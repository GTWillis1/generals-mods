# generals-mods

Mods for *Command & Conquer: Generals – Zero Hour*, played on a Mac through [GeneralsX](https://github.com/fbraz3/GeneralsX).

- **Three new generals**: [USA Drone General](#usa-drone-general), [GLA Tank General](#gla-tank-general) and [China Hacking General](#china-hacking-general)
- **Two game modes**: [Survival](#survival-mode) and [Chaos](#chaos-mode)
- **A campaign**: [The Hacking General](#campaign-the-hacking-general), five solo missions with their own button in the Solo Play menu. [Zero Day](#mission-zero-day), the second one, can also be played on its own
- **Three extras**: [Starting Cash](#starting-cash), [Custom Missions](#custom-missions) and an in-game [Cheat Panel](#cheat-panel)
- **One launcher**: tick the mods you want and press Play

No game files are stored here. Each mod is a script that reads your own installed copy of the game and builds a `.big` archive or a mission map from it.

## Playing

Open **Generals Mod Launcher**, tick any mix of mods, and press **Play**. It merges your picks, starts the game, and remembers your choices for next time.

- New generals are under their own names in the Skirmish army list. Only you can play them; the computer never picks one.
- Survival and Chaos change every Skirmish while they are ticked. Replays of those games won't play back correctly.
- The campaign is under Solo Play, Hacking General while it is ticked. Its missions are also under Solo Play, Custom Mission. Unticking it and pressing Play takes them out of the game again.
- With nothing ticked, or only Starting Cash and Custom Missions, the launcher starts the regular game app. Everything else uses the modded one.
- Mods change the game's rules, so online and LAN games only work if everyone has the same mods loaded.

## Mods

<!-- mods: written by combine.py --readme -->

### Starting Cash

More starting cash choices in Skirmish.

**Skirmish setup**

- Adds $100,000 and $250,000 to the starting cash menu

Folder: [`DemoMod`](DemoMod)

### Cheat Panel

A collapsible panel of cheats during skirmish and campaign games.

**One-click actions**

- Add $100,000
- Finish every building under construction
- Reveal the map
- Add a General's Point
- Unlock all promotions
- Promote the selected units
- Destroy the selected units

**Switches**

- God Mode
- One-Hit Kills
- Instant Build
- Free Build
- No Cooldowns
- Health Bars

**Enemy and game speed**

- **Enemy: Not Thinking** stops the computer from building, training and planning attacks. Units already out still fight and gather
- **Enemy: Frozen** also stops every enemy unit and building from moving or shooting while you carry on
- **Faster** and **Slower** change the game speed during play, from a quarter to eight times normal

**Good to know**

- Never appears in online games or replays
- Loading a saved game wakes a paused enemy up again

Folder: [`CheatPanel`](CheatPanel)

### Custom Missions

Adds the Custom Mission button to the Solo Play menu.

**Main menu**

- Custom Mission sits under Skirmish in the Solo Play menu
- Lists the missions in your own Maps folder, with a choice of difficulty

**Adding missions**

- Put each mission in its own folder inside `~/Library/Application Support/GeneralsX/GeneralsZH/Maps`, such as `My Mission/My Mission.map`
- The list is empty until you add one. Skirmish maps don't show up here

Folder: [`CustomMissions`](CustomMissions)

### Survival Mode

Hold your base against endless, growing waves.

**How to play**

- Start any Skirmish with at least one computer opponent. Opponents lose their bases and send the waves instead
- You have 3 minutes to build, then a wave comes every 75 seconds until your base falls
- Computer players on your team keep their bases and fight beside you

**Waves**

- 25 kinds of attacker from all three factions, unlocked as the waves go on
- Themed waves: Infantry Rush, Mixed Assault, Fast Attack, Tank Column, Siege Party, Air Raid and Everything
- Every 5th wave brings a giant boss: Warlord, Big Red, Old Glory or Burnout, tougher each time
- Attackers arrive as veterans from wave 8, elites from 15 and heroes from 22

**Rewards and difficulty**

- Each wave pays you and your allies $600 or more, rising with every wave
- Easy opponents send smaller waves and Hard ones bigger. More opponents also mean bigger waves
- A bar at the top shows the next wave, the attackers left and your best wave so far

Folder: [`Survival`](Survival)

### Chaos Mode

Something random happens every 90 seconds.

**How it works**

- Works in any Skirmish, and together with Survival Mode
- The first event comes after 2 minutes. A bar at the top counts down to the next one
- Every base is treated the same, yours included

**Good surprises**

- **Crates**: 5 crates of cash or promotions around each base
- **Free tanks**: 3 for everyone
- **Payday**: $5,000 for everyone
- **General's Point** for everyone
- **Basic training**: every unit goes up a rank
- **Good as new**: everything is fully repaired

**Bad surprises**

- **Airstrike** on every base
- **Artillery** on every base
- **EMP** on every command center
- **Blackout**: no power for 30 seconds
- **Tax day**: everyone loses a quarter of their cash
- **Ambush**: rebels appear outside every base
- **Traitors**: one unit from each army switches sides

Folder: [`Chaos`](Chaos)

### USA Drone General

Fights with cheap, tough machines and has little use for infantry.

**New units**

- **Guardian Drone** ($800, 380 health): unmanned light tank, strong against vehicles
- **Repair Drone** ($600, 200 health): repairs nearby ground vehicles by 10 health a second

**New power**

- **Drone Drop** (every 4:00, three levels): flies in 2 Sentry Drones, then 2 Sentries and 1 Guardian, then 3 Sentries and 2 Guardians

**Stronger**

- **Sentry Drone**: comes armed, costs $700 instead of $800, and has 400 health instead of 300

**Weaker**

- **Ranger**: $300 instead of $225, with 25% less health
- **Missile Defender**: $400 instead of $300, with 25% less health

**Not available**

- Crusader, Paladin, Microwave Tank, Ambulance, Paradrop

Folder: [`DroneGeneral`](DroneGeneral)

### GLA Tank General

Rolls over the enemy with armor built from battlefield scrap.

**New unit**

- **Scavenger Tank** ($850, 450 health): its gun improves twice as it collects scrap, ending with an Overlord-class gun. It has its own model, and the turret changes at each scrap level

**New power**

- **Scrap Drop** (every 3:00, three levels): scatters 4, 7 or 10 crates of scrap anywhere. The scrap lasts about 90 seconds

**Stronger**

- **Marauder**: needs no promotion, costs $750 instead of $800, and has 550 health instead of 500
- **Scorpion**: $500 instead of $600

**Weaker**

- **Rebel**: $200 instead of $150
- **RPG Trooper**: $400 instead of $300

**Not available**

- Angry Mob, Rocket Buggy, SCUD Launcher, Bomb Truck, Rebel Ambush

Folder: [`GLATankGeneral`](GLATankGeneral)

### China Hacking General

Doesn't build an army. He steals yours.

**Command center**

- Trains his own dozer plus the workers of 11 other generals, so he can build their bases and armies too
- Radar comes free

**New units**

- **Script Kiddie** ($350, 70 health): cheap hacker who earns slow cash or shuts down enemy buildings
- **Zero Day** ($1,500, 240 health): stealthy hero who captures buildings, steals $1,500 at a time and disables vehicles for 25 seconds, all from longer range than Black Lotus

**New buildings**

- **Server Farm** ($2,000, limit 3): earns $20 every 3 seconds and houses 6 hackers
- **Blue Screen** ($5,000 superweapon, every 6:00): shuts down vehicles and enemy buildings in a huge area for 60 seconds. Power plants keep running, and his own vehicles are not safe
- **Lag Spike** ($1,000): defense tower that freezes nearby enemy vehicles every 8 seconds. The heavier the tank, the longer it stays frozen. Does no damage, and needs power
- **Phishing Site** ($600, limit 5): looks like a Server Farm but is a trap. When destroyed it explodes and disables vehicles and buildings around it for 20 seconds, including your own vehicles

**New powers**

- **Backdoor** (every 4:00, first promotion): takes over one enemy unit for good
- **Copy-Paste** (every 5:00, third-rank promotion): drops copies of 2 Paladins, 2 Marauders and an Overlord
- **Wallhack** (every 3:00, Propaganda Center): shows everything the enemy can see for 30 seconds

**Server Farm upgrades ($2,500 each)**

- **Hack USA Network**: A10 Strike and Spectre Gunship
- **Hack GLA Network**: Rebel Ambush and Sneak Attack
- **Hack China Network**: Artillery Barrage and Carpet Bomb

**Promotions**

- Can buy other factions' unlocks, such as the Stealth Fighter, Marauder, Paladin, Pathfinder, Hijacker, SCUD Launcher and Nuke Cannon
- Can buy the Daisy Cutter, Anthrax Bomb and GPS Scrambler, which are used from the matching faction's command center

**Not available from his own dozer**

- Overlord, Dragon Tank, Inferno Cannon, Nuke Cannon, Helix, Nuclear Missile, Black Lotus, Speaker Tower

Folder: [`HackingGeneral`](HackingGeneral)

### Mission: Zero Day

Break in, take down a firewall, hijack a superweapon.

**How to play**

- Tick it, press Play, then pick Solo Play, Custom Mission, Zero Day
- Needs Custom Missions and the China Hacking General. The launcher ticks both for you
- Easy, Normal and Hard change your funds, the counterattacks and how soon the Particle Cannon fires

**The mission**

- **Break in**: sneak Zero Day past the Patriots and take over an American outpost, guards included
- **Bring down the firewall**: build up and take out three guarded nodes while Cyber Command counterattacks and aims its Particle Cannon at you. Each node pays $3,000 and a promotion
- **Root access**: storm the main base, capture the Particle Cannon and see who it points at next

Folder: [`ZeroDay`](ZeroDay)

### Campaign: The Hacking General

Five missions in a row, with their own button in the Solo Play menu.

**How to play**

- Tick it, press Play, then pick Solo Play, Hacking General and a difficulty
- The missions follow each other, with a save offered after each one. As in the game's own campaigns you start each one at the first rank, but the last three hand you promotions at the start
- Every mission is also in the Custom Mission list, to replay on its own
- Zero Day is the only mission with a clock. In the others you can build for as long as you like: attacks answer what you do, or start slowly and only come from places you can take out

**The missions**

- **1. Phishing Trip**: sneak Zero Day into the mailboxes around Prince Kassad's town. Each one pays out something different, and four passwords open his palace
- **2. Zero Day**: break in, take down the firewall and hijack the Particle Cannon
- **3. Botnet**: six factories send free units to whoever owns them. Take all six, hold them, then storm the server in the middle
- **4. Blackout**: guard a satellite uplink through five transmissions at night. Each one starts only when you walk Zero Day up to it
- **5. Kernel Panic**: capture a Particle Cannon, a SCUD Storm and a Nuclear Missile in any order, use them as you please, then fire all three at once

**Difficulty**

- Easy, Normal and Hard change your funds, the size of the attacks and how often they come

Folder: [`HackingCampaign`](HackingCampaign)

<!-- /mods -->

## Setting up

You need Python 3, Apple's command line tools, GeneralsX in `/Applications`, and the Zero Hour files in `~/GeneralsX/GeneralsZH`.

1. Build the modded game app by following [CheatPanel](CheatPanel/README.md). The new generals and the cheat panel need it.
2. Build the launcher:

```bash
./launcher/build.sh
```

The launcher builds each mod the first time you use it.

## Layout

| Path | What it is |
| --- | --- |
| one folder per mod | `build.py` makes the mod, `mod.json` describes it for the launcher and this page |
| `launcher/` | The launcher app |
| `combine.py` | Merges several mods into one, and writes the feature list above |
| `modkit.py`, `w3dkit.py`, `bigtool.py` | Shared helpers for INI files, 3D models and `.big` archives |
| `mapkit.py` | Reads and writes `.map` files: players, objects and scripts |
| `missionkit.py` | Builds a solo mission from a short script, and catches mistakes such as goals nobody can capture |
| `portraits/` | Draws the portraits for the drone and tank generals |
| `selftest.sh` | Plays a windowless match to check a mod |

*Command & Conquer: Generals* belongs to Electronic Arts. This is an unofficial fan project.
