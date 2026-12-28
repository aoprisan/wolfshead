// Geometry builder, textures, materials and the renderer, including the ray-marched mist.
const T3 = window.THREE;
const V3 = (x, y, z) => new T3.Vector3(x, y, z);
const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const pickOf = a => a[Math.random() * a.length | 0];
let seed = 7; const sr = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (seed / 2147483647) * (b - a); };
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const shared = { uTime: { value: 0 }, uSin: { value: 0 }, uPS: { value: null }, uPD: { value: 10 }, uRes: { value: null }, uCut: { value: 0 }, uGY: { value: 0 }, uSnow: { value: 0 } };

/* ---------- geometry builder: merges primitives with colour, glow and cloth sway ---------- */
class Geo {
  constructor(wuv = 0) { this.w = wuv; this.p = []; this.n = []; this.u = []; this.c = []; this.f = []; }
  add(g, o = {}, col = '#fff', glow = 0, sway = 0) {
    if (g.index) g = g.toNonIndexed();
    const q = o.q || new T3.Quaternion().setFromEuler(new T3.Euler(...(o.r || [0, 0, 0])));
    const s = o.s === undefined ? [1, 1, 1] : Array.isArray(o.s) ? o.s : [o.s, o.s, o.s];
    const m = new T3.Matrix4().compose(V3(...(o.p || [0, 0, 0])), q, V3(...s));
    const nm = new T3.Matrix3().getNormalMatrix(m), P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv;
    const c = new T3.Color(col), v = V3(), n = V3(), flip = s[0] * s[1] * s[2] < 0;
    for (let i = 0; i < P.count; i++) {
      const j = flip ? i - i % 3 + [0, 2, 1][i % 3] : i;
      v.fromBufferAttribute(P, j).applyMatrix4(m); n.fromBufferAttribute(N, j).applyMatrix3(nm).normalize();
      this.p.push(v.x, v.y, v.z); this.n.push(n.x, n.y, n.z); this.c.push(c.r, c.g, c.b);
      this.f.push(glow, typeof sway === 'function' ? sway(v) : sway);
      if (this.w && o.cyl) { this.u.push(U.getX(j) * Math.max(1, Math.round(6.283 * o.cyl / this.w)), v.y / this.w); }
      else if (this.w) { const ax = Math.abs(n.x), ay = Math.abs(n.y), az = Math.abs(n.z), w = this.w; if (ay > ax && ay > az) this.u.push(v.x / w, v.z / w); else if (ax > az) this.u.push(v.z / w, v.y / w); else this.u.push(v.x / w, v.y / w); }
      else this.u.push(U ? U.getX(j) : 0, U ? U.getY(j) : 0);
    }
    return this;
  }
  box(w, h, d, x, y, z, col, glow, r) { return this.add(new T3.BoxGeometry(w, h, d), { p: [x, y, z], r }, col, glow); }
  // bar between two points
  bar(a, b, w, d, col, glow) {
    const A = V3(...a), B = V3(...b), dir = B.clone().sub(A), L = dir.length();
    return this.add(new T3.BoxGeometry(w, L * 1.04, d), { p: A.add(B).multiplyScalar(.5).toArray(), q: new T3.Quaternion().setFromUnitVectors(V3(0, 1, 0), dir.normalize()) }, col, glow);
  }
  // tapered round limb between two points
  limb(a, b, r0, r1, n, col) { const A = V3(...a), B = V3(...b), d = B.clone().sub(A), L = d.length(); return this.add(new T3.CylinderGeometry(r1, r0, L, n, 1, true), { p: A.add(B).multiplyScalar(.5).toArray(), q: new T3.Quaternion().setFromUnitVectors(V3(0, 1, 0), d.normalize()) }, col); }
  // pointed gothic arch; axis 'x' or 'z' is the span direction
  arch(cx, y, cz, half, axis, w, d, col, n = 7, sharp = 1.7) {
    const R = half * sharp, off = R - half, top = Math.acos(off / R), pt = (s, k) => { const a = top * k, h = s * (Math.cos(a) * R - off), v = Math.sin(a) * R; return axis === 'x' ? [cx + h, y + v, cz] : [cx, y + v, cz + h]; };
    for (const s of [-1, 1]) for (let i = 0; i < n; i++) axis === 'x' ? this.bar(pt(s, i / n), pt(s, (i + 1) / n), w, d, col) : this.bar(pt(s, i / n), pt(s, (i + 1) / n), d, w, col);
    return this;
  }
  build() {
    const g = new T3.BufferGeometry(), A = (n, a, k) => g.setAttribute(n, new T3.Float32BufferAttribute(a, k));
    A('position', this.p, 3); A('normal', this.n, 3); A('uv', this.u, 2); A('color', this.c, 3); A('fx', this.f, 2); return g;
  }
  mesh(mat, cast = true) { const m = new T3.Mesh(this.build(), mat); m.castShadow = cast; m.receiveShadow = true; return m; }
}
const Cy = (a, b, h, n = 9, open) => new T3.CylinderGeometry(a, b, h, n, 1, open), Sp = (r, n = 10) => new T3.SphereGeometry(r, n, n * .7 | 0), Bx = (w, h, d) => new T3.BoxGeometry(w, h, d);
const La = (pts, n = 14) => new T3.LatheGeometry(pts.map(p => new T3.Vector2(...p)), n);

