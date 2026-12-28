package main

import (
	"fmt"
	"image/color"
	"math"
	"math/rand"
	"sort"
	"strings"

	"github.com/hajimehoshi/ebiten/v2"
)

// ---------------------------------------------------------------- shared bits

// sp draws a sprite centred at x, y, w wide; if the picture is missing it draws a plain disc.
func sp(dst *ebiten.Image, name string, x, y, w, a float64) {
	if im := art(name); im != nil {
		Spin(dst, im, x, y, w, 0, a)
		return
	}
	Circle(dst, x, y, w*.42, fade(cGold, a))
}

func smallBtn(dst *ebiten.Image, r Rect, label string, off bool) {
	(&Button{R: r, Label: label, Size: 21, Off: off, h: b2f(hover(r))}).Draw(dst)
}

var undoRect = Rect{W/2 - 240, 916, 220, 54}
var overRect = Rect{W/2 + 20, 916, 220, 54}

// board draws the wooden board a puzzle sits on.
func board(dst *ebiten.Image, r Rect) {
	SoftShadow(dst, r, 1.5)
	if im := art("board"); im != nil {
		Pic(dst, im, r, 1)
	} else {
		Round(dst, r, 24, rgba(120, 80, 48, 1))
	}
	RoundLine(dst, r, 24, 4, fade(cGold, .8))
}

// ================================================================ 1. Sorting the Crates
// Apples of every kind jumbled in crates. Move the top apple of one crate onto a crate that is empty or has
// the same kind on top, until every crate holds just one kind.
type Sort struct {
	cr      [][]int
	start   [][]int
	cap     int
	kinds   int
	held    int
	moves   int
	hist    [][][]int
	answer  [][2]int
	lift    float64
	bad     float64
	badAt   int
}

func copyCrates(c [][]int) [][]int {
	o := make([][]int, len(c))
	for i := range c {
		o[i] = append([]int{}, c[i]...)
	}
	return o
}

func sortKey(c [][]int) string {
	s := make([]string, len(c))
	for i, x := range c {
		b := make([]byte, len(x))
		for j, v := range x {
			b[j] = byte('a' + v)
		}
		s[i] = string(b)
	}
	sort.Strings(s)
	return strings.Join(s, "|")
}

func sortLegal(c [][]int, a, b, cp int) bool {
	if a == b || len(c[a]) == 0 || len(c[b]) >= cp {
		return false
	}
	return len(c[b]) == 0 || c[b][len(c[b])-1] == c[a][len(c[a])-1]
}

func sortDone(c [][]int, cp int) bool {
	for _, x := range c {
		if len(x) == 0 {
			continue
		}
		if len(x) != cp {
			return false
		}
		for _, v := range x {
			if v != x[0] {
				return false
			}
		}
	}
	return true
}

// solveSort finds a way to sort the crates (depth first, never visiting a position twice).
func solveSort(c [][]int, cp int, limit int) [][2]int {
	seen := map[string]bool{}
	var path [][2]int
	n := 0
	var dfs func(c [][]int) bool
	dfs = func(c [][]int) bool {
		if sortDone(c, cp) {
			return true
		}
		k := sortKey(c)
		if seen[k] || n > limit {
			return false
		}
		seen[k] = true
		n++
		type mv struct{ a, b, score int }
		var ms []mv
		for a := range c {
			for b := range c {
				if !sortLegal(c, a, b, cp) {
					continue
				}
				top := c[a][len(c[a])-1]
				run := 0
				for i := len(c[a]) - 1; i >= 0 && c[a][i] == top; i-- {
					run++
				}
				if len(c[b]) == 0 && run == len(c[a]) {
					continue // moving a tidy crate into an empty one gets nowhere
				}
				s := 0
				if len(c[b]) > 0 {
					s = 10 + len(c[b])
				}
				if run == len(c[a]) {
					s += 5
				}
				ms = append(ms, mv{a, b, s})
			}
		}
		sort.SliceStable(ms, func(i, j int) bool { return ms[i].score > ms[j].score })
		for _, m := range ms {
			d := copyCrates(c)
			d[m.b] = append(d[m.b], d[m.a][len(d[m.a])-1])
			d[m.a] = d[m.a][:len(d[m.a])-1]
			path = append(path, [2]int{m.a, m.b})
			if dfs(d) {
				return true
			}
			path = path[:len(path)-1]
		}
		return false
	}
	if dfs(c) {
		return path
	}
	return nil
}

func newSort() *Sort {
	z := &Sort{cap: 4, kinds: []int{4, 6, 8}[save.Diff], held: -1}
	empty := 2
	for {
		var all []int
		for k := 0; k < z.kinds; k++ {
			for i := 0; i < z.cap; i++ {
				all = append(all, k)
			}
		}
		rand.Shuffle(len(all), func(i, j int) { all[i], all[j] = all[j], all[i] })
		c := make([][]int, z.kinds+empty)
		for i := 0; i < z.kinds; i++ {
			c[i] = append([]int{}, all[i*z.cap:(i+1)*z.cap]...)
		}
		ok := true
		for i := 0; i < z.kinds; i++ {
			same := 1
			for j := 1; j < z.cap; j++ {
				if c[i][j] == c[i][j-1] {
					same++
				}
			}
			if same > 2 {
				ok = false
			}
		}
		if !ok {
			continue
		}
		a := solveSort(c, z.cap, 60000)
		if a == nil || len(a) < []int{8, 16, 26}[save.Diff] {
			continue
		}
		z.cr, z.start, z.answer = c, copyCrates(c), a
		return z
	}
}

func (z *Sort) Rules() string {
	return "Amos never put two kinds of apple in one crate.\nClick a crate to lift its top apple, then click the crate to put it in. An apple can only go into an empty crate, or onto an apple of the same kind. Each crate holds " + itoa(z.cap) + ".\nWhen every crate holds a single kind, the press is ready. Undo takes back one move."
}

func (z *Sort) slot(i int) Rect {
	n := len(z.cr)
	w := math.Min(170, 1500/float64(n))
	x0 := W/2 - w*float64(n)/2
	return Rect{x0 + float64(i)*w + 8, 250, w - 16, 600}
}

func (z *Sort) Update() {
	z.lift += (b2f(z.held >= 0) - z.lift) * .25
	z.bad = math.Max(0, z.bad-.05)
	for i := range z.cr {
		if !click(z.slot(i)) {
			continue
		}
		switch {
		case z.held < 0 && len(z.cr[i]) > 0:
			z.held = i
			sfx("pickup")
		case z.held == i:
			z.held = -1
			sfx("place")
		case z.held >= 0 && sortLegal(z.cr, z.held, i, z.cap):
			z.hist = append(z.hist, copyCrates(z.cr))
			z.cr[i] = append(z.cr[i], z.cr[z.held][len(z.cr[z.held])-1])
			z.cr[z.held] = z.cr[z.held][:len(z.cr[z.held])-1]
			z.held = -1
			z.moves++
			sfx("place")
		case z.held >= 0:
			z.bad, z.badAt = 1, i
			sfx("no")
		}
	}
	if len(z.hist) > 0 && click(undoRect) {
		z.cr = z.hist[len(z.hist)-1]
		z.hist = z.hist[:len(z.hist)-1]
		z.held = -1
		z.moves++
		sfx("pickup")
	}
	if z.moves > 0 && click(overRect) {
		z.cr, z.hist, z.held, z.moves = copyCrates(z.start), nil, -1, 0
		sfx("pickup")
	}
}

func (z *Sort) Draw(dst *ebiten.Image) {
	board(dst, Rect{W/2 - 800, 150, 1600, 740})
	for i, c := range z.cr {
		r := z.slot(i)
		hov := hover(r)
		SoftShadow(dst, r, .8)
		Round(dst, r, 12, rgba(150, 104, 62, 1))
		for k := 0; k < 6; k++ {
			Line(dst, r.X+6, r.Y+float64(k)*r.H/6+r.H/12, r.X+r.W-6, r.Y+float64(k)*r.H/6+r.H/12, 2, rgba(110, 72, 40, .6))
		}
		RoundLine(dst, r, 12, 4, rgba(92, 58, 30, 1))
		if hov {
			RoundLine(dst, r.In(-6), 16, 3, fade(cGold, .9))
		}
		if z.bad > 0 && z.badAt == i {
			RoundLine(dst, r.In(-6), 16, 5, fade(cRed, z.bad))
		}
		aw := math.Min(r.W*.92, 136.0)
		for j, k := range c {
			x, y := r.CX(), r.Y+r.H-aw*.62-float64(j)*aw*.92
			if i == z.held && j == len(c)-1 {
				y = r.Y - 40 - 30*z.lift
			}
			sp(dst, "apple_"+itoa(k), x, y, aw, 1)
		}
		if sortDoneOne(c, z.cap) {
			Text(dst, "✓", Bold, 40, r.CX(), r.Y+r.H+34, cGreen, Center)
		}
	}
	note(dst, W-180, []string{itoa(z.moves), "moves"})
	smallBtn(dst, undoRect, "Undo", len(z.hist) == 0)
	smallBtn(dst, overRect, "Start Over", z.moves == 0)
}

func sortDoneOne(c []int, cp int) bool {
	if len(c) != cp {
		return false
	}
	for _, v := range c {
		if v != c[0] {
			return false
		}
	}
	return true
}

