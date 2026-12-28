"""Contact sheet of the hidden objects, for checking. usage: python3 sheet.py out.png [name ...]"""
import sys; sys.path.insert(0, ".")
import items; from items import *
names = sys.argv[2:] or list(items.REG); reset(); setup(1800, 1150, 24, exposure=.9); c = 12; bad = 0
for i, n in enumerate(names):
    try: g = build(n)
    except Exception as e: import traceback; print("BAD", n, repr(e), traceback.extract_tb(e.__traceback__)[-1].lineno, [f.lineno for f in traceback.extract_tb(e.__traceback__) if "items" in f.filename][-1]); continue
    g.root.scale = (1 / max(g.size),) * 3; g.root.location = ((i % c - c / 2 + .5) * 1.22, 0, -(i // c) * 1.24); g.root.rotation_euler = (0, 0, .35)
r = (len(names) - 1) // c + 1; box(c * 1.4, .1, r * 1.5, paint("#8a8f99", .9), (0, 1.2, -(r - 1) * 1.24 - .3), 0)
area((-5, -9, 6), (0, 0, -3), 5, 1100, "#fff0dc"); area((8, -7, 0), (0, 0, -3), 4, 400, "#b8ccff"); world("#aab4c4", .5); ce = -(r - 1) * .62 + .5
camera((0, -24, ce + 5), (0, 0, ce), 56); render(sys.argv[1])
