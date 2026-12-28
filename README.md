# Wolfshead

A dark, misty third-person werewolf game for the browser. Winter 1316: a bitten woodward has ten nights in the wood to find the first wolf and keep his own name.
Plain scripts, no build step. Serve it over HTTP (`just serve`), then open http://localhost:8123.

It installs as an app (Add to Home Screen, or the install button in the address bar) and plays offline after the first load.

Phone: drag left to walk, drag right to look, pinch on the right to move the camera, buttons to act. Tap the small map to open the large one.
Computer: WASD, mouse, click to strike, Space dodge, Q torch, R drink, E wolf, F speak, kneel or light, Shift walk quietly, M sound, Tab map, wheel or + and - to move the camera, Esc or P menu.

The cube button, or V, looks from above and across, as in the old isometric games. There the mouse is free: drag with the right button, or with a finger, to turn. Pressed again it puts a turned or zoomed view straight, and when there is nothing to put straight it goes back behind the shoulder.

The map stops the night while it is open. Drag to move it, wheel, pinch or + and - to zoom, C to come back to where you are. Click or tap to set a mark: the marker on the ground then leads there by the trails instead of to the night’s goal, until you reach it or take it away. With the keyboard, move with the arrows and press Enter. It never shows wolves or men, and in the Blind Mire it does not show where you are. The small round map can be switched off.

The menu saves (one slot, not in the middle of a fight), loads, starts the night again, or starts over. The furthest night reached is kept by itself, and any night you have reached can be picked on the title page.

Three difficulties, Mild, Even and Cruel, on the title page and in the menu. They can be changed at any time.

| | Night | What it asks |
|---|---|---|
| I | Flour and River Mud | Learn the axe, the torch and the moon. Find Alys at the ford. |
| II | Forty Years of Smoke | Light three guarded kilns to draw Old Harry out. |
| III | The Broken Chapel | Ring the bell and hold the yard. |
| IV | The Blind Mire | Lamp to lamp on a causeway. Some lights are not lamps. |
| V | The Lych Way | Bring Hild and her lantern through alive. |
| VI | Hue and Cry | Men with axes, and you with no torch. Do not be seen. |
| VII | The Shut Doors | Keep three watch fires alight against four waves. |
| VIII | The Wolf’s Night | You are the wolf. Find your name before it runs out. |
| IX | The White Road | Something you cannot kill, and four hearths to run between. |
| X | The Moot Stones | The first wolf, and three endings. |

God mode is a switch in the menu: nothing hurts, blows land six times as hard, and the menu can go to the marker, clear the foes, finish the step or jump to any night. Progress is not recorded while it is on, but Save still writes the slot. Adding `?god` to the address starts with it on and every night open.

`just test` lets a bot play all ten nights on both story paths, then checks saving and offline play. `python3 test/play.py man cruel 4` plays one night at one difficulty. Asset sources are in `credits.txt`.
