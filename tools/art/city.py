"""The harbor city at night, seen across the water: the menu, windows, posters and photographs. usage: python3 city.py [width] [roof]"""
import sys; sys.path.insert(0, ".")
from props import *
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1920; ROOF = len(sys.argv) > 2; r = random.Random(31 if ROOF else 11)   # ROOF: another stretch of waterfront, seen from the tower itself
reset(); setup(W, W * 9 // 16, 48 if W > 1000 else 24, exposure=.55); s = bpy.context.scene
def facade(name, wall, warm, dens, fx, fz):
    """lit windows in a grid; every building gets its own pattern"""
    b = NB(name); g = b.n("TexCoord").outputs["Object"]; nm = b.n("NewGeometry").outputs["Normal"]; sp = b.n("SeparateXYZ", Vector=g); sn = b.n("SeparateXYZ", Vector=nm); side = b.math("GREATER_THAN", b.math("ABSOLUTE", sn.outputs[0]), .5)
    m = b.n("Mix"); b.t.links.new(side, m.inputs[0]); b.t.links.new(sp.outputs[0], m.inputs[2]); b.t.links.new(sp.outputs[1], m.inputs[3]); x = b.math("MULTIPLY", b.math("ADD", m.outputs[0], 500), fx); z = b.math("MULTIPLY", sp.outputs[2], fz)
    cx, cz = b.math("FLOOR", x), b.math("FLOOR", z); ux, uz = b.math("FRACT", x), b.math("FRACT", z); inside = b.math("MULTIPLY", b.math("MULTIPLY", b.math("GREATER_THAN", ux, .28), b.math("LESS_THAN", ux, .74)), b.math("MULTIPLY", b.math("GREATER_THAN", uz, .25), b.math("LESS_THAN", uz, .78)))
    cv = b.n("CombineXYZ"); b.t.links.new(cx, cv.inputs[0]); b.t.links.new(cz, cv.inputs[1]); b.t.links.new(b.math("MULTIPLY", b.rnd(), 97), cv.inputs[2]); wn = b.n("TexWhiteNoise", Vector=cv.outputs[0]); v = wn.outputs[0]; on = b.math("LESS_THAN", v, dens); up = b.math("LESS_THAN", b.math("ABSOLUTE", sn.outputs[2]), .5)
    lit = b.math("MULTIPLY", b.math("MULTIPLY", inside, on), up); col = b.ramp(b.math("DIVIDE", v, dens), [(0, hx(warm)), (.6, hx("#ffd08a")), (.85, hx("#fff0d0")), (1, hx("#a8d0ff"))]); st = b.math("MULTIPLY", lit, b.math("ADD", .5, b.math("MULTIPLY", v, 3.2)))
    b.bsdf(Base_Color=b.mix(inside, hx(wall), (.01, .014, .025)), Roughness=b.ramp(inside, [(0, (.8,)), (1, (.12,))]), Emission_Color=col, Emission_Strength=st, Normal=b.bump(inside, .6, .05)); return b.m
F = [facade("f%d" % i, *a) for i, a in enumerate((("#4a3a34", "#ff9a40", .42, 1.05, .72), ("#3a4252", "#ffb050", .34, .9, .62), ("#5a4a3c", "#ff9438", .45, 1.2, .78), ("#2c3648", "#ffc070", .28, .8, .55), ("#6a3c30", "#ffa04a", .4, 1.1, .7)))]
trim = paint("#8a7a66", .7); dark = paint("#1a1f2a", .6)
def tower(x, y, w, d, h, m):
    """a stepped old-fashioned block with cornice, roof tank or mast"""
    g = [box(w, d, h, m, (x, y, 0), 0), box(w + .5, d + .5, .4, trim, (x, y, h), 0)]; z = h + .4; k = r.random()
    if h > 16 and k < .75:
        for i in range(r.choice((1, 2, 3))): w *= .74; d *= .74; q = h * r.uniform(.1, .22); box(w, d, q, m, (x, y, z), 0); box(w + .4, d + .4, .3, trim, (x, y, z + q), 0); z += q + .3
        if r.random() < .6: lathe([(w * .5, 0), (w * .3, 2.2), (.1, 3.6), (.06, 7), (0, 7)], copper(tarnish=.9) if r.random() < .5 else dark, 8, loc=(x, y, z)); ball(.22, glow("#ff4030", 30), (x, y, z + 7.1), seg=8)
    elif k > .55: cyl(1.1, 2, wood("#4a3020", "Z"), (x + w * .15, y, z + 1.4)); cone_(1.25, 1., dark, (x + w * .15, y, z + 3.4)); [cyl(.08, 1.5, dark, (x + w * .15 + a * .8, y + b * .8, z)) for a in (-1, 1) for b in (-1, 1)]
def cone_(R_, h, m, loc): lathe([(0, 0), (R_, 0), (0, h)], m, 24, loc=loc)
for row, (y, h0, h1, n) in enumerate(((58, 7, 13, 26), (72, 12, 24, 24), (92, 18, 40, 24), (120, 24, 56, 26))):
    x = -(62 + row * 16)
    while x < 62 + row * 16:
        w = r.uniform(4.5, 8.5) * (1 + row * .12); gap = abs(x + w / 2)
        h = r.uniform(h0, h1) * (1 - .25 * min(1, abs(x) / 90)); 
        if gap < 9 + row * 1.5 and not ROOF: h *= .42 if row else 0
        if h > 2: tower(x + w / 2, y + r.uniform(-2, 2), w, r.uniform(6, 9), h, r.choice(F))
        x += w + r.uniform(.1, .9)
# the clock tower of Midnight Lane, with the mast where the star once came down
def clock_tower():
    st = stone("#a2927a", .35, True); tx, ty = 0, 56
    box(7.4, 7.4, 5, st, (tx, ty, 0), .1); box(5.4, 5.4, 21, st, (tx, ty, 5), .1); [box(6.2, 6.2, .5, trim, (tx, ty, z), .08) for z in (5, 17.2, 25.6)]
    for z in (7, 10, 13): [box(.9, .1, 1.9, glow("#ffb45a", 5), (tx + s_ * 1.2, ty - 2.72, z), 0) for s_ in (-1, 1)]
    def face(t, R_, loc): b = NB("cf"); im = b.n("TexImage", Vector=b.n("TexCoord").outputs["UV"]); im.image = bpy.data.images.load(os.path.join(TEXDIR, "clock4.png")); e = b.n("Emission", Color=im.outputs[0], Strength=1.5); b.t.links.new(e.outputs[0], b.out.inputs[0]); o = disc("clock4", R_); o.data.materials.clear(); o.data.materials.append(b.m); return at(o, loc)
    face("clock4", 2.05, (tx, ty - 2.76, 21.4)); ring(2.15, .16, brass(), (tx, ty - 2.78, 21.4), (H, 0, 0))
    box(4.4, 4.4, 2.6, st, (tx, ty, 26.1), .1); lathe([(3.4, 0), (2.4, 1.6), (.7, 4.6), (.35, 5.6), (0, 5.6)], copper(c="#5a8a78", tarnish=.6), 4, loc=(tx, ty, 28.7), rot=(0, 0, pi / 4)); cyl(.1, 7, brass(), (tx, ty, 34)); [box(1.2, .1, 1.7, glow("#ffc070", 6), (tx + s_ * 1., ty - 2.22, 26.6), 0) for s_ in (-1, 1)]
    [ball(.13, glow("#ffd890", 30), (tx, ty - .15, 34.4 + i * .8), seg=8) for i in range(8)]
if not ROOF: clock_tower()
# waterfront: quay, warehouses, lamps, boats, string lights
box(190, 14, 1.3, stone("#6a645a", .5), (0, 53, -1.4), 0); 
for i in range(46):
    x = -88 + i * 3.9; cyl(.07, 2.6, dark, (x, 46.6, 0)); ball(.2, glow("#ffd9a0", 34), (x, 46.6, 2.7), seg=10)
    if i % 3 == 0: point((x, 45.6, 2.7), 260, "#ffb86a", .3)
for i in range(16):
    x = -86 + i * 11.4
    if abs(x) > 7 or ROOF: h = r.uniform(3.4, 5.6); box(9, 5, h, r.choice(F), (x, 50.5, 0), 0); extrude([[(-4.9, 0), (4.9, 0), (0, 1.9)]], 5.4, dark, 0, (x, 53.2, h), (H, 0, 0))
cols = ("#ff5a4a", "#ffd060", "#5ac8ff", "#7dff9a", "#ff8ad0")
for x0, x1 in ((-50, -30), (-30, -10), (10, 30), (30, 50), (-10, 10)):
    for i in range(26): t = i / 25; ball(.13, glow(cols[i % 5], 26), (x0 + (x1 - x0) * t, 46.2, 5.4 - 2. * 4 * t * (1 - t)), seg=8)
def boat(x, y, k, c, a=0):
    g = [blob([(0, 0, .3, 2.6, .8, .55), (1.4, 0, .45, 1.6, .6, .5)], paint(c, .3, coat=.5), .22, it=6), box(1.8, 1., 1., paint("#e8e2d2", .5), (-.5, 0, .7), .05), box(1.3, .02, .4, glow("#ffcf8a", 9), (-.5, -.51, 1.1), 0), cyl(.05, 4.5, wood("#b98a52", "Z"), (.4, 0, .7))]
    for i in range(16): t = i / 15; g.append(ball(.07, glow(cols[i % 5] if i % 2 else "#ffe0a0", 26), (.4 + (2.4 if i % 2 else -2.6) * t, 0, 5.1 - 4.1 * t), seg=6))
    Group(g).place((x, y, -.3), a, k)
boat(-21, 31, 1.15, "#8a2420", .2); boat(17, 36, 1.0, "#1f4a7a", -.25); boat(31, 27, 1.3, "#e6e0d0", .1); boat(-39, 38, 1.1, "#1f5a4a", -.1); boat(7.5, 25, .8, "#c98a2a", .3)
wt = NB("water"); v = wt.coord(scale=(.55, 1.5, 1)); n1 = wt.noise(v, .9, 6, .6, .4); n2 = wt.noise(v, 4.5, 4, .6); wt.bsdf(Base_Color=(.006, .016, .032, 1), Roughness=.07, IOR=1.33, Normal=wt.bump(wt.math("ADD", n1, wt.math("MULTIPLY", n2, .25)), .32, .5)); box(400, 130, .1, wt.m, (0, -18, -1.45), 0)
b = NB("sky"); g = b.n("TexCoord").outputs["UV"]; sp = b.n("SeparateXYZ", Vector=g); cl = b.noise(b.coord("UV", (3, 8, 1)), 2., 8, .62); stars = b.ramp(b.n("TexVoronoi", Vector=b.coord("UV", (260, 130, 1)), Scale=1.).outputs[0], [(.0, (1,)), (.07, (0,))])
col = b.mix(b.ramp(cl, [(.45, (0,)), (.8, (.5,))]), b.ramp(sp.outputs[1], [(.05, hx("#6a4a5c")), (.22, hx("#33375e")), (.5, hx("#141d40")), (.95, hx("#070c20"))]), hx("#3a4168")); col = b.mix(b.math("MULTIPLY", stars, .6), col, (.9, .95, 1)); e = b.n("Emission", Color=col, Strength=.9); b.t.links.new(e.outputs[0], b.out.inputs[0]); box(620, 1, 200, b.m, (0, 210, -20), 0)
world("#3a4a80", .35); area((0, -30, 60), (0, 60, 10), 60, 9000, "#7f9ae0"); area((-60, 20, 30), (0, 60, 10), 30, 9000, "#ffa860")
camera((0, -20, 6.5), (0, 56, 15.2), 26); bpy.context.scene.camera.data.shift_y = 0; render("/tmp/vista2.png" if ROOF else "/tmp/vista.png")