/* ---------- textures ---------- */
const TX = {}, TEXN = { wall: 1, ground: 1, rock: 1, lime: 1, cloth: 1, metal: 1, leather: 1, wood: 1, pelt: 1, bark: 1, fern: 0, hair: 0, fur: 0, skin_old: 0, skin_f: 0, skin_m: 0 };
async function loadArt(step) {
  const jobs = [], L = new T3.TextureLoader(), get = (k, f, srgb) => jobs.push(L.loadAsync(f).then(t => { t.wrapS = t.wrapT = T3.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = T3.SRGBColorSpace; TX[k] = t; }));
  for (const k in TEXN) { get(k, `tex/${k}.webp`, true); if (TEXN[k]) get(k + '_n', `tex/${k}_n.webp`); } get('metal_r', 'tex/metal_r.webp');
  let done = 0; const all = jobs.length + 1; jobs.push(loadModels()); jobs.forEach(j => j.then(() => step(++done / all))); await Promise.all(jobs);
}
const pbr = (k, o = {}) => ({ map: TX[k], normalMap: TX[k + '_n'] || null, roughnessMap: TX[k + '_r'] || null, ...o });

/* ---------- materials ---------- */
const charUniforms = rim => ({ uFlash: { value: 0 }, uDis: { value: 0 }, uRK: { value: .1 }, uRim: { value: new T3.Color(rim) }, uTime: shared.uTime, uGhost: { value: 0 }, uPS: shared.uPS, uPD: shared.uPD, uRes: shared.uRes });
/* Seen from above: the wood is thinned over head height, and what stands between the camera and the player is cut away. uCut 0 to 1 is how much of it, uGY the ground under the player. */
const CUT = `if(uCut>.01){float hh=vCY-uGY,rr=length((gl_FragCoord.xy/uRes*2.-1.-uPS)*vec2(uRes.x/uRes.y,1.)),nn=fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584))));
      if(uCut*max(smoothstep(3.,6.,hh),vViewPosition.z<uPD-1.2&&hh>.5?1.-smoothstep(.45,.7,rr):0.)>nn)discard;}`;
