package main

import (
	"math"
	"strings"

	"github.com/hajimehoshi/ebiten/v2"
)

// advance records story progress; it never goes backwards.
func advance(ch, stage int) {
	if stage == stDone {
		ch, stage = ch+1, stIntro
		if ch > 7 {
			ch, stage = 7, stDone
		}
	}
	if ch > save.Chapter || (ch == save.Chapter && stage > save.Stage) {
		save.Chapter, save.Stage = ch, stage
	}
	writeSave()
}

// resume opens the story where chapter ch stands.
func resume(ch int) {
	st := save.Stage
	if ch < save.Chapter {
		st = stDone
	}
	switch st {
	case stIntro:
		goTo(newStory(ch, stIntro, false))
	case stHunt:
		goTo(newHunt(ch, false))
	case stMiddle:
		goTo(newStory(ch, stMiddle, false))
	case stPuzzle:
		goTo(newPuzzle(ch, false))
	case stEnd:
		goTo(newStory(ch, stEnd, false))
	default:
		goTo(newBook())
	}
}

// ---------------------------------------------------------------- title screen
type Menu struct {
	btn   Buttons
	party *Party
	show  *Show
	t     float64
}

func newMenu() *Menu {
	m := &Menu{party: newParty(110), show: newShow(false)}
	song("menu")
	y := 560.0
	if classicPath() != "" {
		y = 520
	}
	add := func(s string, do func()) {
		m.btn = append(m.btn, &Button{R: Rect{W/2 - 190, y, 380, 70}, Label: s, Do: do})
		y += 82
	}
	if save.Started {
		add("Continue", func() { resume(save.Chapter) })
	} else {
		add("Begin", func() { chooseDiff(func() { save.Started = true; writeSave(); resume(0) }) })
	}
	add("Map Book", func() { goTo(newBook()) })
	add("Options", func() { game.overlay = newOptions() })
	if classicPath() != "" {
		add("Classic (v1)", func() {
			openCard("Maple Lane Finds Classic", "Play the original Maple Lane Finds from October 2026: five cozy autumn scenes and five puzzles. It opens in its own window, with its own saves, so anything you played in version 1 is still there. Close it to come back here.",
				&Button{Label: "Play Classic", Do: func() { closeCard(); playClassic() }}, &Button{Label: "Not Now", Do: closeCard})
		})
	}
	add("Credits", func() { goTo(&Credits{}) })
	add("Quit", func() { game.quit = true })
	return m
}
func chooseDiff(then func()) {
	var b []*Button
	txt := ""
	for i, d := range diffs {
		txt += d.name + ": " + strings.ToLower(d.about[:1]) + d.about[1:] + "\n"
		b = append(b, &Button{Label: d.name, Do: func() { save.Diff = i; closeCard(); then() }})
	}
	openCard("How Hard Should It Be?", txt+"The puzzles change with it too. You can switch any time in Options.", b...)
}
func (m *Menu) Update() {
	m.t += 1.0 / 60
	if classicRunning.Load() {
		return // the Classic window is in front; wait quietly
	}
	if wanted == "" {
		song("menu")
	}
	m.show.Update()
	m.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		game.quit = true
	}
}

// backdrop is the orchard on the night of the Lantern Walk, drifting very slowly.
func backdrop(dst *ebiten.Image, t float64) {
	z := 1.06 + .02*math.Sin(t*.05)
	if !save.Motion {
		z = 1.06
	}
	Pic(dst, art("vista"), Rect{W/2 - W*z/2 + 12*math.Sin(t*.04), H/2 - H*z/2, W * z, H * z}, 1)
}
func (m *Menu) Draw(dst *ebiten.Image) {
	backdrop(dst, m.t)
	if save.Motion {
		m.show.Draw(dst)
	}
	Pic(dst, art("shade"), Rect{0, 0, W, H}, .8)
	if save.Motion {
		m.party.Draw(dst, Rect{0, 0, W, H}, .9)
	}
	Fit(dst, art("logo"), Rect{W/2 - 640, 60, 1280, 470}, ease(m.t))
	m.btn.Draw(dst)
	TextS(dst, "An Ironite game", Italic, 23, 30, H-30, rgba(226, 220, 206, .9), Left)
	TextS(dst, "Version "+version, Italic, 23, W-30, H-30, rgba(226, 220, 206, .9), Right)
}

