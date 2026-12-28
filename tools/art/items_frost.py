"""The hidden objects. Each function returns a Group about 1 unit long; scenes scale them to real sizes."""
from lib import *
import lib
from math import sin, cos
H = pi / 2
from registry import REG
def item(name, label, size, tilt=None, wall=False, lie=None):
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

IVORY = "#e8dcc0"
def V(p): return [(x, 0, z) for x, z in p]
def flat(o): o.rotation_euler = (H, 0, 0); return o          # XY drawing -> stands up facing the camera

@item("watch", "Pocket watch", .13, wall=True, lie=(-H * .97, 0, 0))
def _():
    b = gold(); return [lathe([(0, 0), (.4, 0), (.46, .04), (.46, .1), (.4, .13), (.385, .115)], b, 64, rot=(H, 0, 0)), at(disc("clock1", .39), (0, -.118, 0)), lathe([(0, .14), (.25, .135), (.385, .115)], glass(thin=True), 48, rot=(H, 0, 0)),
        cyl(.05, .1, b, (0, -.06, .45), bev=.01), ball(.065, b, (0, -.06, .58)), ring(.12, .018, b, (0, -.06, .68), (H, 0, 0))] + [ring(.045, .012, b, (.12 + .07 * i, -.06, .72 - .1 * i - .012 * i * i), (H * (i % 2), .7, 0), (1.35, 1, 1), 20) for i in range(7)]

def disc(tex, r, **k):
    o = lathe([(0, 0), (r, 0)], image(tex + ".png", .6, **k), 64)
    uv = o.data.uv_layers[0].data
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; uv[l.index].uv = (c.x / r / 2 + .5, c.y / r / 2 + .5)
    o.data.flip_normals() if o.data.polygons[0].normal.z < 0 else None
    o.data.transform(Matrix.Rotation(H, 4, "X")); return o

@item("skeleton_key", "Skeleton key", .15, wall=True, lie=(-H, 0, 0))
def _():
    m = iron(c="#6d5c45", rough=.35); return [tube(V([(0, 0), (0, .66)]), .035, m, smooth=False), ring(.045, .022, m, (0, 0, .62)), ring(.045, .022, m, (0, 0, .56)), box(.17, .04, .06, m, (.1, 0, .02), .006), box(.13, .04, .05, m, (.08, 0, .14), .006), box(.04, .04, .1, m, (.16, 0, .06), .006)] + \
        [ring(.1, .026, m, (x, 0, z), (H, 0, 0)) for x, z in ((-.1, .78), (.1, .78), (0, .93))]

@item("handbell", "Brass handbell", .15, lie=(0, H * 1.13, 0))
def _(): return [lathe([(.0, .5), (.08, .49), (.14, .44), (.17, .3), (.22, .15), (.31, .03), (.33, 0), (.3, 0), (.2, .14), (.14, .3), (.1, .42)], brass(), 64, 5), lathe([(0, .48), (.05, .5), (.035, .56), (.07, .68), (.055, .85), (.075, .93), (0, .99)], wood("#3a1d10", "Z", .25, .6), 32, 5), ball(.055, iron(), (0, 0, .05))]

@item("spectacles", "Reading glasses", .15)
def _():
    m = gold(rough=.12); out = []
    for s in (-1, 1):
        out += [ring(.2, .014, m, (s * .26, 0, .2), (H, 0, 0), (1, 1, 1)), at(lathe([(0, .012), (.195, 0), (0, -.012)], glass("#f4fbff"), 40), (s * .26, 0, .2), (H, 0, 0)), tube([(s * .46, 0, .25), (s * .48, .1, .25), (s * .47, .6, .24), (s * .46, .8, .1)], .013, m)]
    return out + [tube([(-.07, 0, .24), (0, -.03, .3), (.07, 0, .24)], .013, m)]

@item("magnifier", "Magnifying glass", .19, wall=True, lie=(-H * .96, 0, 0))
def _(): return [ring(.25, .03, brass(), (0, 0, .74), (H, 0, 0)), at(lathe([(0, .04), (.13, .03), (.24, 0), (.13, -.03), (0, -.04)], glass("#f2fbff"), 48), (0, 0, .74), (H, 0, 0)), cyl(.03, .1, brass(), (0, 0, .4)), lathe([(0, -.02), (.04, -.015), (.05, .05), (.035, .2), (.045, .36), (.03, .41), (0, .42)], wood("#4b2413", "Z", .25, .6), 32, 4)]

@item("thimble", "Silver thimble", .075, lie=(0, H * .9, 0))
def _(): return lathe([(.0, .95), (.2, .93), (.29, .84), (.34, .5), (.4, .12), (.44, .1), (.44, .02), (.4, 0), (.37, .05), (.3, .5), (.2, .85)], silver(hammered=.8), 48, 4)

@item("thread", "Spool of thread", .09, lie=(0, H, 0))
def _():
    w = wood("#b98a55", "Z"); pr = [(.0, .14), (.27, .14)] + [(.27 + .014 * (i % 2), .14 + .72 * i / 44) for i in range(45)] + [(0, .86)]
    return [lathe([(0, 0), (.38, 0), (.4, .03), (.4, .08), (.24, .15), (0, .15)], w), lathe(pr, cloth("#8f1d25", weave=600), 40), lathe([(0, .85), (.24, .85), (.4, .92), (.4, .97), (.38, 1), (.09, 1), (.08, .6)], w)]

@item("chess_king", "Chess king", .14, lie=(0, H * 1.03, 0))
def _():
    m = wood("#231310", "Z", .22, .8, .1); return [lathe([(0, 0), (.24, 0), (.25, .06), (.2, .1), (.21, .14), (.13, .2), (.085, .34), (.09, .56), (.15, .6), (.15, .63), (.1, .65), (.17, .84), (.15, .87), (.05, .92), (0, .93)], m, 48, 4), box(.045, .045, .15, m, (0, 0, .91), .008), box(.13, .045, .045, m, (0, 0, .97), .008)]

@item("chess_rook", "Chess rook", .11, lie=(0, H * 1.04, 0))
def _():
    m = wood("#d9bb86", "Z", .25, .7, .1); o = [lathe([(0, 0), (.3, 0), (.31, .08), (.25, .13), (.26, .18), (.17, .25), (.14, .5), (.16, .62), (.24, .66), (.24, .82), (.15, .82), (.14, .72), (0, .72)], m, 48, 0)]
    return o + [box(.13, .08, .13, m, (.2 * cos(a * pi / 3), .2 * sin(a * pi / 3), .8), .01, (0, 0, a * pi / 3 + H)) for a in range(6)]

@item("chess_knight", "Chess knight", .12, lie=(0, H, 0))
def _():
    m = wood("#231310", "Z", .22, .8, .1)
    head = [(-.17, 0), (.17, 0), (.19, .14), (.13, .3), (.17, .42), (.11, .58), (.02, .66), (.0, .73), (-.05, .66), (-.12, .6), (-.27, .43), (-.29, .35), (-.23, .3), (-.14, .35), (-.05, .36), (-.12, .22), (-.17, .1)]
    return [lathe([(0, 0), (.25, 0), (.26, .06), (.21, .1), (.22, .15), (.15, .22), (0, .22)], m, 48, 3), extrude([smoothp2(head)], .17, m, .045, (0, .085, .2), (H, 0, 0)), ball(.022, m, (-.07, -.08, .74)), ball(.022, m, (-.07, .08, .74))]
