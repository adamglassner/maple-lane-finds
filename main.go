// Maple Lane Finds: a harvest hidden-object mystery by Ironite.
package main

import (
	"math"
	"os"

	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/inpututil"
)

const productName = "Maple Lane Finds"

// version is set by build.sh from the top entry of CHANGELOG.md.
var version = "dev"

// The game is laid out on a 1920x1080 page that is scaled to the window.
const W, H = 1920.0, 1080.0

var (
	S      = 1.0 // page units to real pixels
	OX, OY = 0.0, 0.0
	tick   int64
)

type Scene interface {
	Update()
	Draw(dst *ebiten.Image)
}

type Game struct {
	scene, next Scene
	overlay     Scene // options, help and other cards on top of the scene
	fade        float64
	out, quit   bool
	test        *tour
}

var game *Game

func goTo(s Scene) {
	if game.scene == nil {
		game.scene = s
		return
	}
	if game.out {
		return
	}
	game.next, game.out = s, true
}

func (g *Game) Update() error {
	if g.quit || ebiten.IsWindowBeingClosed() {
		if h, ok := g.scene.(*Hunt); ok {
			h.store()
		}
		writeSave()
		return ebiten.Termination
	}
	tick++
	ebiten.SetCursorShape(ebiten.CursorShapeDefault)
	in.poll()
	if g.test != nil {
		g.test.step(g)
	}
	if inpututil.IsKeyJustPressed(ebiten.KeyF11) || (inpututil.IsKeyJustPressed(ebiten.KeyEnter) && ebiten.IsKeyPressed(ebiten.KeyAlt)) {
		save.Full = !save.Full
		ebiten.SetFullscreen(save.Full)
		writeSave()
	}
	updateMusic()
	updateToasts()
	if g.out {
		g.fade = math.Min(1, g.fade+.07)
		if g.fade >= 1 {
			g.scene, g.next, g.out, g.overlay = g.next, nil, false, nil
		}
		return nil
	}
	g.fade = math.Max(0, g.fade-.05)
	if g.overlay != nil {
		g.overlay.Update()
		return nil
	}
	if g.scene != nil {
		g.scene.Update()
	}
	return nil
}

func (g *Game) Draw(dst *ebiten.Image) {
	if g.test != nil && g.test.shot == "" { // the self-test only draws what it saves
		return
	}
	if g.scene != nil {
		g.scene.Draw(dst)
	}
	if g.overlay != nil {
		g.overlay.Draw(dst)
	}
	drawToasts(dst)
	if g.fade > 0 {
		Fill(dst, Rect{-W, -H, 3 * W, 3 * H}, rgba(6, 9, 16, g.fade))
	}
	if g.test != nil {
		g.test.capture(dst)
	}
}

func (g *Game) Layout(w, h int) (int, int) { panic("LayoutF is used") }
func (g *Game) LayoutF(w, h float64) (float64, float64) {
	k := ebiten.Monitor().DeviceScaleFactor()
	if k <= 0 {
		k = 1
	}
	pw, ph := math.Ceil(w*k), math.Ceil(h*k)
	S = math.Min(pw/W, ph/H)
	OX, OY = (pw-W*S)/2, (ph-H*S)/2
	return pw, ph
}

func main() {
	if !singleInstance() {
		return
	}
	loadSave()
	loadBasics()
	ebiten.SetWindowTitle(productName)
	ebiten.SetWindowSize(1440, 810)
	ebiten.SetWindowSizeLimits(960, 540, -1, -1)
	ebiten.SetWindowResizingMode(ebiten.WindowResizingModeEnabled)
	ebiten.SetWindowClosingHandled(true)
	ebiten.SetFullscreen(save.Full)
	ebiten.SetTPS(60)
	game = &Game{fade: 1}
	if dir := os.Getenv("MLF_TOUR"); dir != "" {
		game.test = newTour(dir)
		ebiten.SetVsyncEnabled(false)
		ebiten.SetTPS(ebiten.SyncWithFPS)
	} else {
		initAudio()
	}
	publishAchievements()
	goTo(newMenu())
	if err := ebiten.RunGame(game); err != nil && err != ebiten.Termination {
		fatal(err.Error())
	}
	writeSave()
	if game.test != nil {
		game.test.finish()
	}
}
