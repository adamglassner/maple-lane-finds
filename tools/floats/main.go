// Finds good "Clear the Lane" boards: random traffic jams, measured by the fewest moves that free the truck.
// usage: go run ./tools/floats > floats_boards.txt   (takes a few minutes)
package main

import (
	"fmt"
	"math/rand"
	"os"
	"sort"
	"time"
)

type car struct {
	v      bool
	line   int
	length int
}

// solve gives the fewest slides (any distance counts as one) to bring car 0 to the right edge.
func solve(cars []car, pos []int8) int {
	type st [14]int8
	var s st
	copy(s[:], pos)
	seen := map[st]int{s: 0}
	q := []st{s}
	for len(q) > 0 {
		s := q[0]
		q = q[1:]
		var g [36]bool
		for i, c := range cars {
			for k := 0; k < c.length; k++ {
				p := int(s[i]) + k
				if c.v {
					g[p*6+c.line] = true
				} else {
					g[c.line*6+p] = true
				}
			}
		}
		if s[0] == 4 {
			return seen[s]
		}
		if len(seen) > 60000 {
			return -2
		}
		for i, c := range cars {
			for _, d := range []int{-1, 1} {
				for k := 1; k < 6; k++ {
					e := int(s[i]) - k
					if d > 0 {
						e = int(s[i]) + c.length - 1 + k
					}
					if e < 0 || e > 5 {
						break
					}
					at := c.line*6 + e
					if c.v {
						at = e*6 + c.line
					}
					if g[at] {
						break
					}
					n := s
					n[i] += int8(d * k)
					if _, ok := seen[n]; !ok {
						seen[n] = seen[s] + 1
						q = append(q, n)
					}
				}
			}
		}
	}
	return -1
}

func main() {
	rand.Seed(2027)
	want := [][3]int{{8, 12, 14}, {17, 22, 14}, {26, 60, 14}}
	got := make([]map[string]int, 3)
	for i := range got {
		got[i] = map[string]int{}
	}
	t0 := time.Now()
	for time.Since(t0) < 400*time.Second {
		var g [36]byte
		for i := range g {
			g[i] = '.'
		}
		cars := []car{{false, 2, 2}}
		pos := []int8{int8(rand.Intn(2))}
		g[12+pos[0]], g[13+pos[0]] = 'A', 'A'
		n := 9 + rand.Intn(5)
		for t := 0; len(cars) < n && t < 200; t++ {
			c := car{rand.Intn(2) == 0, rand.Intn(6), 2 + rand.Intn(5)/3}
			p := rand.Intn(7 - c.length)
			if !c.v && c.line == 2 {
				continue
			}
			ok := true
			for k := 0; k < c.length; k++ {
				at := c.line*6 + p + k
				if c.v {
					at = (p+k)*6 + c.line
				}
				ok = ok && g[at] == '.'
			}
			if !ok {
				continue
			}
			for k := 0; k < c.length; k++ {
				at := c.line*6 + p + k
				if c.v {
					at = (p+k)*6 + c.line
				}
				g[at] = byte('A' + len(cars))
			}
			cars, pos = append(cars, c), append(pos, int8(p))
		}
		m := solve(cars, pos)
		for i, w := range want {
			if m >= w[0] && m <= w[1] {
				got[i][string(g[:])] = m
			}
		}
	}
	for i, w := range want {
		type e struct {
			s string
			m int
		}
		var l []e
		for s, m := range got[i] {
			l = append(l, e{s, m})
		}
		sort.Slice(l, func(a, b int) bool { return l[a].m > l[b].m || (l[a].m == l[b].m && l[a].s < l[b].s) })
		if i < 2 {
			sort.Slice(l, func(a, b int) bool { return l[a].s < l[b].s })
		}
		fmt.Fprintln(os.Stderr, i, len(l))
		for k := 0; k < len(l) && k < w[2]; k++ {
			fmt.Printf("%d %s %d\n", i, l[k].s, l[k].m)
		}
	}
}
