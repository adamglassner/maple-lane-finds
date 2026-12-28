# Midnight Lane Finds

A New Year's hidden-object mystery for Windows 10 and 11, by **Ironite**. The follow-up to
[Frosted Lane Finds](https://github.com/adamglassner/FrostedLaneFinds).

![Midnight Lane Finds](store/hero.jpg)

Every New Year's Eve a great glass star came down the clock tower over Midnight Lane. In 1967 it vanished. Now a lost
mailbag has turned up behind a wall, and Josie Marlow has until midnight to find out why. Eight chapters, eight realistic
3D-rendered searches, eight new puzzles.

## Playing

Install it from [Ironite Launcher](https://github.com/adamglassner/launcher), or download
`MidnightLaneFinds-Setup-v<version>.exe` from [Releases](https://github.com/adamglassner/MidnightLaneFinds/releases).
Windows may show "Windows protected your PC" because the game isn't code-signed: **More info**, then **Run anyway**.

Progress is saved in `%APPDATA%\Ironite\MidnightLaneFinds`.

## Building

`bash build.sh` (Go 1.24 or newer; Git Bash on Windows is fine, no C compiler needed) makes
`dist/MidnightLaneFinds/MidnightLaneFinds.exe`. For the installer: Inno Setup 6.3+, then
`ISCC.exe /DGameVersion=<version> installer\MidnightLaneFindsSetup.iss`.

## Releasing

Add a version section at the top of `CHANGELOG.md` and push to `main`. The release workflow builds the game, publishes
`MidnightLaneFinds-<version>-windows.zip` (Ironite Launcher installs and updates from it) and attaches the installer.

## Testing

- `go test .` checks that every puzzle can be solved at every difficulty (also with the mouse, the way a player does), that
  the dance floor has exactly one answer, that each traffic jam takes as many slides as the game says, and that every key
  object is in its scene.
- `MLF_TOUR=shots MLF_DATA=tmp go run .` plays the whole game by itself with real clicks and saves screenshots.
  `MLF_DIFF=2` does it on Expert.

## Code

| File | What it does |
| --- | --- |
| `story.go` | chapters, story pages, riddles |
| `hunt.go` | the hidden-object scenes |
| `puzzle.go`, `puzzle2.go` | the eight puzzles |
| `menu.go`, `ui.go`, `draw.go` | screens, buttons, fireworks, drawing |
| `save.go` | saves and achievements |
| `tour.go`, `*_test.go` | automatic play-through and tests |

## Art and sound

Everything is made by code in `tools/`. The scenes need Blender as a Python module (`pip install bpy`):

```
cd tools/art
python textures.py && python city.py 1920 && python city.py 2560 roof    # then copy /tmp/vista*.png to /tmp/mlf_tex
python textures.py && python scenes.py <place> 2560 28 <renders>          # once for each place
python sprites.py <renders>                        # puzzle pieces (copy them to assets/art, except desk, wood and street)
python evidence.py ../../assets/art                # object close-ups
python logo.py ../../assets/fonts/title.ttf logo_raw.png
```

Copy `vista.png` and `vista_fw.png` from `/tmp/mlf_tex` into the renders folder, then from the top folder:

```
python tools/pack.py <renders> assets
python tools/ui_art.py <renders> logo_raw.png assets installer/assets store
python tools/make_audio.py assets
```

The **Render art** workflow does the scenes on GitHub's machines and attaches them to the run.
`go run tools/floats/main.go` finds new boards for Clear the Lane.

(c) 2026 Ironite. All rights reserved. Fonts have their own licenses, see `FONT-LICENSES.txt`.
