import humans,wolf,fur,pack,os
fur.texture('../tex/fur.webp');fur.pelt_texture('../tex/pelt');fur.bark_texture('../tex/bark');fur.fern_texture('../tex/fern.webp');K=humans.build();K['wolf']=wolf.build();pack.write('../models.json',K)
for k,v in K.items():print(k,[(m['mat'],len(m['f'])) for m in v['meshes']])
print(os.path.getsize('../models.json')/1e6,'MB')