func (z *Sort) Solved() bool { return sortDone(z.cr, z.cap) }
func (z *Sort) Solve() {
	z.cr = copyCrates(z.start)
	for _, m := range z.answer {
		z.cr[m[1]] = append(z.cr[m[1]], z.cr[m[0]][len(z.cr[m[0]])-1])
		z.cr[m[0]] = z.cr[m[0]][:len(z.cr[m[0]])-1]
	}
}

// ================================================================ 2. The Pumpkin Plot
// Every vine gets exactly one pumpkin right beside it (above, below, left or right). Pumpkins never touch, not even
// corner to corner. The numbers say how many pumpkins go in each row and column.
type Plot struct {
	n          int
	vine       []bool
	ans        []bool
	mark       []int // 0 empty, 1 pumpkin, 2 straw (no pumpkin here)
	given      []bool
	rows, cols []int
}

func (z *Plot) at(x, y int) int { return y*z.n + x }

func plotNear8(n, i, j int) bool {
	ax, ay, bx, by := i%n, i/n, j%n, j/n
	return i != j && abs(ax-bx) <= 1 && abs(ay-by) <= 1
}

// countPlot counts answers up to max, keeping the first it finds.
func countPlot(n int, vine []bool, rows, cols []int, fixed []int, max int, first []bool) int {
	N := n * n
	cand := make([]bool, N)
	for i := 0; i < N; i++ {
		if vine[i] || fixed[i] == 2 {
			continue
		}
		x, y := i%n, i/n
		for _, d := range dirs {
			a, b := x+d[0], y+d[1]
			if a >= 0 && b >= 0 && a < n && b < n && vine[b*n+a] {
				cand[i] = true
			}
		}
	}
	put := make([]bool, N)
	rc, cc := make([]int, n), make([]int, n)
	left := make([]int, n) // candidate cells still to come in each row
	for i := 0; i < N; i++ {
		if cand[i] {
			left[i/n]++
		}
	}
	colLeft := make([]int, n)
	for i := 0; i < N; i++ {
		if cand[i] {
			colLeft[i%n]++
		}
	}
	found := 0
	var rec func(i int)
	rec = func(i int) {
		if found >= max {
			return
		}
		if i == N {
			for k := 0; k < n; k++ {
				if rc[k] != rows[k] || cc[k] != cols[k] {
					return
				}
			}
			if !plotMatch(n, vine, put) {
				return
			}
			if found == 0 && first != nil {
				copy(first, put)
			}
			found++
			return
		}
		y, x := i/n, i%n
		if x == 0 && y > 0 && rc[y-1] != rows[y-1] {
			return
		}
		if !cand[i] {
			rec(i + 1)
			return
		}
		left[y]--
		colLeft[x]--
		ok := fixed[i] != 1 && rc[y]+left[y] >= rows[y] && cc[x]+colLeft[x] >= cols[x]
		// try with no pumpkin
		if ok {
			rec(i + 1)
		}
		// try with a pumpkin
		if rc[y] < rows[y] && cc[x] < cols[x] {
			clash := false
			for _, j := range []int{i - n - 1, i - n, i - n + 1, i - 1} {
				if j >= 0 && plotNear8(n, i, j) && put[j] {
					clash = true
				}
			}
			if !clash {
				put[i] = true
				rc[y]++
				cc[x]++
				rec(i + 1)
				put[i] = false
				rc[y]--
				cc[x]--
			}
		}
		left[y]++
		colLeft[x]++
	}
	rec(0)
	return found
}

// plotMatch checks that vines and pumpkins pair off one to one, each pumpkin beside its own vine.
func plotMatch(n int, vine, put []bool) bool {
	var vs, ps []int
	for i := range vine {
		if vine[i] {
			vs = append(vs, i)
		}
		if put[i] {
			ps = append(ps, i)
		}
	}
	if len(vs) != len(ps) {
		return false
	}
	pidx := map[int]int{}
	for k, p := range ps {
		pidx[p] = k
	}
	match := make([]int, len(ps))
	for i := range match {
		match[i] = -1
	}
	var try func(v int, seen []bool) bool
	try = func(v int, seen []bool) bool {
		x, y := vs[v]%n, vs[v]/n
		for _, d := range dirs {
			a, b := x+d[0], y+d[1]
			if a < 0 || b < 0 || a >= n || b >= n {
				continue
			}
			k, ok := pidx[b*n+a]
			if !ok || seen[k] {
				continue
			}
			seen[k] = true
			if match[k] < 0 || try(match[k], seen) {
				match[k] = v
				return true
			}
		}
		return false
	}
	for v := range vs {
		if !try(v, make([]bool, len(ps))) {
			return false
		}
	}
	return true
}

func newPlot() *Plot {
	n := []int{6, 8, 10}[save.Diff]
	N := n * n
	for {
		z := &Plot{n: n, vine: make([]bool, N), ans: make([]bool, N), mark: make([]int, N), given: make([]bool, N), rows: make([]int, n), cols: make([]int, n)}
		want := N / 5
		got := 0
		for _, i := range rand.Perm(N) {
			if got >= want {
				break
			}
			if z.vine[i] {
				continue
			}
			bad := false
			for j := 0; j < N; j++ {
				if z.ans[j] && plotNear8(n, i, j) {
					bad = true
				}
			}
			if bad {
				continue
			}
			x, y := i%n, i/n
			var free []int
			for _, d := range dirs {
				a, b := x+d[0], y+d[1]
				if a >= 0 && b >= 0 && a < n && b < n && !z.vine[b*n+a] && !z.ans[b*n+a] {
					free = append(free, b*n+a)
				}
			}
			if len(free) == 0 {
				continue
			}
			z.ans[i] = true
			z.vine[free[rand.Intn(len(free))]] = true
			got++
		}
		for i := 0; i < N; i++ {
			if z.ans[i] {
				z.rows[i/n]++
				z.cols[i%n]++
			}
		}
		// show just enough to make the answer the only one
		fixed := make([]int, N)
		tries := 0
		for tries < 12 {
			tries++
			sol := make([]bool, N)
			c := countPlot(n, z.vine, z.rows, z.cols, fixed, 2, sol)
			if c == 1 {
				break
			}
			// find a cell where another answer differs from ours, and give it away
			var diff []int
			for i := 0; i < N; i++ {
				if sol[i] != z.ans[i] && fixed[i] == 0 {
					diff = append(diff, i)
				}
			}
			if len(diff) == 0 {
				for i := 0; i < N; i++ {
					if z.ans[i] && fixed[i] == 0 {
						diff = append(diff, i)
					}
				}
			}
			i := diff[rand.Intn(len(diff))]
			if z.ans[i] {
				fixed[i] = 1
			} else {
				fixed[i] = 2
			}
		}
		if countPlot(n, z.vine, z.rows, z.cols, fixed, 2, nil) != 1 {
			continue
		}
		g := 0
		for i, f := range fixed {
			if f != 0 {
				z.given[i] = true
				z.mark[i] = f
				g++
			}
		}
		if g > []int{3, 4, 5}[save.Diff] {
			continue
		}
		return z
	}
}

func (z *Plot) Rules() string {
	return "Plant the pumpkins for the pick-your-own patch.\nEvery vine gets exactly one pumpkin of its own, right beside it: above, below, left or right. No two pumpkins may touch, not even corner to corner. The numbers along the edges say how many pumpkins go in each row and column.\nClick a square to plant a pumpkin, click again to lay straw where you're sure none goes, and once more to clear it. Right-click lays straw."
}
func (z *Plot) sz() float64 { return math.Min(70, 680/float64(z.n)) }
func (z *Plot) org() (float64, float64) {
	s := z.sz()
	return W/2 - s*float64(z.n)/2 + 30, 540 - s*float64(z.n)/2 + 20
}
func (z *Plot) cellAt(x, y float64) int {
	ox, oy := z.org()
	s := z.sz()
	cx, cy := int(math.Floor((x-ox)/s)), int(math.Floor((y-oy)/s))
	if cx < 0 || cy < 0 || cx >= z.n || cy >= z.n {
		return -1
	}
	return cy*z.n + cx
}
func (z *Plot) Update() {
	if !in.Down && !in.RDown || in.used {
		return
	}
	i := z.cellAt(in.X, in.Y)
	if i < 0 || z.vine[i] || z.given[i] {
		return
	}
	in.used = true
	if in.RDown {
		if z.mark[i] == 2 {
			z.mark[i] = 0
		} else {
			z.mark[i] = 2
		}
	} else {
		z.mark[i] = (z.mark[i] + 1) % 3
	}
	sfx([]string{"click", "place", "step"}[z.mark[i]])
}
func (z *Plot) count(row bool, k int) int {
	c := 0
	for j := 0; j < z.n; j++ {
		i := k*z.n + j
		if !row {
			i = j*z.n + k
		}
		if z.mark[i] == 1 {
			c++
		}
	}
	return c
}
func (z *Plot) Draw(dst *ebiten.Image) {
	s := z.sz()
	ox, oy := z.org()
	b := Rect{ox - s - 30, oy - s - 30, s*float64(z.n) + s + 60, s*float64(z.n) + s + 60}
	board(dst, b)
	for i := 0; i < z.n*z.n; i++ {
		x, y := ox+float64(i%z.n)*s, oy+float64(i/z.n)*s
		c := rgba(108, 86, 52, 1)
		if (i%z.n+i/z.n)%2 == 0 {
			c = rgba(118, 94, 58, 1)
		}
		Fill(dst, Rect{x + 1, y + 1, s - 2, s - 2}, c)
		cx, cy := x+s/2, y+s/2
		switch {
		case z.vine[i]:
			sp(dst, "vine", cx, cy, s*.95, 1)
		case z.mark[i] == 1:
			sp(dst, "pumpkin_s", cx, cy, s*.9, 1)
		case z.mark[i] == 2:
			for k := -1; k <= 1; k++ {
				Line(dst, cx-s*.25, cy+float64(k)*s*.12-s*.05, cx+s*.25, cy+float64(k)*s*.12+s*.05, 3, rgba(222, 190, 110, 1))
			}
		}
		if z.given[i] {
			Box(dst, Rect{x + 3, y + 3, s - 6, s - 6}, 2, fade(cGold, .7))
		}
		if hover(Rect{x, y, s, s}) && !z.vine[i] && !z.given[i] {
			Box(dst, Rect{x + 1, y + 1, s - 2, s - 2}, 3, fade(cCream, .7))
		}
	}
	for k := 0; k < z.n; k++ {
		for _, row := range []bool{true, false} {
			want, have := z.rows[k], z.count(true, k)
			x, y := ox-s*.5, oy+(float64(k)+.5)*s
			if !row {
				want, have = z.cols[k], z.count(false, k)
				x, y = ox+(float64(k)+.5)*s, oy-s*.5
			}
			c := cCream
			if have == want {
				c = rgba(150, 214, 120, 1)
			} else if have > want {
				c = rgba(240, 110, 90, 1)
			}
			Text(dst, itoa(want), Bold, s*.5, x, y, c, Center)
		}
	}
}
func (z *Plot) Solved() bool {
	for i := range z.ans {
		if z.ans[i] != (z.mark[i] == 1) {
			return false
		}
	}
	return true
}
func (z *Plot) Solve() {
	for i := range z.ans {
		if z.ans[i] {
			z.mark[i] = 1
		} else if !z.vine[i] {
			z.mark[i] = 2
		}
	}
}

