package main

import (
	"fmt"
	"image/png"
	"os"
	"path/filepath"

	"github.com/hajimehoshi/ebiten/v2"
)

// tour plays the whole game by itself (MLF_TOUR=<folder>), clicking real
// positions, saving screenshots and failing loudly if anything sticks.
type tour struct {
	dir   string
	wait  int
	shot  string
	n     int
	stuck int
	last  string
	seen  map[string]bool
	fails []string
	log   []string
	did   map[string]bool
	end   bool
}

func newTour(dir string) *tour {
	_ = os.MkdirAll(dir, 0o755)
	save.Full = false
	return &tour{dir: dir, seen: map[string]bool{}, did: map[string]bool{}}
}
func (t *tour) snap(name string) bool {
	if t.seen[name] {
		return false
	}
	t.seen[name] = true
	t.shot = name
	return true
}
func (t *tour) capture(dst *ebiten.Image) {
	if t.shot == "" {
		return
	}
	f, err := os.Create(filepath.Join(t.dir, fmt.Sprintf("%02d_%s.png", t.n, t.shot)))
	if err == nil {
		enc := png.Encoder{CompressionLevel: png.BestSpeed}
		_ = enc.Encode(f, dst)
		f.Close()
	}
	t.n++
	t.shot = ""
}
func (t *tour) click(x, y float64) {
	fake = append(fake, Input{X: x, Y: y}, Input{X: x, Y: y, Down: true, Held: true}, Input{X: x, Y: y, Up: true}, Input{X: x, Y: y})
	t.wait = 8
}
func (t *tour) press(l Buttons, label string) bool {
	for _, b := range l {
		if b.Label == label && !b.Off {
			t.click(b.R.CX(), b.R.CY())
			return true
		}
	}
	return false
}
func (t *tour) fail(s string) { t.fails = append(t.fails, s); fmt.Println("FAIL", s) }
func (t *tour) ok(s string)   { t.log = append(t.log, s); fmt.Println("ok  ", s) }
func (t *tour) finish() {
	fmt.Printf("%d checks passed, %d failed\n", len(t.log), len(t.fails))
	if len(t.fails) > 0 {
		os.Exit(1)
	}
}

func (t *tour) step(g *Game) {
	if t.shot != "" || g.out || g.fade > 0 || len(fake) > 0 {
		return
	}
	if t.wait > 0 {
		t.wait--
		return
	}
	state := fmt.Sprintf("%T %T %d %d", g.scene, g.overlay, save.Chapter, save.Stage)
	if state == t.last {
		t.stuck++
		if t.stuck > 2500 {
			t.fail("stuck at " + state)
			g.quit = true
			return
		}
	} else {
		t.stuck, t.last = 0, state
	}
	var card *Card
	switch o := g.overlay.(type) {
	case *Card:
		card = o
	case *starCard:
		card = o.Card
	case *Options:
		if t.snap("options") {
			return
		}
		t.press(o.btn, "Done")
		return
	}
	if card != nil {
		if card.t < 1 {
			return
		}
		if t.snap("card_" + card.title) {
			return
		}
		for _, l := range []string{"Normal", "Begin", "Got It", "Continue", "Close", "Keep Playing", "Keep Trying"} {
			if os.Getenv("MLF_DIFF") == "2" && l == "Normal" {
				l = "Expert"
			}
			if t.press(card.btn, l) {
				return
			}
		}
		t.fail("card with no way out: " + card.title)
		closeCard()
		return
	}
	switch s := g.scene.(type) {
	case *Menu:
		if s.t < 1.5 {
			return
		}
		if t.end {
			t.ok("back at the title screen")
			g.quit = true
			return
		}
		if t.snap("menu") {
			return
		}
		if !t.did["opt"] {
			t.did["opt"] = true
			t.press(s.btn, "Options")
			return
		}
		if !t.press(s.btn, "Begin") {
			t.press(s.btn, "Continue")
		}
	case *Story:
		if s.t < 1.6 {
			s.t = 1.6
		}
		nm := fmt.Sprintf("story_%d_%d_%d", s.ch+1, s.stage, s.n)
		if s.card {
			nm = fmt.Sprintf("title_%d", s.ch+1)
		}
		if (s.card || s.n == 0 || s.pages[s.n].Hand) && t.snap(nm) {
			return
		}
		t.press(s.btn, "Continue")
	case *Hunt:
		t.hunt(s)
	case *PuzzleScene:
		if s.secs < .2 || s.done > 0 {
			if s.done > 0 && s.done < 100 {
				s.done = 100
			}
			return
		}
		k := s.c.Puzzle
		if t.snap("puzzle_" + k) {
			return
		}
		if !t.did[k] {
			t.did[k] = true
			t.wait = 30
			s.z.Solve()
			t.ok("puzzle can be solved: " + s.c.PuzzleName)
			t.snap("solved_" + k)
		}
	case *Credits:
		if s.t < 1 {
			return
		}
		if t.snap("credits") {
			return
		}
		t.ok("story finished")
		if save.Chapter != 7 || save.Stage != stDone || save.Ach["finished"] == 0 {
			t.fail("ending was not saved")
		}
		g.scene = newBook()
	case *Book:
		if t.snap("scrapbook") {
			return
		}
		if !t.did["book"] {
			t.did["book"] = true
			t.press(s.btn, "Achievements")
			return
		}
		t.end = true
		t.press(s.btn, "Title Screen")
	case *Trophies:
		if t.snap("achievements") {
			return
		}
		t.press(s.b, "Back")
	}
}

