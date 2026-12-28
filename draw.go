package main

import (
	"image"
	"image/color"
	"math"
	"strings"

	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/text/v2"
	"github.com/hajimehoshi/ebiten/v2/vector"
)

type Rect struct{ X, Y, W, H float64 }

func (r Rect) Has(x, y float64) bool { return x >= r.X && y >= r.Y && x < r.X+r.W && y < r.Y+r.H }
func (r Rect) In(d float64) Rect     { return Rect{r.X + d, r.Y + d, r.W - 2*d, r.H - 2*d} }
func (r Rect) CX() float64           { return r.X + r.W/2 }
func (r Rect) CY() float64           { return r.Y + r.H/2 }

func rgba(r, g, b uint8, a float64) color.RGBA {
	a = math.Max(0, math.Min(1, a))
	return color.RGBA{uint8(float64(r) * a), uint8(float64(g) * a), uint8(float64(b) * a), uint8(255 * a)}
}

var (
	cInk    = rgba(44, 30, 20, 1)
	cInk2   = rgba(96, 72, 50, 1)
	cCream  = rgba(240, 228, 204, 1)
	cGold   = rgba(222, 180, 104, 1)
	cIce    = rgba(178, 206, 236, 1)
	cRed    = rgba(150, 34, 30, 1)
	cGreen  = rgba(44, 98, 66, 1)
	cShadow = rgba(8, 10, 18, .72)
)

func fade(c color.RGBA, a float64) color.RGBA {
	a = math.Max(0, math.Min(1, a))
	return color.RGBA{uint8(float64(c.R) * a), uint8(float64(c.G) * a), uint8(float64(c.B) * a), uint8(float64(c.A) * a)}
}

var white = func() *ebiten.Image {
	i := ebiten.NewImage(3, 3)
	i.Fill(color.White)
	return i.SubImage(image.Rect(1, 1, 2, 2)).(*ebiten.Image)
}()

func px(x float64) float32 { return float32(x*S + OX) }
func py(y float64) float32 { return float32(y*S + OY) }

func Fill(dst *ebiten.Image, r Rect, c color.RGBA) {
	vector.DrawFilledRect(dst, px(r.X), py(r.Y), float32(r.W*S), float32(r.H*S), c, false)
}
func Circle(dst *ebiten.Image, x, y, r float64, c color.RGBA) {
	vector.DrawFilledCircle(dst, px(x), py(y), float32(r*S), c, true)
}
func Ring(dst *ebiten.Image, x, y, r, w float64, c color.RGBA) {
	vector.StrokeCircle(dst, px(x), py(y), float32(r*S), float32(w*S), c, true)
}
func Line(dst *ebiten.Image, x0, y0, x1, y1, w float64, c color.RGBA) {
	vector.StrokeLine(dst, px(x0), py(y0), px(x1), py(y1), float32(w*S), c, true)
}
func Box(dst *ebiten.Image, r Rect, w float64, c color.RGBA) {
	vector.StrokeRect(dst, px(r.X), py(r.Y), float32(r.W*S), float32(r.H*S), float32(w*S), c, true)
}