// ================================================================ 3. The Seed Drawers
// A 6 x 6 cabinet: every row, column and block of six holds one of each seed.
type Seeds struct {
	g, ans []int // 0 empty, 1..6 seeds
	given  []bool
	pick   int
}

var seedNames = []string{"Pumpkin seed", "Sunflower seed", "Corn kernel", "Bean", "Pea", "Acorn"}

func seedsCount(g []int, max int) int {
	found := 0
	var rec func() bool
	rec = func() bool {
		best, bn := -1, 7
		for i := 0; i < 36; i++ {
			if g[i] != 0 {
				continue
			}
			n := 0
			for v := 1; v <= 6; v++ {
				if seedOK(g, i, v) {
					n++
				}
			}
			if n < bn {
				best, bn = i, n
			}
		}
		if best < 0 {
			found++
			return found >= max
		}
		for v := 1; v <= 6; v++ {
			if seedOK(g, best, v) {
				g[best] = v
				if rec() {
					g[best] = 0
					return true
				}
				g[best] = 0
			}
		}
		return false
	}
	rec()
	return found
}

func seedOK(g []int, i, v int) bool {
	x, y := i%6, i/6
	bx, by := x/3*3, y/2*2
	for k := 0; k < 6; k++ {
		if g[y*6+k] == v || g[k*6+x] == v {
			return false
		}
	}
	for yy := by; yy < by+2; yy++ {
		for xx := bx; xx < bx+3; xx++ {
			if g[yy*6+xx] == v {
				return false
			}
		}
	}
	return true
}

func newSeeds() *Seeds {
	// a full cabinet, shuffled by rows, columns and seed kinds
	base := make([]int, 36)
	for y := 0; y < 6; y++ {
		for x := 0; x < 6; x++ {
			base[y*6+x] = (x+(y%2)*3+(y/2))%6 + 1
		}
	}
	perm := rand.Perm(6)
	for i := range base {
		base[i] = perm[base[i]-1] + 1
	}
	shuffle := func(f func(a, b int)) {
		for k := 0; k < 30; k++ {
			f(rand.Intn(6), rand.Intn(6))
		}
	}
	shuffle(func(a, b int) { // swap two rows in the same band
		if a/2 == b/2 {
			for x := 0; x < 6; x++ {
				base[a*6+x], base[b*6+x] = base[b*6+x], base[a*6+x]
			}
		}
	})
	shuffle(func(a, b int) { // swap two columns in the same stack
		if a/3 == b/3 {
			for y := 0; y < 6; y++ {
				base[y*6+a], base[y*6+b] = base[y*6+b], base[y*6+a]
			}
		}
	})
	z := &Seeds{ans: base, g: append([]int{}, base...), given: make([]bool, 36), pick: 1}
	target := []int{18, 13, 10}[save.Diff]
	left := 36
	for _, i := range rand.Perm(36) {
		if left <= target {
			break
		}
		v := z.g[i]
		z.g[i] = 0
		if seedsCount(append([]int{}, z.g...), 2) != 1 {
			z.g[i] = v
			continue
		}
		left--
	}
	for i, v := range z.g {
		z.given[i] = v != 0
	}
	return z
}

func (z *Seeds) Rules() string {
	return "Ike's seed cabinet only opens when it's in order.\nEvery row, every column and every block of six drawers must hold one of each of the six seeds. The drawers with brass plates are already right.\nChoose a seed on the right, then click drawers to fill them. Right-click empties a drawer."
}
func (z *Seeds) cellR(i int) Rect {
	s := 104.0
	x0, y0 := W/2-3*s-150, 540-3*s
	gx, gy := float64(i%6), float64(i/6)
	return Rect{x0 + gx*s + math.Floor(gx/3)*14, y0 + gy*s + math.Floor(gy/2)*14, s - 6, s - 6}
}
func (z *Seeds) palR(v int) Rect { return Rect{W/2 + 300, 210 + float64(v-1)*106, 380, 94} }
func (z *Seeds) Update() {
	for v := 1; v <= 6; v++ {
		if click(z.palR(v)) {
			z.pick = v
			sfx("click")
		}
	}
	for i := 0; i < 36; i++ {
		if z.given[i] {
			continue
		}
		r := z.cellR(i)
		if click(r) {
			if z.g[i] == z.pick {
				z.g[i] = 0
			} else {
				z.g[i] = z.pick
			}
			sfx("place")
		}
		if in.RDown && !in.used && r.Has(in.X, in.Y) {
			in.used = true
			z.g[i] = 0
			sfx("click")
		}
	}
}
func (z *Seeds) clash(i int) bool {
	v := z.g[i]
	if v == 0 {
		return false
	}
	z.g[i] = 0
	ok := seedOK(z.g, i, v)
	z.g[i] = v
	return !ok
}
func (z *Seeds) Draw(dst *ebiten.Image) {
	a, b := z.cellR(0), z.cellR(35)
	board(dst, Rect{a.X - 34, a.Y - 34, b.X + b.W - a.X + 68, b.Y + b.H - a.Y + 68})
	for i := 0; i < 36; i++ {
		r := z.cellR(i)
		Round(dst, r, 8, rgba(146, 98, 56, 1))
		RoundLine(dst, r, 8, 3, rgba(96, 60, 32, 1))
		if z.given[i] {
			Round(dst, Rect{r.CX() - 26, r.Y + r.H - 22, 52, 14}, 4, cGold)
		} else {
			Circle(dst, r.CX(), r.Y+r.H-15, 6, rgba(200, 160, 80, 1))
		}
		if z.g[i] > 0 {
			sp(dst, "seed_"+itoa(z.g[i]-1), r.CX(), r.CY()-6, r.W*1.05, 1)
		}
		if z.clash(i) {
			RoundLine(dst, r.In(-3), 10, 4, fade(rgba(240, 90, 70, 1), .9))
		} else if hover(r) && !z.given[i] {
			RoundLine(dst, r.In(-3), 10, 3, fade(cCream, .8))
		}
	}
	for v := 1; v <= 6; v++ {
		r := z.palR(v)
		c := rgba(58, 38, 22, .88)
		if v == z.pick {
			c = rgba(132, 92, 40, .95)
		}
		Round(dst, r, 16, c)
		if v == z.pick || hover(r) {
			RoundLine(dst, r, 16, 3, cGold)
		}
		sp(dst, "seed_"+itoa(v-1), r.X+52, r.CY(), 100, 1)
		Text(dst, seedNames[v-1], Body, 30, r.X+108, r.CY(), cCream, Left)
	}
}
func (z *Seeds) Solved() bool {
	for i := range z.g {
		if z.g[i] != z.ans[i] {
			return false
		}
	}
	return true
}
func (z *Seeds) Solve() { copy(z.g, z.ans) }

// ================================================================ 4. The Measuring Pitchers
// Measure an exact amount of cider into the crock with unmarked pitchers.
type Pitchers struct {
	rounds [][]int // capacities..., target
	round  int
	cap    []int
	have   []int
	crock  int
	want   int
	sel    int // -1 none, 0 barrel, 1.. pitchers
	pours  int
	answer [][2]int
	shown  float64
	spill  float64
}

type jugState struct {
	h     []int
	crock int
}