// ---------------------------------------------------------------- story pages
type Story struct {
	ch, stage, n int
	pages        []Page
	reread       bool
	t            float64
	btn          Buttons
	show         *Show
	card         bool // the chapter title card
}

func newStory(ch, stage int, reread bool) *Story {
	c := &chapters[ch]
	s := &Story{ch: ch, stage: stage, reread: reread, show: newShow(true), card: stage == stIntro}
	s.pages = map[int][]Page{stIntro: c.Intro, stMiddle: c.Middle, stEnd: c.End}[stage]
	if reread {
		s.pages = append(append(append([]Page{}, c.Intro...), c.Middle...), c.End...)
	}
	song("story")
	if ch == 7 && stage == stEnd {
		song("finale")
	}
	s.btn = Buttons{{R: Rect{W - 330, H - 104, 270, 66}, Label: "Continue", Do: s.next}, {R: Rect{60, H - 104, 200, 66}, Label: "Back", Do: s.back}}
	return s
}
func (s *Story) back() {
	if s.n > 0 {
		s.n--
		s.t = 0
	} else if s.reread {
		goTo(newBook())
	} else {
		goTo(newMenu())
	}
}
func (s *Story) next() {
	if s.card {
		s.card = false
		s.t = 0
		return
	}
	if s.n < len(s.pages)-1 {
		s.n++
		s.t = 0
		sfx("page")
		return
	}
	if s.reread {
		goTo(newBook())
		return
	}
	switch s.stage {
	case stIntro:
		advance(s.ch, stHunt)
		goTo(newHunt(s.ch, false))
	case stMiddle:
		advance(s.ch, stPuzzle)
		goTo(newPuzzle(s.ch, false))
	case stEnd:
		advance(s.ch, stDone)
		switch s.ch {
		case 0:
			achieve("ledger")
		case 3:
			achieve("recipe")
		case 5:
			achieve("ribbon")
		case 7:
			achieve("finished")
			goTo(&Credits{end: true})
			return
		}
		goTo(newStory(s.ch+1, stIntro, false))
	}
}
func (s *Story) Update() {
	s.t += 1.0 / 60
	if s.ch == 7 && s.stage == stEnd && s.n >= 2 {
		s.show.Update()
	}
	s.btn.Update()
	if keyHit(ebiten.KeySpace) || keyHit(ebiten.KeyEnter) || keyHit(ebiten.KeyArrowRight) {
		s.next()
	} else if keyHit(ebiten.KeyEscape) || keyHit(ebiten.KeyArrowLeft) {
		s.back()
	}
}
func (s *Story) Draw(dst *ebiten.Image) {
	c := &chapters[s.ch]
	if s.card {
		z := 1.04 + .012*s.t
		Pic(dst, art("still_"+c.Place), Rect{W/2 - W*z/2, H/2 - H*z/2, W * z, H * z}, 1)
		Pic(dst, art("shade"), Rect{0, 0, W, H}, .9)
		k := ease(s.t * 1.2)
		names := []string{"One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight"}
		TextS(dst, "Chapter "+names[s.ch], Italic, 44, W/2, 430, fade(cIce, k), Center)
		TextS(dst, c.Title, Title, 82, W/2, 522, fade(cCream, k), Center)
		Line(dst, W/2-190*k, 590, W/2+190*k, 590, 2, fade(cGold, k))
		TextS(dst, c.Where, Italic, 34, W/2, 634, fade(cCream, ease(s.t*1.2-.5)), Center)
		s.btn[0].Draw(dst)
		s.btn[1].Draw(dst)
		return
	}
	Pic(dst, art("blur_"+c.Place), Rect{0, 0, W, H}, 1)
	Fill(dst, Rect{0, 0, W, H}, rgba(6, 9, 18, .42))
	if save.Motion && s.ch == 7 && s.stage == stEnd && !s.reread {
		s.show.Draw(dst)
	}
	p := s.pages[s.n]
	k := ease(s.t * 2.2)
	w := 1180.0
	size, lh, f := 35.0, 53.0, Body
	if p.Hand {
		size, lh, f = 31, 66, Hand
	}
	tw := w - 200
	if p.Pic != "" {
		tw -= 330
	}
	lines := wrap(p.Text, f, size, tw)
	h := math.Max(400, float64(len(lines))*lh+170)
	if p.Who != "" {
		h += 60
	}
	if p.Pic != "" {
		h = math.Max(h, 520)
	}
	r := Rect{W/2 - w/2, H/2 - h/2 - 26, w, h}
	Paper(dst, r, 1)
	x := r.X + 100
	if p.Pic != "" {
		q := Rect{r.X + 70, r.CY() - 170, 310, 340}
		Fit(dst, art("ev_"+p.Pic), q, k)
		x = r.X + 420
	}
	y := r.Y + (h-float64(len(lines))*lh)/2
	if p.Who != "" {
		Text(dst, p.Who, Title, 25, x, y-24, fade(cRed, k), Left)
		y += 26
	}
	col := cInk
	if p.Hand {
		col = rgba(34, 44, 84, 1)
	}
	for i, l := range lines {
		Text(dst, l, f, size, x, y+float64(i)*lh+lh/2, fade(col, clamp(s.t*3-float64(i)*.22, 0, 1)), Left)
	}
	for i := range s.pages {
		a := .35
		if i == s.n {
			a = 1
		}
		Circle(dst, W/2+(float64(i)-float64(len(s.pages)-1)/2)*26, H-70, 6, fade(cGold, a))
	}
	s.btn.Draw(dst)
}

