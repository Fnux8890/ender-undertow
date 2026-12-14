# Ender Undertow × Horizon PR #19747

Fresh singleplayer captures from [db55c3338c](https://github.com/horizon-rust/horizon/commit/db55c3338c789b38074a2e07e90150678281d9b6) after the main merge. Windows x64, Minecraft 26.3, NVIDIA GeForce GTX 1660 SUPER, driver 621.47, Vulkan. Recorded 14 December 2026.

![Three survival teleports from the same pickup point. The last two columns show the landing during Focus and the first frame with no request.](comparison.png)

## Singleplayer

The player started at (8.5, 30, 8.5) in a glowstone chamber. Each linked GIF shows all 145 frames of a separate live integrated-server run at 20 fps, resized to 512 × 288 and palette encoded without sound. The PNGs below are unedited 960 × 540 exports. Frames are zero-based.

| Encounter | Before · 10 | Grab · 61 | Focus · 101 | Last request · 118 | First omission · 119 | Settled · 144 | Landing (x, y, z) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Shaders off](off-encounter.gif) | [PNG](off-before.png) | [PNG](off-grab.png) | [PNG](off-active.png) | [PNG](off-last_active.png) | [PNG](off-dropped.png) | [PNG](off-settled.png) | 16.5, 30, −6.5 |
| [Golden Hour 2.0.0](golden-encounter.gif) | [PNG](golden-before.png) | [PNG](golden-grab.png) | [PNG](golden-active.png) | [PNG](golden-last_active.png) | [PNG](golden-dropped.png) | [PNG](golden-settled.png) | 23.5, 30, 23.5 |
| [Wide warm bloom 1.0.0](bloom-encounter.gif) | [PNG](bloom-before.png) | [PNG](bloom-grab.png) | [PNG](bloom-active.png) | [PNG](bloom-last_active.png) | [PNG](bloom-dropped.png) | [PNG](bloom-settled.png) | 16.5, 30, 10.5 |

All three runs logged the grab at frame 23, close at 79 and arrival at 85. The native hook requested `ender_undertow_cinematic:focus` on frames 23–118. The first omission was frame 119 (5.95 s). Detail returned from the center out. Golden Hour loaded **Warm horizon**, **Glow** and **Colour grade** at their defaults. The separate [test pack](../glowstone/test-shader/) loaded **Wide warm bloom**. The lamps still glow when the blur clears. A close purple particle crosses the right side of the bloom capture at 119. See [frame 144](bloom-settled.png) for the same landing after it passes.

The hearts and hotbar stay sharp. Undertow also draws a separate blue-violet overlay in `gui_render_post` that visibly tints them. The fixed-camera test below isolates the post chain from that overlay. Camera motion, the new destination and particles make whole-frame equality unsuitable for these gameplay shots.

[Measurements](measurements.json) · Hook traces for [off](traces/off.csv), [Golden Hour](traces/golden.csv) and [bloom](traces/bloom.csv) · [Renderer tests](traces/renderer.txt)

## Fixed-camera GPU readback

A separate 320 × 180 scene uses Horizon's renderer, a colored wall and an opaque white 8 × 8 HUD marker. This is a new fixture with different geometry from the [prior proof](https://github.com/horizon-rust/horizon/pull/19747#issuecomment-7080571877). Compare each row with its own baseline. One warm-up draw precedes three consecutive, synchronized readbacks. The middle draw requests the packaged Focus JSON and fragment shader with parameters `[1, 0.35, 12, 0]`. The next draw supplies no request. A pixel counts once if any decoded RGB channel differs, with zero tolerance.

| Configuration | Baseline | Focus | First omission | Changed with Focus | Changed after drop | Marker RGB in all three |
| --- | --- | --- | --- | ---: | ---: | --- |
| Shaders off | [PNG](fixed/off-before.png) | [PNG](fixed/off-active.png) | [PNG](fixed/off-dropped.png) | 12,607 | 0 | 255, 255, 255 |
| Golden Hour | [PNG](fixed/golden-before.png) | [PNG](fixed/golden-active.png) | [PNG](fixed/golden-dropped.png) | 13,104 | 0 | 255, 255, 255 |
| Wide bloom | [PNG](fixed/bloom-before.png) | [PNG](fixed/bloom-active.png) | [PNG](fixed/bloom-dropped.png) | 22,531 | 0 | 255, 255, 255 |
| Order control | [PNG](fixed/order-before.png) | [PNG](fixed/order-active.png) | [PNG](fixed/order-dropped.png) | 1,317 | 0 | 255, 255, 255 |

All 64 marker pixels stayed white at x = 95–102, y = 42–49. With Focus active, Golden Hour differed from the shaders-off active frame at 20,533 pixels and bloom at 22,830. With Focus omitted those differences returned to 18,504 and 20,338, exactly their baseline differences.

The [order control](repro/order/edge.wgsl) replaces the incoming world with a hard vertical edge in the pack's final pass. An earlier blur would be overwritten. At y = 80, x = 96–102, the red samples went from `0 0 0 255 255 255 255` to `11 55 76 131 178 207 249` and back. This demonstrates that Focus filtered the pack output. The marker spans the edge and stayed sharp.

## Reproduce