// jugBFS finds the fewest pours; moves are (from, to) with 0 = barrel and len(cap)+1 = crock.
func jugBFS(cap []int, want int) [][2]int {
	n := len(cap)
	key := func(h []int, c int) string { return fmt.Sprint(h, c) }
	type node struct {
		h    []int
		c    int
		path [][2]int
	}
	start := node{make([]int, n), 0, nil}
	seen := map[string]bool{key(start.h, 0): true}
	q := []node{start}
	for len(q) > 0 {
		s := q[0]
		q = q[1:]
		if s.c == want {
			return s.path
		}
		for a := 0; a <= n; a++ {
			for b := 1; b <= n+1; b++ {
				if a == b {
					continue
				}
				h, c, ok := jugPour(cap, s.h, s.c, want, a, b)
				if !ok {
					continue
				}
				k := key(h, c)
				if seen[k] {
					continue
				}
				seen[k] = true
				q = append(q, node{h, c, append(append([][2]int{}, s.path...), [2]int{a, b})})
			}
		}
		// emptying a pitcher back into the barrel
		for a := 1; a <= n; a++ {
			if s.h[a-1] == 0 {
				continue
			}
			h := append([]int{}, s.h...)
			h[a-1] = 0
			k := key(h, s.c)
			if !seen[k] {
				seen[k] = true
				q = append(q, node{h, s.c, append(append([][2]int{}, s.path...), [2]int{a, 0})})
			}
		}
	}
	return nil
}

// jugPour pours from a to b (0 barrel, 1..n pitchers, n+1 crock).
func jugPour(cap, h0 []int, c, want, a, b int) ([]int, int, bool) {
	n := len(cap)
	h := append([]int{}, h0...)
	switch {
	case a == 0 && b >= 1 && b <= n: // fill from the barrel
		if h[b-1] == cap[b-1] {
			return nil, 0, false
		}
		h[b-1] = cap[b-1]
	case a >= 1 && a <= n && b == 0: // back into the barrel
		if h[a-1] == 0 {
			return nil, 0, false
		}
		h[a-1] = 0
	case a >= 1 && a <= n && b >= 1 && b <= n:
		m := min(h[a-1], cap[b-1]-h[b-1])
		if m == 0 {
			return nil, 0, false
		}
		h[a-1] -= m
		h[b-1] += m
	case a >= 1 && a <= n && b == n+1: // into the crock: all of it, and never too much
		if h[a-1] == 0 || c+h[a-1] > want {
			return nil, 0, false
		}
		c += h[a-1]
		h[a-1] = 0
	default:
		return nil, 0, false
	}
	return h, c, true
}

func newPitchers() *Pitchers {
	z := &Pitchers{sel: -1}
	nr := []int{2, 3, 3}[save.Diff]
	lo := []int{4, 7, 11}[save.Diff]
	hi := []int{8, 13, 24}[save.Diff]
	np := 2
	for len(z.rounds) < nr {
		cap := make([]int, np)
		for i := range cap {
			cap[i] = 2 + rand.Intn([]int{6, 9, 12}[save.Diff])
		}
		sort.Ints(cap)
		dup := false
		for i := 1; i < np; i++ {
			if cap[i] == cap[i-1] {
				dup = true
			}
		}
		want := 1 + rand.Intn(cap[np-1]+2)
		if len(z.rounds) == 0 {
			want = 4 // June's four cups
		}
		if dup || want == cap[0] || want == cap[np-1] {
			continue
		}
		p := jugBFS(cap, want)
		if p == nil || len(p) < lo || len(p) > hi {
			continue
		}
		z.rounds = append(z.rounds, append(append([]int{}, cap...), want))
	}
	z.begin(0)
	return z
}

func (z *Pitchers) begin(r int) {
	z.round = r
	k := z.rounds[r]
	z.cap, z.want = append([]int{}, k[:len(k)-1]...), k[len(k)-1]
	z.have, z.crock, z.pours, z.sel = make([]int, len(z.cap)), 0, 0, -1
	z.answer = jugBFS(z.cap, z.want)
	z.shown = 0
}

func (z *Pitchers) Rules() string {
	return "June measured with pitchers, never cups.\nNone of the pitchers is marked: all you know is how many cups each one holds when it's full. Click one thing and then another to pour from the first into the second. Pouring from the barrel fills a pitcher to the brim; pouring a pitcher back into the barrel empties it. Pouring one pitcher into another goes until one is empty or the other is full.\nWhatever goes into the crock goes in all at once, and the crock must end up with exactly the right amount, so it can't take a pour that would be too much."
}

// spots: 0 barrel, 1..n pitchers, n+1 crock
func (z *Pitchers) spot(i int) Rect {
	n := len(z.cap)
	if i == 0 {
		return Rect{W/2 - 760, 380, 300, 420}
	}
	if i == n+1 {
		return Rect{W/2 + 470, 470, 290, 330}
	}
	gap := 880.0 / float64(n)
	return Rect{W/2 - 430 + float64(i-1)*gap + (gap-240)/2, 330, 240, 470}
}

func (z *Pitchers) Update() {
	z.spill = math.Max(0, z.spill-.04)
	if z.crock == z.want {
		z.shown++
		if z.shown > 60 && z.round < len(z.rounds)-1 {
			z.begin(z.round + 1)
		}
		return
	}
	n := len(z.cap)
	for i := 0; i <= n+1; i++ {
		if !click(z.spot(i)) {
			continue
		}
		if z.sel < 0 {
			if i == n+1 {
				sfx("no")
				continue
			}
			z.sel = i
			sfx("click")
			continue
		}
		if z.sel == i {
			z.sel = -1
			continue
		}
		h, c, ok := jugPour(z.cap, z.have, z.crock, z.want, z.sel, i)
		if ok {
			z.have, z.crock = h, c
			z.pours++
			sfx("pour")
		} else {
			z.spill = 1
			sfx("no")
		}
		z.sel = -1
	}
	if z.pours > 0 && click(overRect) {
		z.begin(z.round)
		sfx("pickup")
	}
}

func (z *Pitchers) jug(dst *ebiten.Image, r Rect, cap, have int, sel bool, label string) {
	// a glass pitcher: body, handle, cider level and its size on the side
	b := Rect{r.X + 20, r.Y + 70, r.W - 70, r.H - 90}
	Round(dst, Rect{b.X + 8, b.Y + 12, b.W, b.H}, 30, rgba(20, 12, 6, .35))
	Round(dst, b, 30, rgba(230, 236, 240, .18))
	if have > 0 {
		h := b.H * float64(have) / float64(cap) * .92
		Round(dst, Rect{b.X + 6, b.Y + b.H - h - 6, b.W - 12, h}, 24, rgba(214, 140, 40, .92))
		Fill(dst, Rect{b.X + 10, b.Y + b.H - h - 6, b.W - 20, 6}, rgba(250, 210, 120, .8))
	}
	RoundLine(dst, b, 30, 5, rgba(236, 240, 244, .85))
	// the handle on the right, and a little spout at the top left
	hx, hy0, hy1 := b.X+b.W, b.Y+b.H*.2, b.Y+b.H*.62
	hc := rgba(236, 240, 244, .8)
	Line(dst, hx-2, hy0, hx+34, hy0+10, 9, hc)
	Line(dst, hx+34, hy0+10, hx+40, hy1-14, 9, hc)
	Line(dst, hx+40, hy1-14, hx-2, hy1, 9, hc)
	Line(dst, b.X+10, b.Y+8, b.X-16, b.Y-10, 7, hc)
	Line(dst, b.X+b.W*.15, b.Y+20, b.X+b.W*.15, b.Y+b.H-30, 4, rgba(255, 255, 255, .35))
	if sel {
		RoundLine(dst, r.In(-6), 24, 4, cGold)
	} else if hover(r) {
		RoundLine(dst, r.In(-6), 24, 3, fade(cCream, .6))
	}
	TextS(dst, label, Bold, 34, b.CX(), r.Y+36, cCream, Center)
	TextS(dst, itoa(have)+" in it", Italic, 26, b.CX(), r.Y+r.H+18, fade(cCream, .85), Center)
}

func (z *Pitchers) Draw(dst *ebiten.Image) {
	board(dst, Rect{W/2 - 820, 200, 1640, 700})
	n := len(z.cap)
	br := z.spot(0)
	sp(dst, "barrel_s", br.CX(), br.CY()+30, 300, 1)
	TextS(dst, "Cider barrel", Bold, 32, br.CX(), br.Y+16, cCream, Center)
	if z.sel == 0 {
		RoundLine(dst, br.In(-6), 24, 4, cGold)
	} else if hover(br) {
		RoundLine(dst, br.In(-6), 24, 3, fade(cCream, .6))
	}
	for i := 1; i <= n; i++ {
		z.jug(dst, z.spot(i), z.cap[i-1], z.have[i-1], z.sel == i, itoa(z.cap[i-1])+" cups")
	}
	cr := z.spot(n + 1)
	sp(dst, "crock", cr.CX(), cr.CY()+40, 280, 1)
	TextS(dst, "The crock", Bold, 32, cr.CX(), cr.Y+16, cCream, Center)
	TextS(dst, itoa(z.crock)+" of "+itoa(z.want)+" cups", Bold, 34, cr.CX(), cr.Y+cr.H+20, cGold, Center)
	if z.spill > 0 {
		RoundLine(dst, cr.In(-6), 24, 5, fade(cRed, z.spill))
	}
	if hover(cr) && z.sel > 0 {
		RoundLine(dst, cr.In(-6), 24, 3, fade(cCream, .6))
	}
	TextS(dst, "Recipe "+itoa(z.round+1)+" of "+itoa(len(z.rounds))+":  exactly "+itoa(z.want)+" cups in the crock", Italic, 34, W/2, 160, cCream, Center)
	TextS(dst, itoa(z.pours)+" pours  ·  it can be done in "+itoa(len(z.answer)), Italic, 26, W/2, 868, fade(cCream, .8), Center)
	smallBtn(dst, overRect, "Start Over", z.pours == 0)
}
func (z *Pitchers) Solved() bool { return z.round == len(z.rounds)-1 && z.crock == z.want }
func (z *Pitchers) Solve() {
	z.begin(len(z.rounds) - 1)
	for _, m := range z.answer {
		z.have, z.crock, _ = jugPour(z.cap, z.have, z.crock, z.want, m[0], m[1])
	}
}

