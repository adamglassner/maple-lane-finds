package main

import (
	"bytes"
	"embed"
	"encoding/json"
	"image"
	_ "image/jpeg"
	_ "image/png"

	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/text/v2"
)

//go:embed assets
var files embed.FS

//go:embed CHANGELOG.md
var changelog string

func decode(name string) image.Image {
	b, err := files.ReadFile("assets/" + name)
	if err != nil {
		return nil
	}
	m, _, err := image.Decode(bytes.NewReader(b))
	if err != nil {
		return nil
	}
	return m
}

var arts = map[string]*ebiten.Image{}

// art returns a small picture from assets/art, loading it the first time.
func art(name string) *ebiten.Image {
	if v, ok := arts[name]; ok {
		return v
	}
	var v *ebiten.Image
	for _, e := range []string{".png", ".jpg"} {
		if m := decode("art/" + name + e); m != nil {
			v = ebiten.NewImageFromImage(m)
			break
		}
	}
	arts[name] = v
	return v
}

func loadBasics() {
	for i, n := range []string{"title", "body", "italic", "bold", "hand"} {
		b, _ := files.ReadFile("assets/fonts/" + n + ".ttf")
		src, err := text.NewGoTextFaceSource(bytes.NewReader(b))
		if err != nil {
			fatal("A font is missing: " + n)
		}
		fonts[i] = src
	}
	var ic []image.Image
	for _, n := range []string{"16", "32", "48", "256"} {
		if m := decode("art/icon_" + n + ".png"); m != nil {
			ic = append(ic, m)
		}
	}
	ebiten.SetWindowIcon(ic)
}

// Thing is one object hidden in a place. Boxes are in picture pixels.
type Thing struct {
	ID     int    `json:"id"`
	Name   string `json:"name"`
	Label  string `json:"label"`
	Box    [4]int `json:"box"`   // sprite
	Erase  [4]int `json:"erase"` // patch that shows the place without it
	Close  [3]int `json:"close"` // the square shown in close-up searches: x, y, side
	sprite *ebiten.Image
	patch  *ebiten.Image
	sm, pm image.Image
}

// Place is one rendered location.
type Place struct {
	W, H   int
	Things []*Thing
	pic    *ebiten.Image
	img    image.Image
	ids    *image.Gray
}

// loadPlace decodes a location away from the game loop.
func loadPlace(id string) <-chan *Place {
	ch := make(chan *Place, 1)
	go func() {
		p := &Place{img: decode("places/" + id + "/scene.jpg")}
		p.W, p.H = p.img.Bounds().Dx(), p.img.Bounds().Dy()
		b, _ := files.ReadFile("assets/places/" + id + "/things.json")
		_ = json.Unmarshal(b, &p.Things)
		p.ids, _ = decode("places/" + id + "/ids.png").(*image.Gray)
		for _, t := range p.Things {
			t.sm = decode("places/" + id + "/" + t.Name + "_s.png")
			t.pm = decode("places/" + id + "/" + t.Name + "_e.png")
		}
		ch <- p
	}()
	return ch
}

func (p *Place) upload() {
	p.pic = ebiten.NewImageFromImage(p.img)
	p.img = nil
	for _, t := range p.Things {
		t.sprite, t.patch = ebiten.NewImageFromImage(t.sm), ebiten.NewImageFromImage(t.pm)
		t.sm, t.pm = nil, nil
	}
}
func (p *Place) free() {
	if p == nil || p.pic == nil {
		return
	}
	p.pic.Deallocate()
	for _, t := range p.Things {
		t.sprite.Deallocate()
		t.patch.Deallocate()
	}
}