func path(r Rect, rad float64) *vector.Path {
	p := &vector.Path{}
	x, y, w, h, k := px(r.X), py(r.Y), float32(r.W*S), float32(r.H*S), float32(math.Min(rad, math.Min(r.W, r.H)/2)*S)
	p.MoveTo(x+k, y)
	p.LineTo(x+w-k, y)
	p.Arc(x+w-k, y+k, k, -math.Pi/2, 0, vector.Clockwise)
	p.LineTo(x+w, y+h-k)
	p.Arc(x+w-k, y+h-k, k, 0, math.Pi/2, vector.Clockwise)
	p.LineTo(x+k, y+h)
	p.Arc(x+k, y+h-k, k, math.Pi/2, math.Pi, vector.Clockwise)
	p.LineTo(x, y+k)
	p.Arc(x+k, y+k, k, math.Pi, 1.5*math.Pi, vector.Clockwise)
	p.Close()
	return p
}
func tri(dst *ebiten.Image, vs []ebiten.Vertex, is []uint16, c color.RGBA) {
	for i := range vs {
		vs[i].SrcX, vs[i].SrcY = 1, 1
		vs[i].ColorR, vs[i].ColorG, vs[i].ColorB, vs[i].ColorA = float32(c.R)/255, float32(c.G)/255, float32(c.B)/255, float32(c.A)/255
	}
	dst.DrawTriangles(vs, is, white, &ebiten.DrawTrianglesOptions{AntiAlias: true, ColorScaleMode: ebiten.ColorScaleModePremultipliedAlpha})
}
func Round(dst *ebiten.Image, r Rect, rad float64, c color.RGBA) {
	vs, is := path(r, rad).AppendVerticesAndIndicesForFilling(nil, nil)
	tri(dst, vs, is, c)
}
func RoundLine(dst *ebiten.Image, r Rect, rad, w float64, c color.RGBA) {
	vs, is := path(r, rad).AppendVerticesAndIndicesForStroke(nil, nil, &vector.StrokeOptions{Width: float32(w * S), LineJoin: vector.LineJoinRound})
	tri(dst, vs, is, c)
}

// Pic draws img stretched over r.
func Pic(dst, img *ebiten.Image, r Rect, a float64) { PicTint(dst, img, r, a, 1, 1, 1) }
func PicTint(dst, img *ebiten.Image, r Rect, a, cr, cg, cb float64) {
	if img == nil {
		return
	}
	b := img.Bounds()
	op := &ebiten.DrawImageOptions{Filter: ebiten.FilterLinear}
	op.GeoM.Scale(r.W/float64(b.Dx())*S, r.H/float64(b.Dy())*S)
	op.GeoM.Translate(r.X*S+OX, r.Y*S+OY)
	op.ColorScale.Scale(float32(cr), float32(cg), float32(cb), 1)
	op.ColorScale.ScaleAlpha(float32(a))
	dst.DrawImage(img, op)
}

// Spin draws img centred on x,y with width w, turned by rad.
func Spin(dst, img *ebiten.Image, x, y, w, rad, a float64) {
	SpinTint(dst, img, x, y, w, rad, a, 1, 1, 1)
}
func SpinTint(dst, img *ebiten.Image, x, y, w, rad, a, cr, cg, cb float64) {
	if img == nil {
		return
	}
	b := img.Bounds()
	op := &ebiten.DrawImageOptions{Filter: ebiten.FilterLinear}
	op.GeoM.Translate(-float64(b.Dx())/2, -float64(b.Dy())/2)
	op.GeoM.Rotate(rad)
	k := w / float64(b.Dx()) * S
	op.GeoM.Scale(k, k)
	op.GeoM.Translate(x*S+OX, y*S+OY)
	op.ColorScale.Scale(float32(cr), float32(cg), float32(cb), 1)
	op.ColorScale.ScaleAlpha(float32(a))
	dst.DrawImage(img, op)
}

// Fit draws img as large as fits in r, keeping its shape.
func Fit(dst, img *ebiten.Image, r Rect, a float64) {
	if img == nil {
		return
	}
	b := img.Bounds()
	k := math.Min(r.W/float64(b.Dx()), r.H/float64(b.Dy()))
	w, h := float64(b.Dx())*k, float64(b.Dy())*k
	Pic(dst, img, Rect{r.CX() - w/2, r.CY() - h/2, w, h}, a)
}

// Clip returns the part of dst under r.
func Clip(dst *ebiten.Image, r Rect) *ebiten.Image {
	return dst.SubImage(image.Rect(int(px(r.X)), int(py(r.Y)), int(px(r.X+r.W)), int(py(r.Y+r.H)))).(*ebiten.Image)
}

var glowImg = func() *ebiten.Image {
	const n = 128
	p := image.NewRGBA(image.Rect(0, 0, n, n))
	for y := 0; y < n; y++ {
		for x := 0; x < n; x++ {
			d := math.Hypot(float64(x)-63.5, float64(y)-63.5) / 63.5
			v := uint8(255 * math.Pow(math.Max(0, 1-d), 2.2))
			p.SetRGBA(x, y, color.RGBA{v, v, v, v})
		}
	}
	return ebiten.NewImageFromImage(p)
}()