function living(m, u, skin, still) { // adds glow, cloth sway, hit flash, dissolve, and see-through for giants
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); if (still) for (const k of ['uSnow', 'uCut', 'uGY']) s.uniforms[k] = shared[k];
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 fx;varying float vGl;varying vec3 vOP;uniform float uTime;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGl=fx.x;vOP=position;transformed.z+=(sin(uTime*1.7+position.y*3.+position.x*2.)+.4*sin(uTime*3.9+position.x*9.))*fx.y;transformed.x+=cos(uTime*1.3+position.y*2.5+position.z*4.)*fx.y*.6;');
    if (still) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vCY;').replace('#include <project_vertex>', '#include <project_vertex>\n{vec4 q=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;\n#endif\nvCY=(modelMatrix*q).y;}');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying float vGl;varying vec3 vOP;uniform float uFlash,uDis,uRK,uGhost,uPD;uniform vec3 uRim;uniform vec2 uPS,uRes;uniform float uSnow;${still ? 'varying float vCY;uniform float uCut,uGY;' : ''}
      float h3(vec3 p){return fract(sin(dot(floor(p),vec3(12.99,78.23,37.72)))*43758.5);}
      float n3(vec3 p){vec3 f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(p),h3(p+vec3(1,0,0)),f.x),mix(h3(p+vec3(0,1,0)),h3(p+vec3(1,1,0)),f.x),f.y),mix(mix(h3(p+vec3(0,0,1)),h3(p+vec3(1,0,1)),f.x),mix(h3(p+vec3(0,1,1)),h3(p+vec3(1,1,1)),f.x),f.y),f.z);}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      float dn=1.;if(uDis>0.){dn=n3(vOP*26.)*.55+n3(vOP*9.)*.45;if(dn<uDis)discard;}
      if(uGhost>.5&&vViewPosition.z<uPD-.9){vec2 gp=(gl_FragCoord.xy/uRes*2.-1.-uPS)*vec2(uRes.x/uRes.y,1.);if(length(gp)<.75&&fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584))))<.8)discard;}
      ${still ? CUT : ''}`)
      .replace('#include <normal_fragment_maps>', still ? `#include <normal_fragment_maps>
      {float up=uSnow*smoothstep(.25,.7,abs((vec4(normal,0.)*viewMatrix).y)+.3*n3(vOP*5.)-.15);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.55,.60,.67),up);totalEmissiveRadiance+=vec3(.020,.024,.031)*up;}` : '#include <normal_fragment_maps>')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      float rm=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);
      totalEmissiveRadiance+=vColor*vGl*3.2+uRim*rm*uRK+(diffuseColor.rgb*1.5+vec3(.05,.01,.01))*uFlash;
      ${skin ? 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(.10,.035,.02)*(1.-rm);' : ''}
      if(uDis>0.)totalEmissiveRadiance+=vec3(.55,.68,.85)*1.6*(1.-smoothstep(uDis,uDis+.09,dn));`);
  }; m.customProgramCacheKey = () => 'living' + !!skin + !!still; m.u = u; return m;
}
const stoneMat = (t, o = {}) => living(new T3.MeshStandardMaterial({ ...t, vertexColors: true, roughness: .92, envMapIntensity: .5, ...o }), charUniforms('#000'), 0, 1);
const charMat = (rim, o = {}) => living(new T3.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: .1, side: T3.DoubleSide, ...o }), charUniforms(rim));
const SLOT = {
  skin: k => ({ map: TX[k], bumpMap: TX[k], bumpScale: 1.6, roughness: .52, envMapIntensity: .5 }), plain: () => ({ roughness: .22 }),
  hide: () => ({ ...pbr('pelt'), color: new T3.Color(2.6, 2.6, 2.6), roughness: .6, envMapIntensity: .5 }), fur: () => ({ map: TX.fur, alphaTest: .42, roughness: .72, side: T3.DoubleSide, envMapIntensity: .45, color: new T3.Color(2, 2, 2) }),
  cloth: () => ({ color: new T3.Color(2.5, 2.5, 2.5), ...pbr('cloth'), roughness: .93, envMapIntensity: .4, side: T3.DoubleSide }), leather: () => ({ color: new T3.Color(2.6, 2.6, 2.6), ...pbr('leather'), roughness: .6, side: T3.DoubleSide }), metal: () => ({ color: new T3.Color(1.6, 1.6, 1.6), ...pbr('metal'), roughness: 1, metalness: .9, envMapIntensity: 2, side: T3.DoubleSide }),
  wood: () => ({ color: new T3.Color(1, 1, 1), ...pbr('wood'), roughness: .75 }), hair: () => ({ color: new T3.Color(2, 2, 2), map: TX.hair, alphaTest: .45, roughness: .45, side: T3.DoubleSide })
};
// one set per creature: every surface shares the same uniforms, so a hit or a death touches all of it
class CharSet { constructor(rim) { this.u = charUniforms(rim); this.m = {}; } get(slot, skin) { return this.m[slot] ||= living(new T3.MeshStandardMaterial({ vertexColors: true, ...SLOT[slot](skin) }), this.u, slot === 'skin'); } free() { for (const k in this.m) this.m[k].dispose(); } }
const addShader = (vs, fs, u = {}, o = {}) => new T3.ShaderMaterial({ uniforms: { uTime: shared.uTime, uSin: shared.uSin, ...u }, vertexShader: vs, fragmentShader: fs, transparent: true, depthWrite: false, blending: T3.AdditiveBlending, side: T3.DoubleSide, ...o });
const UVV = 'varying vec2 vU;void main(){vU=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const NOISE = 'float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return ns(p)*.5+ns(p*2.1+7.)*.3+ns(p*4.3+3.)*.2;}';

