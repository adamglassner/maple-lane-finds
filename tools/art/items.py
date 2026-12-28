"""The hidden objects of Maple Lane Finds. Each function returns parts about 1 unit long, front towards -Y; scenes scale them."""
from lib import *
import lib
from math import sin, cos
H = pi / 2
from registry import REG
def item(name, label, size, wall=False, lie=None):
    """size: longest side in metres in the scenes; lie: tilt used when it lies down; wall: can hang flat on a wall"""
    def d(fn): REG[name] = dict(fn=fn, label=label, size=size, wall=wall, lie=lie); return fn
    return d
def build(name, lying=False):
    lib.ITEM = True
    try: g = REG[name]["fn"]()
    finally: lib.ITEM = False
    if not isinstance(g, Group): g = Group(*(g if isinstance(g, (list, tuple)) else [g]), name=name)
    g.name = name; r = REG[name]; g.rest(r["lie"] if lying and r["lie"] else (0, 0, 0))
    g.scale = r["size"] / max(g.size); g.root.scale = (g.scale,) * 3
    return g
def V(p, y=0): return [(x, y, z) for x, z in p]
def flat(o): o.rotation_euler = (H, 0, 0); return o          # XY drawing -> stands up facing the camera
def plate(polys, d, m, bev=.01, y=0): return at(extrude(polys, d, m, bev), (0, y + d / 2, 0), (H, 0, 0))
def disc(tex, r, **k):
    o = lathe([(0, 0), (r, 0)], image(tex + ".png", .6, **k), 64); uv = o.data.uv_layers[0].data
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; uv[l.index].uv = (c.x / r / 2 + .5, c.y / r / 2 + .5)
    o.data.flip_normals() if o.data.polygons[0].normal.z < 0 else None
    o.data.transform(Matrix.Rotation(H, 4, "X")); return o
def smoothp2(p, n=4):
    q = [tuple(a) for a in p]; o = []
    for i in range(len(q)):
        a, b, c, d = q[i - 1], q[i], q[(i + 1) % len(q)], q[(i + 2) % len(q)]
        for k in range(n):
            t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o
def cone(r, h, m, loc=(0, 0, 0), rot=(0, 0, 0)): return lathe([(0, 0), (r, 0), (0, h)], m, 40, loc=loc, rot=rot)
def rrect(w, h, r, n=5, cx=0, cy=0): return [(cx + sx * (w / 2 - r) + r * cos(a), cy + sy * (h / 2 - r) + r * sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, H), (-1, -1, pi), (1, -1, 3 * H)) for a in [a0 + H * i / n for i in range(n + 1)]]
def foil(c, r=.16): return metal(c, r, .12, 2, dark="#101018")
def rubber(c="#15140f"): return paint(c, .55, .08)
def gloss(c, r=.18): return paint(c, r, .05, coat=.8)

# ---------------------------------------------------------------- party things
@item("party_horn", "Party blower", .17, wall=True, lie=(0, H * .97, 0))
def _():
    a, b = gloss("#b3132a"), gloss("#e9c14a"); P = [(.0, .42), (.0, .8)]
    curl = [(.17 - .17 * (1 - i / 60 * .8) * cos(i * .2), .8 + .17 * (1 - i / 60 * .8) * sin(i * .2)) for i in range(60)]
    st = [box(.03, .16, .05, a if i % 4 < 2 else b, (0, 0, .4 + i * .045), 0) for i in range(9)]
    seg = []
    for i in range(0, 58, 2): (x0, z0), (x1, z1) = curl[i], curl[i + 2 if i + 2 < 60 else 59]; L = math.hypot(x1 - x0, z1 - z0); seg.append(box(.022, .16, L * 1.15, a if i % 8 < 4 else b, ((x0 + x1) / 2, 0, (z0 + z1) / 2), 0, (0, math.atan2(x1 - x0, z1 - z0), 0), base=False))
    return [lathe([(0, 0), (.035, 0), (.045, .03), (.03, .07), (.03, .22), (.07, .42), (0, .42)], ceramic("#f1ead8"), 28)] + st + seg
@item("noisemaker", "Tin noisemaker", .15, wall=True, lie=(-H, 0, 0))
def _():
    r = gloss("#1d3f86", .25); g = foil("#d9a93c"); o = [lathe([(0, 0), (.03, .01), (.035, .3), (.025, .5), (0, .5)], wood("#b07a3c", "Z", .35, .4), 24, 3), lathe([(0, -.05), (.3, -.05), (.32, -.03), (.32, .03), (.3, .05), (0, .05)], r, 56, rot=(H, 0, 0), loc=(0, 0, .74))]
    return o + [at(extrude([star(8, .24, .11)], .012, g, .003), (0, -.055, .74), (H, 0, 0)), ring(.315, .014, g, (0, 0, .74), (H, 0, 0))] + [ball(.028, gloss("#f2ead6"), (.27 * cos(a * pi / 4), -.055, .74 + .27 * sin(a * pi / 4)), (1, .4, 1), seg=12) for a in range(8)]
@item("party_hat", "Party hat", .17, lie=(0, H * .8, 0))
def _():
    o = [cone(.33, .86, gloss("#5a2a8c", .3)), ball(.085, cloth("#f0c24a", weave=900, sheen=1), (0, 0, .88)), ring(.33, .028, foil("#d9a93c"), (0, 0, .02))]; r = random.Random(4)
    for i in range(34): z = .06 + .68 * r.random(); a = r.uniform(0, 6.28); q = .33 * (1 - z / .86) + .004; o.append(ball(.026, r.choice((foil("#e6bd4a"), gloss("#e8e4da"), gloss("#19a0a8"))), (q * cos(a), q * sin(a), z), (1, 1, 1), seg=10))
    return o
@item("top_hat", "Top hat", .24)
def _(): m = cloth("#0d0d12", weave=1500, sheen=1.); return [lathe([(0, .52), (.27, .52), (.3, .5), (.27, .3), (.265, .07), (.3, .035), (.46, .05), (.5, .085), (.49, .06), (.44, .015), (.3, 0), (.26, .0), (.26, .4)], m, 64, 0, s=(1, .86, 1)), lathe([(.268, .07), (.274, .07), (.277, .17), (.271, .17)], cloth("#7a1420", weave=1200), 64, 0, s=(1, .87, 1))]
@item("bow_tie", "Bow tie", .13, wall=True, lie=(-H, 0, 0))
def _():
    m = cloth("#8f1424", weave=1400, sheen=.9); o = [box(.15, .13, .2, m, (0, -.02, .2), .04, seg=4)]
    for s in (-1, 1): o.append(plate([smoothp2([(s * .05, .24), (s * .3, .1), (s * .5, .06), (s * .48, .3), (s * .5, .54), (s * .3, .5), (s * .05, .36)])], .1, m, .035)); o += [tube([(s * .08, -.05, .3), (s * .2, -.062, .3 + k * .05), (s * .34, -.055, .3 + k * .1)], .006, cloth("#4a0a12"), smooth=True) for k in (-1, 1)]
    return o
@item("sparkler", "Sparkler", .24, wall=True, lie=(0, H, 0))
def _():
    r = random.Random(2); o = [cyl(.009, 1, iron(c="#8a8a90"), (0, 0, 0)), lathe([(0, .38), (.02, .39), (.022, .7), (.02, .98), (0, 1)], paint("#5b5a60", .9, .8), 16)]
    for i in range(46): a, e = r.uniform(0, 6.28), r.uniform(-1.3, 1.5); L = r.uniform(.06, .19); d = (cos(a) * cos(e), sin(a) * cos(e), sin(e)); o.append(tube([(0, 0, 1), tuple(L * q + (1 if k == 2 else 0) for k, q in enumerate(d))], .004, glow("#ffd27a", 14), smooth=False, bres=1))
    return o + [ball(.03, glow("#fff1c8", 30), (0, 0, 1), seg=12)]
@item("rocket", "Firework rocket", .2, wall=True, lie=(0, H, 0))
def _():
    a = gloss("#b3182a"); o = [cyl(.075, .4, gloss("#f0e6cf"), (0, 0, .42), bev=.004), cone(.1, .2, a, (0, 0, .82)), box(.022, .022, .86, wood("#c49a5c", "Z"), (.085, 0, 0), .002), tube([(0, 0, .42), (.01, -.02, .36), (-.02, 0, .31)], .008, cloth("#5f8f4a"))]
    return o + [ring(.077, .014, a, (0, 0, .45 + i * .085), (0, .35, 0)) for i in range(5)]
@item("popper", "Confetti popper", .13, lie=(0, H, 0))
def _():
    r = random.Random(3); o = [lathe([(0, 0), (.1, 0), (.11, .04), (.13, .4), (.26, .62), (.27, .7), (.25, .7), (.12, .42), (0, .42)], foil("#d3a23a"), 40), ring(.27, .015, gloss("#b3182a"), (0, 0, .69)), ring(.118, .015, gloss("#b3182a"), (0, 0, .2)), tube([(0, 0, .02), (.05, -.05, -.1), (.02, -.02, -.2)], .008, cloth("#efe6d2"))]
    return o + [box(.05, .004, .05, gloss(r.choice(("#1fa3a8", "#d8264a", "#efb53a", "#5b3fa0"))), (r.uniform(-.24, .24), r.uniform(-.2, .2), .7 + r.uniform(0, .27)), 0, (r.uniform(0, 3), r.uniform(0, 3), 0)) for _ in range(26)]
