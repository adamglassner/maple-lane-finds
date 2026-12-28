package main

import (
	"image/color"
	"math"
	"math/rand"
	"sort"
	"strings"

	"github.com/hajimehoshi/ebiten/v2"
)

// Where the place is drawn, and the list beside it.
var view = Rect{292, 62, 1600, 900}

type diffSet struct {
	name  string
	n     int // things to find
	shown int // names on the list at once
	hint  float64
	limit int // wrong clicks in a short time before a gust of leaves covers the picture
	about string
}

var diffs = []diffSet{
	{"Relaxed", 13, 12, 35, 7, "Shorter lists and quick hints."},
	{"Normal", 18, 9, 75, 5, "Longer lists, slower hints."},
	{"Expert", 23, 7, 130, 3, "Long lists, slow hints, no mercy."},
}

type flying struct {
	t    *Thing
	x, y float64
	k    float64
}

type target struct {
	t      *Thing
	mode   int
	text   string
	found  bool
	struck float64
}

type Hunt struct {
	ch          int
	c           *Chapter
	replay      bool
	load        <-chan *Place
	p           *Place
	list        []*target
	gone        map[int]bool
	secs        float64
	hints, miss int
	wrong       []int64
	freeze      float64
	charge      float64
	hintT       *target
	hintK       float64
	zoom        float64
	cx, cy      float64 // picture point at the middle of the view
	drag        bool
	dx, dy      float64
	moved       float64
	fly         []*flying
	party       *Party
	btn         Buttons
	over        float64
	marks       []mark
}
type mark struct{ x, y, k float64 }

func newHunt(ch int, replay bool) *Hunt {
	c := &chapters[ch]
	h := &Hunt{ch: ch, c: c, replay: replay, gone: map[int]bool{}, zoom: 1, charge: 1, party: newParty(70)}
	h.load = loadPlace(c.Place)
	h.btn = Buttons{
		{R: Rect{1512, 986, 180, 58}, Label: "Hint", Size: 24, Do: h.hint},
		{R: Rect{1706, 986, 180, 58}, Label: "Menu", Size: 24, Do: func() { pauseCard() }},
	}
	song("hunt")
	if ch == 1 || ch == 6 {
		song("mystery")
	}
	return h
}

func pauseCard() {
	openCard("Paused", "Your progress is saved as you go.",
		&Button{Label: "Keep Playing", Do: closeCard},
		&Button{Label: "Options", Do: func() { game.overlay = newOptions() }},
		&Button{Label: "Map Book", Do: func() { goTo(newBook()) }})
}

func scramble(s string, r *rand.Rand) string {
	var out []string
	for _, w := range strings.Fields(strings.ReplaceAll(strings.ToUpper(s), "'", "")) {
		b := []byte(w)
		for t := 0; t < 30; t++ {
			r.Shuffle(len(b), func(i, j int) { b[i], b[j] = b[j], b[i] })
			if string(b) != w {
				break
			}
		}
		out = append(out, string(b))
	}
	return strings.Join(out, " ")
}

func (h *Hunt) begin() {
	d := diffs[save.Diff]
	by := map[string]*Thing{}
	for _, t := range h.p.Things {
		by[t.Name] = t
	}
	var names []string
	hs := save.Hunt
	if hs != nil && !h.replay && hs.Chapter == h.ch && hs.Diff == save.Diff && len(hs.List) > 0 {
		names = hs.List
		h.secs, h.hints, h.miss = float64(hs.Secs), hs.Hints, hs.Miss
	} else {
		hs = nil
		for n := range by {
			if n != h.c.Key {
				names = append(names, n)
			}
		}
		sort.Strings(names)
		rand.Shuffle(len(names), func(i, j int) { names[i], names[j] = names[j], names[i] })
		if len(names) > d.n-1 {
			names = names[:d.n-1]
		}
		names = append(names, h.c.Key)
	}
	r := rand.New(rand.NewSource(int64(h.ch)*77 + 5))
	for i, n := range names {
		t := by[n]
		if t == nil {
			continue
		}
		g := &target{t: t, mode: h.c.Mode, text: t.Label}
		switch g.mode {
		case modeScrambled:
			g.text = scramble(t.Label, r)
		case modeVowels:
			g.text = vowels(t.Label)
		case modeMixed:
			g.mode = []int{modeRiddles, modeShapes, modeClose}[i%3]
		case modeLight:
			g.mode = modeNames
		}
		if g.mode == modeRiddles {
			g.text = riddles[n]
			if g.text == "" {
				g.text, g.mode = t.Label, modeNames
			}
		}
		h.list = append(h.list, g)
	}
	if hs != nil {
		for _, n := range hs.Found {
			for _, g := range h.list {
				if g.t.Name == n {
					g.found, g.struck = true, 1
					h.gone[g.t.ID] = true
				}
			}
		}
	}
	h.cx, h.cy = float64(h.p.W)/2, float64(h.p.H)/2
	h.store()
	if !save.Tips {
		save.Tips = true
		openCard("How to Search", "Find everything on the list. Roll the mouse wheel to zoom in, and drag to look around. Take your time: clicking wildly blows a gust of leaves over everything for a few seconds.\nStuck? The hint lens refills as you play. Hold the pointer over an outline or close-up to see it larger.", &Button{Label: "Begin", Do: closeCard})
	}
}

