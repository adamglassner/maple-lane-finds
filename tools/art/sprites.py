"""3D pieces for the puzzles and menus, rendered straight down (or from the front) onto transparency.
usage: python3 sprites.py <out folder> [name ...]"""
import sys; sys.path.insert(0, ".")
from scenes_util import *
from props_fall import *
import props_fall as pf
import items
from items import *
OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True); only = sys.argv[2:]
def want(n):
    if only and n not in only: return False
    reset(); return True
def shot(name, w, h, unit=1., film=True, spp=48, ex=.3, lights=True, warm="#ffe2bc", front=0):
    """orthographic; 1 unit = the picture's height. front: tilt towards the viewer instead of straight down"""
    sc = bpy.context.scene; setup(w, h, spp, exposure=ex + .85); sc.render.film_transparent = film; sc.render.image_settings.color_mode = "RGBA" if film else "RGB"
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = unit * max(w, h) / h; o = link(bpy.data.objects.new("c", c)); sc.camera = o
    if front: o.location = (0, -20 * cos(front), .5 * unit - .07 + 20 * sin(front)); o.rotation_euler = (H - front, 0, 0)
    else: o.location = (0, 0, 20)
    if lights:
        if front: area((-1.6, -2, 2.4), (0, 0, .5), 1.1, 90, warm); area((2, -1.4, 1.4), (0, 0, .5), 1., 26, "#a9c4ff"); area((0, 1.6, 2.4), (0, 0, .5), .8, 40, "#fff0dc")
        else: area((-1.6, 1.6, 2.6), (0, 0, 0), 1.2, 75, warm); area((2.2, -.6, 2.2), (0, 0, 0), 1.2, 22, "#a9c0f0")
    world("#8890a0", .45); render(OUTD + "/" + name + ".png")
walnut = lambda: wood("#5a3420", "X", .35, coat=.3, vary=.45)
cu = lambda: copper(rough=.22, tarnish=.35)
def leafcorner(sx, sy, w, h):
    q = [(x * .09, y * .09 - .045) for x, y in pf.leafshape()]; at(extrude([q], .012, cu(), .003), (sx * (w - .07), sy * (h - .07), .03), (0, 0, (pi * .75 if sx * sy > 0 else pi * .25) + (pi if sy < 0 else 0)))
if want("paper"): terrain(1.36, .96, lambda x, y: .004 * sin(x * 5 + y * 3) + .003 * sin(y * 11) + .012 * max(0, abs(x) - .6) ** 2 * 30, 100, paint("#ece0c4", .85, .2, 2, .45), (0, 0, 0)); shot("paper", 1120, 790, 1., True, 40, .35)
if want("board"):   # oiled walnut with copper leaves at the corners
    box(1.56, .96, .03, walnut(), (0, 0, 0), .015); [box(1.56, .012, .045, cu(), (0, s * .474, 0), .004) for s in (-1, 1)]; [box(.012, .96, .045, cu(), (s * .774, 0, 0), .004) for s in (-1, 1)]; [leafcorner(a, b, .775, .475) for a in (-1, 1) for b in (-1, 1)]; shot("board", 1600, 1000, 1., True, 40, .2)
if want("plate"):   # button
    box(1, .2, .03, cu(), (0, 0, 0), .02, seg=4); box(.975, .172, .036, wood("#6b3a1e", "X", .3, coat=.6), (0, 0, 0), .012, seg=3); [at(extrude([[(x * .05, y * .05 - .025) for x, y in pf.leafshape()]], .006, gold()), (s * .455, 0, .036), (0, 0, s * .6)) for s in (-1, 1)]; shot("plate", 520, 108, .2077, True, 40, .35)
if want("seal"):
    lathe([(0, .03), (.34, .03), (.37, .06), (.43, .05), (.45, 0)], paint("#8a1f1a", .25, coat=.7), 96); ring(.4, .014, gold(), (0, 0, .055)); extrude([[(x * .62, y * .62 - .31) for x, y in pf.leafshape()]], .05, gold(rough=.2), .008, (0, 0, .03)); shot("seal", 300, 300)