def smoothp2(p, n=4):
    q = [tuple(a) for a in p] + [p[0]]; o = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for k in range(n):
            t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o

@item("candlestick", "Brass candlestick", .2, lie=(0, H * 1.05, 0))
def _(): return [lathe([(0, 0), (.2, 0), (.21, .03), (.12, .06), (.05, .1), (.06, .16), (.035, .22), (.045, .4), (.03, .46), (.07, .49), (.08, .56), (.0, .56)], brass(), 48, 4), lathe([(0, .54), (.055, .54), (.053, .9), (.04, .93), (0, .92)], wax(), 32, 3), tube([(0, 0, .91), (.005, 0, .95), (-.005, 0, .98)], .006, paint("#1a1512"))]

@item("hourglass", "Hourglass", .16, lie=(0, H, 0))
def _():
    w = wood("#5b2d17", "Z", .25, .6); return [cyl(.27, .07, w, bev=.02), cyl(.27, .07, w, (0, 0, .93), bev=.02)] + [lathe([(0, .06), (.025, .07), (.018, .25), (.03, .5), (.018, .75), (.025, .93), (0, .94)], w, 16, 3, (.21 * cos(a * 2.094 + .5), .21 * sin(a * 2.094 + .5), 0)) for a in range(3)] + \
        [lathe([(.02, .07), (.15, .08), (.17, .2), (.12, .38), (.02, .49), (.02, .51), (.12, .62), (.17, .8), (.15, .92), (.02, .93)], glass("#f5fcff"), 48, 5), lathe([(0, .08), (.145, .085), (.155, .16), (.06, .22), (0, .27)], paint("#c9a56a", .9), 32, 3), lathe([(0, .53), (.09, .62), (.11, .66), (0, .64)], paint("#c9a56a", .9), 32, 2)]

@item("ornament", "Red glass bauble", .11, wall=True)
def _(): return [ball(.4, metal("#a80f16", .08, .15, dark="#30060a"), (0, 0, .4)), cyl(.1, .1, gold(), (0, 0, .77), bev=.02), ring(.06, .014, gold(), (0, 0, .92), (H, 0, 0))]