func (h *Hunt) store() {
	if h.replay || h.p == nil || len(h.list) == 0 || h.left() == 0 {
		return
	}
	s := &huntSave{Chapter: h.ch, Diff: save.Diff, Secs: int(h.secs), Hints: h.hints, Miss: h.miss}
	for _, g := range h.list {
		s.List = append(s.List, g.t.Name)
		if g.found {
			s.Found = append(s.Found, g.t.Name)
		}
	}
	save.Hunt = s
	writeSave()
}

func (h *Hunt) left() (n int) {
	for _, g := range h.list {
		if !g.found {
			n++
		}
	}
	return
}

// active lists the targets now on the paper; the chapter's key find always comes last.
func (h *Hunt) active() (l []*target) {
	n := diffs[save.Diff].shown
	if h.c.Mode == modeRiddles {
		n = min(n, 6)
	} else if h.c.Mode == modeMixed {
		n = min(n, 6)
	}
	for _, g := range h.list {
		if (!g.found || g.struck < 1) && len(l) < n {
			l = append(l, g)
		}
	}
	return
}

func (h *Hunt) scale() float64 { return view.W / float64(h.p.W) * h.zoom }
func (h *Hunt) toPic(x, y float64) (float64, float64) {
	k := h.scale()
	return h.cx + (x-view.CX())/k, h.cy + (y-view.CY())/k
}
func (h *Hunt) toView(x, y float64) (float64, float64) {
	k := h.scale()
	return view.CX() + (x-h.cx)*k, view.CY() + (y-h.cy)*k
}
func (h *Hunt) keepIn() {
	hw, hh := view.W/2/h.scale(), view.H/2/h.scale()
	h.cx = clamp(h.cx, hw, float64(h.p.W)-hw)
	h.cy = clamp(h.cy, hh, float64(h.p.H)-hh)
}

// at returns the thing under (or right beside) a picture point.
func (h *Hunt) at(x, y float64) int {
	r := int(12 / h.zoom)
	best, bd := 0, 1<<30
	for dy := -r; dy <= r; dy++ {
		for dx := -r; dx <= r; dx++ {
			px, py := int(x)+dx, int(y)+dy
			if px < 0 || py < 0 || px >= h.p.W || py >= h.p.H {
				continue
			}
			if id := int(h.p.ids.GrayAt(px, py).Y); id != 0 && !h.gone[id] {
				if d := dx*dx + dy*dy; d < bd {
					best, bd = id, d
				}
			}
		}
	}
	return best
}

func (h *Hunt) hint() {
	if h.charge < 1 || h.freeze > 0 || h.over > 0 {
		sfx("no")
		return
	}
	var l []*target
	for _, g := range h.active() {
		if !g.found {
			l = append(l, g)
		}
	}
	if len(l) == 0 {
		return
	}
	h.hintT, h.hintK, h.charge = l[rand.Intn(len(l))], 1, 0
	h.hints++
	x, y := center(h.hintT.t)
	if vx, vy := h.toView(x, y); !view.In(60).Has(vx, vy) {
		h.zoom, h.cx, h.cy = 1, float64(h.p.W)/2, float64(h.p.H)/2
	}
	sfx("hint")
}
func center(t *Thing) (float64, float64) {
	return float64(t.Box[0]+t.Box[2]) / 2, float64(t.Box[1]+t.Box[3]) / 2
}

