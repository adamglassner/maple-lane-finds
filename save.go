package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"time"
)

// Chapter stages, in order.
const (
	stIntro = iota
	stHunt
	stMiddle
	stPuzzle
	stEnd
	stDone
)

type huntSave struct {
	Chapter int      `json:"chapter"`
	Diff    int      `json:"diff"`
	List    []string `json:"list"`
	Found   []string `json:"found"`
	Secs    int      `json:"secs"`
	Hints   int      `json:"hints"`
	Miss    int      `json:"miss"`
}

type saveData struct {
	Music   float64          `json:"music"`
	Sfx     float64          `json:"sfx"`
	Full    bool             `json:"fullscreen"`
	Motion  bool             `json:"motion"` // falling leaves, sky lanterns, flicker
	Diff    int              `json:"difficulty"`
	Started bool             `json:"started"`
	Chapter int              `json:"chapter"` // furthest chapter reached
	Stage   int              `json:"stage"`
	Stars   [8]int           `json:"stars"`
	Best    [8]int           `json:"best"` // seconds
	Solved  [8]bool          `json:"solved"`
	Finds   int              `json:"finds"`
	Ach     map[string]int64 `json:"achievements"`
	Hunt    *huntSave        `json:"hunt,omitempty"`
	Tips    bool             `json:"tips"`
}

var save = saveData{Music: .6, Sfx: .8, Full: true, Motion: true, Diff: 1, Ach: map[string]int64{}}

// dataDir is %APPDATA%\Ironite\MapleLaneFinds on Windows.
func dataDir() string {
	if d := os.Getenv("MLF_DATA"); d != "" {
		return d
	}
	d, err := os.UserConfigDir()
	if err != nil {
		return ""
	}
	return filepath.Join(d, "Ironite", "MapleLaneFinds")
}

func loadSave() {
	b, err := os.ReadFile(filepath.Join(dataDir(), "save.json"))
	if err != nil {
		return
	}
	s := save
	if json.Unmarshal(b, &s) == nil {
		if s.Ach == nil {
			s.Ach = map[string]int64{}
		}
		s.Diff = max(0, min(2, s.Diff))
		s.Chapter = max(0, min(7, s.Chapter))
		save = s
	} else {
		_ = os.Rename(filepath.Join(dataDir(), "save.json"), filepath.Join(dataDir(), "save-damaged.json"))
	}
}

func writeFile(p string, b []byte) {
	_ = os.MkdirAll(filepath.Dir(p), 0o755)
	if os.WriteFile(p+".tmp", b, 0o644) == nil {
		_ = os.Rename(p+".tmp", p)
	}
}

func writeSave() {
	if b, err := json.MarshalIndent(save, "", " "); err == nil {
		writeFile(filepath.Join(dataDir(), "save.json"), b)
	}
}

// ---------------------------------------------------------------- achievements, shared with Ironite Launcher
type ach struct {
	id, name, desc, cat, icon string
	secret                    bool
}

var achs = []ach{
	{"ledger", "Taking Stock", "Find Amos's ledger in Chapter One.", "Story", "ledger", false},
	{"recipe", "Family Recipe", "Find June's recipe tin in Chapter Four.", "Story", "recipe_tin", false},
	{"ribbon", "Best in Show", "Hear Lyle's side of it at the fair.", "Story", "blue_ribbon", true},
	{"finished", "Same Time Next Fall", "Finish the story.", "Story", "gold_apple", false},
	{"nohint", "Owl Eyes", "Finish a search without a hint.", "Searching", "owl", false},
	{"clean", "Neat as a Pin", "Finish a search without a single wrong click.", "Searching", "pincushion", false},
	{"fast", "Saved by the Bell", "Finish a Normal or Expert search in under six minutes.", "Searching", "school_bell", false},
	{"stars", "Blue Ribbon Season", "Earn three stars in every chapter.", "Searching", "sunflower", false},
	{"finds100", "A Full Pail", "Find 100 objects.", "Searching", "candy_pail", false},
	{"finds300", "Bumper Crop", "Find 300 objects.", "Searching", "corn_cob", false},
	{"puzzles", "Bright Idea", "Solve all eight puzzles without skipping.", "Puzzles", "lantern", false},
	{"tough", "Tough Nut", "Solve a puzzle on Expert.", "Puzzles", "acorn", false},
}

func achieve(id string) {
	if save.Ach[id] != 0 {
		return
	}
	for _, a := range achs {
		if a.id == id {
			save.Ach[id] = time.Now().Unix()
			say("Achievement unlocked", a.name)
			sfx("chime")
			writeSave()
			publishAchievements()
		}
	}
}

// publishAchievements writes the file Ironite Launcher's Achievements page reads.
func publishAchievements() {
	dir := os.Getenv("MLF_ACH")
	if dir == "" {
		if os.Getenv("MLF_DATA") != "" {
			return
		}
		d, err := os.UserConfigDir()
		if err != nil {
			return
		}
		dir = filepath.Join(d, "Ironite", "Achievements")
	}
	type entry struct {
		ID       string `json:"id"`
		Name     string `json:"name"`
		Desc     string `json:"description"`
		Cat      string `json:"category"`
		Hidden   bool   `json:"hidden"`
		Unlocked bool   `json:"unlocked"`
		At       int64  `json:"unlocked_at"`
		Progress int    `json:"progress"`
		Target   int    `json:"target"`
		Icon     string `json:"icon"`
	}
	var l []entry
	for _, a := range achs {
		e := entry{a.id, a.name, a.desc, a.cat, a.secret, save.Ach[a.id] != 0, save.Ach[a.id], 0, 1, "maplelane/" + a.icon + ".png"}
		if e.Unlocked {
			e.Progress = 1
		}
		switch a.id {
		case "finds100":
			e.Target, e.Progress = 100, min(100, save.Finds)
		case "finds300":
			e.Target, e.Progress = 300, min(300, save.Finds)
		}
		l = append(l, e)
		p := filepath.Join(dir, "maplelane", a.icon+".png")
		if _, err := os.Stat(p); err != nil {
			if b, err := files.ReadFile("assets/art/ev_" + a.icon + ".png"); err == nil {
				writeFile(p, b)
			}
		}
	}
	b, _ := json.MarshalIndent(map[string]any{"schema": 1, "game": "maplelane", "title": productName, "updated": time.Now().Unix(), "achievements": l}, "", " ")
	writeFile(filepath.Join(dir, "maplelane.json"), b)
}