// ---------------------------------------------------------------- the scrapbook: every chapter, to replay or reread
type Book struct {
	btn  Buttons
	open int
	sub  Buttons
	t    float64
}

func newBook() *Book {
	b := &Book{open: -1}
	song("menu")
	b.btn = Buttons{{R: Rect{60, H - 100, 230, 64}, Label: "Title Screen", Size: 22, Do: func() { goTo(newMenu()) }},
		{R: Rect{W - 290, H - 100, 230, 64}, Label: "Achievements", Size: 22, Do: func() { goTo(&Trophies{}) }}}
	if save.Started && !(save.Chapter == 7 && save.Stage == stDone) {
		b.btn = append(b.btn, &Button{R: Rect{W/2 - 170, H - 100, 340, 64}, Label: "Continue Story", Size: 24, Do: func() { resume(save.Chapter) }})
	}
	return b
}
func bookRect(i int) Rect { return Rect{92 + float64(i%4)*440, 150 + float64(i/4)*404, 416, 378} }
func reached(ch, stage int) bool {
	return ch < save.Chapter || (ch == save.Chapter && save.Stage >= stage)
}
func (b *Book) Update() {
	b.t += 1.0 / 60
	b.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		goTo(newMenu())
	}
	for i := range chapters {
		if reached(i, stHunt) && click(bookRect(i)) {
			sfx("page")
			b.show(i)
		}
	}
}
func (b *Book) show(i int) {
	c := &chapters[i]
	txt := "Still under way."
	if reached(i, stDone) {
		txt = c.Journal
	}
	bt := []*Button{{Label: "Search Again", Do: func() { goTo(newHunt(i, true)) }}}
	if !reached(i, stMiddle) {
		bt[0] = &Button{Label: "Continue", Do: func() { resume(i) }}
	}
	if reached(i, stEnd) {
		bt = append(bt, &Button{Label: "Puzzle", Do: func() { goTo(newPuzzle(i, true)) }})
	}
	if reached(i, stDone) {
		bt = append(bt, &Button{Label: "Read Again", Do: func() { goTo(newStory(i, stIntro, true)) }})
	}
	if save.Best[i] > 0 {
		txt += "\nBest search: " + clock(save.Best[i])
	}
	bt = append(bt, &Button{Label: "Close", Do: closeCard})
	openCard(c.Title, txt, bt...)
	card := game.overlay.(*Card)
	if len(bt) == 4 {
		for k, q := range bt {
			q.R.X, q.R.W, q.Size = W/2-446+float64(k)*224, 214, 19
		}
	}
	_ = card
}
func (b *Book) Draw(dst *ebiten.Image) {
	Pic(dst, art("desk"), Rect{0, 0, W, H}, 1)
	Fill(dst, Rect{0, 0, W, H}, rgba(6, 8, 16, .5))
	TextS(dst, "Nora's Map Book", Title, 48, W/2, 72, cGold, Center)
	for i := range chapters {
		c := &chapters[i]
		r := bookRect(i)
		can := reached(i, stHunt)
		if can && hover(r) && game.overlay == nil {
			r = r.In(-6)
			ebiten.SetCursorShape(ebiten.CursorShapePointer)
		}
		Paper(dst, r, 1)
		q := Rect{r.X + 22, r.Y + 22, r.W - 44, (r.W - 44) * 9 / 16}
		if can {
			Pic(dst, art("still_"+c.Place), q, 1)
			Text(dst, c.Title, Title, 23, r.CX(), q.Y+q.H+36, cInk, Center)
			if save.Stars[i] > 0 {
				drawStars(dst, r.CX(), q.Y+q.H+82, 44, save.Stars[i])
			} else {
				Text(dst, "in progress", Italic, 23, r.CX(), q.Y+q.H+80, cInk2, Center)
			}
		} else {
			Pic(dst, art("blur_"+c.Place), q, 1)
			Fill(dst, q, rgba(12, 16, 28, .82))
			Fit(dst, art("ev_skeleton_key"), q.In(58), .75)
			Text(dst, "Not yet", Italic, 26, r.CX(), q.Y+q.H+56, cInk2, Center)
		}
		Box(dst, q, 2, rgba(70, 48, 28, .9))
	}
	b.btn.Draw(dst)
}