func (h *Hunt) Update() {
	if h.p == nil {
		select {
		case p := <-h.load:
			p.upload()
			h.p = p
			h.begin()
		default:
		}
		return
	}
	for _, g := range h.list {
		if g.found {
			g.struck = math.Min(1, g.struck+.02)
		}
	}
	for i := 0; i < len(h.fly); i++ {
		h.fly[i].k += .022
		if h.fly[i].k >= 1 {
			h.fly = append(h.fly[:i], h.fly[i+1:]...)
			i--
		}
	}
	for i := 0; i < len(h.marks); i++ {
		h.marks[i].k -= .03
		if h.marks[i].k <= 0 {
			h.marks = append(h.marks[:i], h.marks[i+1:]...)
			i--
		}
	}
	h.hintK = math.Max(0, h.hintK-1.0/240)
	if h.over > 0 {
		h.over++
		if h.over == 110 {
			h.finish()
		}
		return
	}
	h.secs += 1.0 / 60
	h.freeze = math.Max(0, h.freeze-1.0/60)
	h.charge = math.Min(1, h.charge+1/(60*diffs[save.Diff].hint))
	h.btn[0].Off = h.charge < 1
	h.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		h.btn[1].Do()
	}
	if keyHit(ebiten.KeyH) {
		h.hint()
	}
	if hover(view) && in.Wheel != 0 {
		px, py := h.toPic(in.X, in.Y)
		h.zoom = clamp(h.zoom*math.Pow(1.18, clamp(in.Wheel, -2, 2)), 1, 3.4)
		k := h.scale()
		h.cx, h.cy = px-(in.X-view.CX())/k, py-(in.Y-view.CY())/k
	}
	if (in.Down || in.RDown) && hover(view) && !in.used {
		h.drag, h.dx, h.dy, h.moved = true, in.X, in.Y, 0
	}
	if h.drag {
		mx, my := in.X-h.dx, in.Y-h.dy
		h.moved += math.Hypot(mx, my)
		if h.zoom > 1 && (h.moved > 7 || in.RHeld) {
			h.cx -= mx / h.scale()
			h.cy -= my / h.scale()
		}
		h.dx, h.dy = in.X, in.Y
		if !in.Held && !in.RHeld {
			h.drag = false
			if in.Up && (h.moved <= 7 || h.zoom <= 1) && h.freeze <= 0 {
				h.pick(in.X, in.Y)
			}
		}
	}
	h.keepIn()
}

func (h *Hunt) pick(vx, vy float64) {
	x, y := h.toPic(vx, vy)
	id := h.at(x, y)
	for _, g := range h.active() {
		if g.t.ID == id && !g.found {
			g.found = true
			h.gone[id] = true
			save.Finds++
			cx, cy := h.toView(center(g.t))
			h.fly = append(h.fly, &flying{t: g.t, x: cx, y: cy})
			if h.hintT == g {
				h.hintK = 0
			}
			sfx("find")
			if save.Finds >= 100 {
				achieve("finds100")
			}
			if save.Finds >= 300 {
				achieve("finds300")
			}
			h.store()
			if h.left() == 0 {
				h.over = 1
				sfx("win")
			}
			return
		}
	}
	h.miss++
	h.marks = append(h.marks, mark{vx, vy, 1})
	sfx("miss")
	h.wrong = append(h.wrong, tick)
	for len(h.wrong) > 0 && tick-h.wrong[0] > 300 {
		h.wrong = h.wrong[1:]
	}
	if len(h.wrong) >= diffs[save.Diff].limit {
		h.wrong, h.freeze = nil, 4
		sfx("leaves")
	}
}

func (h *Hunt) stars() int {
	s := 3
	if h.hints > 2 {
		s--
	}
	if h.miss > 12 || h.hints > 5 {
		s--
	}
	return s
}

func (h *Hunt) finish() {
	s, t := h.stars(), int(h.secs)
	if s > save.Stars[h.ch] {
		save.Stars[h.ch] = s
	}
	if save.Best[h.ch] == 0 || t < save.Best[h.ch] {
		save.Best[h.ch] = t
	}
	if h.hints == 0 {
		achieve("nohint")
	}
	if h.miss == 0 {
		achieve("clean")
	}
	if save.Diff > 0 && t < 360 {
		achieve("fast")
	}
	all := true
	for _, v := range save.Stars {
		all = all && v == 3
	}
	if all {
		achieve("stars")
	}
	if !h.replay {
		save.Hunt = nil
		advance(h.ch, stMiddle)
	}
	writeSave()
	next := &Button{Label: "Continue", Do: func() {
		if h.replay {
			goTo(newBook())
		} else {
			resume(h.ch)
		}
	}}
	hw, mw := "hints", "wrong clicks"
	if h.hints == 1 {
		hw = "hint"
	}
	if h.miss == 1 {
		mw = "wrong click"
	}
	openCard("Everything Found", clock(t)+"   ·   "+itoa(h.hints)+" "+hw+"   ·   "+itoa(h.miss)+" "+mw+"\n\n "+strings.Repeat(" ", 1), next)
	if c, ok := game.overlay.(*Card); ok {
		game.overlay = &starCard{Card: c, n: s}
	}
}