// Glow adds light.
func Glow(dst *ebiten.Image, x, y, r float64, cr, cg, cb, a float64) {
	op := &ebiten.DrawImageOptions{Filter: ebiten.FilterLinear, Blend: ebiten.BlendLighter}
	op.GeoM.Scale(2*r*S/128, 2*r*S/128)
	op.GeoM.Translate((x-r)*S+OX, (y-r)*S+OY)
	op.ColorScale.Scale(float32(cr*a), float32(cg*a), float32(cb*a), 0)
	dst.DrawImage(glowImg, op)
}

// SoftShadow darkens behind a card.
func SoftShadow(dst *ebiten.Image, r Rect, a float64) {
	for i := 6; i > 0; i-- {
		d := float64(i) * 5
		Round(dst, Rect{r.X - d, r.Y - d + 10, r.W + 2*d, r.H + 2*d}, 10+d, rgba(0, 0, 0, a*.09))
	}
}

// ---------------------------------------------------------------- text
type Font int

const (
	Title Font = iota
	Body
	Italic
	Bold
	Hand
)

type Align int

const (
	Center Align = iota
	Left
	Right
)

var fonts [5]*text.GoTextFaceSource

type fk struct {
	f Font
	s float64
}

var faces = map[fk]*text.GoTextFace{}

func face(f Font, size float64) *text.GoTextFace {
	k := fk{f, size * S}
	if v := faces[k]; v != nil {
		return v
	}
	if len(faces) > 160 {
		faces = map[fk]*text.GoTextFace{}
	}
	v := &text.GoTextFace{Source: fonts[f], Size: size * S}
	faces[k] = v
	return v
}

// Text draws one line; y is its middle.
func Text(dst *ebiten.Image, s string, f Font, size, x, y float64, c color.RGBA, al Align) {
	op := &text.DrawOptions{}
	op.GeoM.Translate(x*S+OX, y*S+OY)
	op.PrimaryAlign = [...]text.Align{text.AlignCenter, text.AlignStart, text.AlignEnd}[al]
	op.SecondaryAlign = text.AlignCenter
	op.ColorScale.ScaleWithColor(c)
	op.Filter = ebiten.FilterLinear
	text.Draw(dst, s, face(f, size), op)
}

// TextS is Text with a soft dark edge, for writing over pictures.
func TextS(dst *ebiten.Image, s string, f Font, size, x, y float64, c color.RGBA, al Align) {
	d := math.Max(1.2, size*.045)
	k := rgba(4, 6, 14, .55*float64(c.A)/255)
	for _, o := range [][2]float64{{d, d}, {-d, d}, {0, 1.8 * d}, {d, -d * .4}, {-d, -d * .4}} {
		Text(dst, s, f, size, x+o[0], y+o[1], k, al)
	}
	Text(dst, s, f, size, x, y, c, al)
}
func TextW(s string, f Font, size float64) float64 {
	w, _ := text.Measure(s, face(f, size), 0)
	return w / S
}

func wrap(s string, f Font, size, w float64) (out []string) {
	for _, para := range strings.Split(s, "\n") {
		cur := ""
		for _, word := range strings.Fields(para) {
			t := strings.TrimSpace(cur + " " + word)
			if cur != "" && TextW(t, f, size) > w {
				out = append(out, cur)
				t = word
			}
			cur = t
		}
		out = append(out, cur)
	}
	return
}

// Para draws wrapped text from the top at y and returns where it ends.
func Para(dst *ebiten.Image, s string, f Font, size, x, y, w, lh float64, c color.RGBA, al Align) float64 {
	for _, l := range wrap(s, f, size, w) {
		lx := x
		if al == Center {
			lx = x + w/2
		}
		if l != "" {
			Text(dst, l, f, size, lx, y+lh/2, c, al)
			y += lh
		} else {
			y += lh * .5
		}
	}
	return y
}

func clamp(v, a, b float64) float64 { return math.Max(a, math.Min(b, v)) }
func ease(t float64) float64        { t = clamp(t, 0, 1); return t * t * (3 - 2*t) }
