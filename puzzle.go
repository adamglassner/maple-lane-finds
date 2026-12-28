package main

import (
	"math"

	"github.com/hajimehoshi/ebiten/v2"
)

// Puzzle is one of the chapter puzzles.
type Puzzle interface {
	Rules() string
	Update()
	Draw(dst *ebiten.Image)
	Solved() bool
	Solve() // put the answer in (used by the self-test)
}

type PuzzleScene struct {
	ch     int
	c      *Chapter
	replay bool
	z      Puzzle
	btn    Buttons
	secs   float64
	done   float64
}

func makePuzzle(kind string) Puzzle {
	switch kind {
	case "sort":
		return newSort()
	case "plot":
		return newPlot()
	case "seeds":
		return newSeeds()
	case "pitchers":
		return newPitchers()
	case "quilt":
		return newQuilt()
	case "hayride":
		return newHayride()
	case "acorns":
		return newAcorns()
	}
	return newLanterns()
}

const skipAfter = 240.0

func newPuzzle(ch int, replay bool) *PuzzleScene {
	c := &chapters[ch]
	p := &PuzzleScene{ch: ch, c: c, replay: replay, z: makePuzzle(c.Puzzle)}
	song("puzzle")
	p.btn = Buttons{
		{R: Rect{60, 996, 210, 60}, Label: "Rules", Size: 23, Do: p.rules},
		{R: Rect{286, 996, 210, 60}, Label: "New Deal", Size: 23, Do: func() { p.z = makePuzzle(c.Puzzle) }},
		{R: Rect{1424, 996, 210, 60}, Label: "Skip", Size: 23, Do: p.skip},
		{R: Rect{1650, 996, 210, 60}, Label: "Menu", Size: 23, Do: pauseCard},
	}
	return p
}
func (p *PuzzleScene) rules() {
	openCard(p.c.PuzzleName, p.z.Rules(), &Button{Label: "Got It", Do: closeCard})
}
func (p *PuzzleScene) skip() {
	openCard("Skip This Puzzle?", "The story will carry on without it. You can come back to it from Nora's map book whenever you like.",
		&Button{Label: "Keep Trying", Do: closeCard}, &Button{Label: "Skip It", Do: p.next})
}
func (p *PuzzleScene) next() {
	if p.replay {
		goTo(newBook())
		return
	}
	advance(p.ch, stEnd)
	writeSave()
	resume(p.ch)
}
func (p *PuzzleScene) Update() {
	if p.secs == 0 {
		p.secs = .001
		p.rules()
		return
	}
	if p.done > 0 {
		p.done++
		if p.done == 150 {
			openCard("Solved", "In "+clock(int(p.secs))+".", &Button{Label: "Continue", Do: p.next})
		}
		return
	}
	p.secs += 1.0 / 60
	p.btn[2].Off = p.secs < skipAfter
	p.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		p.btn[3].Do()
	}
	if game.overlay != nil {
		return
	}
	p.z.Update()
	if p.z.Solved() {
		p.done = 1
		sfx("win")
		if !save.Solved[p.ch] {
			save.Solved[p.ch] = true
			all := true
			for _, v := range save.Solved {
				all = all && v
			}
			if all {
				achieve("puzzles")
			}
		}
		if save.Diff == 2 {
			achieve("tough")
		}
		writeSave()
	}
}
func (p *PuzzleScene) Draw(dst *ebiten.Image) {
	Pic(dst, art("desk"), Rect{0, 0, W, H}, 1)
	Fill(dst, Rect{0, 0, W, H}, rgba(4, 7, 20, .42))
	p.z.Draw(dst)
	TextS(dst, p.c.PuzzleName, Title, 40, W/2, 46, cGold, Center)
	p.btn.Draw(dst)
	if p.btn[2].Off {
		TextS(dst, "ready in "+clock(int(skipAfter-p.secs)+1), Italic, 20, 1529, 980, rgba(214, 206, 186, .75), Center)
	}
	if p.done > 0 {
		k := p.done / 60
		Glow(dst, W/2, H/2, 1100*k, 1, .85, .5, .4*math.Max(0, 1-k*.6))
	}
}

func b2f(b bool) float64 {
	if b {
		return 1
	}
	return 0
}

var dirs = [4][2]int{{0, -1}, {1, 0}, {0, 1}, {-1, 0}}

// ================================================================ 1: the carrier's round
type cell struct{ x, y int }

func near(a, b cell) bool { return abs(a.x-b.x)+abs(a.y-b.y) == 1 }
func abs(a int) int {
	if a < 0 {
		return -a
	}
	return a
}
func sign(a int) int {
	if a < 0 {
		return -1
	}
	if a > 0 {
		return 1
	}
	return 0
}

// note is the little card beside a puzzle with a count on it.
func note(dst *ebiten.Image, x float64, l []string) {
	Round(dst, Rect{x - 118, 196, 236, 306}, 26, rgba(44, 26, 14, .84))
	RoundLine(dst, Rect{x - 118, 196, 236, 306}, 26, 2, fade(cGold, .7))
	Circle(dst, x, 300, 82, rgba(236, 222, 190, 1))
	Ring(dst, x, 300, 82, 4, cGold)
	Text(dst, l[0], Bold, 62, x, 298, cInk, Center)
	for i, s := range l[1:] {
		TextS(dst, s, Italic, 30, x, 416+float64(i)*34, cCream, Center)
	}
}

var resetRect = Rect{W/2 - 110, 916, 220, 54}
