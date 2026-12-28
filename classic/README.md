# Maple Lane Finds Classic

The original Maple Lane Finds (version 1.0, October 2026), kept playable inside Maple Lane Finds 2.
Pick **Classic (v1)** on the v2 main menu. Classic keeps its own saves in `%APPDATA%\MapleLaneFinds`, so anyone who
played 1.0 keeps their progress. Its updater is turned off, because Maple Lane Finds 2 takes care of updates.

The Release workflow builds it on Windows with PyInstaller (`pip install -r requirements.txt pyinstaller`,
`python tools/make_version_info.py`, `pyinstaller MapleLaneFindsClassic.spec`) and ships it as
`Classic/MapleLaneFindsClassic.exe` next to the v2 game.