// ================================================================ 5. The Harvest Quilt
// Squares of four triangles; every edge must match the edge of the square beside it, and the plain cream edges
// go around the outside.
type Quilt struct {
	n     int
	spin  bool
	piece [][4]int // edges N E S W, 0 = border
	at    []int    // piece in each spot
	rot   []int    // quarter turns
	held  int
	ans   []int
	arot  []int
	moves int
}

var quiltCol = []color4{{.93, .89, .78}, {.66, .16, .12}, {.85, .53, .17}, {.89, .69, .18}, {.36, .48, .18}, {.48, .29, .13}, {.17, .24, .38}, {.55, .2, .33}}

type color4 struct{ r, g, b float64 }

func (c color4) c(k float64) color.RGBA {
	return rgba(uint8(math.Min(255, c.r*255*k)), uint8(math.Min(255, c.g*255*k)), uint8(math.Min(255, c.b*255*k)), 1)
}

// poly fills a small convex polygon given in page units.
func poly(dst *ebiten.Image, pts [][2]float64, c color.RGBA) {
	vs := make([]ebiten.Vertex, len(pts))
	for i, p := range pts {
		vs[i] = ebiten.Vertex{DstX: px(p[0]), DstY: py(p[1])}
	}
	var is []uint16
	for i := 1; i+1 < len(pts); i++ {
		is = append(is, 0, uint16(i), uint16(i+1))
	}
	tri(dst, vs, is, c)
}

func (z *Quilt) edge(spot, side int) int { return z.piece[z.at[spot]][(side-z.rot[spot]+4)%4] }

func quiltCount(n int, piece [][4]int, spin bool, max int) int {
	used := make([]bool, len(piece))
	at, rot := make([]int, n*n), make([]int, n*n)
	found := 0
	e := func(s, side int) int { return piece[at[s]][(side-rot[s]+4)%4] }
	var rec func(s int)
	rec = func(s int) {
		if found >= max {
			return
		}
		if s == n*n {
			found++
			return
		}
		x, y := s%n, s/n
		for p := range piece {
			if used[p] {
				continue
			}
			for r := 0; r < 4; r++ {
				if !spin && r > 0 {
					break
				}
				at[s], rot[s] = p, r
				ok := true
				if y == 0 {
					ok = ok && e(s, 0) == 0
				} else {
					ok = ok && e(s, 0) != 0 && e(s, 0) == e(s-n, 2)
				}
				if x == 0 {
					ok = ok && e(s, 3) == 0
				} else {
					ok = ok && e(s, 3) != 0 && e(s, 3) == e(s-1, 1)
				}
				if x == n-1 {
					ok = ok && e(s, 1) == 0
				} else {
					ok = ok && e(s, 1) != 0
				}
				if y == n-1 {
					ok = ok && e(s, 2) == 0
				} else {
					ok = ok && e(s, 2) != 0
				}
				if ok {
					used[p] = true
					rec(s + 1)
					used[p] = false
				}
			}
		}
	}
	rec(0)
	return found
}

// quiltUnique: one answer, or with turning allowed, the four quarter-turns of one answer (the whole quilt turned).
func quiltUnique(n int, piece [][4]int, spin bool) bool {
	if !spin {
		return quiltCount(n, piece, false, 2) == 1
	}
	return quiltCount(n, piece, true, 5) == 4
}

func newQuilt() *Quilt {
	n := []int{3, 4, 5}[save.Diff]
	spin := save.Diff > 0
	ncol := []int{5, 6, 7}[save.Diff]
	for {
		h := make([]int, n*(n-1)) // edges between rows
		v := make([]int, (n-1)*n) // edges between columns
		for i := range h {
			h[i] = 1 + rand.Intn(ncol)
		}
		for i := range v {
			v[i] = 1 + rand.Intn(ncol)
		}
		piece := make([][4]int, n*n)
		for y := 0; y < n; y++ {
			for x := 0; x < n; x++ {
				var p [4]int
				if y > 0 {
					p[0] = h[(y-1)*n+x]
				}
				if x < n-1 {
					p[1] = v[y*(n-1)+x]
				}
				if y < n-1 {
					p[2] = h[y*n+x]
				}
				if x > 0 {
					p[3] = v[y*(n-1)+x-1]
				}
				piece[y*n+x] = p
			}
		}
		if !quiltUnique(n, piece, spin) {
			continue
		}
		z := &Quilt{n: n, spin: spin, piece: piece, held: -1, at: rand.Perm(n * n), rot: make([]int, n*n)}
		z.ans = make([]int, n*n)
		for i := range z.ans {
			z.ans[i] = i
		}
		z.arot = make([]int, n*n)
		if spin {
			for i := range z.rot {
				z.rot[i] = rand.Intn(4)
			}
		}
		if !z.Solved() {
			return z
		}
	}
}

func (z *Quilt) Rules() string {
	s := "Clara's quilt, cut back into squares.\nEvery edge of a square must match the edge of the square beside it, color for color, and the plain cream edges go around the outside. Click a square to pick it up, then click another to swap them."
	if z.spin {
		s += " Right-click a square, or click the one you're holding, to turn it."
	}
	return s
}
func (z *Quilt) sz() float64 { return math.Min(170, 760/float64(z.n)) }
func (z *Quilt) spotR(i int) Rect {
	s := z.sz()
	x0, y0 := W/2-s*float64(z.n)/2, 540-s*float64(z.n)/2+10
	return Rect{x0 + float64(i%z.n)*s, y0 + float64(i/z.n)*s, s, s}
}
func (z *Quilt) Update() {
	for i := range z.at {
		r := z.spotR(i)
		if z.spin && in.RDown && !in.used && r.Has(in.X, in.Y) {
			in.used = true
			z.rot[i] = (z.rot[i] + 1) % 4
			z.moves++
			sfx("place")
			continue
		}
		if !click(r) {
			continue
		}
		switch {
		case z.held < 0:
			z.held = i
			sfx("pickup")
		case z.held == i:
			if z.spin {
				z.rot[i] = (z.rot[i] + 1) % 4
				z.moves++
				sfx("place")
			} else {
				z.held = -1
			}
		default:
			z.at[i], z.at[z.held] = z.at[z.held], z.at[i]
			z.rot[i], z.rot[z.held] = z.rot[z.held], z.rot[i]
			z.held = -1
			z.moves++
			sfx("place")
		}
	}
	if click(Rect{0, 0, W, 900}) && z.held >= 0 {
		z.held = -1
	}
}
func (z *Quilt) square(dst *ebiten.Image, r Rect, e [4]int, a float64) {
	cx, cy := r.CX(), r.CY()
	c := [4][2]float64{{r.X, r.Y}, {r.X + r.W, r.Y}, {r.X + r.W, r.Y + r.H}, {r.X, r.Y + r.H}}
	for s := 0; s < 4; s++ {
		p0, p1 := c[s], c[(s+1)%4]
		col := quiltCol[e[s]]
		poly(dst, [][2]float64{{cx, cy}, p0, p1}, fade(col.c(1), a))
		// a little pattern so colors are easy to tell apart: dots, stripes or crosses by color
		mx, my := (p0[0]+p1[0]+cx)/3, (p0[1]+p1[1]+cy)/3
		k := e[s] % 4
		dc := fade(col.c(.7), .9*a)
		switch k {
		case 1:
			Circle(dst, mx, my, r.W*.04, dc)
		case 2:
			Line(dst, mx-r.W*.06, my-r.W*.06, mx+r.W*.06, my+r.W*.06, 3, dc)
		case 3:
			Line(dst, mx-r.W*.06, my, mx+r.W*.06, my, 3, dc)
			Line(dst, mx, my-r.W*.06, mx, my+r.W*.06, 3, dc)
		}
	}
	for s := 0; s < 4; s++ {
		p0 := c[s]
		Line(dst, cx, cy, p0[0], p0[1], 2, rgba(250, 240, 220, .5*a))
	}
	Box(dst, r.In(5), 2, rgba(250, 240, 220, .45*a))
}
func (z *Quilt) Draw(dst *ebiten.Image) {
	a, b := z.spotR(0), z.spotR(z.n*z.n-1)
	board(dst, Rect{a.X - 40, a.Y - 40, b.X + b.W - a.X + 80, b.Y + b.H - a.Y + 80})
	for i := range z.at {
		r := z.spotR(i)
		var e [4]int
		for s := 0; s < 4; s++ {
			e[s] = z.edge(i, s)
		}
		if i == z.held {
			r = Rect{r.X - 8, r.Y - 14, r.W + 16, r.H + 16}
		}
		z.square(dst, r.In(2), e, 1)
		if i == z.held {
			RoundLine(dst, r, 6, 5, cGold)
		} else if hover(r) {
			Box(dst, r.In(1), 3, fade(cCream, .8))
		}
	}
	// mark matching seams
	for i := range z.at {
		x, y := i%z.n, i/z.n
		r := z.spotR(i)
		if x < z.n-1 && z.edge(i, 1) == z.edge(i+1, 3) {
			Line(dst, r.X+r.W, r.Y+r.H*.3, r.X+r.W, r.Y+r.H*.7, 4, rgba(250, 236, 200, .9))
		}
		if y < z.n-1 && z.edge(i, 2) == z.edge(i+z.n, 0) {
			Line(dst, r.X+r.W*.3, r.Y+r.H, r.X+r.W*.7, r.Y+r.H, 4, rgba(250, 236, 200, .9))
		}
	}
	note(dst, W-210, []string{itoa(z.moves), "moves"})
}
func (z *Quilt) Solved() bool {
	n := z.n
	for i := range z.at {
		x, y := i%n, i/n
		for s, ok := range [4]bool{y == 0, x == n-1, y == n-1, x == 0} {
			if ok != (z.edge(i, s) == 0) {
				return false
			}
		}
		if x < n-1 && z.edge(i, 1) != z.edge(i+1, 3) {
			return false
		}
		if y < n-1 && z.edge(i, 2) != z.edge(i+n, 0) {
			return false
		}
	}
	return true
}
func (z *Quilt) Solve() { copy(z.at, z.ans); copy(z.rot, z.arot) }

