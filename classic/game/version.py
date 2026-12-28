"""Single source of truth for the game's version and update settings.
When you release a new version, change VERSION here (see README "Releasing an update")."""
VERSION = "1.0.0"
APP_NAME = "Maple Lane Finds Classic"
CLASSIC = True                     # the original 1.0 game, played from inside Maple Lane Finds 2: no updater
APP_ID = "MapleLaneFinds"          # used for the save folder and the .exe name
PUBLISHER = "Ironite"
REPO = "adamglassner/maple-lane-finds"
VERSION_URL = f"https://raw.githubusercontent.com/{REPO}/main/version.json"
RELEASES_URL = f"https://github.com/{REPO}/releases"