// ---------------------------------------------------------------- achievements
type Trophies struct{ b Buttons }

func (t *Trophies) Update() {
	if t.b == nil {
		t.b = Buttons{{R: Rect{W/2 - 130, H - 96, 260, 62}, Label: "Back", Do: func() { goTo(newBook()) }}}
	}
	t.b.Update()
	if keyHit(ebiten.KeyEscape) {
		goTo(newBook())
	}
}
func (t *Trophies) Draw(dst *ebiten.Image) {
	Pic(dst, art("desk"), Rect{0, 0, W, H}, 1)
	Fill(dst, Rect{0, 0, W, H}, rgba(6, 8, 16, .5))
	TextS(dst, "Achievements", Title, 48, W/2, 72, cGold, Center)
	for i, a := range achs {
		r := Rect{120 + float64(i%3)*568, 140 + float64(i/3)*206, 544, 186}
		Paper(dst, r, 1)
		on := save.Ach[a.id] != 0
		k, al := 1.0, 1.0
		if !on {
			k, al = .12, .35
		}
		q := Rect{r.X + 24, r.Y + 30, 126, 126}
		if m := art("ev_" + a.icon); m != nil {
			b := m.Bounds()
			f := math.Min(q.W/float64(b.Dx()), q.H/float64(b.Dy()))
			w, h := float64(b.Dx())*f, float64(b.Dy())*f
			PicTint(dst, m, Rect{q.CX() - w/2, q.CY() - h/2, w, h}, al, k, k, k)
		}
		n, d := a.name, a.desc
		if a.secret && !on {
			n, d = "Secret", "Keep reading."
		}
		if !on && (a.id == "finds100" || a.id == "finds300") {
			d += " (" + itoa(save.Finds) + " so far)"
		}
		Para(dst, n, Title, 24, r.X+172, r.Y+34, 350, 30, cInk, Left)
		Para(dst, d, Body, 23, r.X+172, r.Y+78, 350, 28, cInk2, Left)
	}
	if t.b != nil {
		t.b.Draw(dst)
	}
}

// ---------------------------------------------------------------- options
type Options struct {
	btn  Buttons
	drag int
	t    float64
}

