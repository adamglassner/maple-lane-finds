; Maple Lane Finds - standalone setup. Build: bash build.sh, then ISCC.exe /DGameVersion=<version> installer\MapleLaneFindsSetup.iss
; (c) 2026 Ironite
#define GameName    "Maple Lane Finds"
#define Bundle      "MapleLaneFinds"
#define Exe         "MapleLaneFinds.exe"
#ifndef GameVersion
  #define GameVersion "2.0.0"
#endif
#define AppGuid     "{{E083F479-08CA-4C6D-A47D-D09D46A671E3}"
; Maple Lane Finds 1.x (the Python edition) installed per user under this id. Setup removes it first.
#define OldAppId    "{6C1F3A52-8E47-4C1B-9D2E-7A5B0F3E2D91}_is1"
#define Art         "maplelane"
#define Tagline     "A harvest hidden-object mystery. Search eight richly rendered places around Maple Lane, solve eight new puzzles, and find the lost Maple Lane Gold before the Lantern Walk."
#define SaveWhat    "Maple Lane Finds progress and settings"
#include "GameSetup.iss"
