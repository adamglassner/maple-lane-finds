package main

import (
	"fmt"
	"math"
	"math/rand"
	"strings"

	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/inpututil"
)

type Input struct {
	X, Y           float64
	Down, Up, Held bool // left button: just pressed, just released, being held
	RDown, RHeld   bool
	Wheel          float64
	used           bool
}

var (
	in   Input
	fake []Input // the self-test feeds clicks here
)

func (i *Input) poll() {
	if game.test != nil {
		x, y := i.X, i.Y
		if len(fake) > 0 {
			*i = fake[0]
			fake = fake[1:]
		} else {
			*i = Input{X: x, Y: y}
		}
		return
	}
	mx, my := ebiten.CursorPosition()
	*i = Input{X: (float64(mx) - OX) / S, Y: (float64(my) - OY) / S,
		Down: inpututil.IsMouseButtonJustPressed(ebiten.MouseButtonLeft), Up: inpututil.IsMouseButtonJustReleased(ebiten.MouseButtonLeft), Held: ebiten.IsMouseButtonPressed(ebiten.MouseButtonLeft),
		RDown: inpututil.IsMouseButtonJustPressed(ebiten.MouseButtonRight), RHeld: ebiten.IsMouseButtonPressed(ebiten.MouseButtonRight)}
	_, i.Wheel = ebiten.Wheel()
}

func click(r Rect) bool {
	if in.Down && !in.used && r.Has(in.X, in.Y) {
		in.used = true
		return true
	}
	return false
}
func hover(r Rect) bool { return r.Has(in.X, in.Y) }

func keyHit(k ebiten.Key) bool { return game.test == nil && inpututil.IsKeyJustPressed(k) }

// ---------------------------------------------------------------- buttons
type Button struct {
	R     Rect
	Label string
	Size  float64
	Off   bool
	Small bool // a quiet text button
	Do    func()
	h     float64
}

func (b *Button) Update() {
	on := !b.Off && hover(b.R)
	if on {
		if b.h == 0 {
			sfx("hover")
		}
		b.h = math.Min(1, b.h+.12)
		ebiten.SetCursorShape(ebiten.CursorShapePointer)
	} else {
		b.h = math.Max(0, b.h-.08)
	}
	if !b.Off && click(b.R) {
		sfx("click")
		b.Do()
	}
}
func (b *Button) Draw(dst *ebiten.Image) {
	sz := b.Size
	if sz == 0 {
		sz = 27
	}
	a := 1.0
	if b.Off {
		a = .38
	}
	if b.Small {
		c := cCream
		if b.h > 0 {
			c = cGold
		}
		TextS(dst, b.Label, Body, sz, b.R.CX(), b.R.CY(), fade(c, a), Center)
		return
	}
	SoftShadow(dst, b.R, .8*a)
	k := 1 + b.h*.45
	PicTint(dst, art("plate"), b.R, a, k, k, k)
	c := cCream
	if b.h > .5 {
		c = rgba(255, 226, 160, 1)
	}
	Text(dst, b.Label, Title, sz, b.R.CX(), b.R.CY()+1, fade(c, a), Center)
}

type Buttons []*Button

func (l Buttons) Update() {
	for _, b := range l {
		b.Update()
	}
}
func (l Buttons) Draw(dst *ebiten.Image) {
	for _, b := range l {
		b.Draw(dst)
	}
}

// Paper is the aged sheet used for lists, letters and rules.
func Paper(dst *ebiten.Image, r Rect, a float64) {
	SoftShadow(dst, r, a)
	Pic(dst, art("paper"), r, a)
}

// ---------------------------------------------------------------- toasts
type toast struct {
	a, b string
	t    int
}

var toasts []*toast

func say(a, b string) { toasts = append(toasts, &toast{a, b, 0}) }
func updateToasts() {
	if len(toasts) > 0 {
		toasts[0].t++
		if toasts[0].t > 260 {
			toasts = toasts[1:]
		}
	}
}
func drawToasts(dst *ebiten.Image) {
	if len(toasts) == 0 {
		return
	}
	t := toasts[0]
	k := ease(float64(t.t)/24) * ease(float64(260-t.t)/30)
	r := Rect{W/2 - 330, H + 14 - 130*k, 660, 96}
	Round(dst, r, 14, rgba(16, 22, 34, .94*k))
	RoundLine(dst, r, 14, 2, fade(cGold, k))
	Spin(dst, art("seal"), r.X+54, r.CY(), 74, 0, k)
	Text(dst, t.a, Title, 25, r.X+106, r.Y+33, fade(cGold, k), Left)
	Text(dst, t.b, Body, 23, r.X+106, r.Y+65, fade(cCream, k), Left)
}

// ---------------------------------------------------------------- falling leaves
type scrap struct {
	x, y, z, p, s float64
	c             int
}

// Party is autumn leaves drifting down.
type Party struct{ f []scrap }

// leaf tints: maple red, pumpkin orange, gold, rust, brown
var partyCol = [][3]float64{{1, .55, .45}, {1, .78, .55}, {1, .95, .7}, {.95, .7, .55}, {.85, .75, .62}}