func newOptions() *Options {
	o := &Options{}
	o.btn = Buttons{{R: Rect{W/2 - 130, 850, 260, 64}, Label: "Done", Do: func() { writeSave(); closeCard() }}}
	return o
}
func optRow(i int) Rect { return Rect{W/2 + 20, 292 + float64(i)*88, 380, 56} }
func (o *Options) Update() {
	o.t += .08
	o.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		o.btn[0].Do()
		return
	}
	if !in.Held {
		if o.drag == 2 {
			sfx("find")
		}
		o.drag = 0
	}
	for i, v := range []*float64{&save.Music, &save.Sfx} {
		r := optRow(i)
		if in.Down && r.In(-10).Has(in.X, in.Y) {
			o.drag = i + 1
		}
		if o.drag == i+1 {
			*v = clamp((in.X-r.X)/r.W, 0, 1)
		}
	}
	for i := range diffs {
		if click(diffRect(i)) {
			save.Diff = i
			sfx("click")
		}
	}
	if click(optRow(3)) {
		save.Full = !save.Full
		ebiten.SetFullscreen(save.Full)
		sfx("click")
	}
	if click(optRow(4)) {
		save.Motion = !save.Motion
		sfx("click")
	}
}
func diffRect(i int) Rect { r := optRow(2); return Rect{r.X + float64(i)*130, r.Y, 122, 56} }
func (o *Options) Draw(dst *ebiten.Image) {
	Fill(dst, Rect{-W, -H, 3 * W, 3 * H}, rgba(5, 8, 16, .6))
	Paper(dst, Rect{W/2 - 520, 150, 1040, 800}, 1)
	Text(dst, "Options", Title, 46, W/2, 220, cInk, Center)
	for i, s := range []string{"Music", "Sound effects", "Difficulty", "Full screen (F11)", "Falling leaves and lanterns"} {
		Text(dst, s, Body, 32, W/2-20, optRow(i).CY(), cInk, Right)
	}
	for i, v := range []float64{save.Music, save.Sfx} {
		r := optRow(i)
		Round(dst, Rect{r.X, r.CY() - 5, r.W, 10}, 5, rgba(90, 66, 44, .5))
		Round(dst, Rect{r.X, r.CY() - 5, r.W * v, 10}, 5, cRed)
		Circle(dst, r.X+r.W*v+1, r.CY()+3, 18, rgba(0, 0, 0, .3))
		Circle(dst, r.X+r.W*v, r.CY(), 17, rgba(196, 148, 66, 1))
		Circle(dst, r.X+r.W*v-4, r.CY()-5, 6, rgba(255, 230, 170, .8))
	}
	pill := func(r Rect, s string, on bool) {
		c, t := rgba(120, 90, 60, .25), cInk
		if on {
			c, t = cRed, cCream
		}
		if hover(r) && !on {
			c = rgba(190, 140, 60, .4)
		}
		Round(dst, r, 10, c)
		Text(dst, s, Bold, 26, r.CX(), r.CY(), t, Center)
	}
	for i, d := range diffs {
		pill(diffRect(i), d.name, save.Diff == i)
	}
	yes := func(i int, v bool) {
		r := optRow(i)
		pill(Rect{r.X, r.Y, 122, 56}, map[bool]string{true: "On", false: "Off"}[v], v)
	}
	yes(3, save.Full)
	yes(4, save.Motion)
	Text(dst, "A new difficulty applies to the next search or puzzle you start.", Italic, 25, W/2, 780, cInk2, Center)
	o.btn.Draw(dst)
}

// ---------------------------------------------------------------- credits
type Credits struct {
	end  bool
	t    float64
	btn  Buttons
	show *Show
}

func (c *Credits) Update() {
	if c.btn == nil {
		c.show = newShow(true)
		if !c.end {
			song("menu")
		}
		c.btn = Buttons{{R: Rect{W/2 - 130, H - 100, 260, 64}, Label: "Title Screen", Size: 22, Do: func() { goTo(newMenu()) }}}
	}
	c.t += 1.0 / 60
	c.show.Update()
	c.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		goTo(newMenu())
	}
}
func (c *Credits) Draw(dst *ebiten.Image) {
	if c.end {
		Pic(dst, art("still_orchard"), Rect{0, 0, W, H}, 1)
	} else {
		backdrop(dst, c.t)
	}
	Pic(dst, art("shade"), Rect{0, 0, W, H}, 1)
	Fill(dst, Rect{0, 0, W, H}, rgba(6, 9, 18, .45))
	if c.show != nil && save.Motion {
		c.show.Draw(dst)
	}
	h := "Maple Lane Finds"
	if c.end {
		h = "The End"
	}
	TextS(dst, h, Title, 66, W/2, 130, cGold, Center)
	y := 230.0
	for _, l := range [][2]string{{"A game by", "Ironite"}, {"Story, scenes, puzzles, music and sound", "Made for this game by Ironite"}, {"3D scenes rendered with", "Blender Cycles"}, {"Built with", "Go and Ebitengine"}, {"Lettering", "Limelight, EB Garamond and La Belle Aurore"}, {"Finale tune", "Auld Lang Syne, traditional Scottish melody"}} {
		TextS(dst, l[0], Italic, 27, W/2, y, cIce, Center)
		TextS(dst, l[1], Body, 36, W/2, y+40, cCream, Center)
		y += 106
	}
	TextS(dst, "Maple Lane and everyone in it are made up. Thank you for playing, and happy harvest.", Italic, 29, W/2, y+22, cCream, Center)
	if c.btn != nil {
		c.btn.Draw(dst)
	}
}
