# generals-mods

Mods for *Command & Conquer: Generals – Zero Hour*, played on a Mac through [GeneralsX](https://github.com/fbraz3/GeneralsX).

No game files are stored here. Each mod is a script that reads your own installed copy of the game and builds a `.big` archive from it.

## Layout

| Path | What it is |
| --- | --- |
| `bigtool.py` | Lists, extracts and packs `.big` archives |
| `modkit.py` | Shared helpers: read the game's INI files, clone a faction, check it, pack it |
| `portraits/` | Draws the loading-screen portraits for the drone and tank generals |
| `launcher.sh` | Makes a double-click app that starts the game with a mod loaded |
| one folder per mod | `build.py` plus anything that mod needs |

## Mods

| Mod | What it does |
| --- | --- |
| `DemoMod` | Adds $100,000 and $250,000 starting-cash choices to Skirmish |
| `CheatPanel` | In-game cheat panel, built into a separate copy of the game app |
| `DroneGeneral` | USA Drone General: Guardian and Repair Drones, armed Sentries, Drone Drop power |
| `GLATankGeneral` | GLA Tank General: Scavenger tank that changes with scrap, Scrap Drop power |
| `HackingGeneral` | China Hacking General: trains every general's workers, Backdoor steals units, Server Farm steals powers, Blue Screen superweapon |

## Building and playing

You need Python 3 and the Zero Hour files in `~/GeneralsX/GeneralsZH`.

```bash
python3 DroneGeneral/build.py
./launcher.sh DroneGeneral "Drone General"
```

Mods change the game's rules, so online and LAN games only work if everyone has the same mod loaded.

*Command & Conquer: Generals* belongs to Electronic Arts. This is an unofficial fan project.