1. Use a disposable workspace with [Horizon at the tested SHA](https://github.com/Fnux8890/horizon/commit/db55c3338c789b38074a2e07e90150678281d9b6) in `h/` and [Undertow at 7d62f6b](https://github.com/Fnux8890/ender-undertow/commit/7d62f6b7d5b83c93c46a0d3c204b0dfd6ac1abb1) in `eu/`. Its native code, data and cinematic sources match [2dd5fa3](https://github.com/Fnux8890/ender-undertow/commit/2dd5fa38480444ae8fdc4f3cb8eb8081507be0fa). The newer commit also contains the wide-bloom shader. The old media is not an input.
2. Copy the files in [repro](repro/) alongside those directories. On Windows x64 with Rust 1.100.0 MSVC, Python 3 and a fresh Cargo target, run `python build-proof.py`. This builds the locked game and control tool, runs `eu/horizon/build.py`, updates the Horizon pin in a scratch mod copy and logs signals and per-frame parameters. The separate [entry point](repro/entry.rs) registers the native mod with the real host. This is a development link, independent of launcher installation. Horizon sources and shader code stay unchanged. The probe generator reads the pinned Horizon `world_views.rs` fixture and retains its offscreen setup. Its adapter assertion targets the GPU used here.
3. Follow [Horizon preparation](https://github.com/horizon-rust/horizon/blob/db55c3338c789b38074a2e07e90150678281d9b6/docs/native-client.md) using the head's `horizon-prepare`, Java 25 and your own 26.3 installation and server JAR. Use a new output directory. Set `HORIZON_TEST_RESOURCES` to it. Before each run create fresh directories for `HORIZON_HOME`, `HORIZON_LAUNCHER_HOME`, `XDG_DATA_HOME`, `XDG_CONFIG_HOME` and the game directory. Set `HORIZON_LAUNCHER_NO_SELF_UPDATE=1` and `HORIZON_NO_AUDIO=1`.
4. Copy the built data ZIP from `eu/dist` into `GAME/saves/Proof/datapacks/`. Add a tiny second data pack with the same pack.mcmeta and one file `data/proof/function/cue.mcfunction` containing `execute as @a at @s run function undertow:test/encounter`. It schedules the rehearsal only. The survival player opts into the cinematic. The summoned ordinary Enderman has NoAI, PersistenceRequired and the assessed tag. This bypasses mining randomness, cooldown and special variants. The pack still checks reach, chooses a safe landing, lifts and teleports the player.
5. For off, leave `pickedShaderPack:` empty in `GAME/horizon-graphics.txt`. Otherwise copy the relevant source folder into `GAME/shaderpacks/` and use `pickedShaderPack:horizon:golden_hour` or `pickedShaderPack:horizon:glowstone_proof`. Use Vulkan, LOD distance 0, render and simulation distances 4, GUI scale 2, gamma 0.6, view bobbing off and a 960 × 540 game surface.
6. Run the following with the built control tool. Substitute absolute paths for CTL, GAME, RES and the executable. Use the same socket throughout one run. Send each non-comment [chamber command](repro/chamber.txt) through `horizon-ctl --socket CTL command ...` in order, honoring the wait comment. Run the prelude to clear notifications, then schedule the rehearsal and immediately start the main export. Wait for the export completion event after each take using `wait-for event export --since SEQ --timeout 300`, taking SEQ from `events` before the take.

```text
horizon-ctl --socket CTL launch --game bin/encounter.exe --game-dir GAME --resources RES --offscreen --world Proof --creative --seed 41 --radius 4 --test-terrain --width 960 --height 540 --wait
# Apply chamber.txt here, then record state
horizon-ctl --socket CTL export start prelude --size 960x540 --fps 5 --frames 65 --hud
# Wait for prelude completion
horizon-ctl --socket CTL command schedule function proof:cue 25t
horizon-ctl --socket CTL export start scene --size 960x540 --fps 20 --frames 145 --hud --no-settle
# Wait for scene completion
horizon-ctl --socket CTL state
horizon-ctl --socket CTL quit
```

The test terrain and chamber isolate the encounter. The original runs used a persistent control connection for the commands. Horizon's export clock advances the private integrated server and client together. Record the export-start reply time, then align the 145 consecutive hook calls with the 145 PNGs in `GAME/exports/scene`. These runs had one render while the start command was in flight, excluded from the trace. The scene clock advanced by one tick per frame, resetting to 1 on grab. The final tick repeated during export drain. Check these boundaries on each run since timing and landings can vary. The CSV times in microseconds are wall-clock observations. The playback time is the frame index times 50 ms.

For the fixed scene, make an output directory and run `bin/probe.exe OUT KEY PACK bin/horizon-native-mods/ender_undertow_cinematic` from the workspace with new isolated homes each time. Use `off -`, `golden h/crates/horizon-shader-api/packs/golden_hour`, `bloom eu/media/horizon-pr-19747/glowstone/test-shader` and `order order` as the KEY and PACK pairs. Verify that every shader loaded successfully before comparing pixels.

From `h/` run `cargo test --locked -p horizon-client-render --lib post_chain:: -- --nocapture --test-threads=1`. All 18 passed here, including the private-parameter check. Three Undertow scene tests also passed. To check the included evidence offline, run `python repro/verify.py` with Pillow installed. It decodes the GIFs, checks the included screenshot hashes against the traces, and recomputes the RGB and HUD checks.

A separate rebuild using the included scripts reproduced all 12 fixed-camera PNGs byte for byte on the same GPU.
