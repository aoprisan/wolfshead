# Wolfshead: notes for Claude Code

- Scripts load in order: three, art, rig, levels, world, map, sound, game. Top-level names are shared globals; `game.js` is one block. No bundler.
- Metres, north is -z, characters face +z at rotation 0. The moon stands in the north, so walking north is into backlight.
- The ten nights are data in `levels.js` (`NIGHTS`): map, look, people, steps. `STEP` in `game.js` has one entry per kind of step (begin, tick, goal, use, fallen, and save, load, locked for saved games); `enter(n, carry)` clears one night and raises the next. A new landmark is a `KIT` entry in `world.js`.
- Tuning is at the top of `game.js`: `RULE`, `HARD` (difficulty multipliers; `even` is all ones), `DENS`, `TALK`. Wolf behaviour is `wolfAI`; states are howl, stalk, charge, strike, stagger, back, flee, dead.
- Mist is a ray-marched pass in `art.js` (`Post.mist`), half resolution. Density is `m.den` in `visuals()`, scaled by the night's `look.mist` and `G.mistK`. It reads the moon's shadow map for the shafts.
- `ground(x,z)` is the only source of height. `TRAILS` and `PLACES` are set per night by `setMap()` and drive terrain, tree clearing and the guide marker.
- `models.json` is generated: change `tools/humans.py`, `tools/wolf.py` or `tools/fur.py`, then `just models`. `moves.json` comes from `tools/mocap.py`.
- The map: `map.js` (`Chart`) only draws, from `MAP`, `ground()`, `TRAILS` and `W.obst`; `game.js` owns the view (`sheet`), the mark (`G.mark`, saved) and the input. `aim()` is where the marker leads: the mark if there is one, else the step's goal. `route(o)` is the way along the trails and `guide(o)` its first turn. `G.mode` is `map` while it is open. On a `blind` night it must not give away where the player is; it never shows foes. A new place needs a name in `PLACE` (`levels.js`) or the night's `map.names`. `view.zoom` is the camera's distance.
- `update(dt)` is rules, `visuals(dt)` is looks. `window.__c` exposes both for tests. A step must not use `t` for a timer: it holds the step's kind. Run `just test` after changing rules, trails or colliders.
- `tools/site.py` (`just site`) builds `_site/`, which is what Pages publishes, and stamps `sw.js` with a content hash and the offline file list. A new top-level folder or non-`.js` file must be added there. Keep every asset local: a CDN breaks offline play. An update takes effect once all open copies of the game are closed. `test/offline.py` builds the site, stops the server and checks that the game still opens and runs.
- Slow devices: the loop lowers resolution, then drops occlusion, then mist steps, then shadows.
- God mode (`god` in `game.js`) is a switch in the menu, on from the start with `?god` (`TESTING`): anything new that can hurt or drain the player should check `god`.
