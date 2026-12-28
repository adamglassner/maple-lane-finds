# Maple Lane Finds

A harvest hidden-object mystery for Windows, by Ironite. The follow-up to Frosted Lane Finds and Midnight Lane Finds,
set in the same family of games.

![Maple Lane Finds](store/hero.jpg)

Every October the Pell Cider Mill pressed one last batch of cider, and every year Amos Pell sorted a crate of an apple
nobody else had seen in fifty years. Now Amos is gone, and his granddaughter Nora has one harvest week on Maple Lane to
find out why. Eight chapters, eight realistic 3D-rendered scenes, eight hard new puzzles, and a Lantern Walk on Halloween.

## Install

Install it from **Ironite Launcher**, or download `MapleLaneFinds-Setup-v<version>.exe` from
[Releases](https://github.com/adamglassner/maple-lane-finds/releases). Windows 10 or 11, 64-bit.
Progress is saved in `%APPDATA%\Ironite\MapleLaneFinds`.

## Build

Go 1.24+ and bash: `bash build.sh` makes `dist/MapleLaneFinds/MapleLaneFinds.exe`. For the installer: Inno Setup 6.3+,
then `ISCC.exe /DGameVersion=<version> installer\MapleLaneFindsSetup.iss`.

## Release

Bump the version at the top of `CHANGELOG.md` and push to `main`. The Release workflow publishes
`MapleLaneFinds-<version>-windows.zip` (Ironite Launcher installs and updates from it) and attaches the installer.

## Artwork

Everything is modelled in code (`tools/art`) and rendered with Blender Cycles. The "Render art" workflow renders the
eight scenes on GitHub; `tools/pack.py` and `tools/ui_art.py` turn the renders into `assets/`. Music and sound are made
from scratch by `tools/make_audio.py`.