// starCard is a card with the chapter's stars on it.
type starCard struct {
	*Card
	n int
}

func (c *starCard) Draw(dst *ebiten.Image) {
	c.Card.Draw(dst)
	if c.t >= .6 {
		drawStars(dst, W/2, H/2+22, 62, c.n)
	}
}
func drawStars(dst *ebiten.Image, x, y, w float64, n int) {
	for i := 0; i < 3; i++ {
		a, k := 1.0, 1.0
		if i >= n {
			a, k = .28, .25
		}
		SpinTint(dst, art("ev_maple_leaf"), x+(float64(i)-1)*w*1.15, y, w, 0, a, k*1.4, k*1.3, k*1.05)
	}
}

func itoa(n int) string {
	if n < 0 {
		return "-" + itoa(-n)
	}
	if n < 10 {
		return string(rune('0' + n))
	}
	return itoa(n/10) + itoa(n%10)
}

// lights that flicker: x, y (0..1), radius, strength
var flickers = map[string][][5]float64{
	"maze": {{.5, .62, 300, .1, 0}}, "orchard": {{.5, .7, 520, .07, 0}},
}

func (h *Hunt) drawPlace(dst *ebiten.Image) {
	v := Clip(dst, view)
	k := h.scale()
	x0, y0 := h.toView(0, 0)
	Pic(v, h.p.pic, Rect{x0, y0, float64(h.p.W) * k, float64(h.p.H) * k}, 1)
	for _, t := range h.p.Things {
		if h.gone[t.ID] {
			e := t.Erase
			Pic(v, t.patch, Rect{x0 + float64(e[0])*k, y0 + float64(e[1])*k, float64(e[2]-e[0]) * k, float64(e[3]-e[1]) * k}, 1)
		}
	}
	if save.Motion {
		tm := float64(tick) / 60
		for i, f := range flickers[h.c.Place] {
			w := .5 + .25*math.Sin(tm*7.3+float64(i)*2) + .25*math.Sin(tm*11.9+float64(i))*math.Sin(tm*3.1)
			gx, gy := h.toView(f[0]*float64(h.p.W), f[1]*float64(h.p.H))
			Glow(v, gx, gy, f[2]*h.zoom, 1, .5, .16, f[3]*w)
		}
		if h.c.Place == "farmstand" || h.c.Place == "fair" || h.c.Place == "orchard" || h.c.Place == "maze" {
			h.party.Draw(v, view, .8)
		}
	}
	if h.c.Mode == modeLight && h.over == 0 {
		r := []float64{330, 255, 195}[save.Diff]
		flashlight(v, in.X, in.Y, r*(1+.006*math.Sin(float64(tick)/31)))
	}
	// hint lens
	if h.hintK > 0 && h.hintT != nil {
		cx, cy := h.toView(center(h.hintT.t))
		a := math.Min(1, h.hintK*5) * math.Min(1, (1-h.hintK)*9)
		if h.c.Mode == modeLight {
			b := h.hintT.t.Box
			PicTint(v, h.hintT.t.sprite, Rect{x0 + float64(b[0])*k, y0 + float64(b[1])*k, float64(b[2]-b[0]) * k, float64(b[3]-b[1]) * k}, a*.8, 1.3, 1.2, 1)
		}
		r := 74 + 180*math.Pow(1-clamp((1-h.hintK)*4, 0, 1), 2)
		Glow(v, cx, cy, r*1.5, 1, .8, .4, .55*a)
		Ring(v, cx, cy, r, 4, fade(cGold, a))
		Ring(v, cx, cy, r+9, 1.5, fade(cCream, a*.7))
	}
	for _, m := range h.marks {
		// a wrong click: a little red-brown cross
		for _, d := range [][2]float64{{1, 1}, {1, -1}} {
			Line(v, m.x-15*d[0], m.y-15*d[1], m.x+15*d[0], m.y+15*d[1], 6, rgba(30, 14, 6, .6*m.k))
			Line(v, m.x-14*d[0], m.y-14*d[1], m.x+14*d[0], m.y+14*d[1], 3.6, rgba(214, 74, 34, m.k))
		}
	}
	if h.freeze > 0 {
		a := math.Min(1, h.freeze*1.2) * math.Min(1, (4-h.freeze)*5)
		Pic(v, art("gust"), view, a)
		TextS(v, "Whoa there! What a gust of leaves", Title, 40, view.CX(), view.CY(), fade(cCream, a), Center)
	}
}

