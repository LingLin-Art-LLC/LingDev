# LingDev

A scene, timeline and cutscene editor for games written in [Ling](../ling), in the look of
LingStationX. It is itself a Ling program: it runs on the desktop `ling` runtime (Windows, Linux,
macOS) and compiles into a LingOS kernel image as a built-in Raspberry Pi app, the same way
LingStationX does.

```
run.bat                                   # Windows: starts the editor (log in lingdev.log)
ling run --interp ling/main.ling          # any platform, from this folder
ling run --interp ling/main.ling --project projects/Demo/lingdev.toml
```

The engine binary is `../ling/target/release/ling.exe` (built with `cargo build --release --bin ling`
in `../ling`) or an installed `ling` (`cargo install ling-lang`). Set the path in Settings if it is
somewhere else.

![The LingDev editor: a cutscene of the Soul Symphony Ling edition, with the camera, dialog and fx tracks](docs/screenshots/editor-cutscene.jpg)

![Editing the Facility stage of Ling Agent: guards, lights and the extraction point in the 3-D viewport](docs/screenshots/editor-agent.jpg)

## What is in the box

| Area | What you get |
|---|---|
| Scenes | `3d` levels, `2d` menus / HUDs, `cutscene`. A 3D scene names a 2D HUD scene drawn over it; a 2D menu can name a 3D scene drawn behind it. |
| Nodes | box, sphere, cylinder, cone, capsule, torus, plane, model (glb / gltf / lmesh, optional colour cycling), actor (rigged model or orb + controller), light, camera, spawn, trigger, audio, music, midi, 3D text, swarm (stars, wire cubes, orbs), knot (rosette chain of lit cubes), group; panel, label, button (framed or text-row style), image, bar for 2D. |
| Viewport | Orbit / pan / zoom / fly camera, grid, software renderer (wire or flat-lit solid), picking, move / rotate / scale gizmos with snapping, drag-and-drop from the asset browser, scene-camera and cutscene-camera preview. |
| Timeline | Flash-style layers with keyframe diamonds, ruler in seconds and frames, playhead, loop, auto-key, per-key easing (21 curves), key dragging, end-marker. Every transform and the kind-specific numbers can be keyed. |
| Cutscenes | Six tracks: camera (cut, move, orbit, follow), dialog (subtitle + voice file), anim (move node to, show / hide, model clip), audio (sound, music, stop), fx (fade in / out, letterbox, flash, shake), event (go to scene, call script hook, wait, end). Clips drag, resize, split, duplicate; double-click edits. |
| Levels | Spawn points, `solid` boxes / planes the player collides with, trigger zones with actions (`goto:`, `cutscene:`, `say:`, `sound:`, `music:`, `call:`, `set:`, `add:`, `quit`), player controller (WASD / arrows / gamepad, jump, gravity), camera rigs (fixed, orbit, follow, dolly). |
| 2D | Anchored controls (nine anchors), buttons with actions, bars and labels bound to game variables (`health`, `score`, any `game_set` key), images. |
| Scripts | `.ling` files in `scripts/` attached to nodes by name; hooks `_ready _update _draw _input _trigger _hit _net`; a line-based code editor in the dock; runtime API for scenes, variables, sound, music, MIDI beats, AI steering, co-op networking. |
| Audio / music / MIDI | Positional sounds, background music, cutscene voice-over with lengths read from the files, MIDI tracks with a note ribbon and `game_on_beat` for rhythm games (desktop runtime). |
| Build | `ling build` targets: Windows, Linux, macOS, Web, Raspberry Pi kernel image, LingOS app; generated `main.ling`, `Ling.toml`, run and build scripts, a LingOS kernel manifest. |
| FPS stages | `mode=fps` scenes: first-person weapons with viewmodels, guards with patrol / alert / chase AI and articulated idle, walk, run, aim, hit and death poses, zoned damage, blood, decals, muzzle flashes, pickups, keycard doors, consoles, objectives by difficulty, a watch pause screen. The Ling Agent demo is built with it. |
| Breakout + Soul Symphony 2019 | `mode=brick` stages (Ling Breaker demo) and `mode=soul` levels (the 2019 original, ported): textured meshes from SVG, mesh collision, native particles, beat-synced effects from MIDI. |
| Platformer | `mode=story` pages (Moko's Picture Book demo): side-scrolling storybook platforming with fruit goals, enemies that turn into eggs, springs, one-way clouds and egg blocks, all built from tagged box and sphere nodes. |
| Rhythm | `mode=dance` (Dance Ling demo): four-panel step charts with freeze arrows, judgement windows, life, scores and grades, synced to the music's playback position and its transients. |
| Shooter | `mode=hazard` (Ling Hazard demo): an Asteroids-style arena where the music's loudness, transients and energy drive the guns, spawns, bosses and effects. |
| Import | File > Import Ling Game turns an existing Ling game into a project; Soul Symphony's cutscenes, voice-over, models, music and hub level come across. |

## The window

```
 File  Edit  View  Scene  Play  Build  Help                       LingDev - project / scene
 Panels: Hierarchy Assets Inspector Dock   Dock: Timeline Cutscene Script Build Console   [scene v]
 > [] loop  00:00.00 f0   Play   select move rotate scale   solid grid snap autokey campreview  + Add
 +-----------+------------------------------------------------+-----------------+
 | Hierarchy |                                                |  Inspector      |
 |           |             viewport (3D orbit / 2D canvas)    |                 |
 +-----------+                                                |                 |
 | Assets    +------------------------------------------------+                 |
 |           |  dock: timeline | cutscene | script | build | console            |
 +-----------+------------------------------------------------+-----------------+
 nodes keys clips  selected                                   runtime  ms/frame
```

Everything is drawn with the LingStationX toolkit (`core.ling`, `ds.ling`, `icons.ling`): the egui-dark
chrome, ROYGBIV keys, tile lettering, crosshatch buttons.

## Working

1. **File > New Project.** Pick a template: empty 3D scene, 3D level + 2D HUD, 2D menu + 3D
   background, cutscene demo, rhythm / MIDI demo. The folder gets `lingdev.toml`, `Ling.toml`,
   `scenes/`, `scripts/`, `assets/`, the runtime in `rt/`, a generated `main.ling` and `run.bat`.
2. **Add nodes** with Scene > Add, the `+ Add` button, Shift+A, or by dragging a model / sound /
   MIDI / image from the Assets browser into the viewport.
3. **Move things**: Q W E R pick the tool; drag the gizmo axes or the node itself; the Inspector has
   draggable numbers (double-click to type, Shift for fine steps) and a key diamond per property.
4. **Animate**: set the playhead, change a property, press K (or turn Auto Key on). Space plays, L
   loops, `,` and `.` step frames. Right-click a key for its easing.
5. **Cutscene**: Scene > Convert to Cutscene (or a new cutscene scene); right-click a track to add
   clips; the viewport shows the cutscene camera at the playhead; set the Next scene in Scene
   Settings.
6. **Play**: F5 plays the project from its start scene inside the editor, F6 plays the open scene,
   Esc stops. Everything the editor shows is restored afterwards.
7. **Build**: the Build dock tab (Ctrl+B) has one card per target. Build writes
   `build_<target>.bat / .sh` next to `main.ling` and opens it. `Run (ling run)` opens `run.bat`.

Help > Shortcuts lists every key; Help > Scripting Reference lists the hooks and the runtime API.

## Viewport camera

| Input | Action |
|---|---|
| Right-drag | Orbit |
| Middle-drag, Shift + right-drag | Pan |
| Wheel | Zoom |
| Right button + W A S D (Q / E) | Fly |
| F, Home, Numpad 7 / 1 / 3 | Focus selection, reset, top / front / side |
| Camera toolbar button | Look through the scene's camera node |

Runtime cameras are camera nodes with a rig: **fixed** (its pose), **orbit** (around a target node,
distance, pitch, optional spin), **follow** (behind the target, mouse right-drag turns), **dolly**
(its keyed position / rotation on the timeline). Cutscene camera clips override the rig while they
play. Without a camera node the game orbits the player.

## Scripting

A node's Script field names `scripts/<name>.ling`. The generated `main.ling` `use`s every script
and routes the hooks the file defines:

```ling
fn enemy_ready(i) { }                 # once, after the scene loads
fn enemy_update(i, dt) { }            # every frame
fn enemy_draw(i) { }                  # extra drawing after the node
fn enemy_input(i, key) { }            # a key was pressed this frame
fn enemy_trigger(i, other) { }        # a trigger with this script fired (other = the player)
fn enemy_hit(i, other) { }            # the player overlapped this node
fn enemy_net(i, msg) { }              # a network message arrived
```

Inside a hook, `nd_get(i, "px")` / `nd_set(i, "py", v)` read and write the node (columns:
`px py pz rx ry rz sx sy sz col src vis lock tag scr a b c d txt w h anc`). The runtime API lives in
`rt/rt_game.ling` (`game_goto`, `game_push_hud`, `game_play_cutscene`, `game_player`, `game_find`,
`game_spawn`, `game_destroy`, `game_var` / `game_set`, `game_say`, `game_sound`, `game_music`,
`game_sfx`, `game_axis_x/y`, `game_key`, `game_on_beat`, `game_midi_notes`, `net_host_game`,
`net_join_game`), `rt/rt_ai.ling` (`ai_seek`, `ai_flee`, `ai_patrol`, `ai_wander`, `ai_guard`,
`ai_look_at`, `ai_dist`, behaviour trees through `ai_bt`), and `rt/rt_cam.ling`.

Scripts run in the built game and under `ling run main.ling`; the editor's Play uses the built-in
behaviours (controller, rigs, triggers, timelines, cutscenes, HUD buttons) and does not load project
scripts into itself.

## Build targets

| Target | Command written to the build script | Output |
|---|---|---|
| Windows x86-64 | `ling build . --platform win --pack --out dist` | `dist/windows/<name>.exe` |
| Linux x86-64 | `ling build . --platform lin --pack --out dist` | `dist/linux/<name>` |
| macOS | `ling build . --platform mac --pack --out dist` | `dist/macos/<name>` |
| Web | `ling build . --platform web --out dist` | `dist/web/` |
| macOS (Apple Silicon) | `ling build . --platform macarm --pack --out dist` | `dist/macos-arm64/<name>` |
| Raspberry Pi OS (64-bit) | `ling build . --platform pios --pack --out dist` | `dist/linux-arm64/<name>`, for the Pi 3 / 4 / 5 desktop |
| Raspberry Pi (bare metal) | `ling build . --platform rpi --out dist` | `dist/rpi/kernel8.img` |
| LingOS app | `ling build . --platform lingos --out dist` | `dist/apps/<name>.elf` |

**How the desktop builds work.** The generated `Ling.toml` sets `portable = "."`, so the exe runs the
game's `main.ling` on the interpreter, exactly as `ling run --interp main.ling` does. With `--pack`,
the scenes, scripts, runtime and assets are all embedded in that one exe. On first start it unpacks
them to `%TEMP%\ling-pack-<name>`, and later starts reuse what is already there, so big games launch
quickly.

**Linux and Mac from Windows.** These can't be cross-built on Windows: Linux needs the ALSA
libraries, and Mac needs Apple's SDK. On Windows, their build scripts run `ling build` inside the
build-farm Docker image (`fu-build-runner:2030.1`, or the `build_image` setting). Mac works once that
image has a macOS SDK baked in; see `../ling/docker/macos-sdk`.

**Raspberry Pi OS.** The `pios` target builds a normal 64-bit Linux game for the Pi desktop. On
Windows or x86 Linux it builds inside the build-farm image, which has the aarch64 toolchain and
arm64 libraries. On a Pi it builds natively, and there `lin` builds for the Pi too.

**Building on a Pi.** `tools/build_dist.sh linux-arm64` makes `dist/linux-arm64`: LingDev for
Raspberry Pi OS, with an aarch64 `ling` in `bin/`. The editor's Build buttons then work on the Pi.
They run the generated `build_<target>.sh` in a terminal; `lxterminal` on Raspberry Pi OS. Games
need rustup on the Pi (`curl https://sh.rustup.rs -sSf | sh`). The x86 targets (Windows, macOS) go
through Docker there, emulated, so they're slow.

**LingOS and Pi.** The manifest's `entry_os = "main_os.ling"` and `includes_os` make these targets
build the LingOS version of the game. That's the same game on the LingOS platform layer: software
renderer, no audio, read-only files. The project also gets `lingos/Ling.toml`, a kernel manifest
that bundles the game into the LingOS Pi desktop next to LingStationX.

Build and Run start the generated scripts in a terminal window (`tm_sys_run`): `cmd` on Windows,
Terminal on macOS, and on Linux the first terminal it finds (lxterminal on a Raspberry Pi). Without one,
the script runs in the background and logs to `build.log`.

### Raspberry Pi 5 and LingOS

`../LingOS/kernel/rpi-lingdev/Ling.toml` bundles this editor into the Pi kernel image
(`ling build kernel/rpi-lingdev --platform rpi --out dist`, then `live/build-sdcard-rpi.ps1`), and
`kernel/x86_64-lingdev` does the same for the x86-64 desktop image you can boot in QEMU. The LingOS
desktop (`apps/lingdesk`) shows LingDev in the dock and the Applications menu when the image contains
it. LingOS's aarch64 HAL targets the Pi 3 / 4 memory map today; a Pi 5 (BCM2712 + RP1) needs the HAL
follow-up described in `LingOS/live/build-sdcard-rpi.sh` before that board boots it.

### Building LingDev itself

`tools/build_dist.sh` builds the editor for every target this machine can build, into `dist/`:

| Target | Output | How |
|---|---|---|
| Windows x86-64 | `dist/windows/lingdev.exe` with `ling/` and `assets/` | `ling build . --platform win`, with `LING_APP_INTERP=ling` |
| Linux x86-64 | `dist/linux/lingdev` with `ling/` and `assets/` | Built natively in a `rust:1-bookworm` Docker container |
| LingOS x86-64 | `dist/lingos-x86_64/kernel/lingos-lingdev-x86_64` | `ling build kernel/x86_64-lingdev --platform kernel` in `../LingOS` |
| LingOS Raspberry Pi | `dist/lingos-rpi5/rpi/kernel8.img` | `ling build kernel/rpi-lingdev --platform rpi` in `../LingOS` |
| macOS | | Needs Apple's SDK. On a Mac: `LING_APP_INTERP=ling ling build . --platform mac --out dist` |

`LING_APP_INTERP=ling` selects `ling build`'s portable launcher. The executable runs `ling/main.ling`
on the interpreter from the `ling/` folder beside it, so the editor's `use "rt/..."` layout stays
intact. Keep the executable next to its `ling/` and `assets/` folders. Linux is built inside Docker
because the audio, window and gamepad crates need Linux's ALSA, udev and X11 / Wayland libraries,
which do not cross-compile from Windows.

The Pi image builds, but LingOS's aarch64 HAL targets the Pi 3 / 4 memory map. A Pi 5 (BCM2712 + RP1)
needs the HAL follow-up described in `LingOS/live/build-sdcard-rpi.sh` before it boots. Neither LingOS
image was boot-tested here, because no QEMU is installed. On LingOS the editor runs its software
renderer, so the `brick` and `soul` modes, which need the desktop's textured-mesh builtins, do not run there.

On the in-kernel runtime the editor keeps its full interface and the software 3D viewport; it reads
projects from the embedded file table (`includes` in the manifest) and cannot write them yet.

## Soul Symphony

File > Import Ling Game, pick `../soul-symphony-ling`. The importer builds `projects/SoulSymphony`
from the game's own files (models are its `.lmesh` meshes, voice and music stay in its folder):

- **Title**: the original's press-start screen. The five palace pieces sit on the horizon cycling
  colour like the original (`hue=` on the mesh), under the blue title fog and a starry sky. Wire cubes,
  letters and the knotwork rosette drift past. The logo bobs, and "press start" blinks in the Daemon
  font over the pink ink floor. The title plays `SoulSymphony.wav`.
- **Main menu**: the original rows and order (load game, new game, level select, multiplayer,
  options, language, quit). They are plain text rows in the ROYGBIV keys with the ink cursor on the
  selected row, over the original backdrop: the dark fill, warm front light, and the six-petal Celtic
  knot of 30 rainbow cubes lit by three lights circling the knot. The menu plays `Main_Menu.wav`.
  Arrows / W S / gamepad move, Enter / Space / A select, Esc goes back.
- **Level select, multiplayer, options**: the same look. Level select lists the hub and every story
  scene; multiplayer hosts or joins co-op; options sets volume, subtitles and language.
- **14 cutscenes**: intro, prelude, chapters 1 to 8, bonus, finales 1 to 3, with all 263 voiced lines.
  Each line is a dialog clip with its speaker, text and `game/voice/<scene>/NN_<role>_en.wav`, and its
  length is read from the wav. Each line also gets a camera shot that alternates orbit, over-the-shoulder,
  close and wide, the way the original cuts between shots. Letterbox and fades frame each scene, it
  plays the chapter's music, and `Next` follows the story order.
- **Backdrops in each chapter's mood**, built from scene nodes you can edit:

  | Scene | Backdrop |
  |---|---|
  | Intro | Snow-globe planet with a ring, stars, comets |
  | Prelude | Lanterns and falling leaves |
  | Chapter 1 | The marching meadow's trees and fireflies |
  | Chapter 2 | The moon-eye sinking over the old palace, reeds |
  | Chapter 3 | The high court with colour-cycling pillars; the cold comet strikes with a flash and shake |
  | Chapter 4 | The wormhole of spinning rings, bronze drums, the water and fire spirits circling |
  | Chapter 5 | The cold light swelling then shattering, strobes, snow |
  | Chapter 6 | The breathing palace floor, orbiting shards, the plum daemon with gold eyes and wings, the letter ring |
  | Chapter 7 | The star sea with reflections, lantern buoys, the galaxy wheel, the train of light |
  | Chapter 8 | Pop-art colours, the five palace pieces flying home, the letter choir |
  | Finales | The palace floor split by the gap, Coda, the daemon, the spirits, the final chord |
  | Bonus | Coda riding the loop-de-loop |

- **Hub cathedral**: the room from `game/level.ling`, with floor y=3, ceiling -171, walls at
  plus or minus 256, door gaps of plus or minus 40, four corridors and eight pillars. The king, the
  queen and the temple stand in it. You play the orb (`shape=sphere`) and a follow camera tracks you.
  Triggers sit at the wings, and the court trigger plays chapter 1.
- `run_original.bat` plays the original game from its folder.

What stays in the original: the procedurally generated levels, the boss fights, the arcade mode,
saves, and the glyph-baked menus in Thai / Korean / Japanese / Chinese. The LingDev edition speaks
English, with subtitles from the dialogue export.

## Ling Agent (FPS demo)

A small first-person spy shooter in the style of the late-90s console classics ships with the app.
Open it with File > Open Project (`projects/LingAgent`; Help > Rebuild the Ling Agent demo builds it) and press Play, or build it like any project. The
demo is generated by `ling/demo_agent.ling` into `projects/LingAgent`; Help > Rebuild the Ling Agent
demo regenerates it.

![Ling Agent: the Reservoir stage with guards on patrol](docs/screenshots/ling-agent.jpg)

- **Menus**: a title screen over the first stage, a dossier mission select with briefings and
  completed stages ticked, difficulty select (Agent, Special Agent, Elite Agent), and mission
  complete / failed dossiers with time, accuracy, kills and headshots.
- **Stages**:

  | Stage | Objectives (Special Agent) |
  |---|---|
  | Reservoir | Destroy 2 alarm consoles, eliminate 5 hostiles, reach extraction |
  | Facility | Find the keycard, destroy the console, eliminate 6 hostiles, reach extraction |
  | Bunker | Recover the data disk, eliminate all hostiles, reach extraction |

  Agent keeps only the first objective plus extraction. Elite makes guards faster and more accurate.
- **Arsenal**: slappers, PK9 silenced pistol, Vole SMG, D5 assault rifle and riot shotgun. Each has
  its own viewmodel, rate, spread, recoil, magazine and reload, muzzle flash, light and ejected brass.
- **Guards**: soldier, guard, scientist and officer looks. They patrol, spot you by line of sight,
  hear gunfire, chase, aim and fire back. Animations cover idle, walk, run, aim, hit flinch and three
  death falls. Hits are zoned: headshots kill, legs take less. Blood sprays onto nearby walls and
  pools under bodies, and a dead guard drops his weapon.
- **World**: bullet holes, scorch and blood decals, sparks, debris and smoke, pickups for weapons,
  ammo, body armour and mission items, sliding doors that open as you approach (some need a
  keycard), destructible consoles, and the health / armour arcs shown when you are hit.

- **Music**: CC0 tracks from OpenGameArt, credited in `assets/music/agent/CREDITS.txt`. The title
  plays "Spy running theme" (sauer2), the dossier menus "The Quiet Spy" (HydroGene), Reservoir
  "Covert Action" (congusbongus), Facility "Sneaking into the Robot Factory" (Umplix), Bunker
  "Infiltration" (Adiutorium), and the complete / failed screens two more tracks from Umplix's Sneaky
  Music Pack. Rebuilding the demo copies them into the project's `assets/music`. A scene keeps the
  track already playing when its `music` is the same file.
- **Mouse look**: the mouse is captured in the standalone game and in editor Play, and turning is
  unlimited. P / Tab shows the cursor again on the watch; Esc stops Play in the editor.

Controls:

| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Move / strafe | W A S D | Left stick |
| Look | Mouse (captured), arrows, Page Up / Down | Right stick |
| Fire | Left mouse, Ctrl | Right trigger |
| Reload | R | |
| Weapon | 1 to 5, Q / E, mouse wheel | |
| Watch (pause, objectives) | P, Tab, Esc | |
| Abort mission | Q on the watch | |

Make your own stage: Scene > Add FPS > Make stage sets `mode=fps` on the scene, then add guards,
pickups, doors, consoles and the exit from the same menu. Node options live in the Inspector's ex
field, for example `weapon=smg;look=officer;patrol=4_0_4_8` on a guard or `lock=keycard` on a door.
The scene's `obj=consoles_2,kill_5,item_keycard,exit` lists its objectives.

## Ling Breaker (3-D breakout demo)

Help > Rebuild the Ling Breaker demo builds `projects/LingBreaker` from `ling/demo_breaker.ling` and
LingDev's audio; File > Open Project opens it. Scenes with `mode=brick` run the breakout runtime in `ling/rt/rt_brick.ling`.

![Ling Breaker: Prism Garden, a firework burst and a falling power-up](docs/screenshots/ling-breaker.jpg)

![Stage 5, Ling Star, open in the editor: every brick is a box node you can move or retype](docs/screenshots/editor-breaker.jpg)

- **Look**: cel shading with a depth buffer, ink outlines, FXAA and bloom. The field is a neon
  grid whose tiles glow under the ball, with rails along the walls, a star field, nebula glows and
  a ringed planet behind it.
- **Physics**: the ball moves in sub-steps no longer than 0.12 units, so it never tunnels. It
  bounces off rounded brick corners, and the paddle is a capsule that aims the ball by where it hits
  and by the paddle's own motion. The speed rises with each paddle hit, and near-flat paths are
  pushed back to the field.
- **Impacts**: every brick hit bursts the ball like a firework shell. Broken bricks shatter into
  tumbling debris, bombs set off chain reactions, and the camera shakes and the screen flashes.
- **Bricks**:

  | Kind (`t=`) | Behaviour |
  |---|---|
  | `normal` | One hit; the colour follows the row |
  | `tough` | Two or three hits (`hp=`), cracks as it takes damage |
  | `steel` | Unbreakable, except by the fireball |
  | `bomb` | Explodes and takes its neighbours with it |
  | `crystal` | Shatters and always drops a power-up |
  | `gold` | 500 points and a sparkle |

  Any brick can carry `drop=E` (or another letter) and `slide=amplitude` to move side to side.
- **Power-ups**: E expand, M multiball, L laser, S slow, F fireball, C catch, B shield,
  1 extra life, and R shrink (a bad one). An extra life also comes every 25,000 points.
- **Music**: your own masters, `Main_Menu`, `Pepper`, `Progress`, `KooKooClock`, `Battle` and
  `ChipTuneTwo`. `tools/make_breaker_audio.py` converts them, reads their MIDI, and writes a
  `.beats` file for each with the tempo, key and onset times. Kicks pump the bricks and the floor,
  snares flash the rails, bass notes light the paddle and hats twinkle the stars.
- **Sound**: 22 effects are synthesised by the same tool. The brick chimes are one bell, pitched
  per row into the song's pentatonic scale.
- **Screens**: the title over a turning stage, stage select, game over and victory, with a
  saved high score.

| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Move paddle | Mouse (captured), A D, arrows | Left stick |
| Launch / fire lasers | Click, Space | A, right trigger |
| Pause | P (Esc in a built game) | |
| Quit to game over (paused) | Q | |

`--autoplay` makes the paddle play by itself, for attract loops and tests.

## Soul Symphony (2019 original)

`projects/SoulSymphonyZH` is the original Panda3D Soul Symphony (`../soul-symphony-zh`) ported to
Ling. Open it with File > Open Project. Scenes with `mode=soul` run
`ling/rt/rt_soul.ling`.

![The 2019 title: rings of Daemon glyphs, the star mandalas and the colour-cycling logo](docs/screenshots/soul-symphony-2019-title.jpg)

![level02 with its traced floor pattern, colour cycling, falling stars and the minimap](docs/screenshots/soul-symphony-2019-level.jpg)

The assets are imported by `projects/SoulSymphonyZH/tools/ssz_import.py`, which needs Panda3D,
Pillow and `vtracer`:

- **Levels and models**: the `.bam` files become `.ltm` textured meshes at their original scale.
  Panda's Z-up axes are converted to Ling's Y-down ones. Each level also gets a `.marks` file of
  its portals, NPCs, letter mounts, monsters and player start.
- **Textures**: 300 floor, wall and ceiling patterns, 209 stars, the NPC faces and emblems, the
  ball, the portals and the title art are traced into gzipped SVG (`.svgz`). That is 329 MB of PNG
  in 22 MB.
- **Audio and fonts**: the sound effects, the 61-track OGG soundtrack (Ling decodes OGG), and the
  Daemon / Chesilin / Note / Music and Chinese text fonts are copied as they are.

What it reproduces from the original:

- **Title**: 16 rings of 16 wireframe Daemon glyphs turning under a tumbling camera, the two
  star mandalas pulsing and rolling at plus or minus 60 degrees a second, the colour-cycling Chinese
  logo, and the title theme.
- **Ball**: radius 1.5, mass 4, restitution 0.75, gravity 9.81 x 8. Force 100 along the world axes,
  torque on Q / E, an impulse-160 double jump, the Shift brake, and the trigram ball textures
  rolling with the motion. The camera sits at ball + (0, -48, +30) with a 40-degree lens.
- **Levels**: a random floor, wall and ceiling pattern per visit, UVs scrolling and scaling with the
  level clock, colour-cycled translucent surfaces, falling star sprites, frame-blur trails, and
  random soundtrack tracks.
- **World**: spinning letters (+1 each), portals you hold jump at and release to warp, NPCs with
  names and poems, the rainbow health strip, the score in a random Chinese font, the tilted
  minimap, and the bounce, roll, pickup and warp sounds.

What changed from the original:

- **The hub**: `level00` is the hub, and its letters are spinning Note / Music glyphs.
- **See-through walls**: walls and ceilings between the camera and the ball fade in a soft circle
  around it. The floor is left out, so slopes under the ball no longer get a dark bite cut into them.
- **Shadow**: a ray straight down finds the ground under the ball, and a soft shadow is laid on
  that plane, so it follows slopes. It widens and fades as the ball rises.
- **Shockwaves**: a landing sends rings across the floor. They're stronger, faster and wider the
  harder the ball lands. Per pixel, each ring bends the floor texture (refraction) and shades its
  slopes like a bump map.
- **Music**: an 8192-point FFT (4096 frequency bands) of the playing track is summed into seven
  bands, each driving one part of the level: the floor, walls (and torches), ceiling, ball, letters,
  portals and NPCs. Each part flashes toward white and swells on its band's hits.
- **Sharper look**: the vector textures are rasterised at 1024 px and FXAA is off. Only the frame
  blur softens the picture.
- **Letters**: solid filled glyphs instead of outlines.
- **Zoom**: the mouse wheel moves the camera towards or away from the ball (0.3x to 2.6x).
- **Light and fog**: torches every other wall block light the corridors per pixel, and a little
  dark fog sinks the far level into the night.
- **Depth**: surfaces are sorted with a depth buffer.
- **Colour**: every surface and item steps through red, orange, yellow, green, blue, indigo and
  violet every frame, each with its own offset.
- **Monsters**: the yin-yang monsters wander and bounce. Yin costs health and yang heals.
- **Dropped**: the Panda3D splash is gone, and the broken `[` / `]` camera roll is not copied.

Controls are the original's: W A S D / arrows, Q / E, Space (jump, talk, warp), Shift (brake),
left / right stick, A, B, Start, Enter on the title, Esc to quit, and F11 for a screenshot.

## Moko's Picture Book (kawaii platformer demo)

Help > Rebuild Moko's Picture Book builds `projects/MokoStory` from `ling/demo_story.ling`; File >
Open Project opens it. Scenes with
`mode=story` run the side-scrolling storybook runtime in `ling/rt/rt_story.ling`. It plays like
Yoshi's Story, with its own pastel cast: Moko is a pink dino-pup, and the enemies are puffs.

![Rainbow Picnic: Moko under the rainbow, with a banana arc and cloud faces bobbing to the beat](docs/screenshots/moko-rainbow-picnic.jpg)

![Candy Cloud Heights: a lucky fruit chain, three in a row](docs/screenshots/moko-candy-clouds.jpg)

- **Moko**:
  - Runs, and jumps higher the longer the button is held. Jumps get a buffer and coyote time.
  - Holding jump while falling flutters ("pa-pa-pa"). The flutter has a limited burst.
  - Down in the air does a spinning ground pound.
  - The tongue eats fruit and swallows puffs, which turn into eggs. Up to six eggs follow Moko in
    a trail and can be thrown.
- **Health**: the smile flower's eight petals. Hearts give two back. A fall puts Moko back at the
  last safe spot.
- **Pages**: eat 30 fruits to clear a page.
  - Each page has a lucky fruit, and lucky fruit counts three. So do melons.
  - Egg blocks give eggs when bumped from below. Springs bounce Moko up, and cloud platforms are
    one-way.
  - Puffs come in three kinds: walkers, which turn at ledges; flyers; and spiky ones, which can
    only be hit with eggs or a pound.
- **The four pages**: Marshmallow Meadow, Candy Cloud Heights, Sleepy Moon Forest (a night page
  with springs and spiky puffs) and Rainbow Picnic.
  - There is a title screen over a turning page and a page select that shows each page's best
    result.
  - The clear screen shows fruits, melons, time and hearts.
- **Look**: soft toon shading with ink outlines and bloom. Flowers sway, and trees and cloud faces
  bob to the music. Fruits pop with sparkles.
  - Scenery far from the camera is culled, and spheres get fewer segments as they shrink on screen.
  - The HUD is drawn after the post chain (`flush_post`), so it stays crisp.
- **Music and sound**: your own masters, `MoonToys` (title), `Theme of the Marching Meadow`,
  `Pelipo`, `MoonTime` and `BirdEye`. `tools/make_story_audio.py` converts them and writes `.beats`
  files from the MIDI where there is one; the other pages bob at a steady tempo. The same tool
  synthesises 19 effects: boings, the flutter, the tongue slurp, nom and gulp, egg pops, the pound
  thump, the fruit chimes (one bell, pitched along a major scale), the page turn and the clear
  fanfare.

| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Move | A D, arrows | Left stick |
| Run | Shift | X |
| Jump / flutter (hold) | Space, W, up | A |
| Ground pound (in the air) | S, down | Stick down |
| Tongue | J, X, left click | B |
| Throw egg | K, C, right click | Y |
| Pause | P (Esc in a built game); Q quits to the pages | |

`--autoplay` makes Moko walk the page by itself.

## Dance Ling (rhythm game demo)

Help > Rebuild Dance Ling builds `projects/DanceLing`; File > Open Project opens it.
Rebuild Dance Ling regenerates it. It's a four-panel dance game in the style of DDR with the look
of Rez: you fly a neon wireframe tunnel, and every hit plays a note. The whole game runs in one
`mode=dance` scene (`ling/rt/rt_dance.ling`).

![Dance Ling: rainbow arrows tinted by beat position, a Marvelous, the wireframe tunnel](docs/screenshots/dance-ling-play.jpg)

![The title menu over the spectrum ring, crystal facets and glass polyhedra](docs/screenshots/dance-ling-title.jpg)

![Results: AAA, a Marvelous full combo, the achievements it unlocked](docs/screenshots/dance-ling-results.jpg)

- **Modes**:
  - **Game Start**: three stages. An AA or better on the final stage opens the **Extra Stage**,
    played on the Challenge chart with the Risky gauge, where one miss ends it.
  - **Free Play**: play any song, any number of times.
  - **Nonstop**: a course of songs played back to back, with the gauge carried between them.
  - **Challenge**: the same courses on the LIFE4 battery gauge.
  - There are four courses: Pelipo Trilogy, Skyward, Kento Rush and Ling Marathon (every song).
- **Music and charts**: seven of your remixes from `assets/music/dance-ling/`.
  `tools/make_dance_audio.py` converts and analyses them with librosa: the beat grid (beat tracking,
  then a straight-line fit so it never drifts), the key, per-beat loudness, and the transients in
  three bands (kick, snare, hats). It writes five charts per song, Beginner, Easy, Normal, Hard and
  Challenge, with every note on a detected transient.
  - Notes go where the music hits hardest, compared with the local loudness, so breakdowns thin
    out.
  - Lanes follow the band that hit. Jumps land on the strongest downbeats, and long gaps over
    sustained sound become freeze arrows.
- **Arrows**: each body is tinted by where the note lands in the beat. Quarters are red, eighths
  blue, sixteenths yellow, and off-grid notes (32nds, swing) green. A rainbow runs through each
  arrow's glow and double rim, a shine sweeps across it every beat, and arrows bounce on the beat.
- **Options** (Tab on the song wheel):
  - Speed x1 to x8.
  - Boost or Brake.
  - Hidden, Sudden or Stealth.
  - Mirror, Left, Right or Shuffle.
  - Reverse scroll, Dark (no receptors), and Little (no 16ths).
  - The gauge: Normal, LIFE4 or Risky.
  - The timing offset, in 5 ms steps.
- **Judging**: Marvelous within 25 ms, Perfect 50, Great 95, Good 140. A note counts as missed after
  180 ms. FAST or SLOW shows under the judgement. Freeze arrows must be held to their end. When the
  gauge is nearly empty, the edges throb red with DANGER.
  - Each hit plays a note of the song's pentatonic scale in its key, so you add a melody over the
    track, as in Rez.
- **Scoring**: up to 1,000,000 points, plus an EX score.
  - DDR-style grades with plus and minus steps: AAA, AA+, AA, AA- and so on down to D, or E for a
    failed song.
  - Clear lamps: Clear, LIFE4 Clear, Full Combo, Great, Perfect and Marvelous Full Combo. The combo
    counter is coloured by the full combo it's still on.
  - Calories, records and play counts per chart, and a Records screen.
  - **28 achievements**, from First Steps to Marvelous!, Hard Core, Marathon, Mirror Mirror and
    Rez Composer. They show as unlock toasts and have their own screen.
  - Records and achievements are saved in `dance_scores.txt` and `dance_profile.txt`.
- **Victory**: after the last note, STAGE CLEAR (or the full-combo title it earned) drops in letter
  by letter over rotating rays, with fireworks on every beat and bursts of crystal shards, before
  the grade and the results. A failed song gets its own red FAILED sequence.
- **Look**:
  - A neon wireframe tunnel at the song's tempo, lined with faceted low-poly crystal shards in the
    song's colours.
  - Glass and wire polyhedra, and 3-D graffiti words.
  - A radial FFT spectrum ring.
  - Glow particles, bloom and frame-blur trails.
  - Kicks punch the camera, snares throw out shapes, and hats spark, all fired from the chart's
    transients.
- **Sound**: 13 synthesised effects, including the FM hit note, freeze lock and release, a miss
  glitch, the combo riser, the ready riser, the go impact, and clear, fail and full-combo stingers.

| Action | Keyboard | Gamepad |
|---|---|---|
| Left / Down / Up / Right | Arrows, A S W D | X A Y B, left stick |
| Song / difficulty (song wheel) | Up / Down, Left / Right | |
| Options, scroll speed | Tab, Q / E | |
| Accept, back | Enter or Space, Esc | Start or A, Back |

`--autoplay` plays perfectly and walks the menus by itself, for attract loops and tests.

## Ling Hazard (music shooter demo)

Help > Rebuild Ling Hazard builds `projects/LingHazard`; File > Open Project opens it. It's an Asteroids-style arena shooter in
the spirit of Beat Hazard, where the music is the weapon. It runs in one `mode=hazard` scene
(`ling/rt/rt_hazard.ling`) on the Dance Ling remixes, whose charts supply the beat grid, energy and
transients, plus a live 4096-point FFT of the playing track.

![Ling Hazard: faceted asteroids, spectrum-coloured bullets, a x16 multiplier](docs/screenshots/ling-hazard-play.jpg)

![Overdrive and power-ups, with tags flashing over the field](docs/screenshots/ling-hazard-overdrive.jpg)

- **The music drives it**: the louder the track, the bigger, brighter and harder-hitting your
  bullets, and the faster you fire. The HAZARD meter shows that loudness.
  - Kicks throw asteroids in from the edges and punch the camera.
  - Snares bring enemy waves.
  - Hats spark the field.
  - The arena border pulses with the bass.
  - When the song's energy sits at its peak, the boss arrives.
- **Enemies**:
  - Asteroids split into smaller ones.
  - Drones chase you.
  - Gunships keep their distance and shoot.
  - Spinners spray spirals.
  - The boss, a glass icosahedron in counter-rotating rings, fires rings and aimed bursts in time
    with the music.
- **Power-ups**:
  - POWER: wider, faster guns, five levels.
  - SHIELD.
  - BOMB: a smart bomb that clears the screen.
  - 1UP.
  - x2: double score.
  - OVERDRIVE: giant piercing bullets.
  - Kills build a multiplier up to x16, which a hit resets.
- **Winning**: survive the song for SONG SURVIVED, with fireworks and shards. Losing every life gives
  SIGNAL LOST. There are four difficulties: Chill, Normal, Hazard and Insane. The best score is kept
  in `hazard_best.txt`.
- **Look**: faceted glass rocks and ships with wire cages in the song's colours, and glowing bullets
  coloured by spectrum band. Behind the field are a kaleidoscope of wire shapes and spectrum rings,
  and graffiti tags flash on events: BASS DROP, MULTIPLIER, WARNING, BOSS DESTROYED.
  `tools/make_hazard_audio.py` synthesises the 14 sound effects.

| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Fly | W A S D, arrows | Left stick |
| Aim, fire | Mouse, left button or J | Right stick |
| Smart bomb | Space, right button | A |

## Soul Symphony Battle Edition (port)

Help > Rebuild Soul Symphony Battle Edition builds `projects/SoulSymphonyBattle`; File > Open
Project opens it. It is a Ling port of
the Python / Panda3D game ([Soul-Symphony-Battle-Edition](https://github.com/taellinglin/Soul-Symphony-Battle-Edition)),
built as its default "4-D obstacle arena". It runs in one `mode=battle` scene
(`ling/rt/rt_battle.ling`, with the HUD in `rt_battle_hud.ling`). `tools/ssbe_import.py` brings over
the original's sounds, voice banks, music, ball and room textures and font (the landmark models it also imports are no longer drawn).

![Soul Symphony Battle Edition: the psychedelic sea, the ceiling overhead and a hypercube monster](docs/screenshots/soul-symphony-battle.jpg)

- **You** are a rolling ball that floats on the water, jumps without limit, lifts with the wheel
  and thrusts with Q / E. The numbers are the original's: radius 0.68, speed cap 15.25, jump 23.4,
  camera 6.8 behind, FOV 120.
- **Hyperdimensional**: everything has a 4th coordinate w. Moving the mouse (or Z / C) shifts yours
  between -7.2 and 7.2. Monsters live at their own w, and melee, contact and AI distances count the
  w gap x4. The level boxes carry the room texture, which slides with the gap between their w and
  yours, with the tesseract's inner cube drifting inside them. Past |w| 0.2 is hyperspace, with
  wobbling gravity, bouncy contacts and a darker sky.
- **The sea loops on itself**: the 422 x 422 arena wraps. Each time you cross the seam you come
  round onto the other sheet: keep going one way and you are on the ceiling (the mirrored sea
  overhead), keep going and you are back on the ground. The view rolls over as you near the seam,
  the ceiling sheet runs its colours inverted, and the HUD says CEILING.
- **The sea is a gravity map**: the water and the ceiling show a live thermal cross-section of the
  gravity field. Black holes are wells, blowers are hills, each warp pocket is a saddle, and
  monsters and you make small dents. The colours run on a ROYGBIV ramp, with equipotential contour
  lines. The sea, the ceiling and the platforms are see-through. They light up in vivid pools under
  every monster (in its lure's colour), power-up, health pickup, XP orb and enemy shot.
- **Warped pockets**: 22 discs of stretched space drift on the sea, shown as rings of chevrons
  pointing along their grain. Moving with the grain carries you up to about 2.6x as far; against
  it, as little as about 0.3x.
- **Viscous air**: the frame bends like syrup and smears behind you, ink outlines and bloom included. It gets thicker in
  hyperspace, inside a pocket, and the faster you go.
- **Waves**: the sea surface is real wave geometry, five rolling swells up to about 1.8 high. The
  ball floats on the same waves the engine draws. Every wave has a whole number of cycles across the
  map, so they meet up across the wrap.
- **Your ball in warped space**: inside a pocket the ball squashes along its motion when space is
  compressed (slow), with violet rings closing in and a dense halo. It stretches when space expands
  (fast), with cyan rings flying out and afterimages trailing behind. Compressed space also
  thickens the viscous air.
- **The bestiary** is deep-sea creatures in their real proportions, dressed for a DMT circus:
  saturated colour cycling through stripes, rings and polka-dot photophores.
  - Anglerfish (normal): a lure on a stalk and needle teeth.
  - Siphonophore (raider): a pulsing bell, its train of little bells and long trailing tentacles.
  - Gulper eel (vanguard): a whip of a body behind a huge pouch mouth, with a glowing tail tip.
  - Giant isopod (juggernaut): plated and arched, with paddling legs and feeling antennae.
  - Vampire squid (giant and boss): huge and slow. It has a black-crimson cloak of webbed arms
    that folds up over its body, enormous pale eyes whose pupils follow you, and light that walks
    round its arm tips. A darkness hangs about it, and when it hunts it bleeds glowing blue mucus
    into the water.
  - Every creature's light glows through the fog from far away. Any part close to the camera
    fades out, so nothing fills the view.
- **World trees**: about eleven giant stalks run from the sea up to the ceiling.
  - Each is symmetrical about its waist, with roots splaying over the water and over the ceiling's
    sea, and banded in a mirrored, spiralling DMT rainbow.
  - Pulses roll in from both roots and swell the trunk as they pass.
  - Each is reflected in the sea below and the ceiling above, and lights a rainbow pool on the water.
  - They're solid: the ball bounces off them and monsters steer round them. If one comes between
    the ball and the camera, the camera moves in so the ball stays in view.
- **The gimbal**: the level hangs in a ring-orbital gimbal that keeps rebalancing.
  - Gravity's pull drifts smoothly, up to about 20 degrees, never jumping.
  - Three great rings round the arena swing with it, and the horizon leans and pitches into it.
  - The platforms contort: they ride a plane tilted with the pull, pivoting about you, plus a slow
    travelling bend. Collision uses the same shapes.
- **Cinematic focus**: near a monster the camera swings round so the monster and the ball share
  the frame. It looks between them and zooms (FOV 120 down to 72) while pulling back, a slow dolly
  zoom with a slight dutch angle.
- **Force feedback**: every hit is felt, by what landed it.
  - The sword (and its shockwave) gives a short hit-stop, the game freezing for a beat, plus a
    strong camera kick and a sharp rumble.
  - Rockets give a light tick each, with blasts heavier.
  - Bombs give a low thud.
  - Every hit throws sparks along the blow and leaves an impact ring on heavy ones, with a layered
    thud by weapon. Gamepads rumble.
- **Hit reactions**:
  - A struck monster recoils: shoved back along the blow, lifted, spun and shaking. Each species
    has its own reaction: the angler's jaw snaps open, the jelly's bell clenches and its tentacles
    whip, the eel thrashes, the isopod curls its plates, and the vampire squid flares its cloak
    wide and inks.
  - A monster that's hit flashes, shakes, squashes and sprays in its own colour.
  - When you're hit you're knocked back, the camera shakes and your shell bursts into tumbling
    shards. A new shell assembles round the ball from flying facets, and the ball blinks while
    you're invulnerable for 1.6 s.
- **Monsters live everywhere**: every monster runs its own state machine wherever it is, chasing
  the nearest player.
  - Jellies swim in pulses and bob, eels dart and weave, isopods crawl along the water, the squid
    glides high, and anglers lurk and then lunge.
  - They keep clear of each other, and the small ones shy away from a squid.
- **Ambient voices** (`tools/make_battle_synth.py`, seamless synth loops):
  - Soft shimmering arpeggios from power-ups, health and orbs.
  - From black holes, a low Shepard tone through a comb and a low-pass: endlessly falling from the
    ones that pull, endlessly rising from the ones that blow you away.
  - Each species has a signal: angler sonar pings, jelly glass chords, eel FM wobble, isopod
    clicks, squid moan. The nearest of each kind sets it. It gets louder and faster the more
    aggressive its state, deeper for giants and bosses, and quieter across a w gap.
- **Co-op over the network** (N): two to four players over `ling-net`'s LWP-1 transport (the
  `p2p_*` builtins), a post-quantum authenticated link using ML-DSA-87 identities, a hybrid ML-KEM
  handshake and XChaCha20-Poly1305.
  - **Hosting**: HOST gives you a key, `SSB-<lan ip>:4747#<identity fingerprint>`. COPY it and
    send it.
  - **Joining**: your friend pastes it and presses JOIN. On connecting, the host's identity
    fingerprint must match the key, or the link is dropped (KEY MISMATCH).
  - **Shared world**: both sides build the same world from the host's seed. Balls sync at 15 Hz,
    and the host simulates the monsters and sends them at 20 Hz. Hits, deaths (XP orbs and drops
    for everyone) and enemy shots are events.
  - **Over the internet**: on HOST the game asks the router to forward TCP 4747 to it (UPnP,
    a two-hour lease, removed when you stop hosting or quit), and the key gains the public
    address: `SSB-<public ip>:4747,<lan ip>:4747#<fingerprint>`, so the same key works from
    anywhere. The panel says whether it worked. If the router has UPnP off, forward TCP 4747 by
    hand; if the ISP uses carrier-grade NAT (a shared address), only LAN play works. Your identity
    seed is kept with the save.
- **The sword** is a crystal blade.
  - **Blade**: a dark faceted core inside a glass shell that cycles the spectrum, light running up
    both edges and a hot line down the middle, energy rings rising from the guard to the tip, and
    a turning star at the point.
  - **Hilt**: a guard of swept crystal wings round a pulsing gem, a grip wrapped in dark and gold
    bands, and a gem in the pommel. Motes circle the blade.
  - **In motion**: swings and spins leave a rainbow ribbon trail, and thrown copies share the
    design (ghosted when they're in another w).
  - **Colour**: the hue follows your sword mods.
- **Spin attack**: the sword orbits the ball twice, blade out, trailing afterimages. The spin ends
  by releasing a shockwave, a ring of energy that races out across the water to about 4.6x the
  sword's reach. Its front hits each monster once (within your w, roughly) and knocks it outward,
  and the sea lights up under it.
- **Two levels** (1 / 2 on the title screen; a host's choice goes to everyone who joins):
  - **Arena**: the original 4-D obstacle arena.
  - **Möbius**: platforms laid along a Möbius band round the arena, three lanes across with a half
    twist, so the outer lane rises over to become the inner one, plus spokes of stepping stones in
    from the hub. Its glowing edges hang over the sea. Every edge of the map loops back mirrored:
    over the x seam the world returns flipped in z, over the z seam flipped in x, each time
    swapping ground and ceiling. Your heading and motion mirror with it, so nothing jumps.
  - **The membrane** (Möbius): the sea is a membrane between ground and ceiling. Hold X to sink
    through it and come out on the other side as the view turns over.
- **Hyperbolic lens** (L: on 0.9 / strong 1.6 / off): the frame is remapped like a Poincaré disk.
  The middle swells, the edges crowd in, the corners stay put. HUD markers follow the remap.
- **Hyperbolic space** (H: on / deep / off): round the ball the level is drawn as if space had
  negative curvature. Distances across the ground fold in as R·tanh(d/R), so the endless sea
  becomes a disk rushing to a rim, and the ground bends into a saddle that rises at your sides
  and dips ahead and behind. It deepens in hyperspace and on the Möbius level. The engine warps
  every vertex (`set_camera_hyper`), and near the ball it is practically flat, so play is
  unchanged. With the lens on top, both the space and the view are hyperbolic.
- **Lock-on** (Shift): locks the monster nearest the middle of your view within 50. The camera
  frames it, the sword and the throw aim at it, rockets go for it first, and turning brackets mark
  it with its distance. Shift again lets go.
- **Boost and dashes**: Ctrl (LT) eases the ball up to 1.8x its top speed and pull, and back down
  when you let go. Brake is Alt (left stick click). Double-tap a direction (W W, S S, A A, D D, or
  flick the left stick twice) to dash, relative to the camera: a forward leap, a hop back, or a
  low side dash, with afterimages and a kick.
- **Zoom**: the scroll wheel zooms the camera from close up to far out (the FOV eases with it).
  The ball's lift moved to V (and RT on the pad).
- **Bosses** take a different form each time (anglerfish, siphonophore, gulper eel, giant isopod
  or vampire squid), are giant, and from wave 2 sometimes come as twins. They spawn clear above
  the boss room's floor, and every monster is kept above whatever platform or sea is under it.
- **Display**: the game reads the primary monitor (resolution, refresh rate, DPI and colour depth,
  in physical pixels) and opens borderless fullscreen. Up to about 2200 px wide it renders at the
  monitor's own resolution; on bigger panels (1440p, 4K) it renders at half and scales up 2x, crisp,
  so the software renderer keeps its frame rate. Frames are paced to the monitor's refresh.
  `assets/display.cfg` holds `fullscreen=auto` (add `scale=1|2|4` to force a scale), `--windowed`
  opens a window, and Esc frees the mouse (Esc again quits). Any LingDev game can opt in with the
  same file.
- **The save** (`%APPDATA%\SoulSymphonyBattle\save_state.txt`, or `~/.soulsymphonybattle` elsewhere)
  holds your level and stats, the wave, which level you're on, your mods and your lens, space and
  zoom settings. Your network identity is kept there too, so a packed exe keeps everything.
- **Performance**: rockets have a live budget (150) and a cheap target lookup, big swarms draw
  their detail on a third of the projectiles, distant world trees are coarser, and a crowd of
  thrown blades draws simpler copies. The hyperbolic warp only bends what's in front of the
  camera, following the live FOV, so nothing behind it gets pulled into view. Built
  games run on the Cranelift JIT, about 3x faster on the game's own code than `--interp`. The
  remaining frame time is mostly the software rasteriser.
- **Controls follow the camera**: W A S D move relative to where the camera actually looks, so the
  focus shot, the lock and the seams never skew them. The camera only swings round to follow you
  when you're mainly moving forward, so strafing and backing up keep a fixed frame.
- **Gamepad** (any controller the OS sees; it also rumbles):

  | Control | Does |
  |---|---|
  | Left stick | Move |
  | Right stick | Turn (x), shift w (y) |
  | A | Jump (and start on the title) |
  | X / B | Throw the sword / spin |
  | Y | Rockets (hold with RAPID) |
  | RB | Hyperbomb |
  | LB | Lock-on |
  | LT / RT | Boost / lift |
  | Left stick click | Brake |
  | Left stick, flicked twice | Dash that way (forward leap, back hop, side dash) |
  | D-pad | Down: sink through the membrane. Up: hyperbolic space. Left: lens. Right: stats. On the title, left / right pick the level |
  | Start / Back | Start or restart / network panel |

- **Mods** are pickups that stack and hybridise. They drop from kills alongside the stat swords,
  hum their own voice until you take them (arpeggios for the sword, FM bells for rockets, a low
  dorian hum for bombs) and show their name and next level over themselves. Every stack combines
  with every other, and they reset on a new game.
  - **Sword**: SPREAD fans the throw into 1 / 3 / 5 / 7 blades, LAYERS stacks them in tiers up and
    down (3-D), and PHASE throws copies into other slices of w (4-D: each blade hits monsters near
    its own w). BEAM joins the ball to every blade (from II, each blade to the next; at III they run
    on past) with beams that burn whatever they touch. The throw now flies from the ball's centre,
    about twice as far, and comes back to wherever the ball is.
  - **Rockets** are procedural, each projectile built from your stacks.
    - SCATTER: more projectiles in a wider cone.
    - LASER: each zaps the nearest monster as it flies.
    - RAPID: hold R to stream fire.
    - HOMING: tighter turns.
    - PLASMA: bigger, slower, piercing.
    - BLAST: bursts on impact.
    - SPEED: faster flight.
    - SPLIT: shatters into fragments.

    So SCATTER + LASER + RAPID is a hose of lightning-throwing shards. Their look follows the
    build: hue from the mix, orbs, shards, hot cores, sparks.
  - **Bombs**: the hyperbomb's area is bigger, and is now a mandala on the water: counter-rotating
    rings, 12-fold petals, star polygons, and its colours on the sea. SIZE widens it, CLUSTER sets
    off more round it, VORTEX pulls monsters in, SHOCK arcs lightning, STASIS slows what it
    catches, and LINGER makes it last longer.
- **Combat**: left mouse throws the sword, right mouse spins it, R fires homing missiles (each locks onto the nearest monster, counting w gaps, and turns harder as it closes in) and the
  middle mouse drops a hyperbomb. Hypercube monsters come in normal, juggernaut, vanguard, raider
  and giant variants, with wander / guard / hunt / attack / run states, ranged shots, teleports
  and liminal vanishing. Kills drop XP orbs and sword power-ups, and each kill adds a guard stack.
  Clear a wave to open the boss room; beating the boss brings the next, bigger wave. Progress saves
  to `save_state.txt`.
- The game starts in autoplay (the original's player AI). Any move key takes over, and 30 s idle
  hands it back.

## Engine additions (ling 2030.1.49+)

These builtins were added to the Ling runtime (`../ling/src/runtime/game3d.rs`, `gfx/raster.rs`,
`gfx/depth.rs`, `crates/ling-audio`) for the two demos above. LingDev reaches them through
`plat_*` wrappers, which are no-ops on LingOS.

| Builtin | What it does |
|---|---|
| `tm_tex_load(path, size)` | SVG / SVGZ (rendered with resvg) or PNG into a power-of-two texture |
| `tm_load(path)`, `tm_group`, `tm_bounds`, `tm_edges` | `.ltm` meshes, their groups, bounds and outline edges |
| `tm_draw(...)` | Textured, perspective-correct, near-clipped mesh: tint, alpha, UV scroll / scale, shading, blend, cull |
| `tm_hole(x, y, z, r)` | The soft see-through circle around a point for surfaces in front of it |
| `tm_billboard`, `tm_sprite` | Camera-facing textured quads; rotated 2-D sprites (multi-threaded) |
| `tm_fov(deg, w)` | Horizontal field of view |
| `tm_voice(v, vol, pitch)` | Retune a playing sample voice |
| `coll_build`, `coll_sphere`, `coll_ray` | Triangle-mesh collision on a uniform grid: sphere push-out with contact normal, ray casts |
| `pfx_emit`, `pfx_burst`, `pfx_rain`, `pfx_step`, `pfx_draw`, `pfx_clear`, `pfx_count`, `pfx_max` | Native particles: glow dots, streaks, textured sprites |
| `tm_draw(..., lit)` | Per-pixel point lights (from `light` nodes) and distance fog on textured meshes |
| `tm_wall_spots(mesh, group, spacing, up)` | Evenly spaced points and normals on a mesh's walls, used for Soul Symphony's torches |
| `tm_quad(tex, x, y, z, u, v, tint, alpha, blend, bias)` | A textured quad in any orientation (half-extent vectors u and v); tex -2 is a soft shadow; `bias` sorts decals after the floor under them |
| `tm_glyph(font, ch, px)` | A font glyph filled solid into a texture: `[tex, span in ems]` |
| `tm_ripple(x, z, strength, speed, wavelength, life)`, `tm_ripple_use(on)` | Floor shockwaves: expanding rings that refract and bump-shade the textured draws made while on |
| `music_fft_groups(track, size, groups)` | A `size`-point FFT at the playback position, summed into log-spaced groups (8192 gives 4096 bands) |
| `tm_wire(kind, x, y, z, size, rx, ry, rz, colour, detail, thick)` | Native wireframe shapes as depth-sorted 3-D lines: cube, tetrahedron, octahedron, icosahedron, torus, sphere, ring, star prism and grid |
| `tm_solid(kind, x, y, z, size, rx, ry, rz, colour, alpha, blend, stretch)` | Faceted, flat-shaded low-poly solids (cube, tetrahedron, octahedron, icosahedron, crystal shard) |
| `tm_collide(ax, ay, ar, bx, by, br)` | Every overlapping pair of circles between two sets, natively (bullets against rocks) |
| `tm_sys_os()`, `tm_sys_arch()`, `tm_sys_run(script)` | The host OS and CPU, and running a build script in a terminal |
| `tm_quad(..., u0, v0, ru, rv)` | An optional UV rect for `tm_quad`: offset and repeats, with the texture wrapping |
| `tm_field_tex(id, size, x0, z0, span, t, wells, contrast, gamma, bands, lights, alpha)` | A thermal-map texture of a gravity field's cross section (wells `[x, z, mass, radius, ...]`), with contour lines, coloured light pools `[x, z, radius, colour, ...]` and per-texel alpha |
| `tm_wave_grid(tex, x0, z0, span, n, t, waves, ybase, sign, tint, alpha, blend, u0, v0, ru, rv)` | A textured grid whose vertices ride a sum of sine waves: a sea with real wave geometry |
| `tm_screen_trail(k)` | Blend the frame with the last one, for a smeared, syrupy persistence |
| `tm_lens_guard(d)` | Skip solids, quads and 3-D triangles with a corner within d of the eye, so nothing brushing the camera smears across the view |
| `str_to_hex`, `hex_to_str`, `random_hex(n)`, `rand_seed(n)` | Text to and from hex (for `p2p_*` payloads), OS randomness for keys, a seeded `rand()` for shared worlds |
| `net_upnp_map(port, desc)`, `net_upnp_poll()`, `net_upnp_unmap()` | Ask the router (UPnP IGD) to forward a TCP port, in the background; the answer is the public address, carrier NAT, or why it failed |
| `net_local_ip()`, `clipboard_set(s)`, `clipboard_get()`, `p2p_fingerprint(seed_hex)` | The LAN address, the system clipboard, and the fingerprint peers will see for an identity |
| `tm_screen_lens(k)` | A hyperbolic (Poincaré-disk) lens over the frame: radius r shows the frame at atanh(r tanh k) / k |
| `set_camera_hyper(R, saddle, x, y, z)` | Hyperbolic space round a pivot: ground distances drawn as R·tanh(d/R), plus a view-aligned saddle (R 0 = off) |
| `display_info()`, `open_fullscreen_scaled(title, scale)` | The primary monitor as [w, h, Hz, dpi, bits] in physical pixels; borderless fullscreen rendering at 1/scale, scaled up |
| `set_camera_roll(angle)` | Roll the software camera about its view axis (the GPU model path doesn't roll) |

The z-buffer now interpolates depth perspective-correctly (1/w), so long walls and floor slabs no
longer hide small objects.

## Publishing to lingfu

`Ling.toml` and `ling.ignore` are ready for `lingfu publish`. The package holds `ling/`,
`assets/` (the demo music and sound effects, about 80 MB), `tools/` and the README. Your
`projects/` folder stays local. Publish the Ling engine with the additions above first, because
Ling Breaker and Soul Symphony (2019) need them. LingDev itself and Ling Agent run on 2030.1.49.

## Files

```
LingDev/
  run.bat                 launcher
  ling/main.ling          desktop entry       ling/main_os.ling   LingOS entry
  ling/theme core ds icons  toolkit (LingStationX look)
  ling/shell modals help  menus, dialogs      ling/app.ling        layout + loop
  ling/project actions gen  projects, commands, generated game sources
  ling/hier inspector assets view3d view2d timeline cutscene scriptpanel buildpanel console
  ling/importers.ling     Import Ling Game (Soul Symphony)
  ling/plat_desktop.ling  ling/plat_os.ling   platform layers (same functions)
  ling/rt/                runtime shared with games: rt_data rt_ease rt_cam rt_scene rt_sw3d
                          rt_draw rt_hud rt_cut rt_game rt_ai
  assets/font.ttf         the UI font (also copied into projects as assets/fonts/ui.ttf)
  projects/               Demo, CutDemo, MenuDemo, RhythmDemo, SoulSymphony
```

A project:

```
MyGame/
  lingdev.toml   name, title, start, window, fps, scene=... (one line per scene)
  Ling.toml      read by ling build / lingfu
  main.ling      generated player (desktop)   main_os.ling  generated player (LingOS)
  scenes/*.lscene   scripts/*.ling   assets/{models,images,audio,music,midi,fonts}   rt/
  run.bat run.sh BUILD.md   build_<target>.bat / .sh after a Build   lingos/Ling.toml
```

Scene-wide options live in the scene's `ex` field: `fog=r,g,b,near,far`, `shade=0|1|2` (flat, cel,
holographic), `rim=strength`, `rimcol=r,g,b`, `bg3d=scene` (a 3D backdrop behind a 2D menu),
`bgspin` / `bgsway` / `bgzd` (how that backdrop's camera moves). Node options use the node's `ex`
(Inspector > Extra): `hue=speed;gain=g` colour-cycles a mesh, `shape=sphere` makes an orb actor,
`style=text` / `blink=1` / `font=Daemon` style 2D controls, `rainbow=1` / `flat=1` for swarms.

A scene file is text, one record per line, fields `key=value` separated by `|`, values escaped
(`%7C` for `|`, `%3D` for `=`, `%0A` for a newline):

```
lingdev-scene|v=1
scene|name=Level|kind=3d|bg=526603|fps=30|len=2|cw=1280|ch=720|amb=0.25|cam...|hud=scenes/hud.lscene|next=|music=|grav=9|floor=0|ex=|nextid=10
node|id=1|kind=plane|name=Ground|par=0|px=0|py=0|pz=0|rx=0|ry=0|rz=0|sx=16|sy=0.02|sz=16|col=2763826|src=|vis=1|lock=0|tag=solid|scr=|a=0|b=0|c=0|d=0|txt=|ex=|w=160|h=40|anc=tl
key|n=8|p=py|t=1|v=-3.5|e=sine_in_out
clip|tr=dialog|t=0.8|d=3.5|k=say|a=Narrator|b=Before form, there was vibration.|c=|n=0|e=linear
```

Nodes have stable ids; parents, keys and clips refer to ids. Conventions: +y is down, as in the
renderer; sizes of primitives are half extents; rotations are radians in files and degrees in the
Inspector.

## Command line

```
ling run --interp ling/main.ling [path/lingdev.toml | scene.lscene] [--project p] [--scene rel]
    [--select name] [--tab 0-4] [--time s] [--modal name] [--play] [--size WxH]
    [--shot N --name label]        # screenshot after N frames into screenshots/, then quit
    [--drive "frame,x,y,down;..."] # scripted pointer input
ling run --interp main.ling [--scene rel] [--shot N] [--shots 60,200] [--autoplay] [--size WxH]     # a built game
```

## Notes

- The editor runs under the tree-walking interpreter (`--interp`), as LingStationX does; the code
  keeps to the subset the LingOS kernel compiles (no closures, lists as values, state in the store).
- `&&` / `||` do not short-circuit in Ling, and a missing list element is a unit value that fails in
  arithmetic; the code guards for that.
- Models load on the desktop runtime through `gltf_load` / `mesh_load`; the editor viewport shows
  them as labelled boxes and play mode draws the real mesh.