// ================================================================ 6. Hayride Roads
// Join the stops with paths of hay. Each stop's number is how many paths leave it; paths run straight, never cross,
// and two stops can share at most two paths. Every stop must be reachable from every other.
type isle struct {
	x, y, n int
}
type Hayride struct {
	g      int
	is     []isle
	br     map[[2]int]int // bridges between island pairs (low index first)
	ans    map[[2]int]int
	drag   int
	bad    float64
}

func pairKey(a, b int) [2]int {
	if a > b {
		a, b = b, a
	}
	return [2]int{a, b}
}

// between lists the grid squares strictly between two islands in a line.
func between(a, b isle) []cell {
	var out []cell
	dx, dy := sign(b.x-a.x), sign(b.y-a.y)
	for x, y := a.x+dx, a.y+dy; x != b.x || y != b.y; x, y = x+dx, y+dy {
		out = append(out, cell{x, y})
	}
	return out
}

func (z *Hayride) islandAt(x, y int) int {
	for i, s := range z.is {
		if s.x == x && s.y == y {
			return i
		}
	}
	return -1
}

// crosses says whether a path from a to b would cross a path in the map m.
func (z *Hayride) crosses(m map[[2]int]int, a, b int) bool {
	A, B := z.is[a], z.is[b]
	for k, v := range m {
		if v == 0 || k == pairKey(a, b) {
			continue
		}
		C, D := z.is[k[0]], z.is[k[1]]
		if (A.y == B.y) == (C.y == D.y) {
			continue
		}
		var h0, h1, v0, v1 isle
		if A.y == B.y {
			h0, h1, v0, v1 = A, B, C, D
		} else {
			h0, h1, v0, v1 = C, D, A, B
		}
		x0, x1 := min(h0.x, h1.x), max(h0.x, h1.x)
		y0, y1 := min(v0.y, v1.y), max(v0.y, v1.y)
		if v0.x > x0 && v0.x < x1 && h0.y > y0 && h0.y < y1 {
			return true
		}
	}
	return false
}

func newHayride() *Hayride {
	g := []int{7, 9, 11}[save.Diff]
	want := []int{9, 14, 21}[save.Diff]
	for {
		z := &Hayride{g: g, br: map[[2]int]int{}, ans: map[[2]int]int{}, drag: -1}
		z.is = append(z.is, isle{rand.Intn(g), rand.Intn(g), 0})
		occupied := func(c cell) bool {
			if z.islandAt(c.x, c.y) >= 0 {
				return true
			}
			for k := range z.ans {
				for _, q := range between(z.is[k[0]], z.is[k[1]]) {
					if q == c {
						return true
					}
				}
			}
			return false
		}
		for tries := 0; len(z.is) < want && tries < 4000; tries++ {
			a := rand.Intn(len(z.is))
			d := dirs[rand.Intn(4)]
			L := 2 + rand.Intn(g/2)
			nx, ny := z.is[a].x+d[0]*L, z.is[a].y+d[1]*L
			if nx < 0 || ny < 0 || nx >= g || ny >= g || occupied(cell{nx, ny}) {
				continue
			}
			ok := true
			for k := 1; k < L; k++ {
				if occupied(cell{z.is[a].x + d[0]*k, z.is[a].y + d[1]*k}) {
					ok = false
				}
			}
			for _, q := range dirs {
				if z.islandAt(nx+q[0], ny+q[1]) >= 0 {
					ok = false
				}
			}
			if !ok {
				continue
			}
			z.is = append(z.is, isle{nx, ny, 0})
			b := len(z.is) - 1
			if z.crosses(z.ans, a, b) {
				z.is = z.is[:b]
				continue
			}
			z.ans[pairKey(a, b)] = 1 + rand.Intn(2)
		}
		if len(z.is) < want {
			continue
		}
		// a few extra paths between stops that can already see each other
		for a := range z.is {
			for b := range z.is {
				if a >= b || z.ans[pairKey(a, b)] > 0 || !z.sees(a, b) || rand.Float64() > .35 {
					continue
				}
				if !z.crosses(z.ans, a, b) && !z.blocked(z.ans, a, b) {
					z.ans[pairKey(a, b)] = 1 + rand.Intn(2)
				}
			}
		}
		for k, v := range z.ans {
			z.is[k[0]].n += v
			z.is[k[1]].n += v
		}
		return z
	}
}

// sees: two islands in a line with nothing between them.
func (z *Hayride) sees(a, b int) bool {
	A, B := z.is[a], z.is[b]
	if (A.x != B.x) == (A.y != B.y) {
		return false
	}
	for _, c := range between(A, B) {
		if z.islandAt(c.x, c.y) >= 0 {
			return false
		}
	}
	return true
}

// blocked: a path from a to b would run over the end of another path (an island in the way is caught by sees).
func (z *Hayride) blocked(m map[[2]int]int, a, b int) bool { return false }

func (z *Hayride) Rules() string {
	return "Lay hay so the wagons can get down to the maze.\nThe number on each stop is how many paths of hay leave it. Paths run in straight lines across or down, never cross each other, and any two stops can share one path or two. In the end every stop must be joined to every other.\nDrag from one stop to another to lay a path; do it again for a second path, and once more to take them both up."
}
func (z *Hayride) sz() float64 { return math.Min(96, 760/float64(z.g)) }
func (z *Hayride) pos(i int) (float64, float64) {
	s := z.sz()
	return W/2 - s*float64(z.g)/2 + (float64(z.is[i].x)+.5)*s, 540 - s*float64(z.g)/2 + (float64(z.is[i].y)+.5)*s + 10
}
func (z *Hayride) under(x, y float64) int {
	s := z.sz()
	for i := range z.is {
		a, b := z.pos(i)
		if math.Hypot(x-a, y-b) < s*.48 {
			return i
		}
	}
	return -1
}
func (z *Hayride) degree(i int) int {
	d := 0
	for k, v := range z.br {
		if k[0] == i || k[1] == i {
			d += v
		}
	}
	return d
}
func (z *Hayride) toggle(a, b int) bool {
	if a == b || !z.sees(a, b) {
		return false
	}
	k := pairKey(a, b)
	if z.br[k] == 0 && z.crosses(z.br, a, b) {
		return false
	}
	z.br[k] = (z.br[k] + 1) % 3
	if z.br[k] == 0 {
		delete(z.br, k)
	}
	return true
}
func (z *Hayride) Update() {
	z.bad = math.Max(0, z.bad-.05)
	if in.Down && !in.used {
		if i := z.under(in.X, in.Y); i >= 0 {
			in.used = true
			z.drag = i
		}
	}
	if in.Up && z.drag >= 0 {
		if j := z.under(in.X, in.Y); j >= 0 && j != z.drag {
			if z.toggle(z.drag, j) {
				sfx("place")
			} else {
				z.bad = 1
				sfx("no")
			}
		}
		z.drag = -1
	}
	if len(z.br) > 0 && click(overRect) {
		z.br = map[[2]int]int{}
		sfx("pickup")
	}
}
func (z *Hayride) Draw(dst *ebiten.Image) {
	s := z.sz()
	x0, y0 := W/2-s*float64(z.g)/2, 540-s*float64(z.g)/2+10
	board(dst, Rect{x0 - 30, y0 - 30, s*float64(z.g) + 60, s*float64(z.g) + 60})
	Round(dst, Rect{x0, y0, s * float64(z.g), s * float64(z.g)}, 12, rgba(86, 104, 52, 1))
	for i := 0; i <= z.g; i++ {
		Line(dst, x0+float64(i)*s, y0, x0+float64(i)*s, y0+s*float64(z.g), 1, rgba(120, 140, 70, .35))
		Line(dst, x0, y0+float64(i)*s, x0+s*float64(z.g), y0+float64(i)*s, 1, rgba(120, 140, 70, .35))
	}
	for k, v := range z.br {
		ax, ay := z.pos(k[0])
		bx, by := z.pos(k[1])
		vertical := ax == bx
		for j := 0; j < v; j++ {
			off := 0.0
			if v == 2 {
				off = (float64(j) - .5) * s * .22
			}
			if vertical {
				Line(dst, ax+off, ay, bx+off, by, s*.14, rgba(214, 178, 96, 1))
				Line(dst, ax+off-s*.03, ay, bx+off-s*.03, by, 2, rgba(250, 220, 140, .8))
			} else {
				Line(dst, ax, ay+off, bx, by+off, s*.14, rgba(214, 178, 96, 1))
				Line(dst, ax, ay+off-s*.03, bx, by+off-s*.03, 2, rgba(250, 220, 140, .8))
			}
		}
	}
	if z.drag >= 0 {
		ax, ay := z.pos(z.drag)
		Line(dst, ax, ay, in.X, in.Y, 6, fade(cGold, .7))
	}
	for i, is := range z.is {
		x, y := z.pos(i)
		d := z.degree(i)
		c := rgba(150, 96, 52, 1)
		if d == is.n {
			c = rgba(92, 128, 64, 1)
		} else if d > is.n {
			c = rgba(170, 52, 40, 1)
		}
		Circle(dst, x+3, y+5, s*.42, rgba(20, 12, 6, .4))
		Circle(dst, x, y, s*.42, c)
		Ring(dst, x, y, s*.42, 4, rgba(244, 226, 180, 1))
		Text(dst, itoa(is.n), Bold, s*.5, x, y, cCream, Center)
		if i == z.under(in.X, in.Y) {
			Ring(dst, x, y, s*.5, 3, fade(cGold, .9))
		}
	}
	smallBtn(dst, overRect, "Start Over", len(z.br) == 0)
}
func (z *Hayride) Solved() bool {
	for i, is := range z.is {
		if z.degree(i) != is.n {
			return false
		}
	}
	// everything joined up
	seen := map[int]bool{0: true}
	q := []int{0}
	for len(q) > 0 {
		a := q[0]
		q = q[1:]
		for k, v := range z.br {
			if v == 0 {
				continue
			}
			for _, p := range [][2]int{{k[0], k[1]}, {k[1], k[0]}} {
				if p[0] == a && !seen[p[1]] {
					seen[p[1]] = true
					q = append(q, p[1])
				}
			}
		}
	}
	return len(seen) == len(z.is)
}
func (z *Hayride) Solve() {
	z.br = map[[2]int]int{}
	for k, v := range z.ans {
		z.br[k] = v
	}
}