func (h *Hunt) Draw(dst *ebiten.Image) {
	Pic(dst, art("wood"), Rect{0, 0, W, H}, 1)
	if h.p == nil {
		TextS(dst, "Raking up the leaves...", Italic, 38, W/2, H/2, cCream, Center)
		return
	}
	SoftShadow(dst, view.In(-6), 1.6)
	h.drawPlace(dst)
	Box(dst, view.In(-4), 5, rgba(34, 28, 40, 1))
	Box(dst, view.In(-6), 2, rgba(206, 164, 92, 1))
	Box(dst, view.In(-1), 2, rgba(18, 12, 8, .8))
	TextS(dst, h.c.Title, Title, 27, view.X+4, 32, cGold, Left)
	TextS(dst, h.c.Where, Italic, 25, view.X+view.W-4, 33, cCream, Right)

	// the list
	pr := Rect{18, 26, 256, 940}
	Paper(dst, pr, 1)
	Text(dst, "TO FIND", Title, 25, pr.CX(), pr.Y+42, cInk, Center)
	Text(dst, itoa(h.left())+" left", Italic, 22, pr.CX(), pr.Y+72, cInk2, Center)
	Line(dst, pr.X+36, pr.Y+92, pr.X+pr.W-36, pr.Y+92, 1.5, rgba(150, 60, 40, .7))
	y := pr.Y + 104
	act := h.active()
	var look func()
	for _, g := range act {
		a := 1 - ease(g.struck)
		col := fade(cInk, a)
		switch g.mode {
		case modeShapes:
			hh := math.Min(108, 810/float64(len(act)))
			r := Rect{pr.X + 40, y + 5, pr.W - 80, hh - 10}
			shape(dst, g.t, r, a)
			if hover(r) && !g.found {
				look = func() { peek(dst, g, r) }
			}
			y += hh
		case modeClose:
			hh := math.Min(118, 810/float64(len(act)))
			w := math.Min(hh-12, pr.W-80)
			r := Rect{pr.CX() - w/2, y + 5, w, w}
			closeup(dst, g.t, r, a)
			if hover(r) && !g.found {
				look = func() { peek(dst, g, r) }
			}
			y += hh
		case modeRiddles:
			sz := 21.0
			lines := wrap(g.text, Italic, sz, pr.W-44)
			for i, l := range lines {
				Text(dst, l, Italic, sz, pr.X+22, y+16+float64(i)*24, col, Left)
			}
			hh := float64(len(lines))*24 + 18
			y += hh
			Line(dst, pr.X+90, y-6, pr.X+pr.W-90, y-6, 1, rgba(120, 80, 50, .35*a))
		default:
			sz, step := 26.0, math.Min(66, 800/float64(len(act)))
			for TextW(g.text, Body, sz) > pr.W-36 {
				sz -= .5
			}
			Text(dst, g.text, Body, sz, pr.CX(), y+step/2, col, Center)
			if g.found {
				w := TextW(g.text, Body, sz) * math.Min(1, g.struck*3)
				Line(dst, pr.CX()-w/2, y+step/2+2, pr.CX()+w/2, y+step/2+2, 2.4, fade(cRed, a))
			}
			y += step
		}
	}
	if look != nil {
		look()
	}
	// the hint lens and the bar under the picture
	d := diffs[save.Diff]
	TextS(dst, h.c.Goal, Body, 27, view.X+4, 1002, cCream, Left)
	TextS(dst, d.name+"   ·   "+clock(int(h.secs))+"   ·   wheel to zoom, drag to look around", Italic, 22, view.X+4, 1036, rgba(214, 200, 176, .85), Left)
	lx, ly := 1456.0, 1014.0
	k := .35 + .65*h.charge
	if h.charge >= 1 {
		Glow(dst, lx, ly, 74+6*math.Sin(float64(tick)/18), 1, .75, .35, .5)
	}
	SpinTint(dst, art("ev_lantern"), lx, ly, 84, 0, 1, k, k, k)
	ringArc(dst, lx, ly, 48, 4, h.charge)
	h.btn.Draw(dst)
	for _, f := range h.fly {
		e := ease(f.k)
		tx, ty := pr.CX(), pr.Y+pr.H*.5
		x := f.x + (tx-f.x)*e
		yy := f.y + (ty-f.y)*e - 170*math.Sin(e*math.Pi)
		b := f.t.sprite.Bounds()
		w := float64(b.Dx()) * h.scale()
		big := 1 + 1.1*math.Sin(math.Min(1, f.k*1.6)*math.Pi*.5)*(1-e*.6)
		Glow(dst, x, yy, 120*(1-e*.5), 1, .8, .4, .55*(1-e))
		Spin(dst, f.t.sprite, x, yy, w*big, .5*math.Sin(e*3), 1-math.Pow(e, 6))
	}
}