if want("desk"):   # the farmhouse table the puzzles sit on
    for i in range(9): box(2.2, .148, .03, wood("#7a4a28", "X", .45, 0.1, worn=.3), (0, -.6 + i * .15, -.03), .004)
    def it(n, x, y, a, s=1.): g = items.build(n, True); g.root.location = (x, y, 0); g.root.rotation_euler = (0, 0, a); g.root.scale = (g.scale * s,) * 3
    for t, w, x, y, a in (("map_farm", .62, -.72, .3, .25), ("recipe", .3, .8, -.3, -.3), ("newspaper", .34, -.82, -.38, -.12)):
        p = box(w, w * (.667 if t == "map_farm" else .643 if t == "recipe" else 1.333), .0012, image(t + ".png", .85, age=.4), (x, y, 0), 0, (0, 0, a))
    for q in (("ledger", -.72, .1, .3, 1.2), ("pocketknife", .8, .25, .3, 1.3), ("thimble", .7, .42, 1.9, 1.3), ("acorn", -.8, .42, .3, 1.3), ("maple_leaf", .84, -.02, .8, 1.2), ("oak_leaf", .88, .45, -.4, 1.2), ("gold_apple", -.5, .45, .2, 1.3), ("pinecone", .5, .46, 1.8, 1.), ("candy_corn", -.86, -.12, .6, 1.4)): it(*q)
    fallen(-1, 1, -.55, .55, 0, 60, .05); area((-.5, .9, 1.6), (0, 0, 0), .4, 26, "#ffd19a"); area((1.5, -1, 1.6), (0, 0, 0), 1, 7, "#8caaf0"); world("#5a5048", .3); shot("desk", 1920, 1080, 1., False, 40, .55, False)
if want("wood"): [box(3, .25, .03, wood("#4a2c18", "X", .4, 0.1), (0, -1 + i * .25, 0), .004) for i in range(9)]; [box(3, .003, .004, cu(), (0, y, .032), 0) for y in (-.47, -.462, .462, .47)]; shot("wood", 1920, 1080, 1., False, 32, -.1)
if want("disc"): lathe([(0, .03), (.36, .03), (.38, .05), (.44, .05), (.46, .02), (.46, 0)], cu(), 72); lathe([(0, .032), (.36, .032)], paint("#f0e6cd", .5), 64); shot("disc", 160, 160)
if want("stump"):
    lathe([(0, 0), (.5, 0), (.5, .02), (0, .03)], wood("#b08a5a", "X", .6, f=.3), 96); [ring(r, .004, wood("#7a5a3a", "X", .6), (0, 0, .03)) for r in [.03 + .045 * k for k in range(11)]]
    lathe([(.5, -.2), (.5, .02), (.47, .03)], wood("#5a3a22", "Z", .9, f=.6), 96, flute=18, fdepth=.03); shot("stump", 900, 900, 1.02, True, 40, .3)
# apples for the crates, eight kinds that are easy to tell apart
APPLES = (("#b81e1a", "#d84a22", 0), ("#d89412", "#eab52a", 1), ("#5a9a2a", "#8ab83a", 0), ("#7a4a22", "#9a6a3a", .6), ("#e06a7a", "#f0a0a0", 0), ("#3a0c1a", "#6a1a2a", 0), ("#e8dca0", "#f4ecc8", 0), ("#d8601a", "#e8902a", .3))
for k, (a, b, fr) in enumerate(APPLES):
    if not want("apple_%d" % k): continue
    for o in pf.apple_body(a, b, freckle=fr): pass
    at(extrude([[(x * .2, y * .38) for x, y in pf.leafshape("x")]], .01, pf.leafmat("#3a6a24", "#5a8a30")), (.12, 0, .96), (0, .8 if k % 2 else -.8, .3 if k % 2 else -.4))
    shot("apple_%d" % k, 200, 200, 1.18, True, 40, .25, front=.35)
if want("vine"):
    tube([(-.4, -.3, .02), (-.1, -.1, .03), (.15, .05, .02), (.4, .32, .02)], .025, paint("#4a6a24", .6)); tube([(-.1, -.1, .03), (-.3, .2, .02), (-.38, .3, .02)], .018, paint("#4a6a24", .6))
    for x, y, s, a in ((-.2, -.25, .3, .4), (.18, .12, .34, 2.4), (-.3, .22, .26, 1.4), (.32, -.1, .24, -.6), (0, -.02, .2, 3.6)): at(extrude([[(px * s, py * s - s / 2) for px, py in pf.leafshape("maple")]], .01, pf.leafmat("#3a6a24", "#5a8a30"), .002), (x, y, .04), (0, 0, a))
    tube([(.2, -.3, .02), (.28, -.36, .03), (.24, -.42, .02), (.3, -.45, .03)], .008, paint("#4a6a24", .6)); shot("vine", 200, 200, 1.)