// ================================================================ 7. Acorn Hop
// Peg solitaire on the stump: hop an acorn over its neighbour into an empty hole and take away the one you jumped.
// Finish with a single acorn in the middle.
type Acorns struct {
	hole   [49]bool // the 7 x 7 cross
	peg    [49]bool
	start  [49]bool
	sel    int
	hist   [][49]bool
	answer [][2]int
	moves  int
}

func crossHole(i int) bool {
	x, y := i%7, i/7
	return (x >= 2 && x <= 4) || (y >= 2 && y <= 4)
}

func newAcorns() *Acorns {
	z := &Acorns{sel: -1}
	for i := range z.hole {
		z.hole[i] = crossHole(i)
	}
	want := []int{9, 16, 24}[save.Diff]
	for {
		var p [49]bool
		p[24] = true
		var rev [][2]int
		cnt := 1
		for tries := 0; cnt < want && tries < 4000; tries++ {
			// undo a hop: an acorn at "to" hops backwards to "from", putting back the one in between
			var opts [][3]int
			for to := 0; to < 49; to++ {
				if !p[to] {
					continue
				}
				for _, d := range dirs {
					x, y := to%7+d[0], to/7+d[1]
					fx, fy := to%7+2*d[0], to/7+2*d[1]
					if fx < 0 || fy < 0 || fx > 6 || fy > 6 {
						continue
					}
					m, f := y*7+x, fy*7+fx
					if z.hole[m] && z.hole[f] && !p[m] && !p[f] {
						opts = append(opts, [3]int{to, m, f})
					}
				}
			}
			if len(opts) == 0 {
				break
			}
			o := opts[rand.Intn(len(opts))]
			p[o[0]], p[o[1]], p[o[2]] = false, true, true
			rev = append(rev, [2]int{o[2], o[0]})
			cnt++
		}
		if cnt < want {
			continue
		}
		z.peg, z.start = p, p
		for i := len(rev) - 1; i >= 0; i-- {
			z.answer = append(z.answer, rev[i])
		}
		return z
	}
}

func (z *Acorns) Rules() string {
	return "Acorn Hop, the game on the stump.\nClick an acorn, then click an empty hole two places away in a straight line, with another acorn in between. Your acorn hops over, and the one it jumped is taken off the board. Keep going until only one acorn is left, and it must end in the very middle.\nUndo takes back a hop. Think a few hops ahead: it's easy to strand an acorn in a corner."
}
func (z *Acorns) pos(i int) (float64, float64) {
	return W/2 + (float64(i%7)-3)*104, 540 + (float64(i/7)-3)*104 + 10
}
func (z *Acorns) hop(a, b int) bool {
	ax, ay, bx, by := a%7, a/7, b%7, b/7
	if !z.peg[a] || z.peg[b] || !z.hole[b] {
		return false
	}
	if !((ax == bx && abs(ay-by) == 2) || (ay == by && abs(ax-bx) == 2)) {
		return false
	}
	m := (a + b) / 2
	if !z.peg[m] {
		return false
	}
	z.peg[a], z.peg[m], z.peg[b] = false, false, true
	return true
}
func (z *Acorns) Update() {
	for i := 0; i < 49; i++ {
		if !z.hole[i] {
			continue
		}
		x, y := z.pos(i)
		if !click(Rect{x - 48, y - 48, 96, 96}) {
			continue
		}
		switch {
		case z.peg[i] && z.sel != i:
			z.sel = i
			sfx("pickup")
		case z.sel == i:
			z.sel = -1
		case z.sel >= 0:
			old := z.peg
			if z.hop(z.sel, i) {
				z.hist = append(z.hist, old)
				z.moves++
				z.sel = -1
				sfx("place")
			} else {
				sfx("no")
			}
		}
	}
	if len(z.hist) > 0 && click(undoRect) {
		z.peg = z.hist[len(z.hist)-1]
		z.hist = z.hist[:len(z.hist)-1]
		z.sel = -1
		sfx("pickup")
	}
	if z.moves > 0 && click(overRect) {
		z.peg, z.hist, z.sel, z.moves = z.start, nil, -1, 0
		sfx("pickup")
	}
}
func (z *Acorns) left() (n int) {
	for _, v := range z.peg {
		if v {
			n++
		}
	}
	return
}
func (z *Acorns) Draw(dst *ebiten.Image) {
	Circle(dst, W/2+10, 560, 420, rgba(20, 12, 6, .45))
	if im := art("stump"); im != nil {
		Spin(dst, im, W/2, 550, 860, 0, 1)
	} else {
		Circle(dst, W/2, 550, 420, rgba(150, 110, 70, 1))
		for r := 60.0; r < 420; r += 38 {
			Ring(dst, W/2, 550, r, 2, rgba(120, 84, 50, .6))
		}
	}
	for i := 0; i < 49; i++ {
		if !z.hole[i] {
			continue
		}
		x, y := z.pos(i)
		Circle(dst, x, y, 30, rgba(52, 32, 18, .9))
		Ring(dst, x, y, 30, 3, rgba(170, 126, 80, .7))
		if i == 24 {
			Ring(dst, x, y, 38, 3, fade(cGold, .8))
		}
		if z.peg[i] {
			k := 1.0
			if i == z.sel {
				k = 1.18
			}
			sp(dst, "acorn_s", x, y-6, 84*k, 1)
			if i == z.sel {
				Ring(dst, x, y, 46, 4, cGold)
			}
		} else if z.sel >= 0 {
			sx, sy := z.sel%7, z.sel/7
			if ((sx == i%7 && abs(sy-i/7) == 2) || (sy == i/7 && abs(sx-i%7) == 2)) && z.peg[(z.sel+i)/2] {
				Ring(dst, x, y, 34, 3, fade(cCream, .8))
			}
		}
	}
	note(dst, W-230, []string{itoa(z.left()), "acorns", "left"})
	smallBtn(dst, undoRect, "Undo", len(z.hist) == 0)
	smallBtn(dst, overRect, "Start Over", z.moves == 0)
}
func (z *Acorns) Solved() bool { return z.left() == 1 && z.peg[24] }
func (z *Acorns) Solve() {
	z.peg = z.start
	for _, m := range z.answer {
		z.hop(m[0], m[1])
	}
}

// ================================================================ 8. Lantern Light
// Hang lanterns so every open square of the orchard is lit. A lantern lights its row and column until a wall stops
// it. No lantern may shine on another. A numbered post has exactly that many lanterns right beside it.
type Lanterns struct {
	n       int
	wall    []int // -1 open, 0..4 numbered post, 5 plain wall
	lamp    []int // 0 none, 1 lantern, 2 dot
	ans     []bool
	given   []bool
}

func (z *Lanterns) sees(i, j int) bool { return lanternSees(z.n, z.wall, i, j) }

func lanternSees(n int, wall []int, i, j int) bool {
	if i == j {
		return true
	}
	ax, ay, bx, by := i%n, i/n, j%n, j/n
	if ax != bx && ay != by {
		return false
	}
	dx, dy := sign(bx-ax), sign(by-ay)
	for x, y := ax+dx, ay+dy; ; x, y = x+dx, y+dy {
		if wall[y*n+x] >= 0 {
			return false
		}
		if x == bx && y == by {
			return true
		}
	}
}

