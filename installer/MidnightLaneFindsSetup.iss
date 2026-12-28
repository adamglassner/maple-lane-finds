; Midnight Lane Finds - standalone setup. Build: bash build.sh, then ISCC.exe /DGameVersion=<version> installer\MidnightLaneFindsSetup.iss
; (c) 2026 Ironite
#define GameName    "Midnight Lane Finds"
#define Bundle      "MidnightLaneFinds"
#define Exe         "MidnightLaneFinds.exe"
#ifndef GameVersion
  #define GameVersion "1.0.0"
#endif
#define AppGuid     "{{91D4D288-19D6-45D8-AEAB-B9612433F9AF}"
#define Art         "midnightlane"
#define Tagline     "A New Year's hidden-object mystery. Search eight richly rendered places, solve eight new puzzles, and bring back the Midnight Star before the count of ten."
#define SaveWhat    "Midnight Lane Finds progress and settings"
#include "GameSetup.iss"