/* ---------- post: mist, occlusion, bloom, grade, grain ---------- */
function noise3D(n = 32) { // tileable value noise, two octaves, sampled by the mist
  const R = new Float32Array(n * n * n), rn = new T3.Data3DTexture(new Uint8Array(n * n * n), n, n, n); let q = 91; const rr = () => (q = (q * 16807) % 2147483647) / 2147483647;
  for (const [c, w] of [[8, .55], [16, .3], [32, .15]]) { const g = Array.from({ length: c * c * c }, rr), G = (x, y, z) => g[(x % c) + (y % c) * c + (z % c) * c * c]; let i = 0;
    for (let z = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, i++) { const X = x * c / n, Y = y * c / n, Z = z * c / n, a = X | 0, b = Y | 0, d = Z | 0; let u = X - a, v = Y - b, t = Z - d; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); t = t * t * (3 - 2 * t); const L = (p, r, k) => p + (r - p) * k;
      R[i] += w * L(L(L(G(a, b, d), G(a + 1, b, d), u), L(G(a, b + 1, d), G(a + 1, b + 1, d), u), v), L(L(G(a, b, d + 1), G(a + 1, b, d + 1), u), L(G(a, b + 1, d + 1), G(a + 1, b + 1, d + 1), u), v), t); } }
  for (let i = 0; i < R.length; i++) rn.image.data[i] = clamp((R[i] - .22) / .56) * 255; rn.format = T3.RedFormat; rn.minFilter = rn.magFilter = T3.LinearFilter; rn.wrapS = rn.wrapT = rn.wrapR = T3.RepeatWrapping; rn.unpackAlignment = 1; rn.needsUpdate = true; return rn;
}
class Post {
  constructor(r, q) {
    this.r = r; this.cam = new T3.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new T3.Mesh(new T3.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sc = new T3.Scene(); this.sc.add(this.q); const V2 = () => ({ value: new T3.Vector2() }), N = () => ({ value: null });
    const M = (fs, u) => new T3.ShaderMaterial({ uniforms: u, vertexShader: 'varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 vU;' + fs, depthTest: false, depthWrite: false });
    this.bright = M('uniform sampler2D t;uniform vec2 px;void main(){vec3 c=vec3(0);for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,mod(float(i),2.)<.5?-1.:1.)*px;c+=min(max(texture2D(t,vU+o).rgb,vec3(0.)),vec3(8.));}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.7,2.2,l),1.);}', { t: N(), px: V2() });
    this.blur = M('uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,vU).rgb*.227;c+=(texture2D(t,vU+d*1.385).rgb+texture2D(t,vU-d*1.385).rgb)*.316;c+=(texture2D(t,vU+d*3.23).rgb+texture2D(t,vU-d*3.23).rgb)*.0703;gl_FragColor=vec4(c,1.);}', { t: N(), d: V2() });
    this.ao = M(`uniform sampler2D d;uniform vec2 px,k;uniform float n,f;float z(vec2 u){float v=texture2D(d,u).r;return n*f/(f-v*(f-n));}vec3 P(vec2 u){float q=z(u);return vec3((u*2.-1.)*k*q,q);}
      void main(){vec3 p=P(vU);if(p.z>26.){gl_FragColor=vec4(1.);return;}vec3 a=P(vU+vec2(px.x,0.))-p,a2=p-P(vU-vec2(px.x,0.)),b=P(vU+vec2(0.,px.y))-p,b2=p-P(vU-vec2(0.,px.y));if(abs(a2.z)<abs(a.z))a=a2;if(abs(b2.z)<abs(b.z))b=b2;vec3 N=normalize(cross(b,a));if(N.z>0.)N=-N;
      float r=.55/p.z/k.y*.5,o=0.,s=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283;for(int i=0;i<9;i++){float t=(float(i)+.5)/9.,g=s+float(i)*2.4;vec2 u=vU+vec2(cos(g)*k.y/k.x,sin(g))*r*t;vec3 v=P(u)-p;float l=length(v);o+=max(0.,dot(v/l,N)-.12)*smoothstep(1.,.15,l);}
      gl_FragColor=vec4(clamp(1.-o/9.*2.4,0.,1.),p.z*.02,0.,1.);}`, { d: N(), px: V2(), k: V2(), n: { value: .12 }, f: { value: 300 } });
    this.aob = M('uniform sampler2D t;uniform vec2 px;void main(){vec2 c=texture2D(t,vU).rg;float s=0.,w=0.;for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){vec2 q=texture2D(t,vU+(vec2(float(x),float(y))+.5)*px).rg;float k=exp(-abs(q.g-c.g)*220.);s+=q.r*k;w+=k;}gl_FragColor=vec4(s/max(w,.001),c.g,0.,1.);}', { t: N(), px: V2() });
    // the mist: density falls with height above the ground, drifts, and is lit by the moon (through the trees' shadows), the torch and nearby fires
    this.mist = M(`precision highp sampler3D;uniform sampler2D d,sm;uniform sampler3D nz;uniform mat4 ipv,sv;uniform vec3 cp,md,mc,ac;uniform vec4 L[4];uniform vec3 LC[4];uniform float uTime,den,fall,gy,n,f,shad,seed;
      float un(vec4 v){return dot(v,vec4(1.,1./256.,1./65536.,1./16777216.)*(255./256.));}
      void main(){float z=texture2D(d,vU).r;vec4 w=ipv*vec4(vU*2.-1.,z*2.-1.,1.);vec3 r=w.xyz/w.w-cp;float D=length(r);r/=D;D=min(D,70.);
      float j=fract(52.98*fract(dot(gl_FragCoord.xy+seed,vec2(.0671,.00584)))),T=1.,pt=0.;vec3 S=vec3(0.);float mu=dot(r,md),ph=.13+.55*pow(max(0.,mu*.5+.5),9.)+1.5*pow(max(0.,mu),42.);
      for(int i=0;i<STEPS;i++){float u=(float(i)+1.)/float(STEPS),t=D*u*u*(.35+.65*u),dt=t-pt;vec3 p=cp+r*(pt+dt*j);pt=t;
        float nn=texture(nz,p*vec3(.036,.075,.036)+vec3(uTime*.010,-uTime*.004,uTime*.006)).r*.72+texture(nz,p*.13-vec3(uTime*.02,0.,-uTime*.013)).r*.38;
        float h=max(0.,p.y-gy),e=den*(exp(-h*fall)*(.25+2.1*nn*nn)+.045+.6*exp(-h*2.2)*nn),a=1.-exp(-e*dt);
        float s=1.;if(shad>.5){vec4 q=sv*vec4(p,1.);vec3 c=q.xyz/q.w;if(all(greaterThan(c,vec3(0.)))&&all(lessThan(c,vec3(1.))))s=step(c.z-.002,un(texture2D(sm,c.xy)));s=.12+.88*s;}
        vec3 l=ac+mc*ph*s;for(int k=0;k<4;k++){vec3 v=L[k].xyz-p;float q=dot(v,v);l+=LC[k]*L[k].w/(q+.35)*exp(-sqrt(q)*.16);}
        S+=T*a*l;T*=1.-a;}
      gl_FragColor=vec4(S,T);}`, { d: N(), sm: N(), nz: { value: noise3D() }, ipv: { value: new T3.Matrix4() }, sv: { value: new T3.Matrix4() }, cp: { value: V3() }, md: { value: V3() }, mc: { value: new T3.Color() }, ac: { value: new T3.Color() }, L: { value: Array.from({ length: 4 }, () => new T3.Vector4()) }, LC: { value: Array.from({ length: 4 }, () => V3()) }, uTime: shared.uTime, den: { value: .1 }, fall: { value: .3 }, gy: { value: 0 }, n: { value: .12 }, f: { value: 300 }, shad: { value: 1 }, seed: { value: 0 } });
    this.mist.defines = { STEPS: q.steps };
    this.mb = M('uniform sampler2D t,d;uniform vec2 px;uniform float n,f;float z(vec2 u){float v=texture2D(d,u).r;return n*f/(f-v*(f-n));}void main(){float c=z(vU),w=0.;vec4 s=vec4(0.);for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){vec2 u=vU+vec2(float(x),float(y))*px;float k=exp(-abs(z(u)-c)/(c*.06+.05))*exp(-float(x*x+y*y)*.16);s+=texture2D(t,u)*k;w+=k;}gl_FragColor=s/max(w,1e-4);}', { t: N(), d: N(), px: V2(), n: { value: .12 }, f: { value: 300 } });
    this.comp = M(`uniform sampler2D t,b1,b2,ao,ms;uniform float uTime,uBeast,uHurt,uFade,uEye;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}
      vec3 film(vec3 x){return (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);}
      void main(){vec2 q=vU-.5;vec2 u=vU+q*dot(q,q)*.10*uBeast;vec3 c=texture2D(t,u).rgb;float l0=dot(c,vec3(.3,.59,.11));c*=mix(texture2D(ao,u).r,1.,smoothstep(.4,1.6,l0));vec4 m=texture2D(ms,u);float g=max(0.,max(c.r,c.g)-1.5)*.35;c=c*max(m.a,min(.6,g))+m.rgb;
      c+=texture2D(b1,u).rgb*.10*(.3+m.a)+texture2D(b2,u).rgb*.20*(.3+m.a);c*=1.5;c=film(max(vec3(0.),c-.004));
      float l=dot(c,vec3(.3,.59,.11)),warm=smoothstep(.02,.22,c.r-c.b);vec3 cold=vec3(l)*mix(vec3(.80,.94,1.16),vec3(1.,1.01,1.03),smoothstep(.05,.6,l));c=mix(mix(c,cold,.62),c,warm*.75);
      vec3 be=mix(vec3(l*l*1.7+l*.25)*vec3(.92,1.,1.06),vec3(c.r*1.25,l*.3,l*.25),smoothstep(.12,.3,c.r-c.g*1.1));c=mix(c,be,uBeast*.85);
      float v=dot(q,q);c*=1.-v*1.25;c=mix(c,vec3(.20,.008,.008)*(l+.25),clamp(v*2.8*uHurt,0.,.8));
      c=pow(clamp(c,0.,1.),vec3(1./2.2));vec2 gp=floor(gl_FragCoord.xy/1.5);float gr=(h(gp+fract(uTime)*917.)-.5)+.5*(h(floor(gp/2.)+fract(uTime*1.3)*311.)-.5);c+=gr*.062*(1.-l*.7);gl_FragColor=vec4(c*uFade,1.);}`,
      { t: N(), b1: N(), b2: N(), ao: N(), ms: N(), uTime: shared.uTime, uBeast: { value: 0 }, uHurt: { value: 0 }, uFade: { value: 1 } });
    const RT = (s, o = {}) => new T3.WebGLRenderTarget(4, 4, { type: T3.HalfFloatType, samples: s, depthBuffer: !!s, ...o });
    this.white = new T3.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); this.white.needsUpdate = true; this.main = RT(q.msaa); this.main.depthTexture = new T3.DepthTexture(4, 4, T3.UnsignedIntType); this.o = [0, 1].map(() => new T3.WebGLRenderTarget(4, 4, { depthBuffer: false })); this.a = [RT(0), RT(0)]; this.b = [RT(0), RT(0)]; this.m = [RT(0), RT(0)]; this.pv = new T3.Matrix4();
  }
  size(w, h) { this.main.setSize(w, h); this.a.forEach(t => t.setSize(w >> 2, h >> 2)); this.b.forEach(t => t.setSize(w >> 4, h >> 4)); this.o.forEach(t => t.setSize(w >> 1, h >> 1)); this.m.forEach(t => t.setSize(w >> 1, h >> 1)); for (const k of ['ao', 'aob', 'mb']) this[k].uniforms.px.value.set(2 / w, 2 / h); this.bright.uniforms.px.value.set(1 / w, 1 / h); shared.uRes.value.set(w, h); }
  pass(m, to) { this.q.material = m; this.r.setRenderTarget(to); this.r.render(this.sc, this.cam); }
  soft(src, p, n) { const u = this.blur.uniforms; let s = src; for (let i = 0; i < n; i++) { u.t.value = s.texture; u.d.value.set(1 / p[0].width, 0); this.pass(this.blur, p[0]); u.t.value = p[0].texture; u.d.value.set(0, 1 / p[0].height); this.pass(this.blur, p[1]); s = p[1]; } }
  render(scene, cam, moon) {
    const r = this.r, dt = this.main.depthTexture; r.setRenderTarget(this.main); r.render(scene, cam);
    if (!this.lite) { const a = this.ao.uniforms, t = Math.tan(cam.fov * Math.PI / 360); a.d.value = dt; a.k.value.set(t * cam.aspect, t); this.pass(this.ao, this.o[0]); this.aob.uniforms.t.value = this.o[0].texture; this.pass(this.aob, this.o[1]); }
    const m = this.mist.uniforms; m.d.value = dt; m.ipv.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).invert(); m.cp.value.copy(cam.position); m.sv.value.copy(moon.shadow.matrix); m.sm.value = moon.shadow.map ? moon.shadow.map.texture : null; m.shad.value = moon.castShadow && moon.shadow.map && !this.noShafts ? 1 : 0; this.pass(this.mist, this.m[0]);
    this.mb.uniforms.t.value = this.m[0].texture; this.mb.uniforms.d.value = dt; this.pass(this.mb, this.m[1]);
    this.bright.uniforms.t.value = this.main.texture; this.pass(this.bright, this.a[1]); this.soft(this.a[1], this.a, 1); this.soft(this.a[1], this.b, 2);
    const u = this.comp.uniforms; u.t.value = this.main.texture; u.ao.value = this.lite ? this.white : this.o[1].texture; u.ms.value = this.m[1].texture; u.b1.value = this.a[1].texture; u.b2.value = this.b[1].texture; this.pass(this.comp, null);
  }
}

// a cold sky and one low fire, baked once, for wet mud, eyes and iron to reflect
function reflections(r) {
  const s = new T3.Scene(), b = (w, h, d, x, y, z, c, k) => { const m = new T3.Mesh(new T3.BoxGeometry(w, h, d), new T3.MeshBasicMaterial({ color: new T3.Color(c).multiplyScalar(k), side: T3.DoubleSide })); m.position.set(x, y, z); s.add(m); };
  b(60, 40, 60, 0, 14, 0, '#39465a', .34); b(60, .5, 60, 0, -5, 0, '#0c0d0f', .4); b(26, 9, 1, 0, 9, -28, '#93a9c9', 1.5); b(5, 5, 1, -4, 14, -26, '#e4eeff', 9); for (let i = 0; i < 26; i++) { const a = i * 2.4; b(.8, 22, .8, Math.cos(a) * 21, 6, Math.sin(a) * 21, '#07090c', 1); }
  const p = new T3.PMREMGenerator(r), t = p.fromScene(s, .03).texture; p.dispose(); return t;
}