@item("star_ornament", "Tin star", .13, wall=True, lie=(-H * .97, 0, 0))
def _():
    m = silver(rough=.28); bm = bmesh.new(); p = star(5, .5, .2); v = [bm.verts.new((x, 0, z + .42)) for x, z in p]; a = bm.verts.new((0, -.11, .42)); b = bm.verts.new((0, .11, .42))
    for i in range(10): bm.faces.new((v[i], v[(i + 1) % 10], a)); bm.faces.new((v[(i + 1) % 10], v[i], b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return [finish(bm, m, angle=10), ring(.05, .012, m, (0, 0, .96), (H, 0, 0))]

@item("candy_cane", "Candy cane", .15, wall=True, lie=(-H, 0, 0))
def _():
    path = [(0, 0, .72 * i / 24) for i in range(25)] + [(-.17 + .17 * cos(a * pi / 18), 0, .72 + .17 * sin(a * pi / 18)) for a in range(1, 20)]
    o = [tube(path, .055, ceramic("#f4eee6"), smooth=False, bres=6)]
    for ph, r, c in ((0, .017, "#b3141c"), (.6, .007, "#b3141c"), (3.1, .017, "#b3141c")):
        q = []
        for i in range(0, 170):
            f = i / 170 * (len(path) - 1); k = int(f); p = Vector(path[k]).lerp(Vector(path[min(k + 1, len(path) - 1)]), f - k); t = (Vector(path[min(k + 1, len(path) - 1)]) - Vector(path[k])).normalized(); n = Vector((0, 1, 0)); bi = t.cross(n); a = i * .22 + ph
            q.append(tuple(p + (n * cos(a) + bi * sin(a)) * .05))
        o.append(tube(q, r, ceramic(c), smooth=False, bres=3))
    return o

@item("ice_skate", "Ice skate", .2, lie=(H * .97, 0, 0))
def _():
    l = leather("#3a1c10"); s = silver(rough=.15); return [blob([(-.12 + .06 * i, 0, .295 - .003 * i, .12, .09 + .012 * sin(i * .55), .1 - .003 * i) for i in range(7)] + [(-.12 - .004 * i, 0, .32 + .07 * i, .115, .09, .09) for i in range(7)], l, .03), ring(.095, .014, l, (-.145, 0, .82), s=(1.05, .85, 1)), box(.62, .19, .035, wood("#3a2418"), (.09, 0, .175), .01), box(.72, .02, .09, s, (.1, 0, .02), .006),
        tube(V([(.44, .06), (.5, .07), (.55, .12), (.54, .19)]), .014, s), box(.05, .04, .1, s, (-.12, 0, .09)), box(.05, .04, .1, s, (.28, 0, .09))] + [tube([(.02 - .028 * i, -.07, .4 + .055 * i), (.045 - .028 * i, 0, .425 + .055 * i), (.02 - .028 * i, .07, .4 + .055 * i)], .012, cloth("#e8dcc0")) for i in range(6)]

@item("mitten", "Red mitten", .15, wall=True, lie=(-H, 0, 0))
def _(): return [blob([(0, 0, .42, .2, .1, .16), (0, 0, .58, .21, .1, .18), (0, 0, .76, .185, .085, .17), (.21, 0, .5, .075, .07, .16, (0, .45, 0)), (.14, 0, .4, .11, .08, .11)], knit("#6a0d13", f=.9), .028), lathe([(.13, .02), (.21, .0), (.23, .08), (.22, .24), (.17, .3)], knit(IVORY, f=.9), 40, 4, s=(1, .62, 1))]

@item("snow_globe", "Snow globe", .15)
def _():
    t = leaf("#12361f", "#1c4c2b"); return [lathe([(0, 0), (.37, 0), (.38, .05), (.33, .1), (.34, .2), (.29, .25), (0, .25)], wood("#3d1c10", "X", .22, .8), 56, 3), ball(.36, glass("#f4faff"), (0, 0, .56), seg=48), lathe([(0, .33), (.16, .32), (.28, .28), (.2, .24), (0, .24)], snow(5), 40, 3)] + \
        [cone(.12 - .03 * i, .15, t, (-.07, 0, .32 + .09 * i)) for i in range(3)] + [box(.13, .1, .09, paint("#7d2419"), (.1, -.03, .31)), extrude([[(-.09, 0), (.09, 0), (0, .08)]], .13, snow(5), .004, (.1, .03, .4), (H, 0, 0))]
def cone(r, h, m, loc=(0, 0, 0), rot=(0, 0, 0)): return lathe([(0, 0), (r, 0), (r * .95, h * .06), (0, h)], m, 32, loc=loc, rot=rot)

@item("nutcracker", "Nutcracker", .24)
def _():
    red = paint("#8c1a1c", .3, coat=.6); blk = paint("#15130f", .25, coat=.8); gd = gold(); wh = paint("#efe6d4", .4, coat=.4); skin = paint("#d9a47a", .4, coat=.4)
    o = [cyl(.17, .06, wood("#3d1c10", "X", .3)), cyl(.12, .3, red, (0, 0, .42), bev=.02), cyl(.125, .03, blk, (0, 0, .48)), box(.05, .02, .045, gd, (0, -.125, .47)), cyl(.09, .15, skin, (0, 0, .72), bev=.02), cyl(.105, .16, blk, (0, 0, .85), bev=.015), cyl(.12, .02, gd, (0, 0, .85)), blob([(0, -.07, .72, .06, .035, .07), (0, -.06, .79, .03, .03, .02)], cloth("#f3efe6", weave=900), .015), box(.07, .02, .025, wh, (0, -.095, .765)), ball(.018, skin, (0, -.1, .8))]
    for s in (-1, 1): o += [cyl(.052, .18, wh, (s * .06, 0, .24)), cyl(.058, .19, blk, (s * .06, 0, .06), bev=.02), ball(.05, blk, (s * .06, -.05, .09), (1, 1.4, .8)), cyl(.04, .25, red, (s * .155, 0, .43), bev=.015), ball(.04, skin, (s * .155, 0, .41)), cyl(.06, .025, gd, (s * .15, 0, .68)), ball(.014, blk, (s * .035, -.088, .83)), ball(.014, gd, (s * .04, -.12, .56)), ball(.014, gd, (s * .04, -.12, .64))]
    return o

@item("teacup", "Teacup", .13)
def _():
    m = ceramic("#eee8dd"); g = gold(); return [lathe([(0, 0), (.24, .0), (.4, .05), (.42, .07), (.25, .04), (0, .04)], m, 56, 4), ring(.415, .008, g, (0, 0, .068)), lathe([(0, .06), (.12, .06), (.13, .09), (.24, .2), (.28, .4), (.3, .43), (.27, .4), (.22, .2), (0, .12)], m, 56, 4), ring(.298, .009, g, (0, 0, .43)), lathe([(0, .35), (.262, .35)], paint("#4a1c08", .05), 40), tube(V([(.26, .36), (.4, .4), (.44, .28), (.36, .18), (.22, .18)]), .022, m)]

@item("teapot", "Teapot", .21)
def _():
    m = ceramic("#2d4a5c"); return [lathe([(0, 0), (.17, 0), (.18, .03), (.3, .14), (.34, .28), (.26, .43), (.16, .48), (0, .48)], m, 56, 5), lathe([(.17, .47), (.16, .5), (.08, .55), (.03, .57), (.05, .62), (.0, .66)], m, 40, 4), tube(V([(.28, .16), (.42, .22), (.46, .38), (.55, .5)]), .055, m, radii=[1.3, 1, .7, .5]), tube(V([(-.24, .42), (-.44, .48), (-.52, .3), (-.42, .14), (-.28, .14)]), .032, m), ring(.17, .01, gold(), (0, 0, .485))]

@item("inkwell", "Inkwell and quill", .19)
def _(): return [lathe([(0, 0), (.2, 0), (.21, .04), (.19, .2), (.1, .25), (.1, .3), (.12, .32), (.08, .32), (.075, .2), (0, .2)], glass("#8fa7c9"), 8, 0, angle=10), lathe([(0, .02), (.17, .02), (.16, .16), (0, .16)], paint("#0a0f24", .1), 24), ring(.11, .02, brass(), (0, 0, .31)), feather("#efe8da", (.02, 0, .12), (0, .35, .2), .85)]
def feather(c, loc=(0, 0, 0), rot=(0, 0, 0), L=1.):
    m = cloth(c, weave=1500, sheen=.6); bm = bmesh.new(); N = 60
    for s in (-1, 1):
        for i in range(N):
            t = i / N
            if t < .22 or (i % 13 == 5 and s > 0) or i % 17 == 9: continue
            w = .13 * sin(min(1, (t - .2) * 1.7) * 1.9) ** .7 * (1 - max(0, t - .72) * 2.6); z = t; b = [(0, 0, z), (0, 0, z + .022), (s * w, .03 * s, z + .095), (s * w, .03 * s, z + .075)]
            bm.faces.new([bm.verts.new(q) for q in b])
    f = finish(bm, m, False); return Group(f, tube([(0, 0, 0), (0, .01, .5), (.0, 0, 1)], .012, wax(), radii=[1, .8, .2])).place(loc, 0, L).root if False else _pose([f, tube([(0, 0, 0), (0, .01, .5), (0, 0, 1)], .012, wax(), radii=[1, .8, .2])], loc, rot, L)
def _pose(objs, loc, rot, s=1):
    e = link(bpy.data.objects.new("p", None)); e.location = loc; e.rotation_euler = rot; e.scale = (s,) * 3
    for o in objs: o.parent = e
    return e

@item("feather", "White feather", .19, wall=True, lie=(-H, 0, 0))
def _(): return [feather("#f1ece2")]

@item("fountain_pen", "Fountain pen", .16, lie=(0, H, 0))
def _(): return [lathe([(0, 0), (.035, .01), (.045, .1), (.05, .45), (.045, .5)], paint("#101c33", .12, coat=1), 32, 3), lathe([(.045, .49), (.055, .5), (.056, .6), (.05, .95), (.03, .99), (0, 1)], paint("#101c33", .12, coat=1), 32, 0), ring(.055, .009, gold(), (0, 0, .5)), ring(.054, .009, gold(), (0, 0, .57)), box(.022, .012, .34, gold(), (0, -.065, .6), .005), ball(.018, gold(), (0, -.065, .6))]

@item("letter", "Sealed letter", .17, wall=True, lie=(-H * .98, 0, 0))
def _():
    p = paint("#d9c69c", .85, dirt=.5); return [box(1, .02, .66, p, bev=.004), extrude([[(-.49, .655), (.49, .655), (0, .27)]], .012, p, .003, (0, -.011, 0), (H, 0, 0)), lathe([(0, .0), (.09, 0), (.1, .02), (.085, .035), (.06, .025), (0, .025)], paint("#7d1015", .25, coat=.5), 24, 3, (0, -.02, .29), (H, 0, 0)), extrude([star(5, .045, .02)], .012, paint("#7d1015", .25, coat=.5), .003, (0, -.042, .29), (H, 0, 0))]

@item("compass", "Compass", .12, wall=True, lie=(-H * .97, 0, 0))
def _():
    b = brass(); return [lathe([(0, 0), (.44, 0), (.48, .03), (.48, .14), (.43, .16), (.42, .12)], b, 64, rot=(H, 0, 0)), at(disc("compass", .43), (0, -.1, 0)), lathe([(0, .15), (.42, .14)], glass(thin=True), 40, rot=(H, 0, 0)), extrude([[(-.045, 0), (0, .3), (.045, 0)]], .012, paint("#a3201c", .3), .002, (0, -.12, 0), (H, .5, 0)), extrude([[(-.045, 0), (0, -.3), (.045, 0)]], .012, silver(), .002, (0, -.12, 0), (H, .5, 0)), ball(.03, b, (0, -.125, 0)), cyl(.05, .06, b, (0, -.08, .47)), ring(.07, .016, b, (0, -.08, .59), (H, 0, 0))]

@item("binoculars", "Binoculars", .18)
def _():
    l = leather("#17130f"); b = brass(rough=.3); o = []
    for s in (-1, 1): o += [lathe([(0, 0), (.21, 0), (.22, .03), (.21, .1)], b, 40, loc=(s * .25, 0, 0)), lathe([(.2, .08), (.19, .3), (.13, .46), (.12, .6)], l, 40, 0, (s * .25, 0, 0)), lathe([(.12, .58), (.13, .6), (.13, .72), (.15, .74), (.15, .8), (.1, .8), (0, .74)], b, 40, 0, (s * .25, 0, 0)), at(lathe([(0, .02), (.19, .01)], glass("#8fb0d0", thin=True), 32), (s * .25, 0, .02))]
    return o + [cyl(.05, .4, b, (0, 0, .24), bev=.01), box(.3, .07, .04, b, (0, 0, .3)), box(.3, .07, .04, b, (0, 0, .58)), cyl(.075, .06, b, (0, 0, .43), bev=.01)]

@item("camera", "Folding camera", .18)
def _():
    l = leather("#17120e"); s = silver(); return [box(.95, .17, .62, l, (0, .12, 0), .05), box(.97, .15, .05, s, (0, .12, .6), .015), box(.45, .32, .02, l, (0, -.13, .1), .005)] + [box(.4 - .022 * i, .03, .4 - .022 * i, leather("#2a0f0d"), (0, .03 - .042 * i, .13 + .011 * i), .01) for i in range(6)] + \
        [box(.27, .03, .3, s, (0, -.22, .17), .02), lathe([(.13, 0), (.13, .05), (.09, .06), (.08, .03), (0, .03)], s, 40, 0, (0, -.23, .32), (H, 0, 0)), at(ball(.08, glass("#6a86b8"), s=(1, 1, .4)), (0, -.26, .32), (H, 0, 0)), box(.2, .11, .08, s, (0, .12, .65), .01), cyl(.06, .05, s, (.34, .12, .65), bev=.01), cyl(.05, .03, s, (-.34, .12, .65), bev=.01)]

@item("violin", "Violin", .34, wall=True, lie=(-H * .97, 0, 0))
def _():
    w = wood("#8a3d14", "Z", .18, 1., .1, 1.6); bl = paint("#14100d", .2, coat=.5)
    half = [(0, 0), (.1, .005), (.165, .05), (.175, .12), (.15, .185), (.105, .23), (.1, .27), (.13, .32), (.142, .39), (.11, .45), (.05, .478), (0, .482)]; body = smoothp2(half + [(-x, y) for x, y in half[-2:0:-1]])
    return [extrude([body], .09, w, .018, (0, .045, 0), (H, 0, 0)), box(.035, .035, .34, w, (0, 0, .45), .01), box(.042, .02, .42, bl, (0, -.065, .33), .006), box(.05, .02, .13, bl, (0, -.06, .03), .008), extrude([[(-.05, 0), (.05, 0), (.04, .035), (-.04, .035)]], .012, wood("#c9a066"), .002, (0, -.05, .195), (H - .0, 0, 0)), at(ring(.026, .012, w), (0, -.02, .82), (0, H, 0)), ball(.022, w, (0, -.02, .82))] + \
        [tube([(-.013 + .009 * i, -.066, .12), (-.013 + .009 * i, -.085, .22), (-.011 + .007 * i, -.08, .77)], .0018, silver(), smooth=False, bres=2) for i in range(4)] + [cyl(.008, .1, bl, (-.05, -.01, .74 + i * .03), (0, H, 0)) for i in range(2)] + \
        [tube(V([(s * .075, .28), (s * .055, .26), (s * .07, .21), (s * .09, .165), (s * .07, .15)]), .005, bl, loc=(0, -.047, 0)) for s in (-1, 1)]

@item("harmonica", "Harmonica", .14)
def _(): return [box(1, .22, .07, wood("#5a2413"), (0, 0, .06), .008), box(.96, .24, .055, silver(), (0, .01, 0), .025), box(.96, .24, .055, silver(), (0, .01, .13), .025)] + [box(.05, .03, .045, paint("#0d0a08"), (-.4 + .0885 * i, -.105, .073), .003) for i in range(10)] + [textobj("NORTH STAR", .11, .008, iron(), (0, .0, .187))]

@item("trumpet", "Bugle", .26, wall=True, lie=(-H * .95, 0, 0))
def _():
    b = brass(rough=.14, tarnish=.3); return [lathe([(.02, 0), (.022, .1), (.035, .22), (.07, .31), (.15, .37), (.16, .372), (.14, .36), (.05, .28)], b, 48, 5, (.13, 0, .2), (0, H, 0)), tube(V([(.16, .2), (-.3, .2), (-.45, .18), (-.45, .02), (-.3, 0), (.15, 0), (.27, .03), (.27, .12), (.15, .13), (-.52, .13)]), .02, b, res=14), lathe([(.012, 0), (.02, .04), (.045, .08), (.05, .09), (.03, .07)], b, 32, 0, (-.5, 0, .13), (0, -H, 0)), tube(V([(-.2, .13), (-.2, .0)]), .008, b, smooth=False), tube(V([(.05, .2), (.05, .13)]), .008, b, smooth=False), tube([(-.4, 0, .19), (-.2, -.03, -.1), (.1, -.03, -.12), (.2, 0, 0)], .01, cloth("#7d1a1c"))]

@item("toy_train", "Toy locomotive", .19)
def _():
    k = iron(c="#1c2320", rough=.35, tarnish=.3); r = paint("#8f1f17", .3, coat=.5, chips=.6, under="#8a8a86"); b = brass(); return [box(.8, .24, .06, r, (0, 0, .12), .01), lathe([(0, 0), (.13, 0), (.14, .03), (.14, .46), (0, .46)], k, 40, 0, (-.36, 0, .32), (0, H, 0)), box(.26, .27, .3, k, (.24, 0, .18), .015), box(.32, .33, .035, r, (.24, 0, .47), .015), box(.12, .29, .12, paint("#d9b25a"), (.24, 0, .3), .005), lathe([(.04, 0), (.035, .1), (.06, .17), (.065, .2), (.04, .2)], k, 32, 0, (-.26, 0, .44)), ball(.05, b, (-.08, 0, .46)), ball(.035, b, (-.37, 0, .4)), extrude([[(0, 0), (.12, 0), (0, .09)]], .22, r, .004, (-.4, .11, .04), (H, 0, 0), (-1, 1, 1))] + \
        [Group(lathe([(0, 0), (.1, 0), (.11, .015), (.11, .035), (0, .035)], r, 32), ring(.1, .012, b, (0, 0, .035)), box(.18, .015, .012, b, (0, 0, .03)), box(.015, .18, .012, b, (0, 0, .03))).root for _ in ()] + [q for s in (-1, 1) for x, rr in ((-.27, .075), (-.08, .1), (.12, .1), (.3, .1)) for q in (cyl(rr, .035, r, (x, s * .14 + .017, rr), (H, 0, 0), .006), cyl(rr * .35, .05, b, (x, s * .14 + .025, rr), (H, 0, 0), .006))]

@item("horseshoe", "Horseshoe", .17, wall=True, lie=(-H * .97, 0, 0))
def _():
    o = [(.4 * cos(a) * (1 if sin(a) > -.2 else .93), .52 * sin(a)) for a in [(-.33 + 1.66 * i / 40) * pi for i in range(41)]]; n = [(.27 * cos(a), .38 * sin(a)) for a in [(-.30 + 1.6 * i / 40) * pi for i in range(41)]]
    return [flat(extrude([o + n[::-1]], .07, iron(c="#5a4a3e", tarnish=.9), .012))] + [box(.03, .02, .06, paint("#0d0a08"), (.335 * cos(a), -.072, .45 * sin(a) - .03), .003, (0, H - a, 0)) for a in (.1, .5, .95, 2.2, 2.65, 3.05)]

@item("gear", "Brass gear", .13, wall=True, lie=(-H * .97, 0, 0))
def _(): return [flat(extrude([gearpoly(.5, 22, .07), circ(.07)] + [[(r * cos(a0 + k), r * sin(a0 + k)) for r, k in [(.14, -.2)] + [(.36, -.38 + .076 * i) for i in range(11)] + [(.14, .2)]] for a0 in [i * 2 * pi / 5 for i in range(5)]], .07, brass(), .008)), lathe([(.07, 0), (.12, 0), (.12, .06), (.07, .06)], brass(), 32, 0, (0, -.06, 0), (H, 0, 0))]

@item("screwdriver", "Screwdriver", .19, wall=True, lie=(0, H * .97, 0))
def _(): return [lathe([(0, .55), (.06, .56), (.065, .6), (.05, .66), (.075, .75), (.075, .9), (.05, .98), (0, 1)], wood("#9c5a24", "Z", .3, .7), 8, 3, angle=25), cyl(.045, .07, brass(), (0, 0, .5)), cyl(.022, .45, iron(c="#77777a"), (0, 0, .06)), extrude([[(-.02, 0), (.02, 0), (.034, -.07), (-.034, -.07)]], .014, iron(c="#77777a"), .002, (0, .007, .07), (H, 0, 0))]

@item("pliers", "Pliers", .17, wall=True, lie=(-H * .97, 0, 0))
def _():
    m = iron(c="#4a484a", rough=.35); o = [cyl(.1, .1, m, (0, .05, .62), (H, 0, 0), .015), cyl(.04, .13, m, (0, .065, .62), (H, 0, 0), .01)]
    for s in (-1, 1): o += [flat(extrude([smoothp2([(s * .01, .6), (s * .1, .66), (s * .1, .8), (s * .05, .98), (s * .012, 1), (s * .012, .75)])], .08, m, .01, (0, .04, 0))), tube(V([(s * .04, .58), (s * .14, .45), (s * .2, .25), (s * .15, .0)]), .038, m, radii=[1, 1.1, 1, .8])]
    return o

@item("hammer", "Claw hammer", .24, wall=True, lie=(0, H, 0))
def _():
    m = iron(c="#66666a", rough=.3); return [lathe([(0, 0), (.045, .01), (.05, .1), (.035, .4), (.04, .85), (0, .86)], wood("#b07a42", "Z", .4, .2), 24, 4, s=(1, .75, 1)), box(.13, .1, .11, m, (0, 0, .82), .02), lathe([(0, 0), (.055, 0), (.06, .02), (.06, .05), (.04, .07), (.045, .13)], m, 32, 0, (-.2, 0, .875), (0, H, 0))] + [tube(V([(.05, .88), (.15, .9), (.24, .86), (.3, .78)]), .03, m, loc=(0, s * .022, 0), radii=[1.4, 1.1, .8, .3]) for s in (-1, 1)]

@item("oil_can", "Oil can", .18)
def _():
    m = copper(); return [lathe([(0, 0), (.3, 0), (.32, .02), (.32, .2), (.3, .24), (.14, .42), (.06, .48), (.05, .56), (0, .56)], m, 48), tube(V([(0, .52), (.05, .64), (.25, .82), (.46, .95)]), .03, m, radii=[1.3, 1, .7, .35]), tube(V([(-.28, .2), (-.45, .26), (-.44, .5), (-.25, .52), (-.06, .5)]), .02, m), ring(.31, .012, m, (0, 0, .22))]

@item("padlock", "Padlock", .12, wall=True, lie=(-H * .97, 0, 0))
def _():
    b = brass(rough=.35); return [flat(extrude([smoothp2([(-.3, .1), (-.26, .03), (0, 0), (.26, .03), (.3, .1), (.32, .35), (.26, .55), (-.26, .55), (-.32, .35)], 3)], .22, b, .03, (0, .11, 0))), tube(V([(-.2, .5), (-.2, .75), (-.13, .92), (0, .97), (.13, .92), (.2, .75), (.2, .5)]), .045, silver(rough=.3)), cyl(.07, .02, iron(), (0, -.11, .28), (H, 0, 0)), box(.025, .02, .11, paint("#0b0907"), (0, -.13, .16), .003), cyl(.03, .008, paint("#0b0907"), (0, -.128, .29), (H, 0, 0))]

@item("wrench", "Wrench", .19, wall=True, lie=(-H * .97, 0, 0))
def _():
    m = iron(c="#5f5c5a", rough=.35); a = [(-.05, .2), (.05, .2), (.045, .75), (.12, .82), (.13, .93), (.07, 1), (.05, .88), (-.05, .88), (-.07, 1), (-.13, .93), (-.12, .82), (-.045, .75)]; return [flat(extrude([a], .07, m, .01, (0, .035, 0))), flat(extrude([circ(.13, 32, 0, .12), circ(.075, 6, 0, .12)], .07, m, .01, (0, .035, 0)))]

@item("lantern", "Storm lantern", .26)
def _():
    m = iron(c="#7a2a1c", rough=.4, tarnish=.7); return [lathe([(0, 0), (.2, 0), (.21, .03), (.21, .12), (.17, .17), (.1, .2), (0, .2)], m, 48), lathe([(.1, .2), (.15, .28), (.15, .4), (.1, .52)], glass("#fdf6e8"), 48, 5), lathe([(.13, .52), (.15, .53), (.1, .6), (.09, .7), (.12, .72), (.05, .76), (0, .76)], m, 40), tube(V([(0, .22), (0, .3)]), .02, cloth(IVORY), smooth=False), ring(.23, .009, m, (0, 0, .78), (H, 0, 0), (1.1, 1, 1), a0=0, a1=pi)] + [tube(V([(s * .18, .12), (s * .22, .3), (s * .22, .5), (s * .1, .7)]), .014, m) for s in (-1, 1)] + [ring(.155, .006, m, (0, 0, z)) for z in (.3, .4)]

@item("pinecone", "Pinecone", .11, lie=(0, H * .9, 0))
def _():
    m = wood("#6b4a30", "Z", .7); bm = bmesh.new()
    for i in range(110):
        t = i / 110; a = i * 2.39996; r = .3 * sin(pi * (.12 + .8 * t)) ** .8; z = .06 + t * .78; w = .085 * (1.1 - .6 * t); ou = r + .06
        P = lambda rr, da, zz: bm.verts.new((rr * cos(a + da), rr * sin(a + da), zz)); k = w / max(.08, r)
        v = [P(r * .2, 0, z - .02), P(r, -k, z + .02), P(ou, -k * .6, z + .05), P(ou + .03, 0, z + .075), P(ou, k * .6, z + .05), P(r, k, z + .02)]; bm.faces.new(v)
        u = [P(r * .2, 0, z - .05), P(r, k, z - .01), P(ou, k * .6, z + .015), P(ou + .03, 0, z + .065), P(ou, -k * .6, z + .015), P(r, -k, z - .01)]; bm.faces.new(u)
    return [finish(bm, m, False), lathe([(0, 0), (.1, .05), (.12, .4), (0, .85)], m, 16, 3)]

@item("walnut", "Walnut", .075)
def _(): return [at(ball(.45, wood("#9c6f42", "X", .6, f=2), seg=40), (0, 0, .36), s=(1, .8, .8)), at(ring(.45, .035, wood("#8a5d34", "X", .6)), (0, 0, .36), (0, 0, 0), (1, .8, 1))]

@item("holly", "Holly sprig", .14, wall=True, lie=(-H * .95, 0, 0))
def _():
    l = paint("#17402a", .25, coat=.5); hf = []
    for i in range(6): t = i / 5; hf += [(.1 + .09 * sin(pi * min(1, t + .1)), .08 + t * .7), (.05 + .07 * sin(pi * t), .15 + t * .7)]
    leafp = [(0, 0)] + [(x, y) for x, y in hf[:-1]] + [(0, .98)] + [(-x, y) for x, y in hf[:-1][::-1]]; o = []
    for a, s, yy in ((-1.9, .55, 0), (1.9, .55, .02), (.35, .5, -.02)): o += [_pose([extrude([leafp], .02, l, .004), tube([(0, 0, .02), (0, .9, .03)], .008, paint("#3d6b45"), smooth=False)], (0, yy, .3), (H - .25, a, 0), s)]
    return o + [ball(.07, paint("#a3121a", .12, coat=1), p) for p in ((-.05, -.1, .3), (.07, -.09, .33), (.01, -.13, .22))]

@item("cardinal", "Cardinal figurine", .13)
def _():
    r = paint("#a01a18", .3, coat=.5); return [blob([(0, 0, .3, .2, .15, .17, (0, -.35, 0)), (-.13, 0, .52, .12, .11, .12), (-.09, 0, .66, .04, .03, .1, (0, .5, 0)), (.27, 0, .2, .2, .06, .04, (0, .35, 0)), (.05, -.11, .3, .17, .04, .1, (0, .3, 0)), (.05, .11, .3, .17, .04, .1, (0, .3, 0))], r, .025), blob([(-.2, 0, .49, .05, .07, .07)], paint("#17110e"), .02), cone(.045, .1, paint("#d9772a", .3), (-.22, 0, .5), (0, -H, 0)), ball(.02, paint("#080606", .05), (-.18, -.09, .55)), ball(.02, paint("#080606", .05), (-.18, .09, .55)), lathe([(0, 0), (.17, 0), (.14, .08), (0, .1)], wood("#5b3a22"), 24, 2), cyl(.012, .14, iron(), (0, -.04, .05)), cyl(.012, .14, iron(), (0, .04, .05))]

@item("button", "Coat button", .07, wall=True, lie=(-H * .95, 0, 0))
def _(): return [lathe([(0, 0), (.44, 0), (.5, .05), (.49, .12), (.42, .15), (.36, .09), (0, .08)], paint("#5a3a22", .2, coat=.7), 48, 3, rot=(H, 0, 0))] + [cyl(.055, .03, paint("#0c0806"), (x, -.075, z), (H, 0, 0)) for x in (-.11, .11) for z in (-.11, .11)]

@item("coin", "Silver dollar", .08, wall=True, lie=(-H * .95, 0, 0))
def _(): return [lathe([(0, 0), (.5, 0), (.5, .09), (.46, .1), (.44, .08), (0, .08)], silver(), 72, rot=(H, 0, 0)), flat(extrude([star(5, .24, .1)], .03, silver(), .008, (0, -.07, 0)))] + [ball(.02, silver(), (.36 * cos(a * pi / 8), -.08, .36 * sin(a * pi / 8)), seg=10) for a in range(16)]

@item("ring", "Sapphire ring", .08, wall=True, lie=(-H * .8, 0, 0))
def _(): return [ring(.32, .04, gold(), (0, 0, .34), (H, 0, 0)), lathe([(.06, .62), (.13, .72), (.11, .74)], gold(), 6), lathe([(0, .62), (.13, .75), (.08, .82), (0, .82)], glass("#1f45c9"), 8, angle=5)] + [ball(.02, gold(), (.12 * cos(a), .12 * sin(a), .76), seg=8) for a in (.8, 2.4, 3.9, 5.5)]

@item("locket", "Gold locket", .12, wall=True, lie=(-H * .97, 0, 0))
def _():
    g = gold(); ht = [(.32 * 16 * sin(t) ** 3 / 16, .32 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 19 + .3) for t in [2 * pi * i / 48 for i in range(48)]]
    return [flat(extrude([ht], .14, g, .05, (0, .07, 0))), flat(extrude([[(x * .55, (z - .32) * .55 + .32) for x, z in ht]], .02, metal("#b98a2f", .3), .008, (0, -.065, 0))), ring(.05, .014, g, (0, 0, .62), (H, 0, 0))] + [ring(.035, .009, g, (s * (.03 + .045 * i), 0, .68 + .05 * i - .002 * i * i), (H * (i % 2), .6, 0), steps=16) for s in (-1, 1) for i in range(8)]

@item("scissors", "Scissors", .16, wall=True, lie=(-H * .97, 0, 0))
def _():
    m = silver(rough=.15); o = [cyl(.025, .05, brass(), (0, .02, .48), (H, 0, 0))]
    for s in (-1, 1): o += [at(extrude([[(-.012, 0), (.045, 0), (.04, .1), (0, .54)]], .02, m, .003), (0, s * .012, .46), (H, s * .16, 0), (s, 1, 1)), tube(V([(0, .5), (-s * .07, .36), (-s * .1, .26)]), .026, m, loc=(0, s * .012, 0)), at(ring(.1, .024, m), (-s * .13, s * .012, .13), (H, 0, 0), (.85, 1.25, 1))]
    return o

@item("die", "Ivory die", .06)
def _():
    P = {1: [(0, 0)], 3: [(-.25, -.25), (0, 0), (.25, .25)], 5: [(-.25, -.25), (.25, -.25), (0, 0), (-.25, .25), (.25, .25)]}; b = paint("#0d0a0a", .3); o = [box(1, 1, 1, ceramic("#e6d9b8", .25), bev=.13, seg=5)]
    return o + [ball(.09, b, (x, -.47, .5 + z), (1, .5, 1)) for x, z in P[5]] + [ball(.09, b, (x, z, .97), (1, 1, .5)) for x, z in P[3]] + [ball(.12, b, (.47, 0, .5), (.5, 1, 1)), ball(.09, b, (-.47, 0, .5), (.5, 1, 1))]

@item("playing_card", "Queen of Hearts", .13, wall=True, lie=(-H, 0, 0))
def _(): return [box(.71, .012, 1, image("card.png", .5, .02, coat=.2), bev=0)]

@item("domino", "Domino", .1, lie=(-H, 0, 0))
def _(): return [box(.5, .13, 1, paint("#15120f", .15, coat=.8), bev=.03), box(.42, .01, .015, gold(), (0, -.066, .49), 0)] + [ball(.04, paint("#eee6d2", .4), (x, -.063, z), (1, .3, 1), seg=14) for x, z in ((-.13, .15), (.13, .35), (0, .25), (-.13, .35), (.13, .15), (-.13, .62), (.13, .88))]

@item("paintbrush", "Paintbrush", .19, lie=(0, H, 0), wall=True)
def _(): return [lathe([(0, 0), (.015, .01), (.03, .35), (.022, .6), (0, .61)], paint("#234a3a", .2, coat=.6), 20, 4), lathe([(.022, .59), (.03, .66), (.034, .78), (0, .78)], silver(), 24), lathe([(0, .76), (.034, .77), (.045, .86), (.02, .96), (0, 1)], cloth("#5a3a20", weave=900), 24, 3)]

@item("pipe", "Briar pipe", .16, lie=(H * .9, 0, 0))
def _(): return [lathe([(0, 0), (.09, .02), (.13, .12), (.13, .28), (.115, .36), (.075, .36), (.07, .1), (0, .08)], wood("#5b2412", "Z", .2, .9), 40, 4, (-.36, 0, 0)), tube(V([(-.33, .06), (-.18, .1), (.05, .22)]), .045, wood("#5b2412", "X", .2, .9), radii=[1.5, 1, .8]), cyl(.042, .04, silver(), (.04, 0, .215), (0, 1.15, 0)), tube(V([(.05, .22), (.25, .32), (.42, .36), (.58, .36)]), .032, paint("#0e0c0b", .15, coat=.7), radii=[1.1, 1, .8, .8])]

@item("matchbox", "Matchbox", .1, lie=(-H, 0, 0), wall=True)
def _(): return [box(1, .26, .62, image("matchbox.png", .8), bev=.01), box(.94, .2, .56, paint("#cdb487"), (.1, 0, .03), .01)]

@item("corkscrew", "Corkscrew", .15, wall=True, lie=(-H * .95, 0, 0))
def _(): return [lathe([(0, 0), (.06, .02), (.075, .12), (.055, .3), (.075, .48), (.06, .58), (0, .6)], wood("#7a4422", "Z", .3, .6), 24, 4, (-.3, 0, .92), (0, H, 0)), cyl(.025, .35, silver(), (0, 0, .55)), tube([(.05 * cos(i * .6) * (1 if i > 6 else i / 6), .05 * sin(i * .6) * (1 if i > 6 else i / 6), .02 + .0125 * i) for i in range(46)], .014, silver(), smooth=False)]

@item("spoon", "Silver spoon", .16, wall=True, lie=(-H * .97, 0, 0))
def _(): return [at(lathe([(0, 0), (.07, .012), (.11, .045), (.12, .06), (.105, .05), (.06, .022), (0, .012)], silver(rough=.12), 40, 3), (0, .03, .14), (H, 0, 0), (.85, 1.25, 1)), tube(V([(0, .27), (0, .4), (0, .7), (0, .97)]), .018, silver(rough=.12), radii=[1, .8, 1, 1.7]), ball(.05, silver(), (0, 0, .95), (1, .35, 1.4))]

@item("salt_shaker", "Salt shaker", .11, lie=(0, H * 1.05, 0))
def _(): return [lathe([(0, 0), (.24, 0), (.25, .04), (.2, .35), (.17, .66), (0, .66)], glass("#eef6f8"), 10, angle=10), lathe([(0, .05), (.2, .05), (.18, .42), (0, .44)], paint("#f2f2ee", .9), 20), lathe([(.175, .64), (.2, .65), (.2, .74), (.18, .86), (.1, .95), (0, .97)], silver(), 40, 0)] + [ball(.014, paint("#080706"), (.08 * cos(a), .08 * sin(a), .955), seg=8) for a in (0, 1.26, 2.5, 3.8, 5)]

@item("light_bulb", "Light bulb", .12, lie=(0, H * 1.12, 0))
def _(): return [lathe([(.12, .3), (.15, .36), (.28, .6), (.3, .74), (.2, .93), (0, 1)], glass("#fff8ea"), 48, 6)] + [lathe([(0, 0), (.05, 0), (.06, .05)] + [(.115 + .014 * (i % 2), .06 + .24 * i / 13) for i in range(14)] + [(.12, .31)], brass(), 40), tube([(-.04, 0, .3), (-.07, 0, .62), (-.03, 0, .7), (0, 0, .64), (.03, 0, .7), (.07, 0, .62), (.04, 0, .3)], .008, copper())]

@item("pocketknife", "Pocketknife", .14, lie=(-H * .97, 0, 0), wall=True)
def _():
    h = smoothp2([(0, 0), (.3, -.03), (.56, .02), (.58, .1), (.3, .13), (0, .12)]); return [flat(extrude([h], .1, ceramic("#5e1512", .2), .025, (0, .05, .1))), box(.08, .11, .12, silver(), (.03, 0, .1), .02), box(.08, .11, .1, silver(), (.53, 0, .11), .02), at(extrude([[(0, 0), (.42, .02), (.48, .07), (.4, .12), (0, .1)]], .02, silver(rough=.1), .003), (.02, .01, .22), (H, -2.5, 0))] + [ball(.012, brass(), (x, -.05, .16), seg=8) for x in (.15, .3, .43)]

@item("whistle", "Conductor's whistle", .1, lie=(H * .95, 0, 0), wall=True)
def _(): return [cyl(.23, .24, brass(), (-.2, .12, .25), (H, 0, 0), .02), box(.55, .2, .13, brass(), (.13, 0, .33), .015), box(.08, .21, .05, paint("#0b0907"), (.0, 0, .43), .003), ring(.08, .018, brass(), (-.48, 0, .28), (H, 0, 0))]

@item("jingle_bell", "Sleigh bells", .16, wall=True, lie=(-H * .97, 0, 0))
def _(): return [box(1, .03, .15, leather("#4a2412"), (0, .06, .17), .01)] + [q for i in range(5) for x in (-.38 + .19 * i,) for q in (ball(.095, brass(), (x, -.03, .24)), box(.12, .02, .014, paint("#0b0907"), (x, -.115, .215), .002), ball(.016, paint("#0b0907"), (x - .055, -.105, .222), seg=8), ball(.016, paint("#0b0907"), (x + .055, -.105, .222), seg=8))]

@item("spinning_top", "Spinning top", .11, lie=(0, H * .62, 0))
def _(): return [lathe([(0, 0), (.02, .02), (.05, .1), (.3, .32), (.34, .4)], paint("#8f1f17", .2, coat=.8), 48, 3), lathe([(.34, .4), (.34, .46), (.28, .5)], paint("#d9b25a", .2, coat=.8), 48), lathe([(.28, .5), (.1, .56), (.04, .62), (.03, .9), (.045, .95), (0, .98)], paint("#1f4a3e", .2, coat=.8), 48, 3)]

@item("perfume", "Perfume bottle", .13)
def _(): return [lathe([(0, 0), (.22, 0), (.26, .06), (.27, .3), (.2, .46), (.07, .52), (.07, .6), (0, .6)], glass("#d9a5b5"), 10, 2, angle=12), lathe([(0, .05), (.2, .05), (.22, .28), (0, .3)], paint("#c9863c", .05), 20), ring(.08, .02, gold(), (0, 0, .57)), lathe([(.05, .58), (.06, .64), (.14, .74), (.13, .88), (0, 1)], glass("#e8bfca"), 8, 0, angle=5)]

@item("ticket", "Train ticket", .13, wall=True, lie=(-H, 0, 0))
def _(): return [box(1, .012, .46, image("ticket.png", .85), bev=0)]

@item("stamp", "Postage stamp", .075, wall=True, lie=(-H, 0, 0))
def _():
    b = stampmesh(); return [b]
def stampmesh(): return box(.8, .012, 1, image("stamp.png", .85), bev=0)

@item("photograph", "Loose photograph", .15, wall=True, lie=(-H, 0, 0))
def _(): return [box(1, .012, .8, image("photo.png", .35, coat=.2), bev=0)]

@item("bow", "Red velvet bow", .16, wall=True, lie=(-H * .9, 0, 0))
def _():
    m = cloth("#8c1118", weave=700, sheen=1.); o = [blob([(0, -.04, .62, .07, .05, .075)], m, .02)]
    for s in (-1, 1): o += [ribbon([(0, 0, .62), (s * .2, -.05, .85), (s * .46, -.02, .82), (s * .46, .03, .52), (s * .2, .03, .5), (0, 0, .62)], .17, m), ribbon([(0, 0, .6), (s * .1, -.02, .38), (s * .22, .02, .2), (s * .24, 0, .0)], .13, m)]
    return o
def ribbon(pts, w, m, n=30):
    bm = bmesh.new(); P = smooth3(pts, n); vs = []
    for i, p in enumerate(P):
        t = (Vector(P[min(i + 1, len(P) - 1)]) - Vector(P[max(i - 1, 0)])).normalized(); k = .35 + .65 * min(1, sin(pi * i / (len(P) - 1)) * 1.6 + (i / (len(P) - 1) if len(pts) < 5 else 0)); d = Vector((0, 1, 0)) * w * .38 * k; d2 = t.cross(Vector((0, 1, 0))) * w * .5 * k
        vs.append([bm.verts.new(Vector(p) - d + d2 * .3), bm.verts.new(Vector(p) + d2 * .0), bm.verts.new(Vector(p) + d + d2 * .3)])
    for i in range(len(vs) - 1):
        for j in (0, 1): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    o = finish(bm, m, angle=80); md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .012; return o
def smooth3(p, n):
    o = []; L = len(p) - 1
    for i in range(L):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(L, i + 2)]
        for k in range(max(2, n // L)):
            t = k / max(2, n // L); o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(3)))
    return o + [tuple(p[-1])]

@item("kettle", "Copper kettle", .23)
def _():
    m = copper(); return [lathe([(0, 0), (.3, 0), (.33, .04), (.33, .2), (.24, .36), (.14, .42), (0, .42)], m, 56, 3), lathe([(.14, .41), (.13, .44), (.04, .48), (.03, .52), (.05, .56), (0, .6)], brass(), 32, 3), tube(V([(.3, .12), (.42, .18), (.44, .3), (.55, .4)]), .05, m, radii=[1.4, 1, .75, .6]), tube(V([(-.24, .36), (-.24, .62), (-.1, .78), (.1, .78), (.24, .62), (.24, .36)]), .022, brass())]

@item("snowshoe", "Snowshoe", .32, wall=True, lie=(-H * .97, 0, 0))
def _():
    f = V([(0, 0), (.03, .15), (.15, .4), (.18, .65), (.1, .9), (0, .97), (-.1, .9), (-.18, .65), (-.15, .4), (-.03, .15)]); w = wood("#a9743d", "Z", .35, .3); s = leather("#c9a873"); o = [tube(f, .016, w, closed=True)]
    def hw(z): return .165 * max(0, sin(pi * min(1, max(0, (z - .1) / .86)) ** .75)) ** .75
    for i in range(-9, 10):
        for sg in (-1, 1):
            P = [(x, z) for x, z in ((i * .045 + sg * (q - .5) * .7, q) for q in [.2 + .02 * k for k in range(36)]) if abs(x) < hw(z)]
            if len(P) > 1: o.append(tube(V([P[0], P[-1]]), .0045, s, smooth=False, bres=2))
    return o + [box(.3, .02, .025, w, (0, 0, .36)), box(.31, .02, .025, w, (0, 0, .74))]

@item("bottle_ship", "Ship in a bottle", .24)
def _():
    g = glass("#e3f2ee"); w = wood("#5b2d17"); o = [lathe([(0, 0), (.2, .0), (.22, .05), (.22, .55), (.12, .7), (.07, .74), (.07, .94), (.085, .95), (.085, 1), (.06, 1)], g, 48, 0, (-.5, 0, .28), (0, H, 0)), cyl(.058, .1, wood("#b98a55", "X", .8), (.43, 0, .28), (0, H, 0)), box(.05, .34, .12, w, (-.36, 0, 0)), box(.05, .34, .12, w, (.0, 0, 0)), blob([(-.18, 0, .2, .19, .05, .05)], w, .02)]
    for x, hh in ((-.27, .2), (-.17, .24), (-.07, .19)): o += [cyl(.005, hh, w, (x, 0, .2)), flat(extrude([[(x - .045, .25), (x + .04, .25), (x + .03, .22 + hh * .8), (x - .035, .22 + hh * .8)]], .004, cloth(IVORY), 0))]
    return o

@item("music_box", "Music box", .15)
def _():
    w = wood("#5b2412", "X", .2, .9); b = brass(); o = [box(.9, .6, .3, w, bev=.02), at(box(.9, .03, .6, w, bev=.012), (0, .29, .3), (-.25, 0, 0)), box(.8, .5, .01, paint("#7a1c1f", .95), (0, 0, .3)), lathe([(0, 0), (.09, 0), (.09, .5), (0, .5)], b, 32, 0, (-.32, .02, .37), (0, H, 0)), tube([(.44, -.1, .16), (.58, -.1, .16), (.58, -.1, .3), (.66, -.1, .3)], .016, b, smooth=False)]; R = random.Random(2)
    return o + [ball(.011, b, (R.uniform(-.3, .16), .02 + .09 * cos(a), .37 + .09 * sin(a)), seg=8) for a in [R.uniform(0, 6.3) for _ in range(70)]] + [box(.4, .16, .012, silver(), (-.08, -.15, .37), .002)]

@item("shoehorn", "Tin whistle", .19, wall=True, lie=(0, H, 0))
def _(): return [cyl(.03, .82, brass(), (0, 0, 0)), lathe([(.031, 0), (.036, .0), (.036, .1), (.02, .2), (0, .2)], paint("#7a1c1f", .3), 24, 0, (0, 0, .8))] + [cyl(.012, .01, paint("#0b0907"), (0, -.024, .15 + .09 * i), (H, 0, 0)) for i in range(6)]

@item("milk_bottle", "Milk bottle", .2, lie=(0, H * 1.03, 0))
def _(): return [lathe([(0, 0), (.17, 0), (.19, .03), (.19, .5), (.1, .72), (.085, .86), (.105, .9), (.105, .96), (.08, .97), (.07, .85), (.0, .8)], glass("#eef7f5"), 48, 0), lathe([(0, .02), (.17, .03), (.17, .48), (.09, .68), (0, .69)], ceramic("#f3eee2"), 40)]

@item("ribbon_spool", "Wax seal stamp", .13, lie=(0, H * .98, 0))
def _(): return [cyl(.17, .1, brass(), bev=.015), cyl(.08, .16, brass(), (0, 0, .1), bev=.02), lathe([(0, .25), (.09, .26), (.1, .3), (.07, .45), (.12, .72), (.11, .88), (0, .96)], wood("#3a1a0f", "Z", .2, .9), 40, 4)]

@item("tuning_fork", "Tuning fork", .16, wall=True, lie=(-H * .97, 0, 0))
def _(): return [tube(V([(-.07, 1), (-.07, .55), (-.05, .42), (0, .38), (.05, .42), (.07, .55), (.07, 1)]), .024, silver(rough=.15)), cyl(.022, .36, silver(rough=.15), (0, 0, .03)), ball(.036, silver(), (0, 0, .03))]

@item("metronome", "Metronome", .19)
def _():
    w = wood("#5b2412", "Z", .2, .9); bm = bmesh.new(); a = [bm.verts.new((x * .3, y * .26, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b = [bm.verts.new((x * .11, y * .1, .95)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(b); bm.faces.new(a[::-1]); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.015, segments=2, affect="EDGES")
    s = .17; return [finish(bm, w), box(.72, .64, .06, w, (0, 0, -.05), .015), at(extrude([[(-.17, .1), (.17, .1), (.075, .8), (-.075, .8)]], .01, ceramic(IVORY)), (0, -.245, 0), (H - s, 0, 0)), at(box(.018, .012, .82, silver(), bev=.003), (0, -.25, .12), (-s - .02, .16, 0)), at(box(.09, .04, .07, brass(), bev=.01), (.075, -.18, .58), (-s, .16, 0))]
