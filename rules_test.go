package main

import (
	"testing"
)

var kinds = []string{"sort", "plot", "seeds", "pitchers", "quilt", "hayride", "acorns", "lanterns"}

// Every puzzle starts unsolved, can be solved, and is never handed out broken.
func TestPuzzlesStartUnsolvedAndCanBeSolved(t *testing.T) {
	for d := 0; d < 3; d++ {
		save.Diff = d
		for _, k := range kinds {
			for i := 0; i < 40; i++ {
				z := makePuzzle(k)
				if z.Solved() {
					t.Fatalf("%s starts solved", k)
				}
				z.Solve()
				if !z.Solved() {
					t.Fatalf("%s (difficulty %d) can't be solved", k, d)
				}
			}
		}
	}
}

// The puzzles that are reasoned out must have exactly one answer.
func TestOneAnswer(t *testing.T) {
	for d := 0; d < 3; d++ {
		save.Diff = d
		for i := 0; i < 15; i++ {
			p := newPlot()
			fixed := make([]int, len(p.mark))
			for j, g := range p.given {
				if g {
					fixed[j] = p.mark[j]
				}
			}
			if c := countPlot(p.n, p.vine, p.rows, p.cols, fixed, 2, nil); c != 1 {
				t.Fatalf("pumpkin plot (difficulty %d): %d answers", d, c)
			}
			s := newSeeds()
			if c := seedsCount(append([]int{}, s.g...), 2); c != 1 {
				t.Fatalf("seed drawers (difficulty %d): %d answers", d, c)
			}
			l := newLanterns()
			lf := make([]int, len(l.lamp))
			for j, g := range l.given {
				if g {
					lf[j] = l.lamp[j]
				}
			}
			if c := countLanterns(l.n, l.wall, lf, 2, nil); c != 1 {
				t.Fatalf("lantern light (difficulty %d): %d answers", d, c)
			}
			q := newQuilt()
			if !quiltUnique(q.n, q.piece, q.spin) {
				t.Fatalf("quilt (difficulty %d): more than one answer", d)
			}
		}
	}
}

// The pitchers can always be done in as few pours as the game says.
func TestPitchersPar(t *testing.T) {
	for d := 0; d < 3; d++ {
		save.Diff = d
		for i := 0; i < 20; i++ {
			z := newPitchers()
			for r := range z.rounds {
				z.begin(r)
				for _, m := range z.answer {
					var ok bool
					z.have, z.crock, ok = jugPour(z.cap, z.have, z.crock, z.want, m[0], m[1])
					if !ok {
						t.Fatalf("a pour in the answer isn't allowed")
					}
				}
				if z.crock != z.want {
					t.Fatalf("the answer doesn't measure %d", z.want)
				}
			}
		}
	}
}
