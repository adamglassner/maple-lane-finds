package main

import "testing"

// These tests solve every puzzle the way a player does: with the mouse.

func mouse(z Puzzle, x, y float64, down, held, up, right bool) {
	tick++
	in = Input{X: x, Y: y, Down: down, Held: held, Up: up, RDown: right, RHeld: right}
	z.Update()
}
func tap(z Puzzle, x, y float64) {
	mouse(z, x, y, true, true, false, false)
	mouse(z, x, y, false, false, true, false)
}
func rtap(z Puzzle, x, y float64) {
	mouse(z, x, y, false, false, false, true)
	mouse(z, x, y, false, false, false, false)
}
func rest(z Puzzle, n int) {
	for ; n > 0; n-- {
		mouse(z, 5, 5, false, false, false, false)
	}
}

func TestSolveByHand(t *testing.T) {
	for d := 0; d < 3; d++ {
		save.Diff = d
		for n := 0; n < 6; n++ {
			for _, k := range kinds {
				z := makePuzzle(k)
				switch p := z.(type) {
				case *Sort:
					for _, m := range p.answer {
						a, b := p.slot(m[0]), p.slot(m[1])
						tap(z, a.CX(), a.CY())
						tap(z, b.CX(), b.CY())
					}
				case *Plot:
					ox, oy := p.org()
					s := p.sz()
					for i, v := range p.ans {
						if v && !p.given[i] {
							tap(z, ox+(float64(i%p.n)+.5)*s, oy+(float64(i/p.n)+.5)*s)
						}
					}
				case *Seeds:
					for i := range p.g {
						if p.given[i] {
							continue
						}
						r := p.palR(p.ans[i])
						tap(z, r.CX(), r.CY())
						c := p.cellR(i)
						tap(z, c.CX(), c.CY())
					}
				case *Pitchers:
					for r := range p.rounds {
						if p.round != r {
							t.Fatalf("pitchers didn't move on to round %d", r)
						}
						for _, m := range p.answer {
							a, b := p.spot(m[0]), p.spot(m[1])
							tap(z, a.CX(), a.CY())
							tap(z, b.CX(), b.CY())
						}
						rest(z, 70)
					}
				case *Quilt:
					for i := range p.at {
						j := 0
						for q := range p.at {
							if p.at[q] == p.ans[i] {
								j = q
							}
						}
						if j != i {
							a, b := p.spotR(j), p.spotR(i)
							tap(z, a.CX(), a.CY())
							tap(z, b.CX(), b.CY())
						}
					}
					for i := range p.at {
						for g := 0; p.rot[i] != p.arot[i] && g < 4; g++ {
							r := p.spotR(i)
							rtap(z, r.CX(), r.CY())
						}
					}
				case *Hayride:
					for k, v := range p.ans {
						for c := 0; c < v; c++ {
							ax, ay := p.pos(k[0])
							bx, by := p.pos(k[1])
							mouse(z, ax, ay, true, true, false, false)
							mouse(z, bx, by, false, true, false, false)
							mouse(z, bx, by, false, false, true, false)
						}
					}
				case *Acorns:
					for _, m := range p.answer {
						ax, ay := p.pos(m[0])
						bx, by := p.pos(m[1])
						tap(z, ax, ay)
						tap(z, bx, by)
					}
				case *Lanterns:
					ox, oy := p.org()
					s := p.sz()
					for i, v := range p.ans {
						if v && !p.given[i] {
							tap(z, ox+(float64(i%p.n)+.5)*s, oy+(float64(i/p.n)+.5)*s)
						}
					}
				}
				if !z.Solved() {
					t.Fatalf("%s (difficulty %d) couldn't be solved with the mouse", k, d)
				}
			}
		}
	}
}