func ringArc(dst *ebiten.Image, x, y, r, w, f float64) {
	n := int(56 * f)
	for i := 0; i < n; i++ {
		a, b := float64(i)/56*2*math.Pi-math.Pi/2, float64(i+1)/56*2*math.Pi-math.Pi/2
		Line(dst, x+r*math.Cos(a), y+r*math.Sin(a), x+r*math.Cos(b), y+r*math.Sin(b), w, cGold)
	}
}

// shape draws a thing as a flat dark outline.
func shape(dst *ebiten.Image, t *Thing, r Rect, a float64) {
	b := t.sprite.Bounds()
	k := math.Min(r.W/float64(b.Dx()), r.H/float64(b.Dy()))
	w, hh := float64(b.Dx())*k, float64(b.Dy())*k
	PicTint(dst, t.sprite, Rect{r.CX() - w/2, r.CY() - hh/2, w, hh}, a*.9, .07, .06, .07)
}
func peek(dst *ebiten.Image, g *target, r Rect) {
	q := Rect{r.X + r.W + 46, clamp(r.CY()-130, 70, 680), 260, 260}
	Paper(dst, q, 1)
	if g.mode == modeClose {
		closeup(dst, g.t, q.In(34), 1)
		return
	}
	shape(dst, g.t, q.In(34), 1)
}

// closeup shows one small square of a thing, much enlarged.
func closeup(dst *ebiten.Image, t *Thing, r Rect, a float64) {
	b := t.sprite.Bounds()
	c := t.Close
	k := r.W / float64(c[2])
	Fill(dst, r, fade(rgba(40, 36, 44, 1), a))
	Pic(Clip(dst, r), t.sprite, Rect{r.X - float64(c[0])*k, r.Y - float64(c[1])*k, float64(b.Dx()) * k, float64(b.Dy()) * k}, a)
	Box(dst, r, 3, fade(rgba(150, 108, 44, 1), a))
}

// vowels rubs the vowels out of a name.
func vowels(s string) string {
	var o []rune
	for _, r := range strings.ToUpper(s) {
		if strings.ContainsRune("AEIOU", r) {
			r = '_'
		}
		if r == ' ' {
			o = append(o, ' ', ' ')
		}
		if len(o) > 0 && r != ' ' && o[len(o)-1] != ' ' {
			o = append(o, '\u200a')
		}
		o = append(o, r)
	}
	return string(o)
}

var lightShader *ebiten.Shader

const lightSrc = `//kage:unit pixels
package main
var Center vec2
var Radius float
func Fragment(dst vec4, src vec2, color vec4) vec4 {
	d := distance(dst.xy, Center) / Radius
	a := smoothstep(.72, 1.08, d)*.86 + smoothstep(.95, 1.5, d)*.13
	ring := (1. - smoothstep(0., .5, d))*.05 + smoothstep(.62, .78, d)*(1.-smoothstep(.78, .95, d))*.045
	return vec4(ring, ring*.95, ring*.8, a * .992)
}`

// flashlight covers everything outside the beam.
func flashlight(dst *ebiten.Image, x, y, r float64) {
	if lightShader == nil {
		s, err := ebiten.NewShader([]byte(lightSrc))
		if err != nil {
			fatal(err.Error())
		}
		lightShader = s
	}
	b := dst.Bounds()
	op := &ebiten.DrawRectShaderOptions{Uniforms: map[string]any{"Center": []float32{px(x), py(y)}, "Radius": float32(r * S)}}
	op.GeoM.Translate(float64(b.Min.X), float64(b.Min.Y))
	dst.DrawRectShader(b.Dx(), b.Dy(), lightShader, op)
}

var _ color.Color = cInk
