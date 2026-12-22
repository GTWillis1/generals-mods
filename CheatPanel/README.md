# Cheat panel and game modes

A collapsible cheat panel for skirmish and campaign games, plus the Survival and Chaos modes, added to the GeneralsX engine itself. It ships as a separate app, so the normal install stays clean for online play.

- `cheat-panel.patch`: all the source changes, made against GeneralsX commit `0dc1097c`.
- `LICENSE.md`: the engine is GPL v3 with EA's additional terms, and so is this patch.

The patch also adds a windowless self-test (`ModSelfTest.cpp`) that the custom generals are checked with, through `selftest.sh` in the main folder. It keeps the computer from randomly picking a custom general it has no plan for.

The launcher turns each part on or off when it starts the game: `GX_SURVIVAL=1` and `GX_CHAOS=1` switch the modes on, and `GX_HIDE_CHEATS=1` hides the cheat panel. The modes live in `ModGameModes.cpp`.

Custom generals also get a portrait on the skirmish loading screen: the game looks for a picture named after the faction, such as `FactionAmericaDroneGeneral_Portrait`.

## Building

Install what the GeneralsX wiki lists for macOS, then:

```bash
git clone https://github.com/fbraz3/GeneralsX.git && cd GeneralsX
git checkout -b cheat-menu 0dc1097c
git apply path/to/generals-mods/CheatPanel/cheat-panel.patch
cmake --preset macos-vulkan -DRTS_DEBUG_CHEATS=ON
cmake --build build/macos-vulkan --target z_generals
./package-cheats-app.sh
```

The last step copies the installed `C&C GeneralsXZH.app` to `C&C GeneralsXZH - Cheats.app` and puts the new build inside it.