// countLanterns counts answers up to max (lantern positions as a bool grid).
func countLanterns(n int, wall []int, fixed []int, max int, first []bool) int {
	N := n * n
	lamp := make([]bool, N)
	no := make([]bool, N)
	for i, f := range fixed {
		if f == 2 {
			no[i] = true
		}
	}
	vis := make([][]int, N) // squares each open square can see (incl. itself)
	for i := 0; i < N; i++ {
		if wall[i] >= 0 {
			continue
		}
		for j := 0; j < N; j++ {
			if wall[j] < 0 && lanternSees(n, wall, i, j) {
				vis[i] = append(vis[i], j)
			}
		}
	}
	adj := func(i int) []int {
		var o []int
		for _, d := range dirs {
			x, y := i%n+d[0], i/n+d[1]
			if x >= 0 && y >= 0 && x < n && y < n && wall[y*n+x] < 0 {
				o = append(o, y*n+x)
			}
		}
		return o
	}
	canPut := func(i int) bool {
		if wall[i] >= 0 || lamp[i] || no[i] {
			return false
		}
		for _, j := range vis[i] {
			if lamp[j] {
				return false
			}
		}
		for _, d := range dirs {
			x, y := i%n+d[0], i/n+d[1]
			if x >= 0 && y >= 0 && x < n && y < n {
				if w := wall[y*n+x]; w >= 0 && w <= 4 {
					c := 0
					for _, q := range adj(y*n + x) {
						if lamp[q] {
							c++
						}
					}
					if c >= w {
						return false
					}
				}
			}
		}
		return true
	}
	numOK := func(final bool) bool {
		for i := 0; i < N; i++ {
			w := wall[i]
			if w < 0 || w > 4 {
				continue
			}
			c, free := 0, 0
			for _, q := range adj(i) {
				if lamp[q] {
					c++
				} else if canPut(q) {
					free++
				}
			}
			if c > w || c+free < w || (final && c != w) {
				return false
			}
		}
		return true
	}
	found := 0
	var rec func()
	rec = func() {
		if found >= max || !numOK(false) {
			return
		}
		// pick the unlit square with the fewest ways to light it
		best, bn := -1, 1<<30
		var bopts []int
		for i := 0; i < N; i++ {
			if wall[i] >= 0 {
				continue
			}
			lit := false
			for _, j := range vis[i] {
				if lamp[j] {
					lit = true
					break
				}
			}
			if lit {
				continue
			}
			var opts []int
			for _, j := range vis[i] {
				if canPut(j) {
					opts = append(opts, j)
				}
			}
			if len(opts) < bn {
				best, bn, bopts = i, len(opts), opts
			}
		}
		if best < 0 {
			if numOK(true) {
				if found == 0 && first != nil {
					copy(first, lamp)
				}
				found++
			}
			return
		}
		// each way to light it; afterwards forbid that spot so the same answer isn't counted twice
		var undo []int
		for _, j := range bopts {
			lamp[j] = true
			rec()
			lamp[j] = false
			no[j] = true
			undo = append(undo, j)
			if found >= max {
				break
			}
		}
		for _, j := range undo {
			no[j] = false
		}
	}
	for i, f := range fixed {
		if f == 1 {
			lamp[i] = true
		}
	}
	rec()
	return found
}

func newLanterns() *Lanterns {
	n := []int{7, 8, 10}[save.Diff]
	N := n * n
	for {
		z := &Lanterns{n: n, wall: make([]int, N), lamp: make([]int, N), ans: make([]bool, N), given: make([]bool, N)}
		for i := range z.wall {
			z.wall[i] = -1
		}
		nw := N * 18 / 100
		for _, i := range rand.Perm(N)[:nw] {
			z.wall[i] = 5
			z.wall[(n-1-i/n)*n+(n-1-i%n)] = 5 // the rows of the orchard are laid out evenly
		}
		// light it greedily to make an answer
		for _, i := range rand.Perm(N) {
			if z.wall[i] >= 0 {
				continue
			}
			lit := false
			for j := 0; j < N; j++ {
				if z.ans[j] && z.sees(i, j) {
					lit = true
				}
			}
			if !lit {
				z.ans[i] = true
			}
		}
		// number the posts
		for i := 0; i < N; i++ {
			if z.wall[i] != 5 {
				continue
			}
			c := 0
			for _, d := range dirs {
				x, y := i%n+d[0], i/n+d[1]
				if x >= 0 && y >= 0 && x < n && y < n && z.ans[y*n+x] {
					c++
				}
			}
			if rand.Float64() < []float64{.85, .7, .6}[save.Diff] || c == 0 && rand.Float64() < .5 {
				z.wall[i] = c
			}
		}
		fixed := make([]int, N)
		gave := 0
		for tries := 0; tries < 10; tries++ {
			sol := make([]bool, N)
			c := countLanterns(n, z.wall, fixed, 2, sol)
			if c == 1 {
				break
			}
			if c == 0 {
				gave = 99
				break
			}
			var diff []int
			for i := 0; i < N; i++ {
				if z.wall[i] < 0 && sol[i] != z.ans[i] && fixed[i] == 0 {
					diff = append(diff, i)
				}
			}
			if len(diff) == 0 {
				gave = 99
				break
			}
			i := diff[rand.Intn(len(diff))]
			if z.ans[i] {
				fixed[i] = 1
			} else {
				fixed[i] = 2
			}
			gave++
		}
		if gave > []int{2, 3, 4}[save.Diff] || countLanterns(n, z.wall, fixed, 2, nil) != 1 {
			continue
		}
		for i, f := range fixed {
			if f == 1 {
				z.lamp[i], z.given[i] = 1, true
			} else if f == 2 {
				z.lamp[i], z.given[i] = 2, true
			}
		}
		return z
	}
}

func (z *Lanterns) Rules() string {
	return "Light the orchard for the Lantern Walk.\nEvery open square must be lit. A lantern lights its whole row and column until a stone wall gets in the way. No lantern may shine on another lantern. A wall with a number on it has exactly that many lanterns right beside it: above, below, left or right.\nClick a square to hang a lantern, and again to mark it as dark. Right-click marks a square where no lantern goes."
}
func (z *Lanterns) sz() float64 { return math.Min(88, 760/float64(z.n)) }
func (z *Lanterns) org() (float64, float64) {
	s := z.sz()
	return W/2 - s*float64(z.n)/2, 540 - s*float64(z.n)/2 + 10
}
func (z *Lanterns) Update() {
	if !(in.Down || in.RDown) || in.used {
		return
	}
	ox, oy := z.org()
	s := z.sz()
	x, y := int(math.Floor((in.X-ox)/s)), int(math.Floor((in.Y-oy)/s))
	if x < 0 || y < 0 || x >= z.n || y >= z.n {
		return
	}
	i := y*z.n + x
	if z.wall[i] >= 0 || z.given[i] {
		return
	}
	in.used = true
	if in.RDown {
		if z.lamp[i] == 2 {
			z.lamp[i] = 0
		} else {
			z.lamp[i] = 2
		}
	} else {
		z.lamp[i] = (z.lamp[i] + 1) % 3
	}
	sfx([]string{"click", "switch", "step"}[z.lamp[i]])
}
func (z *Lanterns) lit(i int) bool {
	for j, v := range z.lamp {
		if v == 1 && z.sees(i, j) {
			return true
		}
	}
	return false
}
func (z *Lanterns) Draw(dst *ebiten.Image) {
	s := z.sz()
	ox, oy := z.org()
	board(dst, Rect{ox - 30, oy - 30, s*float64(z.n) + 60, s*float64(z.n) + 60})
	N := z.n * z.n
	for i := 0; i < N; i++ {
		x, y := ox+float64(i%z.n)*s, oy+float64(i/z.n)*s
		r := Rect{x + 1, y + 1, s - 2, s - 2}
		w := z.wall[i]
		if w >= 0 {
			Fill(dst, r, rgba(112, 76, 44, 1)) // a crate
			Box(dst, r.In(4), 2, rgba(70, 46, 26, 1))
			Line(dst, r.X+5, r.CY(), r.X+r.W-5, r.CY(), 2, rgba(84, 56, 32, .8))
			if w <= 4 {
				c := cCream
				cnt := 0
				for _, d := range dirs {
					a, b := i%z.n+d[0], i/z.n+d[1]
					if a >= 0 && b >= 0 && a < z.n && b < z.n && z.lamp[b*z.n+a] == 1 {
						cnt++
					}
				}
				if cnt == w {
					c = rgba(170, 224, 140, 1)
				} else if cnt > w {
					c = rgba(250, 120, 100, 1)
				}
				Text(dst, itoa(w), Bold, s*.5, r.CX(), r.CY(), c, Center)
			}
			continue
		}
		c := rgba(38, 30, 26, 1) // the orchard after dark
		if z.lit(i) {
			c = rgba(206, 150, 66, 1)
		}
		Fill(dst, r, c)
		switch z.lamp[i] {
		case 1:
			bad := false
			for j, v := range z.lamp {
				if v == 1 && j != i && z.sees(i, j) {
					bad = true
				}
			}
			Glow(dst, r.CX(), r.CY(), s*.8, 1, .7, .3, .5)
			sp(dst, "lantern_on", r.CX(), r.CY(), s*.9, 1)
			if bad {
				Box(dst, r.In(3), 4, rgba(250, 90, 70, .9))
			}
		case 2:
			Circle(dst, r.CX(), r.CY(), s*.08, rgba(240, 228, 204, .8))
		}
		if z.given[i] {
			Box(dst, r.In(3), 2, fade(cGold, .7))
		}
		if hover(r) && !z.given[i] {
			Box(dst, r.In(1), 3, fade(cCream, .6))
		}
	}
}
func (z *Lanterns) Solved() bool {
	for i := range z.ans {
		if z.ans[i] != (z.lamp[i] == 1) {
			return false
		}
	}
	return true
}
func (z *Lanterns) Solve() {
	for i := range z.ans {
		if z.ans[i] {
			z.lamp[i] = 1
		} else if z.wall[i] < 0 {
			z.lamp[i] = 2
		}
	}
}
