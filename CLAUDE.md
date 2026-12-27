# Wolfshead: notes for Claude Code

- Scripts load in order: three, art, rig, world, sound, game. Top-level names are shared globals; `game.js` is one block. No bundler.
- Metres, north is -z, characters face +z at rotation 0. The moon stands in the north, so walking north is into backlight.
- Tuning is at the top of `game.js`: `RULE`, `DENS`, `TALK`. Wolf behaviour is `wolfAI`; states are howl, stalk, charge, strike, stagger, back, flee, dead.
- Mist is a ray-marched pass in `art.js` (`Post.mist`), half resolution. Density is `m.den` in `visuals()`, scaled by `G.mistK`. It reads the moon's shadow map for the shafts.
- `ground(x,z)` is the only source of height. `TRAILS` and `PLACES` in `world.js` drive terrain, tree clearing and the guide marker.
- `models.json` is generated: change `tools/humans.py`, `tools/wolf.py` or `tools/fur.py`, then `just models`. `moves.json` comes from `tools/mocap.py`.
- `update(dt)` is rules, `visuals(dt)` is looks. `window.__c` exposes both for tests. Run `just test` after changing rules, trails or colliders.
- `tools/site.py` (`just site`) builds `_site/`, which is what Pages publishes, and stamps `sw.js` with a content hash and the offline file list. A new top-level folder or non-`.js` file must be added there. Keep every asset local: a CDN breaks offline play. An update takes effect once all open copies of the game are closed. `test/offline.py` builds the site, stops the server and checks that the game still opens and runs.
- Slow devices: the loop lowers resolution, then drops occlusion, then mist steps, then shadows.