func newParty(n int) *Party {
	s := &Party{}
	for i := 0; i < n; i++ {
		s.f = append(s.f, scrap{rand.Float64(), rand.Float64(), .3 + .7*rand.Float64(), rand.Float64() * 6, .6 + 1.2*rand.Float64(), rand.Intn(len(partyCol))})
	}
	return s
}
func (s *Party) Draw(dst *ebiten.Image, r Rect, a float64) {
	t := float64(tick) / 60
	for i := range s.f {
		f := &s.f[i]
		im := art("leaf_" + itoa(i%4))
		if im == nil {
			return
		}
		x := math.Mod(f.x+.05*math.Sin(t*.5*f.s+f.p)+.01*t*f.z+10, 1)
		y := math.Mod(f.y+t*.03*(.4+f.z), 1)
		flip := math.Cos(t*1.7*f.s + f.p) // it tumbles, catching the light
		b := im.Bounds()
		w := 46 * f.z
		c := partyCol[f.c]
		k := .7 + .35*math.Max(0, flip)
		op := &ebiten.DrawImageOptions{}
		op.GeoM.Translate(-float64(b.Dx())/2, -float64(b.Dy())/2)
		op.GeoM.Scale(w*S/float64(b.Dx()), w*S/float64(b.Dx())*(.25+.75*math.Abs(flip)))
		op.GeoM.Rotate(f.p + 1.2*math.Sin(t*.8*f.s+f.p))
		op.GeoM.Translate((r.X+x*r.W)*S+OX, (r.Y+y*r.H)*S+OY)
		op.ColorScale.Scale(float32(c[0]*k), float32(c[1]*k), float32(c[2]*k), 1)
		op.ColorScale.ScaleAlpha(float32(a * (.55 + .45*f.z)))
		op.Filter = ebiten.FilterLinear
		dst.DrawImage(im, op)
	}
}

// ---------------------------------------------------------------- sky lanterns
type lantern struct{ x, y, v, sw, p, z, life, t float64 }

// Show is paper lanterns rising slowly into the evening sky.
type Show struct {
	l    []*lantern
	wait float64
	busy bool
}

func newShow(busy bool) *Show { return &Show{wait: 20, busy: busy} }
func (f *Show) Update() {
	if f.wait--; f.wait <= 0 {
		f.wait = 70 + rand.Float64()*110
		if f.busy {
			f.wait *= .5
		}
		z := .45 + .55*rand.Float64()
		f.l = append(f.l, &lantern{x: 120 + rand.Float64()*(W-240), y: H + 60, v: .35 + .5*z, sw: 10 + 20*rand.Float64(), p: rand.Float64() * 6, z: z, life: 900 + 500*rand.Float64()})
	}
	for i := 0; i < len(f.l); i++ {
		h := f.l[i]
		h.t++
		h.y -= h.v
		if h.t > h.life || h.y < -80 {
			f.l = append(f.l[:i], f.l[i+1:]...)
			i--
		}
	}
}
func (f *Show) Draw(dst *ebiten.Image) {
	im := art("sky_lantern")
	for _, h := range f.l {
		a := math.Min(1, h.t/90) * math.Min(1, (h.life-h.t)/160) * math.Min(1, (h.y+80)/260)
		x := h.x + h.sw*math.Sin(h.t/130+h.p)
		fl := .85 + .15*math.Sin(h.t*.23+h.p)*math.Sin(h.t*.071)
		Glow(dst, x, h.y+8*h.z, 120*h.z, 1, .62, .25, .22*a*fl)
		if im != nil {
			Spin(dst, im, x, h.y, 46*h.z, .05*math.Sin(h.t/90+h.p), a*(.75+.25*h.z))
		}
		Glow(dst, x, h.y+16*h.z, 16*h.z, 1, .85, .5, .6*a*fl)
	}
}

// ---------------------------------------------------------------- cards over the scene
type Card struct {
	title, body string
	btn         Buttons
	h           float64
	t           float64
}

func openCard(title, body string, btns ...*Button) {
	c := &Card{title: title, body: body, h: 420, btn: btns}
	lines := len(wrap(body, Body, 30, 760))
	c.h = math.Max(320, 210+float64(lines)*40+70)
	y := H/2 + c.h/2 - 104
	n := float64(len(btns))
	for i, b := range btns {
		b.R = Rect{W/2 - n*150 + float64(i)*300 + 10, y, 280, 60}
		b.Size = 23
	}
	game.overlay = c
}
func closeCard() { game.overlay = nil }
func (c *Card) Update() {
	c.t = math.Min(1, c.t+.08)
	c.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		closeCard()
	}
}
func (c *Card) Draw(dst *ebiten.Image) {
	k := ease(c.t)
	Fill(dst, Rect{-W, -H, 3 * W, 3 * H}, rgba(5, 8, 16, .6*k))
	r := Rect{W/2 - 480, H/2 - c.h/2, 960, c.h}
	Paper(dst, r, k)
	if k < .6 {
		return
	}
	Text(dst, c.title, Title, 42, W/2, r.Y+76, cInk, Center)
	Line(dst, W/2-120, r.Y+112, W/2+120, r.Y+112, 2, cRed)
	Para(dst, c.body, Body, 30, W/2-380, r.Y+130, 760, 40, cInk, Center)
	c.btn.Draw(dst)
}

func clock(sec int) string { return fmt.Sprintf("%d:%02d", sec/60, sec%60) }

func upper(s string) string { return strings.ToUpper(s) }