if want("pumpkin_s"): Group(*pumpkin_body(.4, .62, "#e07414", 10)).place((0, 0, 0)); shot("pumpkin_s", 200, 200, 1.05, True, 40, .25, front=.5)
# the six seeds of Ike's cabinet
if want("seed_0"): at(lathe([(0, 0), (.3, .02), (.34, .05), (.3, .08), (0, .1)], paint("#efe4c8", .5, .2), 48, 3), (0, 0, 0), (0, 0, 0), (1, .62, 1)); ring(.3, .018, paint("#e0d4b0", .5), (0, 0, .05), s=(1, .62, 1)); shot("seed_0", 200, 200, 1.)
if want("seed_1"):
    b = NB("sun"); v = b.n("TexCoord").outputs["Object"]; sx = b.n("SeparateXYZ", Vector=v); st = b.ramp(b.math("SINE", b.math("MULTIPLY", sx.outputs[0], 34)), [(.4, (0,)), (.6, (1,))]); b.bsdf(Base_Color=b.mix(st, (.04, .04, .05), (.85, .83, .78)), Roughness=.4); m = b.m
    at(lathe([(0, -.4), (.12, -.3), (.22, 0), (.18, .25), (0, .42)], m, 32, 3), (0, 0, .1), (H, 0, 0), (1, .5, 1)); shot("seed_1", 200, 200, 1.)
if want("seed_2"): lathe([(0, 0), (.24, .02), (.3, .2), (.26, .32), (0, .36)], paint("#e8b41e", .3, .1, coat=.6), 40, 4, s=(1, .7, 1)); ball(.09, paint("#f4e4a0", .6), (0, -.06, .3), (1, .6, .4)); shot("seed_2", 200, 200, .9)
if want("seed_3"): blob([(-.15, 0, .1, .2, .17, .12), (.15, .02, .1, .2, .17, .12), (0, .07, .1, .16, .12, .1)], paint("#8a1a1a", .25, .05, coat=.8), .02, it=8); shot("seed_3", 200, 200, 1.)
if want("seed_4"): ball(.3, paint("#6a9a2a", .3, .1, coat=.6), (0, 0, .3)); shot("seed_4", 200, 200, 1.)
if want("seed_5"): g = items.build("acorn"); g.root.scale = (1 / max(g.size) * .8,) * 3; shot("seed_5", 200, 200, 1., front=.4)
if want("acorn_s"): g = items.build("acorn"); g.root.scale = (1 / max(g.size) * .85,) * 3; shot("acorn_s", 200, 200, 1., front=.6)
if want("barrel_s"):
    g, _ = barrel(.36, .9); g.root.location = (0, 0, 0); box(.12, .18, .06, brass(), (0, -.36, .2), .01); cyl(.025, .1, brass(), (0, -.43, .14)); shot("barrel_s", 400, 400, 1.1, True, 40, .25, front=.18)
if want("crock"):
    m = ceramic("#c9a06a", .3, speckle=.4); lathe([(0, 0), (.36, 0), (.4, .08), (.4, .62), (.36, .7), (.38, .72), (0, .72)], m, 64, 3); lathe([(.395, .45), (.405, .45), (.405, .5), (.395, .5)], ceramic("#2a4a6a", .3), 64)
    lathe([(0, .7), (.36, .7)], paint("#c8801e", .1, coat=1.), 48); shot("crock", 400, 400, 1.1, True, 40, .25, front=.32)
if want("lantern_on"):
    g = items.build("lantern"); g.root.scale = (1 / max(g.size) * .9,) * 3; point((0, -.15, .45), 6, "#ffb060", .05); ball(.12, glow("#ffc060", 20), (0, 0, .4)); shot("lantern_on", 200, 200, 1., True, 40, .3, front=.05)