@item("mirror_ball", "Mirror ball", .15)
def _():
    bm = bmesh.new(); r = random.Random(1); s = silver(rough=.05, tarnish=.05); N = 15
    for i in range(1, N):
        th = pi * i / N; n = max(3, int(2 * N * sin(th)))
        for j in range(n):
            a = 2 * pi * j / n; c = Vector((sin(th) * cos(a), sin(th) * sin(a), cos(th))); t = Vector((-sin(a), cos(a), 0)); b = c.cross(t); w = .088; c2 = c * .44 + Vector((0, 0, .45)); j1, j2 = r.uniform(-.006, .006), r.uniform(-.006, .006)
            bm.faces.new([bm.verts.new(c2 + t * x * w * .46 + b * z * w * .46 + c * (x * j1 + z * j2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return [finish(bm, s, False), ball(.43, paint("#17171c", .4), (0, 0, .45)), cyl(.06, .06, s, (0, 0, .87)), ring(.04, .012, s, (0, 0, .96), (H, 0, 0))]
@item("maracas", "Maraca", .2, wall=True, lie=(0, H, 0))
def _(): r = gloss("#c4481d"); return [lathe([(0, 0), (.04, .01), (.045, .06), (.03, .2), (.035, .52), (0, .52)], wood("#caa06a", "Z", .35, .4), 28, 3), lathe([(.03, .5), (.12, .54), (.2, .66), (.21, .78), (.15, .92), (0, 1)], r, 48, 5), ring(.207, .014, gloss("#f1d48a"), (0, 0, .75)), ring(.19, .01, gloss("#1d6a5c"), (0, 0, .66)), ring(.18, .01, gloss("#1d6a5c"), (0, 0, .85))]
@item("tambourine", "Tambourine", .21, wall=True, lie=(-H, 0, 0))
def _():
    w = wood("#a8622c", "X", .3, .6); o = [at(lathe([(.46, -.07), (.5, -.07), (.5, .07), (.46, .07)], w, 72), (0, 0, .5), (H, 0, 0)), at(lathe([(0, .06), (.46, .06)], paint("#e9dcc0", .6, .1), 64), (0, .0, .5), (H, 0, 0))]
    for i in range(8): a = i * pi / 4 + .2; o += [at(cyl(.062, .012, brass(rough=.15), bev=.004), (.485 * cos(a), -.09 + k, .5 + .485 * sin(a)), (H, 0, 0)) for k in (0, .03)]
    return o
@item("drumsticks", "Drumsticks", .26, wall=True, lie=(-H, 0, 0))
def _(): return [lathe([(0, 0), (.02, .005), (.024, .04), (.022, .7), (.012, .93), (.02, .955), (.019, .985), (0, 1)], wood("#d6a86a", "Z", .35, .5), 20, 0, (s * .1, .022 * s, .02), (0, s * -.2, 0)) for s in (-1, 1)]
@item("saxophone", "Toy saxophone", .26, wall=True, lie=(-H * .97, 0, 0))
def _():
    b = brass(rough=.13, tarnish=.2); o = [tube(V([(-.28, .93), (-.17, .96), (-.12, .88), (-.1, .7), (-.05, .4), (-.02, .16), (.05, .04), (.16, .03), (.24, .12), (.27, .28)]), .06, b, res=16, bres=10, radii=[.28, .32, .4, .55, .8, 1.05, 1.2, 1.35, 1.5, 1.7]), lathe([(.1, 0), (.12, .1), (.2, .2), (.21, .205), (.18, .19), (.09, .08)], b, 48, 4, (.27, 0, .26), (0, .1, 0)), lathe([(0, 0), (.02, .01), (.026, .14), (0, .15)], rubber(), 20, 0, (-.4, 0, .885), (0, 1.2, 0))]
    return o + [cyl(.032, .03, b, (-.1 + .012 * i, -.055 - .004 * i, .7 - .085 * i), (H, 0, 0), .006) for i in range(6)] + [tube([(-.05 + .012 * i * 1, -.07, .74 - .1 * i), (.0 + .012 * i, -.09, .7 - .1 * i)], .008, b, smooth=False) for i in range(6)]
@item("ukulele", "Ukulele", .34, wall=True, lie=(-H * .97, 0, 0))
def _():
    w = wood("#a55f28", "Z", .25, .8, .2); d = wood("#4a2412", "Z", .3); half = [(0, 0), (.13, .015), (.19, .1), (.17, .2), (.115, .27), (.13, .35), (.12, .43), (.05, .47), (0, .475)]
    return [plate([smoothp2(half + [(-x, y) for x, y in half[-2:0:-1]])], .12, w, .015), box(.055, .045, .4, d, (0, -.035, .44), .008), box(.085, .035, .14, w, (0, -.02, .83), .01), cyl(.05, .01, paint("#0b0705", .9), (0, -.056, .32), (H, 0, 0)), ring(.056, .008, ceramic("#efe2c2"), (0, -.064, .32), (H, 0, 0)), box(.13, .025, .025, d, (0, -.07, .13), .004)] + [cyl(.012, .05, silver(), (s * .045, -.02, z), (0, s * H, 0)) for s in (-1, 1) for z in (.86, .93)] + [tube([(x, -.085, .14), (x, -.068, .85)], .0022, silver(), smooth=False, bres=1) for x in (-.018, -.006, .006, .018)]
@item("microphone", "Microphone", .19, lie=(0, H, 0))
def _():
    s = silver(rough=.14, tarnish=.15); return [box(.3, .2, .46, s, (0, 0, .5), .09, seg=6)] + [box(.035, .215, .36, paint("#17171a", .5), (x, 0, .55), .015) for x in (-.09, -.03, .03, .09)] + [box(.32, .22, .03, s, (0, 0, .7), .012), cyl(.05, .1, s, (0, 0, .42), bev=.01), cyl(.022, .36, s, (0, 0, .06)), lathe([(0, 0), (.24, 0), (.25, .025), (.1, .06), (.03, .09), (0, .09)], s, 48)]
@item("record", "Vinyl record", .24, wall=True, lie=(-H, 0, 0))
def _(): return [at(lathe([(0, 0)] + [(.17 + .33 * i / 60, .008 + .004 * (i % 2)) for i in range(60)] + [(.5, .0)], paint("#0b0b0d", .16, .0, coat=.5), 96), (0, 0, .5), (H, 0, 0)), at(disc("record_label", .17), (0, -.013, .5)), cyl(.012, .02, silver(), (0, -.0, .5), (H, 0, 0))]
@item("headphones", "Headphones", .2, lie=(-H * .9, 0, 0))
def _():
    k = rubber("#16161a"); s = silver(); o = [ring(.38, .03, k, (0, 0, .5), (H, 0, 0), (1, 1.1, 1.5), a0=0, a1=pi)]
    for q in (-1, 1): o += [lathe([(0, 0), (.16, 0), (.19, .03), (.19, .09), (.13, .14), (0, .14)], k, 40, 3, (q * .4, 0, .34), (0, -q * H, 0), (1.15, .9, 1)), cyl(.12, .02, s, (q * .4, 0, .34), (0, q * H, 0), .006), cyl(.016, .2, s, (q * .385, 0, .42))]
    return o
@item("baton", "Conductor's baton", .29, wall=True, lie=(0, H, 0))
def _(): return [lathe([(0, 0), (.045, .02), (.06, .09), (.03, .19), (.014, .22), (0, .22)], wood("#4a2210", "Z", .2, .8), 32, 5), lathe([(0, .2), (.013, .2), (.006, 1), (0, 1)], paint("#f3efe6", .3, coat=.4), 16), ring(.02, .007, gold(), (0, 0, .2))]
@item("parasol", "Paper parasol", .15, lie=(0, H * .75, 0))
def _():
    bm = bmesh.new(); n = 16; top = bm.verts.new((0, 0, .97)); vs = [bm.verts.new((.48 * cos(2 * pi * i / n), .48 * sin(2 * pi * i / n), .72 + (.03 if i % 2 else 0))) for i in range(n)]
    for i in range(n): bm.faces.new((top, vs[i], vs[(i + 1) % n]))
    bm2 = bm; o = finish(bm2, cloth("#e0632a", weave=2400, sheen=.3), False); return [o, ring(.3, .012, gloss("#f3dc9a"), (0, 0, .822), steps=32), ring(.17, .01, gloss("#2a7f86"), (0, 0, .89), steps=32), cyl(.014, .98, wood("#d3ab72", "Z")), ball(.03, gloss("#8f1424"), (0, 0, .985))] + [tube([(0, 0, .6), (.44 * cos(a * pi / 4), .44 * sin(a * pi / 4), .725)], .006, wood("#d3ab72"), smooth=False, bres=1) for a in range(8)]
@item("balloon_dog", "Balloon dog", .2)
def _():
    m = paint("#c81e54", .08, 0, coat=1.); E = [(0, 0, .5, .26, .1, .1), (-.24, 0, .66, .085, .085, .15, (0, .3, 0)), (-.3, 0, .84, .07, .07, .07), (-.44, 0, .8, .13, .08, .075), (.32, 0, .68, .06, .06, .17, (0, .35, 0))] + [(-.25, s * .09, .97, .055, .055, .1) for s in (-1, 1)] + [(x, s * .1, .24, .075, .075, .22) for x in (-.24, .22) for s in (-1, 1)]
    return [at(ball(1, m), e[:3], e[6] if len(e) > 6 else (0, 0, 0), e[3:6]) for e in E] + [ball(.03, m, (-.585, 0, .8)), ball(.025, m, (.385, 0, .86))]

# ---------------------------------------------------------------- clocks
@item("wristwatch", "Wristwatch", .12, wall=True, lie=(-H, 0, 0))
def _():
    l = leather("#5a2f18"); g = gold(rough=.14); return [at(lathe([(0, 0), (.17, 0), (.19, .02), (.19, .06), (.16, .075), (.15, .06)], g, 56), (0, 0, .5), (H, 0, 0)), at(disc("clock_b", .16), (0, -.064, .5)), cyl(.02, .04, g, (.185, -.03, .5), (0, H, 0)), box(.15, .03, .34, l, (0, 0, .66), .01), box(.15, .03, .34, l, (0, 0, 0), .01), box(.18, .045, .03, g, (0, 0, .96), .006), box(.17, .045, .025, l, (0, 0, .86), .006)] + [cyl(.008, .004, paint("#120a06"), (0, -.016, .06 + i * .05), (H, 0, 0)) for i in range(4)]
@item("alarm_clock", "Alarm clock", .16)
def _():
    r = gloss("#1f7f86", .2); s = silver(rough=.12); o = [at(lathe([(0, -.1), (.3, -.1), (.34, -.07), (.34, .09), (.31, .12), (.29, .1)], r, 64), (0, 0, .4), (H, 0, 0)), at(disc("clock_a", .295), (0, -.095, .4)), ring(.31, .022, s, (0, -.105, .4), (H, 0, 0))]
    for q in (-1, 1): o += [lathe([(.15, 0), (.13, .07), (.05, .11), (0, .115)], s, 40, 3, (q * .2, 0, .7), (0, q * .5, 0)), cyl(.018, .1, s, (q * .16, 0, .64), (0, q * .5, 0)), cyl(.022, .14, s, (q * .22, 0, 0), (0, q * -.4, 0))]
    return o + [ring(.09, .014, s, (0, 0, .82), (H, 0, 0), a0=0, a1=pi), cyl(.012, .12, s, (0, 0, .72)), ball(.03, s, (0, 0, .83))]
@item("egg_timer", "Kitchen timer", .1)
def _(): r = gloss("#b8231c"); return [lathe([(0, 0), (.28, .0), (.44, .12), (.49, .32), (.47, .4), (0, .4)], r, 56, 4), lathe([(.47, .42), (.49, .5), (.42, .74), (.26, .88), (0, .9)], r, 56, 4), lathe([(0, .39), (.45, .39), (.45, .43), (0, .43)], silver(), 48), tube([(0, 0, .88), (.03, 0, .98), (.09, 0, 1.03)], .03, paint("#3c6a2a"))] + [box(.012, .02, .05 if i % 3 else .09, gloss("#f3eee2"), (.482 * sin(a), -.482 * cos(a), .29 if i % 3 else .25), 0, (0, 0, a)) for i, a in enumerate([k * .19 - 1.5 for k in range(17)])] + [cone(.03, .07, gloss("#f3eee2"), (0, -.487, .46))]
@item("calendar", "Desk calendar", .15, wall=True, lie=(-H, 0, 0))
def _(): return [box(.86, .07, 1., wood("#4a2614", "Z", .3, .6), (0, .03, 0), .02), box(.72, .03, .82, image("calendar.png", .85), (0, -.02, .07), .003)] + [ring(.03, .008, silver(), (s * .2, -.03, .9), (0, H, 0)) for s in (-1, 1)]

# ---------------------------------------------------------------- kitchen things
@item("pretzel", "Soft pretzel", .15, wall=True, lie=(-H, 0, 0))
def _():
    p = [(-.1, .1), (-.24, .22), (-.42, .45), (-.4, .72), (-.2, .82), (-.03, .68), (.04, .5), (.16, .28), (.3, .1)]; m = paint("#8a4517", .3, .3, 1.5, .5, coat=.5); r = random.Random(1); q = [(.3, .1), (.24, .22)]
    a = tube(V([(-.3, .1), (-.16, .28), (-.04, .5), (.03, .68), (.2, .82), (.4, .72), (.42, .45), (.24, .2), (0, .1), (-.24, .2), (-.42, .45), (-.4, .72), (-.2, .82), (-.03, .68), (.04, .5), (.16, .28), (.3, .1)]), .068, m, res=12, radii=[.7] + [1] * 5 + [1.15] * 5 + [1] * 5 + [.7])
    return [a] + [box(.024, .02, .024, gloss("#f7f4ee"), (.42 * cos(t) * r.uniform(.96, 1.05), -.066, .47 + .36 * sin(t) * r.uniform(.96, 1.04)), .003, (r.random(), r.random(), r.random())) for t in [r.uniform(0, 6.28) for _ in range(34)]]
@item("cupcake", "Cupcake", .12)
def _():
    w = paint("#c99a3e", .5); ic = ceramic("#f0c9cf", .35); r = random.Random(6); o = [lathe([(0, 0), (.24, 0), (.34, .4), (0, .4)], w, 72, flute=24, fdepth=.035), ball(.075, gloss("#b3101e", .08), (0, 0, .97))]
    for i in range(4): R_ = .31 - .075 * i; o.append(ring(R_, .095 - .008 * i, ic, (0, 0, .44 + .125 * i)))
    o.append(lathe([(0, .4), (.3, .4), (.2, .7), (.05, .9), (0, .9)], ic, 32, 2))
    return o + [cyl(.012, .06, gloss(r.choice(("#1f8f96", "#e2a52c", "#7a3fa0"))), ((.37 - .075 * k) * cos(a), (.37 - .075 * k) * sin(a), .46 + .125 * k), (r.uniform(0, 3), r.uniform(0, 3), 0)) for k, a in [(r.choice((0, 1, 2)), r.uniform(0, 6.28)) for _ in range(34)]]
@item("donut", "Frosted donut", .12, wall=False, lie=(-H * .9, 0, 0))
def _():
    r = random.Random(8); o = [at(ring(.32, .175, paint("#b9742e", .55, .3, 2)), (0, 0, .16), s=(1, 1, .9)), at(ring(.32, .165, gloss("#4a2010", .12)), (0, 0, .195), s=(1.02, 1.02, .85))]
    return [Group(o + [cyl(.013, .07, gloss(r.choice(("#f3ead8", "#e0a02c", "#c02848", "#2a93a0"))), ((.32 + q * cos(b)) * cos(a), (.32 + q * cos(b)) * sin(a), .195 + .155 * sin(b)), (H, 0, r.uniform(0, 3))) for a, b, q in [(r.uniform(0, 6.28), r.uniform(.5, 2.6), .165) for _ in range(44)]]).root]
@item("croissant", "Croissant", .16)
def _():
    m = paint("#b56a20", .35, .5, 1.6, .55, coat=.35); o = []
    for i in range(9): t = (i - 4) / 4.; a = t * 1.15; r = .17 * (1 - abs(t) ** 1.7 * .68); o.append(at(ball(1, m, seg=28), (.46 * sin(a), -.42 * cos(a) + .3, r * .92), (0, 0, a), (.095, r, r)))
    return o
@item("whisk", "Whisk", .24, wall=True, lie=(0, H, 0))
def _(): s = silver(rough=.12, tarnish=.15); return [lathe([(0, 0), (.03, .01), (.035, .1), (.026, .3), (.032, .42), (0, .43)], s, 28, 4), ring(.02, .008, s, (0, 0, -.01), (H, 0, 0))] + [at(tube(V([(.015, .41), (.06, .52), (.16, .76), (.11, .95), (0, 1), (-.11, .95), (-.16, .76), (-.06, .52), (-.015, .41)]), .0075, s, bres=3), (0, 0, 0), (0, 0, k * pi / 5)) for k in range(5)]
@item("rolling_pin", "Rolling pin", .28, lie=(0, H, 0))
def _(): w = wood("#c99557", "Z", .4, .3); return [lathe([(0, .2), (.09, .2), (.098, .215), (.098, .785), (.09, .8), (0, .8)], w, 40)] + [lathe([(0, 0), (.03, .005), (.042, .05), (.03, .15), (.034, .19), (0, .19)], gloss("#a02420"), 28, 4, (0, 0, 0 if s > 0 else 1), (0 if s > 0 else pi, 0, 0)) for s in (-1, 1)]
@item("pepper_mill", "Pepper mill", .19, lie=(0, H, 0))
def _(): w = wood("#3a1a0c", "Z", .2, .9); return [lathe([(0, 0), (.17, 0), (.18, .04), (.14, .12), (.1, .3), (.13, .5), (.12, .62), (0, .62)], w, 48, 5), lathe([(0, .63), (.12, .63), (.09, .68), (.16, .8), (.12, .92), (0, .95)], w, 48, 5), ball(.035, silver(), (0, 0, .975)), ring(.125, .01, silver(), (0, 0, .625))]
@item("cookie_cutter", "Star cookie cutter", .13, wall=True, lie=(-H, 0, 0))
def _(): c = copper(rough=.16); p = star(5, .5, .24); q = [(x * .955, y * .955) for x, y in p]; return [at(extrude([p, q[::-1]], .26, c), (0, .13, .45), (H, 0, 0)), at(tube([(-.2, 0, .45), (-.12, .2, .45), (.12, .2, .45), (.2, 0, .45)], .02, c), (0, .1, 0))]
@item("measuring_cup", "Measuring cup", .16)
def _(): m = foil("#b9bcc0", .22); return [lathe([(0, 0), (.27, 0), (.29, .02), (.3, .52), (.32, .54), (.31, .55), (.285, .53), (.275, .03), (0, .03)], m, 56), tube(V([(.29, .46), (.44, .47), (.5, .36), (.46, .14), (.29, .1)]), .024, m), extrude([[(-.09, 0), (.09, 0), (0, .16)]], .03, m, .004, (-.27, 0, .53), (0, 0, H))] + [box(.1 if i % 2 else .16, .006, .012, paint("#a3201c"), (0, -.302, .1 + .1 * i), 0) for i in range(4)]
@item("oven_mitt", "Oven mitt", .22, wall=True, lie=(-H, 0, 0))
def _(): m = cloth("#c9a23c", "#e9e0c8", weave=500, stripes=9, axis=0); return [blob([(0, 0, .2, .2, .07, .2), (0, 0, .45, .22, .08, .2), (0, 0, .7, .2, .08, .2), (.24, 0, .5, .08, .06, .16, (0, .5, 0)), (.14, 0, .36, .12, .06, .12)], m, .03), box(.44, .16, .09, cloth("#8f1c22", weave=700), (0, 0, .0), .04, seg=4), ring(.05, .012, cloth("#8f1c22"), (-.2, 0, -.04), (H, 0, 0))]
@item("lollipop", "Swirl lollipop", .18, wall=True, lie=(-H * .97, 0, 0))
def _():
    c = [gloss("#c4163a", .06), gloss("#f4ecdf", .06), gloss("#e58a1e", .06)]; o = [cyl(.018, .6, paint("#f1ede2", .5), (0, 0, 0)), at(lathe([(0, -.05), (.24, -.045), (.27, 0), (.24, .045), (0, .05)], c[1], 56, 3), (0, 0, .73), (H, 0, 0))]
    for k in range(3): o.append(tube([((.012 + .245 * i / 60) * cos(i * .16 + k * 2.09), -.045 + .012 * (i / 60) ** 3, .73 + (.012 + .245 * i / 60) * sin(i * .16 + k * 2.09)) for i in range(61)], .022, c[k if k != 1 else 0], smooth=False, bres=4))
    return o
@item("lemon", "Lemon", .095)
def _(): return [at(lathe([(0, -.5), (.05, -.47), (.12, -.4), (.29, -.24), (.35, 0), (.29, .24), (.12, .4), (.07, .48), (0, .5)], paint("#e2b714", .35, .5, 1.2, .1, coat=.3), 48, 5), (0, 0, .35), (0, H, .3))]
@item("macaron", "Macaron", .085, lie=(H * .75, 0, 0))
def _(): m = paint("#7fae8a", .55, .25, 2, .15); return [lathe([(0, .6), (.3, .57), (.45, .45), (.47, .38), (0, .38)], m, 48, 3), lathe([(0, .22), (.47, .22), (.45, .14), (.3, .02), (0, 0)], m, 48, 3), lathe([(0, .2), (.42, .2), (.45, .3), (.42, .4), (0, .4)], paint("#f0e2c4", .5), 48, 2)] + [ball(.035, m, (.465 * cos(a), .465 * sin(a), z), seg=8) for z in (.37, .23) for a in [k * pi / 17 for k in range(34)]]
@item("ladle", "Ladle", .27, wall=True, lie=(-H * .8, 0, 0))
def _(): s = silver(rough=.12, tarnish=.2); return [lathe([(0, 0), (.09, .012), (.15, .07), (.165, .14), (.155, .14), (.14, .075), (.08, .025), (0, .015)], s, 48, 3), tube(V([(.15, .13), (.19, .3), (.17, .7), (.15, .92), (.1, .98), (.06, .93)]), .016, s, radii=[1.4, 1, 1, 1, .9, .8])]
@item("cheese", "Wedge of cheese", .13)
def _():
    m = paint("#dca22a", .45, .1, 1, .12); r = random.Random(5); return [extrude([[(0, 0), (1, -.27), (1, .27)]], .42, m, .02)] + [ball(q, paint("#b87f18", .6), (x, y, z), (1, 1, 1), seg=16) for x, y, z, q in ((.4, -.1, .3, .05), (.62, -.16, .16, .07), (.8, -.21, .3, .045), (.86, -.225, .1, .04), (.5, .02, .42, .06), (.78, .08, .42, .075), (.3, -.075, .12, .035))]
@item("popcorn", "Box of popcorn", .18)
def _():
    r = random.Random(3); o = [lathe([(.26 + .1 * i / 16, .66 * i / 16) for i in range(17)], image("popbox.png", .6), 4, angle=20, rot=(0, 0, pi / 4)), lathe([(0, .5), (.33, .5)], paint("#e8dcc0"), 4, rot=(0, 0, pi / 4))]; c = paint("#f5ead0", .7, .3)
    for i in range(70): a, q = r.uniform(0, 6.28), .24 * r.random() ** .5; o.append(ball(r.uniform(.035, .055), c if i % 5 else paint("#e8c878", .7), (q * cos(a), q * sin(a), .64 + r.uniform(0, .22) * (1 - q * 2.6)), (r.uniform(.8, 1.2), 1, r.uniform(.8, 1.2)), seg=8))
    return o

# ---------------------------------------------------------------- dressing up
@item("opera_glasses", "Opera glasses", .14)
def _():
    g = gold(rough=.16); p = ceramic("#e9e2ea", .12); o = []
    for s in (-1, 1): o += [lathe([(0, 0), (.2, 0), (.22, .02), (.22, .08), (.2, .1)], g, 40, 0, (s * .24, 0, 0)), lathe([(.19, .09), (.17, .3), (.12, .42)], p, 40, 3, (s * .24, 0, 0)), lathe([(.12, .41), (.14, .43), (.15, .52), (.12, .54), (0, .5)], g, 40, 0, (s * .24, 0, 0))]
    return o + [box(.26, .05, .03, g, (0, 0, .12), .008), box(.26, .05, .03, g, (0, 0, .38), .008), cyl(.02, .3, g, (0, 0, .11)), cyl(.06, .05, g, (0, 0, .24), bev=.01), tube([(.47, 0, .1), (.62, 0, .12), (1.02, 0, .15)], .022, p), ball(.035, g, (1.03, 0, .15))]
@item("fan", "Folding fan", .23, wall=True, lie=(-H * .97, 0, 0))
def _():
    bm = bmesh.new(); n = 30; a = [pi * (.09 + .82 * i / n) for i in range(n + 1)]; vs = [[bm.verts.new((r * cos(t), (.014 if i % 2 else -.014), r * sin(t) + .03)) for r in (.24, .5)] for i, t in enumerate(a)]
    for i in range(n): bm.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
    o = [finish(bm, cloth("#12343f", weave=2000, sheen=.5), False)]; g = gold(rough=.25)
    for i in range(0, n + 1, 2): t = a[i]; o.append(tube([(0, -.012, .03), (.27 * cos(t), -.018, .03 + .27 * sin(t))], .0075, wood("#e3cfa4", "X"), smooth=False, bres=2))
    return o + [tube([(.5 * cos(t), -.02, .03 + .5 * sin(t)) for t in a], .008, g, smooth=False), ball(.02, g, (0, -.02, .03))] + [at(extrude([star(5, .035, .015)], .004, g), (.38 * cos(t), -.022, .03 + .38 * sin(t)), (H, 0, 0)) for t in a[3::4]]
@item("pearls", "Pearl necklace", .17, wall=True, lie=(-H, 0, 0))
def _(): m = ceramic("#f3ebe0", .08); b = ball(.035, m, (0, 0, .97), seg=16); return [b] + [dup(b, (.36 * sin(a) * (1 - .12 * cos(a)), 0, .5 + .47 * cos(a))) for a in [2 * pi * i / 42 for i in range(1, 42)]] + [ball(.06, gold(), (0, 0, .0)), ball(.045, glass("#1f8a5a"), (0, -.045, .0))]
@item("glove", "Knitted glove", .2, wall=True, lie=(-H, 0, 0))
def _():
    m = knit("#23508f", "#e6dcc4", f=1.6, stripes=2.6); o = [blob([(0, 0, .22 + .05 * i, .17 + .012 * min(i, 3), .075, .1) for i in range(8)] + [(-.142 + .095 * i, 0, .62 + .035 * k + (0, .03, .025, -.015)[i] * k, .056, .055, .06) for i in range(4) for k in range(8)] + [(.17 + .022 * k, 0, .36 + .05 * k, .058, .055, .06) for k in range(6)], m, .02, it=10)]
    return o + [lathe([(.12, .0), (.165, .0), (.17, .1), (.16, .2), (.13, .2)], knit("#b3202c", f=1.6), 40, 3, s=(1, .55, 1))]
@item("shoe", "Red dancing shoe", .19)
def _():
    m = gloss("#a50f22", .1); ins = paint("#d8b48a", .6); bm = bmesh.new(); N, K = 34, 14; g = []; S_ = lambda t: t * t * (3 - 2 * t)
    for i in range(N + 1):
        t = i / N; x = -.44 + .94 * t; zs = .36 * (1 - S_(min(1, t / .62))) + .015; w = .085 + .055 * math.sin(pi * min(1, max(0, (t - .28) / .8))) if t < .9 else .118 * math.sqrt(max(0, 1 - ((t - .9) / .1) ** 2)) + .004; w = min(w, .13)
        top_ = zs + (.21 - .17 * S_(min(1, t / .5)) if t < .5 else .04 + .11 * S_((t - .5) / .22) if t < .72 else .15 * math.sqrt(max(.02, 1 - ((t - .72) / .285) ** 2))); closed = max(0, min(1, (t - .58) / .12)); row = []
        for k in range(K + 1):
            a = -H + pi * k / K if False else pi * k / K; yy = -w * math.cos(a); up = math.sin(a) ** .6; row.append((x, yy, up))
        ring_ = [(x, -w * .8, zs)] + [(x, -w, zs + .03)] + [(x, -w * (1 - .12 * q), zs + (top_ - zs) * (.3 + .7 * q)) for q in (.33, .66, 1.)] + [(x, -w * .85 * (1 - closed), top_ + .02 * closed), (x, w * .85 * (1 - closed), top_ + .02 * closed)] + [(x, w * (1 - .12 * q), zs + (top_ - zs) * (.3 + .7 * q)) for q in (1., .66, .33)] + [(x, w, zs + .03), (x, w * .8, zs)]
        g.append([bm.verts.new(p) for p in ring_])
    for i in range(N):
        t = i / N
        for j in range(len(g[0]) - 1):
            if j == 5 and t < .6: continue
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
        bm.faces.new((g[i][-1], g[i + 1][-1], g[i + 1][0], g[i][0]))
    bm.faces.new(g[0][:5] + g[0][7:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = finish(bm, m, angle=70); md = o.modifiers.new("d", "SUBSURF"); md.levels = 1; md.render_levels = 2
    st = [tube([(-.3, -.09, .46), (-.24, -.07, .6), (-.27, 0, .66), (-.32, .07, .6), (-.33, .09, .47)], .014, m)]
    return [o, lathe([(0, 0), (.032, 0), (.03, .05), (.05, .3), (.075, .39), (0, .39)], m, 28, 3, (-.37, 0, 0)), ball(.026, gold(), (-.25, -.085, .585))] + st
@item("lipstick", "Lipstick", .09, lie=(0, H, 0))
def _(): g = gold(rough=.12); o = lathe([(0, .5), (.13, .5), (.13, .82), (.1, .93), (.04, 1), (0, 1)], gloss("#a80f26", .22), 40, 0); return [cyl(.2, .34, gloss("#101014", .1), bev=.012, steps=48), cyl(.165, .2, g, (0, 0, .34), bev=.01), o]
@item("hand_mirror", "Hand mirror", .22, wall=True, lie=(-H * .98, 0, 0))
def _(): g = silver(rough=.2, tarnish=.6); return [at(lathe([(0, .03), (.24, .03), (.27, .0), (.27, -.03), (.235, -.045), (.225, -.03), (0, -.03)], g, 64), (0, 0, .72), (H, 0, 0), (.86, 1.1, 1)), at(lathe([(0, 0), (.22, 0)], metal("#e6eaee", .02, .02), 56), (0, -.034, .72), (H, 0, 0), (.86, 1.1, 1)), lathe([(0, 0), (.035, .01), (.05, .07), (.028, .2), (.04, .38), (.06, .43), (0, .45)], g, 28, 4, s=(1, .5, 1))] + [ball(.022, g, (.255 * .86 * cos(a), -.03, .72 + .255 * 1.1 * sin(a)), seg=10) for a in [k * pi / 12 for k in range(24)]]
@item("comb", "Tortoiseshell comb", .15, wall=True, lie=(-H, 0, 0))
def _(): m = paint("#6a3312", .15, .05, 4, .8, coat=.9); return [plate([smoothp2([(-.5, .34), (-.46, .47), (0, .52), (.46, .47), (.5, .34), (0, .31)])], .05, m, .012)] + [box(.018, .04, .32, m, (-.46 + i * .0317, 0, .02), .004, seg=1) for i in range(30)] + [box(.05, .045, .36, m, (s * .475, 0, 0), .01) for s in (-1, 1)]
@item("umbrella", "Umbrella", .34, wall=True, lie=(0, H, 0))
def _():
    m = cloth("#17326a", weave=1500, sheen=.5); w = wood("#6a3516", "Z", .25, .7)
    return [lathe([(0, .1), (.02, .1), (.05, .2), (.07, .4), (.045, .62), (.055, .66), (.03, .7), (0, .7)], m, 64, 4, flute=8, fdepth=.16), ring(.055, .009, m, (0, 0, .48)), cyl(.011, .78, silver(), (0, 0, .02)), tube(V([(0, .76), (0, .88), (.03, .965), (.09, .985), (.14, .94), (.14, .88)]), .019, w)]
@item("cane", "Walking stick", .36, wall=True, lie=(0, H, 0))
def _(): w = wood("#1c0f09", "Z", .15, .9); g = gold(rough=.15); return [lathe([(0, 0), (.012, 0), (.017, .9), (0, .9)], w, 24), lathe([(0, .88), (.024, .885), (.02, .92), (.045, .96), (.035, .995), (0, 1)], g, 32, 4), lathe([(0, 0), (.015, 0), (.015, .05), (0, .05)], g, 24)]

# ---------------------------------------------------------------- workshop things
@item("flashlight", "Flashlight", .2, lie=(0, H, 0))
def _(): k = metal("#a8231c", .25, .2, 2); s = silver(rough=.15); return [lathe([(0, 0), (.09, 0), (.095, .02), (.095, .62), (.0, .62)], k, 48), lathe([(.095, .6), (.1, .62), (.17, .8), (.175, .96), (.16, .97), (.15, .9), (0, .82)], s, 48), at(lathe([(0, 0), (.155, 0)], glass("#fff4d8", thin=True), 40), (0, 0, .955)), box(.045, .03, .1, paint("#141414"), (0, -.1, .44), .01)] + [ring(.096, .008, s, (0, 0, .06 + .025 * i)) for i in range(6)]
@item("battery", "Battery", .1, lie=(0, H, 0))
def _(): return [cyl(.24, .62, gloss("#15151a", .25), (0, 0, .02), bev=.02), lathe([(.241, .63), (.241, .86), (.22, .9), (0, .9)], copper(rough=.2), 48), cyl(.08, .07, silver(), (0, 0, .9), bev=.015), cyl(.22, .03, silver(), (0, 0, 0)), box(.12, .01, .035, gloss("#e9dfc6"), (0, -.24, .5), 0), box(.035, .01, .12, gloss("#e9dfc6"), (0, -.24, .4575), 0)]
@item("pulley", "Pulley", .17, wall=True, lie=(-H * .97, 0, 0))
def _(): i = iron(c="#54555a", rough=.4); b = brass(); return [at(lathe([(0, -.05), (.26, -.05), (.27, -.04), (.2, 0), (.27, .04), (.26, .05), (0, .05)], b, 64), (0, 0, .4), (H, 0, 0))] + [plate([smoothp2([(-.09, .3), (-.1, .7), (0, .76), (.1, .7), (.09, .3), (0, .24)])], .03, i, .006, s * .08) for s in (-1, 1)] + [cyl(.045, .24, i, (0, .12, .4), (H, 0, 0), .01), tube(V([(0, .72), (0, .8), (.08, .86), (.08, .95), (0, 1), (-.08, .95), (-.07, .88)]), .025, i)]
@item("crank", "Winch handle", .21, wall=True, lie=(-H * .97, 0, 0))
def _(): i = iron(c="#5b5d63", rough=.35); return [tube(V([(-.45, .1), (-.2, .1), (-.1, .14), (.1, .62), (.2, .68), (.24, .68)]), .035, i, res=14), lathe([(0, 0), (.05, .01), (.065, .08), (.05, .2), (.04, .24), (0, .24)], wood("#8a4a20", "Z", .3, .6), 28, 4, (.22, 0, .68), (0, H, 0)), box(.12, .1, .1, i, (-.47, 0, .05), .012), cyl(.03, .105, paint("#0a0a0a"), (-.47, .052, .1), (H, 0, 0))]
@item("tape_measure", "Tape measure", .12)
def _(): return [at(cyl(.3, .22, gloss("#d8a01c", .25), bev=.04), (0, .11, .3), (H, 0, 0)), at(cyl(.2, .012, silver(), bev=.004), (0, -.112, .3), (H, 0, 0)), box(.16, .2, .12, gloss("#d8a01c", .25), (.24, 0, 0), .02), box(.55, .13, .008, image("ruler.png", .4, repeat=(1, 1)), (.58, 0, .03), 0), box(.012, .15, .06, silver(), (.86, 0, .0), .002)]
@item("paint_tube", "Tube of paint", .13, wall=True, lie=(-H, 0, 0))
def _(): s = foil("#c3c5c9", .3); return [blob([(0, 0, .55, .17, .13, .15), (0, 0, .38, .18, .09, .16), (0, 0, .18, .19, .045, .14)], s, .024, it=6), box(.4, .035, .08, s, (0, 0, .0), .01), lathe([(.13, .66), (.06, .74), (.06, .8), (0, .8)], s, 32), cyl(.08, .16, gloss("#efece4"), (0, 0, .8), bev=.012), at(lathe([(.183, .28), (.178, .5)], gloss("#1c5fb0"), 40), s=(1, .62, 1))]
@item("prism", "Glass prism", .15)
def _(): return [at(extrude([[(-.24, 0), (.24, 0), (0, .416)]], 1, glass("#f4fbff"), .006), (-.5, 0, 0), (H, 0, H)), box(.9, .015, .012, foil("#e65a3a"), (0, -.05, .004), 0), box(.9, .015, .012, foil("#3a8ae6"), (0, .03, .004), 0)]
@item("marble", "Glass marble", .078)
def _(): return [ball(.5, glass("#dff3f5"), (0, 0, .5), seg=48)] + [at(tube([(.17 * sin(t * 2.6 + k), .17 * cos(t * 2.6 + k), t * .36) for t in [i / 12 - 1 for i in range(25)]], .06, gloss(c), bres=4), (0, 0, .5)) for k, c in ((0, "#c2442a"), (2.1, "#1f6fb8"), (4.2, "#e4b32c"))]
@item("glass_fish", "Glass fish", .17)
def _(): g = glass("#ff9a3c"); return [at(ball(1, g, seg=40), (-.08, 0, .4), s=(.32, .13, .21)), plate([smoothp2([(.2, .4), (.42, .64), (.5, .58), (.42, .4), (.5, .22), (.42, .16)])], .05, glass("#e8431e"), .015), plate([smoothp2([(-.2, .55), (-.05, .76), (.14, .7), (.1, .53)])], .04, glass("#e8431e"), .012), ball(.035, gloss("#101010"), (-.29, -.09, .45)), ball(.02, gloss("#ffffff"), (-.3, -.118, .46)), lathe([(0, 0), (.16, 0), (.12, .06), (.04, .12), (.04, .22), (0, .22)], glass("#dff2f4"), 32, 3, (-.06, 0, 0))]
@item("goggles", "Safety goggles", .17, lie=(-H * .95, 0, 0))
def _():
    b = brass(rough=.3); l = leather("#4a2614"); o = [tube([(-.45, .02, .2), (-.5, .3, .22), (-.2, .62, .22), (.2, .62, .22), (.5, .3, .22), (.45, .02, .2)], .035, l, bres=4), box(.1, .06, .05, l, (0, 0, .2), .015)]
    for s in (-1, 1): o += [at(lathe([(.18, .1), (.21, .06), (.21, -.02), (.19, -.05), (.165, -.04), (.165, .1)], b, 48), (s * .25, 0, .21), (H, 0, 0)), at(lathe([(0, 0), (.168, 0)], glass("#3a5a48", .05), 40), (s * .25, .0, .21), (H, 0, 0)), at(ring(.2, .03, l), (s * .25, .08, .21), (H, 0, 0))]
    return o
@item("tongs", "Glassmaker's jacks", .24, wall=True, lie=(-H * .97, 0, 0))
def _(): i = iron(c="#66686e", rough=.3); w = wood("#b98a52", "Z", .4); return [tube(V([(-.1, .52), (-.12, .2), (-.06, .04), (0, 0), (.06, .04), (.12, .2), (.1, .52)]), .022, i, res=14)] + [lathe([(0, .5), (.034, .51), (.03, .75), (.016, .98), (0, 1)], w, 20, 3, (s * .1, 0, 0), (0, -s * .03, 0)) for s in (-1, 1)]
@item("magnet", "Horseshoe magnet", .13, wall=True, lie=(-H, 0, 0))
def _():
    def arc(a0, a1): return [(.4 * cos(a), .4 * sin(a) + .5) for a in [a0 + (a1 - a0) * i / 24 for i in range(25)]] + [(.2 * cos(a), .2 * sin(a) + .5) for a in [a1 + (a0 - a1) * i / 24 for i in range(25)]]
    r = gloss("#b01c1c", .3); return [plate([arc(0, pi)], .18, r, .015)] + [box(.2, .18, .3, r, (s * .3, 0, .2), .012) for s in (-1, 1)] + [box(.2, .18, .2, silver(), (s * .3, 0, 0), .012) for s in (-1, 1)]
@item("plumb_bob", "Plumb bob", .14, wall=True, lie=(0, H * 1.02, 0))
def _(): b = brass(rough=.18); return [lathe([(0, 0), (.02, .04), (.15, .42), (.17, .52), (.13, .6), (.05, .64), (.05, .7), (0, .72)], b, 48, 3), tube([(0, 0, .7), (.02, 0, .82), (-.03, 0, .92), (.04, 0, 1)], .011, cloth("#efe6d2"))]
@item("funnel", "Copper funnel", .16, lie=(0, H * .8, 0))
def _(): c = copper(rough=.2); return [lathe([(.05, 0), (.06, .28), (.33, .78), (.35, .84), (.36, .86), (.34, .86), (.05, .3), (.035, 0)], c, 56), ring(.35, .015, c, (0, 0, .86)), ring(.06, .02, c, (.41, 0, .82), (H, 0, 0))]
@item("fuse", "Glass fuse", .11, lie=(0, H, 0))
def _(): b = brass(rough=.15); return [cyl(.15, .2, b, bev=.015), cyl(.15, .2, b, (0, 0, .8), bev=.015), lathe([(.13, .15), (.13, .85)], glass("#f0fbff"), 40), tube([(0, 0, .15), (.03, 0, .4), (-.02, 0, .6), (0, 0, .85)], .014, copper())]
@item("trowel", "Garden trowel", .21, wall=True, lie=(-H * .97, 0, 0))
def _(): return [plate([smoothp2([(-.12, .5), (-.13, .25), (-.07, .06), (0, 0), (.07, .06), (.13, .25), (.12, .5), (0, .54)])], .02, metal("#7d8288", .3, .5), .006), tube(V([(0, .5), (0, .6), (0, .68)], .0), .022, iron(c="#77797e"), smooth=False), lathe([(0, .66), (.04, .67), (.045, .75), (.035, .85), (.042, .96), (0, 1)], gloss("#1f6a4a"), 28, 4)]

# ---------------------------------------------------------------- post office and desk
@item("invitation", "The lost invitation", .18, wall=True, lie=(-H, 0, 0))
def _(): return [box(1, .014, .68, image("invite_env.png", .85, age=.35), bev=.002)]
@item("rubber_stamp", "Rubber stamp", .12, lie=(0, H * 1.1, 0))
def _(): return [box(.62, .32, .1, wood("#8a5426", "X", .4), (0, 0, .06), .015), box(.58, .28, .06, rubber("#7a2320"), (0, 0, 0), .004), lathe([(0, .15), (.09, .16), (.06, .3), (.05, .5), (.13, .72), (.12, .86), (0, .92)], wood("#5a2a12", "Z", .2, .8), 40, 5)]
@item("parcel", "Brown paper parcel", .19)
def _():
    p = paint("#a87a48", .85, .4, 2, .35); s = cloth("#e2d3ac", weave=900); return [box(1, .7, .46, p, bev=.02), box(1.012, .02, .472, s, (0, 0, -.004), .003), box(.02, .712, .472, s, (.05, 0, -.004), .003), box(.24, .29, .008, image("stamp_star.png", .8), (.32, -.12, .462), 0), box(.02, .006, .2, s, (0, 0, 0), 0)] + [tube([(.05, 0, .475), (.05 + x, y, .52), (.05 + x * 1.7, y * 1.4, .475)], .011, s) for x, y in ((.1, .06), (-.09, .08), (.06, -.1), (-.08, -.07))]
@item("postcard", "Picture postcard", .15, wall=True, lie=(-H, 0, 0))
def _(): return [box(1, .012, .68, image("postcard.png", .4, coat=.3), bev=0)]
@item("paper_plane", "Paper airplane", .18, wall=False)
def _():
    m = paint("#eef0ee", .85, .05); bm = bmesh.new(); f = lambda *p: bm.faces.new([bm.verts.new(q) for q in p]); n = (-.5, 0, .12)
    for s in (-1, 1): f(n, (.5, s * .3, .26), (.5, s * .03, .23)); f(n, (.5, s * .03, .23), (.5, 0, 0)); f(n, (.5, s * .3, .262), (.42, s * .33, .3))
    o = finish(bm, m, False); md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .008; return [o]
@item("paper_clip", "Giant paper clip", .11, wall=True, lie=(-H, 0, 0))
def _():
    P = [(-.06, .3), (-.06, .72)] + [(.05 - .11 * cos(a), .72 + .11 * sin(a)) for a in [i * pi / 8 for i in range(1, 8)]] + [(.16, .72), (.16, .2)] + [(-.02 + .18 * cos(a), .2 - .18 * sin(a)) for a in [i * pi / 8 for i in range(1, 8)]] + [(-.2, .2), (-.2, .8)] + [(.02 - .22 * cos(a), .8 + .2 * sin(a)) for a in [i * pi / 8 for i in range(1, 8)]] + [(.24, .8), (.24, .3)]
    return [tube(V(P), .026, metal("#2f86c8", .15, .05), smooth=False, bres=6)]
@item("safety_pin", "Safety pin", .14, wall=True, lie=(-H, 0, 0))
def _(): s = silver(rough=.12, tarnish=.1); return [tube(V([(-.1, .84), (-.1, .16)] + [(-.1 + .1 + .1 * cos(a), .12 - .1 * sin(a)) for a in [pi - i * pi / 10 * 1 for i in range(0, 11)][::1]] + [(.1, .16), (.11, .5), (.09, .86)]), .02, s, smooth=False), ring(.06, .02, s, (0, 0, .1), (H, 0, 0)), box(.28, .1, .15, s, (0, 0, .82), .045, seg=4)]
@item("letter_opener", "Letter opener", .22, wall=True, lie=(-H, 0, 0))
def _(): g = gold(rough=.2); return [plate([[(0, 0), (.03, .08), (.036, .62), (-.036, .62), (-.03, .08)]], .012, silver(rough=.08), .004), box(.16, .03, .03, g, (0, 0, .62), .01), lathe([(0, .64), (.028, .65), (.035, .75), (.024, .88), (.04, .95), (0, 1)], ceramic("#1d4a7a"), 28, 4, s=(1, .6, 1))]
@item("pushpin", "Pushpin", .1, lie=(0, H * 1.25, 0))
def _(): m = gloss("#0f7a4a", .12); return [cyl(.018, .45, silver(rough=.1)), lathe([(0, .38), (.24, .39), (.26, .42), (.2, .47), (.11, .52), (.1, .74), (.19, .82), (.24, .92), (.22, .98), (0, 1)], m, 48, 3)]
@item("typewriter", "Toy typewriter", .2)
def _():
    m = gloss("#1d5a5e", .25); k = ceramic("#efe8d6"); s = silver(); o = [extrude([[(-.42, 0), (.42, 0), (.42, .22), (.1, .42), (-.05, .44), (-.42, .14)]], .92, m, .03, (.46, 0, 0), (H, 0, -H)), cyl(.075, 1., rubber("#1a1a1c"), (-.5, .2, .5), (0, H, 0), .01), cyl(.05, .1, s, (-.6, .2, .5), (0, H, 0), .01), cyl(.05, .1, s, (.5, .2, .5), (0, H, 0), .01), box(.7, .004, .36, paint("#f4efe0", .9), (0, .27, .52), 0, (-.15, 0, 0))]
    return o + [cyl(.032, .04, k, (-.33 + .073 * i + .02 * j, -.36 + .1 * j, .19 + .075 * j), bev=.008, steps=16) for i in range(9) for j in (0, 1, 2, 3)]
@item("desk_bell", "Service bell", .11)
def _(): s = silver(rough=.08, tarnish=.1); return [lathe([(0, 0), (.44, 0), (.46, .05), (.4, .1), (0, .1)], gloss("#141418"), 56), lathe([(.42, .15), (.4, .2), (.33, .38), (.18, .5), (0, .54)], s, 64, 4), cyl(.03, .16, s, (0, 0, .5)), ball(.06, s, (0, 0, .67), (1, 1, .5))]
@item("room_key", "Hotel room key", .15, wall=True, lie=(-H, 0, 0))
def _(): b = brass(rough=.18); return [plate([[(-.17, .02), (.17, .02), (.17, .36), (.0, .5), (-.17, .36)][::-1]], .04, gloss("#7a1420"), .008), at(textobj("12", .2, .01, gold()), (0, -.026, .2), (H, 0, 0)), ring(.05, .012, b, (0, 0, .53), (H, 0, 0)), plate([circ(.11, 32, 0, .68), circ(.045, 20, 0, .71)], .03, b, .004), box(.05, .03, .3, b, (0, 0, .78), .004), box(.05, .03, .05, b, (.05, 0, .99), .003), box(.04, .03, .04, b, (.045, 0, .9), .003)]
@item("globe", "Pocket globe", .15)
def _(): b = brass(); return [at(lathe([(.34 * sin(i * pi / 24), -.34 * cos(i * pi / 24)) for i in range(25)], image("globe.png", .35, .02, coat=.5, age=.1), 64), (0, 0, .58), (0, .4, 0)), ring(.375, .016, b, (0, 0, .58), (H, 0, 0), a0=-2.2, a1=1.2), lathe([(0, 0), (.2, 0), (.21, .03), (.08, .08), (.03, .12), (.03, .2), (0, .2)], wood("#4a2212", "X", .25, .7), 40, 3), ball(.025, b, (.145, 0, .93)), ball(.025, b, (-.145, 0, .235))]

# ---------------------------------------------------------------- cinema
@item("film_reel", "Film reel", .22, wall=True, lie=(-H, 0, 0))
def _():
    s = foil("#aeb2b8", .25); hol = [circ(.115, 28, .28 * cos(a), .28 * sin(a) + .5) for a in [k * 2 * pi / 5 + .3 for k in range(5)]] + [circ(.045, 20, 0, .5)]
    return [plate([circ(.5, 80, 0, .5)] + hol, .018, s, .004, y) for y in (-.06, .06)] + [at(lathe([(.18, -.05), (.4, -.05), (.4, .05), (.18, .05)], paint("#1f1712", .2, coat=.6), 72), (0, 0, .5), (H, 0, 0)), tube([(.4, 0, .5), (.46, 0, .2), (.6, 0, .06)], .012, paint("#1f1712", .2, coat=.6))]
@item("clapperboard", "Clapperboard", .2, wall=True, lie=(-H, 0, 0))
def _():
    k = paint("#111114", .5); w = gloss("#efeae0"); o = [box(1, .05, .66, image("clapper.png", .6), bev=.008)]
    for rot, z in ((0, .67), (-.2, .78)): o.append(at(Group([box(1, .05, .1, k, (.5, 0, 0), .006)] + [extrude([[(0, 0), (.09, 0), (.15, .1), (.06, .1)]], .006, w, 0, (.08 + .2 * i, -.026, 0), (H, 0, 0)) for i in range(4)]).root, (-.5, 0, z), (0, rot, 0)))
    return o
@item("glasses3d", "3-D glasses", .15, wall=True, lie=(-H, 0, 0))
def _():
    w = paint("#f0ece2", .7); L = [(-.5, .1), (-.5, .42), (.5, .42), (.5, .1), (.1, .06), (.05, .2), (-.05, .2), (-.1, .06)]; wins = [rrect(.3, .2, .03, 4, s * .27, .245) for s in (-1, 1)]
    return [plate([L] + wins, .016, w, .002), at(box(.32, .004, .22, glass("#ff1a1a", thin=True), bev=0), (-.27, .0, .135)), at(box(.32, .004, .22, glass("#12b8ff", thin=True), bev=0), (.27, .0, .135))] + [box(.012, .6, .08, w, (s * .495, .3, .3), .002) for s in (-1, 1)]
@item("megaphone", "Megaphone", .2, lie=(0, H * .8, 0))
def _(): r = gloss("#16407a", .25); return [lathe([(.07, 0), (.08, .02), (.075, .12), (.3, .86), (.33, .92), (.31, .92), (.06, .12), (.05, .02)], r, 56), ring(.32, .02, gold(), (0, 0, .92)), ring(.08, .016, gold(), (0, 0, .12)), tube(V([(.13, .3), (.3, .32), (.32, .5), (.21, .55)]), .02, gold())]

# ---------------------------------------------------------------- toys, keepsakes, the harbor
@item("yoyo", "Yo-yo", .09, lie=(-H * .8, 0, 0))
def _(): r = gloss("#c4481a", .1); return [at(lathe([(0, s * .02), (.1, s * .03), (.4, s * .05), (.44, s * .1), (.38, s * .2), (.2, s * .23), (0, s * .2)], r, 56, 0), (0, 0, .45), (H, 0, 0)) for s in (-1, 1)] + [at(extrude([star(5, .16, .07)], .01, gold()), (0, -.205, .45), (H, 0, 0)), ring(.1, .03, cloth("#efe6d2"), (0, 0, .45), (H, 0, 0)), tube([(.1, 0, .5), (.3, 0, .8), (.5, -.03, .7), (.6, 0, .95)], .011, cloth("#efe6d2")), ring(.05, .011, cloth("#efe6d2"), (.62, 0, .99), (H, 0, 0))]
@item("rubber_duck", "Rubber duck", .12)
def _(): y = paint("#e8b414", .2, .05, coat=.5); return [blob([(.05, 0, .22, .33, .24, .2), (.32, 0, .34, .14, .11, .1, (0, -.6, 0)), (-.18, 0, .52, .17, .16, .16)], y, .035), at(ball(1, y), (.08, -.2, .28), (0, -.25, 0), (.18, .05, .1)), at(ball(1, y), (.08, .2, .28), (0, -.25, 0), (.18, .05, .1)), at(ball(1, gloss("#d8571a"), seg=24), (-.36, 0, .5), s=(.09, .09, .035)), ball(.028, gloss("#0c0c0c"), (-.3, -.095, .58)), ball(.028, gloss("#0c0c0c"), (-.3, .095, .58))]
@item("kite", "Toy kite", .26, wall=True, lie=(-H, 0, 0))
def _():
    q = [((0, 1), (.33, .68), (0, .68)), ((0, 1), (0, .68), (-.33, .68)), ((0, .22), (0, .68), (.33, .68)), ((0, .22), (-.33, .68), (0, .68))]; c = ("#c4281e", "#e0a21e", "#1a6fa0", "#e8e0cc"); o = [plate([list(t)], .008, cloth(k, weave=2000, sheen=.2), 0) for t, k in zip(q, c)]
    o += [box(.012, .012, .78, wood("#b98a52", "Z"), (0, .01, .22), 0), box(.66, .012, .012, wood("#b98a52"), (0, .01, .674), 0), tube(V([(0, .22), (.05, .14), (-.05, .07), (.06, 0)]), .006, cloth("#efe6d2"))]
    return o + [plate([[(x - .05, z - .03), (x - .05, z + .03), (x + .05, z - .03), (x + .05, z + .03)]], .008, cloth(k, weave=1500), 0) for x, z, k in ((.045, .15, "#c4281e"), (-.045, .07, "#1a6fa0"))]
@item("sailboat", "Model sailboat", .24)
def _(): w = wood("#8a3f1c", "X", .25, .8); s = cloth("#ece4d0", weave=900); return [blob([(0, 0, .12, .34, .1, .07), (.2, 0, .13, .18, .06, .05), (-.2, 0, .12, .16, .09, .06)], w, .025, it=5), box(.05, .02, .1, w, (0, 0, .0), .005), box(.34, .16, .03, wood("#3a1d10"), (0, 0, -.02), .006), cyl(.011, .82, wood("#c69a5a", "Z"), (0, 0, .15)), plate([smoothp2([(.02, .26), (.3, .26), (.17, .55), (.02, .94)], 5)], .008, s, 0), plate([smoothp2([(-.03, .28), (-.36, .24), (-.18, .5), (-.03, .84)], 5)], .008, cloth("#a8281e", weave=900), 0), tube(V([(0, .26), (.31, .25)]), .008, wood("#c69a5a"), smooth=False)]
@item("penguin", "Penguin figurine", .13)
def _(): k = gloss("#14161c", .15); w = gloss("#f3f1ea", .15); o = gloss("#dd8a1c"); return [blob([(0, 0, .36, .24, .2, .32), (0, 0, .74, .16, .15, .16)], k, .035), blob([(0, -.06, .34, .19, .17, .26), (0, -.07, .72, .11, .1, .1)], w, .03), cone(.04, .12, o, (0, -.14, .72), (H, 0, 0))] + [at(ball(1, k), (s * .25, 0, .4), (0, s * -.25, 0), (.04, .1, .2)) for s in (-1, 1)] + [at(ball(1, o), (s * .1, -.12, .03), s=(.09, .12, .03)) for s in (-1, 1)] + [ball(.02, k, (s * .055, -.158, .78)) for s in (-1, 1)] + [ring(.155, .035, knit("#b3182a", f=4), (0, 0, .6)), box(.07, .04, .2, knit("#b3182a", f=4), (.1, -.19, .42), .015)]
@item("teddy", "Teddy bear", .19)
def _(): m = cloth("#8a5426", weave=420, sheen=1.); l = cloth("#c99a62", weave=420, sheen=1.); E = [(0, 0, .34, .22, .18, .24), (0, 0, .72, .19, .17, .17)] + [(s * .15, 0, .87, .07, .04, .07) for s in (-1, 1)] + [(s * .25, -.04, .42, .07, .08, .16) for s in (-1, 1)] + [(s * .16, -.22, .12, .09, .18, .09) for s in (-1, 1)]; return [blob(E, m, .03, it=6), at(ball(1, l), (0, -.14, .67), s=(.09, .08, .07)), ball(.025, gloss("#120d0a"), (0, -.215, .7))] + [ball(.02, gloss("#120d0a"), (s * .07, -.15, .77)) for s in (-1, 1)] + [at(ball(1, l), (s * .16, -.385, .12), s=(.06, .02, .06)) for s in (-1, 1)] + [at(ball(1, gloss("#a01a24")), (s * .06, -.17, .54), (0, s * .4, 0), (.07, .03, .045)) for s in (-1, 1)]
@item("robot", "Tin robot", .19)
def _(): m = metal("#5f8f9a", .3, .3, 2); r = gloss("#b3261c"); s = silver(); return [box(.4, .28, .36, m, (0, 0, .24), .03), box(.28, .24, .22, m, (0, 0, .64), .03), cyl(.05, .05, s, (0, 0, .6)), cyl(.012, .1, s, (0, 0, .86)), ball(.03, r, (0, 0, .98)), box(.22, .01, .16, s, (0, -.143, .34), .008)] + [ball(.035, glow("#ffcc55", 3), (q * .07, -.12, .77), (1, .5, 1)) for q in (-1, 1)] + [box(.14, .01, .03, paint("#101010"), (0, -.123, .68), 0)] + [cyl(.02, .012, c, (-.06 + .06 * i, -.15, .42), (H, 0, 0)) for i, c in enumerate((r, gloss("#e0a81e"), gloss("#1f8a4a")))] + [box(.1, .12, .3, m, (q * .26, 0, .28), .03) for q in (-1, 1)] + [ring(.045, .02, s, (q * .26, 0, .24), (H, 0, 0), a0=-1, a1=4.1) for q in (-1, 1)] + [box(.15, .24, .24, r, (q * .11, -.02, 0), .025) for q in (-1, 1)]
@item("paper_crane", "Paper crane", .16)
def _():
    m = paint("#d8432e", .7, .05); bm = bmesh.new(); f = lambda *p: bm.faces.new([bm.verts.new(q) for q in p])
    for s in (-1, 1): f((-.14, 0, .3), (.14, 0, .3), (0, s * .1, .06)); f((-.13, 0, .3), (.13, 0, .3), (.02, s * .42, .66)); f((-.12, 0, .3), (0, s * .08, .08), (-.44, 0, .72)); f((.12, 0, .3), (0, s * .08, .08), (.48, 0, .78))
    f((-.44, 0, .72), (-.4, .015, .66), (-.56, 0, .6)); f((-.44, 0, .72), (-.4, -.015, .66), (-.56, 0, .6)); o = finish(bm, m, False); md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .012; return [o]
@item("trophy", "Silver trophy", .2, lie=(0, H * 1.02, 0))
def _(): s = silver(rough=.1, tarnish=.25); return [box(.4, .4, .14, wood("#1f100a", "X", .2, .8), bev=.015), lathe([(0, .14), (.13, .14), (.12, .18), (.04, .24), (.035, .36), (.1, .44), (.23, .6), (.27, .9), (.29, .92), (.26, .92), (.21, .62), (0, .5)], s, 56, 4), box(.2, .01, .07, gold(), (0, -.203, .04), .003)] + [tube(V([(q * .26, .84), (q * .42, .84), (q * .43, .66), (q * .3, .54), (q * .18, .54)]), .02, s) for q in (-1, 1)]
@item("medal", "Gold medal", .15, wall=True, lie=(-H, 0, 0))
def _(): g = gold(rough=.15); return [at(lathe([(0, 0), (.24, 0), (.25, .015), (.25, .05), (.22, .055), (.21, .04), (0, .04)], g, 64), (0, 0, .26), (H, 0, 0)), at(extrude([star(5, .17, .075)], .03, silver(rough=.12), .005), (0, -.04, .26), (H, 0, 0)), ring(.04, .012, g, (0, -.02, .54), (H, 0, 0))] + [plate([[(-.03 + s * .0, .54), (.05 * 1 + s * 0, .54), (s * .2 + .06, 1), (s * .2 - .06, 1)]], .012, cloth(c, weave=1200), 0, -.02 + s * .006) for s, c in ((-1, "#1c4a9a"), (1, "#b01c28"))]
@item("radio", "Transistor radio", .18, lie=(-H, 0, 0))
def _(): m = gloss("#1f8a86", .2); g = gold(rough=.2); return [box(1, .3, .64, m, bev=.05, seg=5), box(.5, .02, .46, g, (-.2, -.15, .09), .01), at(cyl(.15, .04, ceramic("#efe8d4"), bev=.01), (.27, -.14, .4), (H, 0, 0)), at(cyl(.045, .03, g, bev=.006), (.27, -.18, .4), (H, 0, 0)), cyl(.045, .03, g, (.17, -.14, .13), (H, 0, 0)), cyl(.045, .03, g, (.36, -.14, .13), (H, 0, 0)), cyl(.01, .42, silver(), (.42, .08, .62), (0, .35, 0)), ball(.018, silver(), (.565, .08, 1.02))] + [box(.44, .012, .014, paint("#17302f"), (-.2, -.162, .14 + .045 * i), 0) for i in range(9)] + [tube([(-.38, 0, .63), (-.36, 0, .74), (.1, 0, .74), (.12, 0, .63)], .018, leather("#4a2614"))]
@item("thermos", "Thermos flask", .22, lie=(0, H, 0))
def _(): return [cyl(.155, .66, cloth("#8f1f24", "#1f3a2a", weave=1800, stripes=16, axis=2) if False else gloss("#20508a", .3), bev=.012, steps=56), ring(.156, .008, silver(), (0, 0, .08)), ring(.156, .008, silver(), (0, 0, .58)), lathe([(.15, .66), (.11, .73), (.11, .76), (0, .76)], silver(), 48), lathe([(0, .74), (.125, .74), (.12, .98), (.1, 1), (0, 1)], gloss("#efe9da"), 48), tube(V([(.12, .94), (.2, .93), (.2, .8), (.12, .79)]), .016, gloss("#efe9da"))]
@item("cowbell", "Cowbell", .14, wall=True)
def _(): m = metal("#a9743a", .35, .6, 2); return [lathe([(.0, .74), (.17, .74), (.2, .7), (.31, .02), (.32, 0), (.29, 0), (.18, .66)], m, 4, angle=20, rot=(0, 0, pi / 4), s=(1.15, .75, 1)), tube(V([(-.12, .73), (-.12, .9), (0, .97), (.12, .9), (.12, .73)]), .03, m), ball(.06, iron(), (0, 0, .02))]
@item("seashell", "Seashell", .12, wall=True, lie=(-H * .9, 0, 0))
def _():
    bm = bmesh.new(); n, k = 90, 12; g = []
    for j in range(k + 1):
        r = j / k; g.append([bm.verts.new((r * .5 * cos(a) * (1 + .025 * cos(i / n * 18 * 2 * pi)) * 1.0, -.2 * sin(r * pi * .92) ** .8 * (1 + .1 * cos(i / n * 18 * 2 * pi)) * (1 - .3 * abs(cos(a))), .06 + r * .86 * sin(a) * (.62 + .38 * sin(a)))) for i in range(n + 1) for a in [pi * (.04 + .92 * i / n)]])
    for j in range(k):
        for i in range(n): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    o = finish(bm, paint("#e2a98a", .3, .1, 2.5, .45, coat=.5), angle=180); md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .02; return [o, plate([[(-.12, 0), (.12, 0), (.08, .12), (-.08, .12)]], .06, paint("#e2a98a", .3, coat=.5), .01)]
@item("starfish", "Starfish", .14, wall=True, lie=(-H, 0, 0))
def _():
    m = paint("#c8622a", .7, .6, 3, .3); E = [(0, 0, .5, .16, .07, .16)]; r = random.Random(4)
    for i in range(5): a = H + i * 2 * pi / 5; E += [((.12 + .075 * k) * cos(a), 0, .5 + (.12 + .075 * k) * sin(a), .1 - .015 * k, .065 - .008 * k, .1 - .015 * k) for k in range(5)]
    return [blob(E, m, .026, it=5)] + [ball(.012, paint("#efc79a", .6), (q * cos(a), -.062 + .055 * (q / .42) ** 2 * .9, .5 + q * sin(a)), seg=8) for a in [H + i * 2 * pi / 5 for i in range(5)] for q in (.05, .13, .2, .27, .34)]
@item("lighthouse", "Toy lighthouse", .21, lie=(0, H * 1.03, 0))
def _(): w = gloss("#f0ebdf", .3); r = gloss("#b5231c", .3); f = lambda z: .17 - .075 * z / .68; return [lathe([(0, 0), (.26, 0), (.24, .06), (0, .06)], stone("#77736a", 3, False), 24)] + [lathe([(f(.136 * i), .06 + .128 * i), (f(.136 * (i + 1)), .06 + .128 * (i + 1))], r if i % 2 else w, 40) for i in range(5)] + [lathe([(0, .7), (.14, .7), (.14, .73), (0, .73)], paint("#1a1a1e", .4), 40), lathe([(.075, .73), (.075, .87)], glass("#fff3c8", thin=True), 24), ball(.045, glow("#ffd977", 8), (0, 0, .8)), lathe([(.1, .87), (.0, .99)], r, 32), ball(.018, gold(), (0, 0, 1))] + [cyl(.005, .07, paint("#1a1a1e"), (.13 * cos(a), .13 * sin(a), .73), steps=6) for a in [k * pi / 7 for k in range(14)]] + [ring(.13, .006, paint("#1a1a1e"), (0, 0, .8))]
@item("anchor", "Brass anchor", .16, wall=True, lie=(-H * .97, 0, 0))
def _(): b = brass(rough=.25, tarnish=.6); return [tube(V([(-.36, .3), (-.27, .1), (0, .02), (.27, .1), (.36, .3)]), .045, b, radii=[.6, 1, 1.2, 1, .6]), cyl(.036, .76, b, (0, 0, .04)), cyl(.028, .46, b, (-.23, 0, .72), (0, H, 0)), ball(.045, b, (-.24, 0, .72)), ball(.045, b, (.24, 0, .72)), ring(.075, .02, b, (0, 0, .89), (H, 0, 0))] + [plate([[(s * .36, .42), (s * .44, .24), (s * .27, .27)]], .05, b, .008) for s in (-1, 1)]
@item("butterfly", "Butterfly brooch", .11, wall=True, lie=(-H * .95, 0, 0))
def _():
    g = gold(rough=.15); o = [lathe([(0, .16), (.03, .2), (.035, .5), (.03, .74), (0, .78)], g, 20, 3, (0, -.03, 0))]
    for s in (-1, 1):
        for P, c in (([(.03, .52), (.2, .84), (.42, .94), (.5, .78), (.4, .56), (.2, .48)], "#1d6fd0"), ([(.03, .46), (.2, .44), (.38, .34), (.34, .14), (.2, .1), (.08, .26)], "#18a08c")): p = smoothp2([(s * x, z) for x, z in P]); cx, cz = sum(x for x, z in p) / len(p), sum(z for x, z in p) / len(p); o += [plate([p], .03, g, .006), plate([[(cx + (x - cx) * .8, cz + (z - cz) * .8) for x, z in p]], .02, gloss(c, .06), .005, -.02)]
        o.append(tube(V([(s * .015, .76), (s * .07, .9), (s * .14, .97)], -.03), .008, g))
    return o
@item("rain_boot", "Red rain boot", .21, lie=(H, 0, 0))
def _():
    r = gloss("#b3221c", .12); w = rubber("#e8e0cc"); return [lathe([(.1, .1), (.145, .22), (.135, .42), (.15, .62), (.165, .84), (.15, .84), (.12, .4)], r, 56, 5, (-.1, 0, 0), s=(1, .88, 1)), blob([(-.12, 0, .15, .14, .12, .13), (.0, 0, .15, .15, .12, .14), (.14, 0, .13, .16, .12, .11), (.27, 0, .115, .13, .115, .09)], r, .028, it=10), extrude([smoothp2([(-.27, -.09), (-.05, -.115), (.12, -.105), (.3, -.13), (.42, -.06), (.42, .06), (.3, .13), (.12, .105), (-.05, .115), (-.27, .09)])], .05, w, .01), box(.17, .22, .045, w, (-.17, 0, -.02), .012), at(ring(.16, .02, w), (-.1, 0, .84), s=(1, .88, 1))]
# more objects: the general ones from Frosted Lane Finds, and the new autumn ones
import items_frost, items_fall  # noqa: E402,F401