func (t *tour) hunt(s *Hunt) {
	if s.p == nil || s.over > 0 {
		return
	}
	nm := fmt.Sprintf("hunt_%d", s.ch+1)
	if s.c.Mode == modeLight && !t.seen[nm] {
		in.X, in.Y = 900, 620
	}
	if t.snap(nm) {
		return
	}
	if s.ch == 0 && !t.did["miss"] { // wrong click, then a hint
		t.did["miss"] = true
		m := s.miss
		s.pick(view.X+view.W/2, view.Y+30)
		if s.miss != m+1 {
			t.fail("a wrong click wasn't counted")
		}
		s.charge = 1
		s.hint()
		t.wait = 50
		t.snap("hint")
		return
	}
	if s.ch == 1 && !t.did["zoom"] {
		t.did["zoom"] = true
		s.zoom, s.cx, s.cy = 2.6, 1100, 900
		s.keepIn()
		t.wait = 5
		t.snap("zoomed")
		return
	}
	if len(s.fly) > 0 {
		s.fly[0].k += .2
	}
	s.zoom = 1
	s.keepIn()
	for _, g := range s.active() {
		if g.found {
			g.struck = 1
			continue
		}
		// click a pixel that really shows the thing
		b := g.t.Box
		cx, cy := center(g.t)
		bx, by, bd := -1, -1, 1e18
		for y := b[1]; y < b[3]; y++ {
			for x := b[0]; x < b[2]; x++ {
				if int(s.p.ids.GrayAt(x, y).Y) == g.t.ID {
					if d := (float64(x)-cx)*(float64(x)-cx) + (float64(y)-cy)*(float64(y)-cy); d < bd {
						bx, by, bd = x, y, d
					}
				}
			}
		}
		if bx < 0 {
			t.fail("nothing to click for " + g.t.Name + " in " + s.c.Place)
			g.found = true
			return
		}
		x, y := s.toView(float64(bx)+.5, float64(by)+.5)
		n := s.left()
		t.click(x, y)
		t.did[fmt.Sprint(s.ch, n)] = true
		if t.stuck > 2000 {
			t.fail("couldn't find " + g.t.Name + " in " + s.c.Place)
			s.gone[g.t.ID], g.found = true, true
		}
		if n == 1 {
			t.ok(fmt.Sprintf("search finished: %s (%d things)", s.c.Place, len(s.list)))
			t.snap("almost_" + s.c.Place)
		}
		return
	}
}
