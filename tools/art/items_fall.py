"""The new autumn objects of Maple Lane Finds. Each returns parts about 1 unit tall/long, front towards -Y; scenes scale them.
Everything is friendly harvest and Halloween fare: no witches, ghosts, bones or anything frightening."""
from lib import *
import lib
from math import sin, cos
from registry import REG
import random
R = random.Random(13)
H = pi / 2


def item(name, label, size, wall=False, lie=None):
    def d(fn): REG[name] = dict(fn=fn, label=label, size=size, wall=wall, lie=lie); return fn
    return d


def V(p, y=0): return [(x, y, z) for x, z in p]
def plate(polys, d, m, bev=.01, y=0): return at(extrude(polys, d, m, bev), (0, y + d / 2, 0), (H, 0, 0))
def gloss(c, r=.18): return paint(c, r, .05, coat=.8)
def smoothp2(p, n=4):
    out = []; N = len(p)
    for i in range(N):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % N], p[(i + 2) % N]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out


# ---------------------------------------------------------------- shared shapes
def apple_body(c, c2=None, freckle=0., r=.5, loc=(0, 0, 0)):
    """an apple: a lathe with the dimple on top, a stalk and a soft blush"""
    b = NB("apple"); v = b.coord(rnd=True); n = b.noise(v, 5, 4, .6); st = b.noise(v, 60, 3, .5)
    col = b.mix(b.ramp(n, [(.3, (0,)), (.75, (1,))]), hx(c), hx(c2 or c))
    if freckle: col = b.mix(b.ramp(st, [(.62, (0,)), (.66, (freckle,))]), col, (.42, .26, .08))
    b.bsdf(Base_Color=col, Roughness=.32, Coat_Weight=.35, Coat_Roughness=.2, Normal=b.bump(n, .05, .01)); m = b.m
    P = [(0, .06), (.16, .03), (.36, .1), (.48, .32), (.5, .52), (.45, .74), (.32, .88), (.12, .87), (0, .8)]
    o = lathe(P, m, 48, 5, loc, s=r / .5)
    o2 = tube([(loc[0], loc[1], loc[2] + .78 * r / .5), (loc[0] + .02, loc[1], loc[2] + .98 * r / .5), (loc[0] + .05, loc[1], loc[2] + 1.06 * r / .5)], .022 * r / .5, wood("#4a2c14", "Z", .6), radii=[1, .8, .6])
    return [o, o2]


def leafshape(kind="maple"):
    if kind == "maple":
        P = [(0, 1), (.12, .72), (.32, .86), (.3, .62), (.6, .7), (.48, .48), (.62, .4), (.36, .3), (.4, .16), (.12, .22), (.04, 0)]
        return P + [(-x, y) for x, y in reversed(P[:-1])]
    P = [(0, 1), (.1, .88), (.2, .9), (.18, .76), (.3, .7), (.22, .56), (.32, .48), (.2, .38), (.26, .26), (.12, .2), (.06, .04)]
    return P + [(-x, y) for x, y in reversed(P)]


def leafmat(c, c2):
    b = NB("leafm"); v = b.coord(rnd=True); n = b.noise(v, 3, 4, .6); vein = b.noise(v, 40, 2, .4)
    b.bsdf(Base_Color=b.mix(b.ramp(n, [(.35, (0,)), (.7, (1,))]), hx(c), hx(c2)), Roughness=.6, Normal=b.bump(vein, .25, .003)); return b.m


def pumpkin_body(r, h, c="#d86a14", ribs=10, loc=(0, 0, 0), stem=True):
    b = NB("pumpkin"); v = b.coord(rnd=True); n = b.noise(v, 4, 4, .6)
    b.bsdf(Base_Color=b.mix(b.ramp(n, [(.3, (0,)), (.75, (1,))]), hx(c), shade(c, .78)), Roughness=.42, Coat_Weight=.25, Normal=b.bump(n, .08, .01)); m = b.m
    o = [lathe([(0, .06 * h), (.4 * r, 0), (.82 * r, .16 * h), (r, .48 * h), (.9 * r, .82 * h), (.5 * r, h), (.12 * r, .95 * h), (0, .9 * h)], m, 96, 5, loc, flute=ribs, fdepth=.12)]
    if stem: o.append(tube([(loc[0], loc[1], loc[2] + .9 * h), (loc[0] + .02 * r, loc[1], loc[2] + 1.08 * h), (loc[0] + .1 * r, loc[1], loc[2] + 1.18 * h)], .07 * r, wood("#6b5a2a", "Z", .7), radii=[1.3, .9, .7]))
    return o


# ---------------------------------------------------------------- the story keys
@item("ledger", "Amos's cider ledger", .24, lie=(-H, 0, 0))
def _():
    c = leather("#4a2414", 2); p = paint("#efe4c8", .8, .3)
    o = [box(.74, .16, 1, c, (0, 0, 0), .03), box(.7, .13, .97, p, (.04, 0, .015), .01), box(.74, .17, .1, c, (0, 0, .12), .02), box(.74, .17, .1, c, (0, 0, .78), .02)]
    o += [box(.4, .01, .2, image("lab_ledger.png", .7), (0, -.085, .45), 0)]
    return o


@item("recipe_tin", "June's recipe tin", .15)
def _():
    m = image("tin_apples.png", .3, .02, metal_=.6, coat=.4); r = gloss("#8a1f1a")
    return [box(1, .66, .62, m, (0, 0, 0), .04), box(1.03, .69, .14, r, (0, 0, .58), .03), box(.18, .06, .04, brass(), (0, -.36, .62), .01)]


@item("slate", "Ike's writing slate", .22, wall=True, lie=(-H, 0, 0))
def _():
    w = wood("#a87a48", "X", .5, 0.07); s = paint("#2a2e30", .75, .05, dirt=.4)
    return [box(1, .06, .74, w, (0, 0, 0), .012), box(.86, .065, .6, s, (0, 0, .07), 0), box(.7, .066, .3, image("slate_horse.png", .8), (0, 0, .22), 0)]


@item("gold_apple", "A Maple Lane Gold", .085)
def _(): return apple_body("#d89412", "#eab52a", freckle=1.) + [at(plate([[(x * .25, y * .5) for x, y in leafshape("x")]], .012, leafmat("#5a7a2a", "#83a03a"), 0), (.06, 0, .92), (H + .4, .9, .5))]


@item("blue_ribbon", "1970 blue ribbon", .18, wall=True, lie=(-H, 0, 0))
def _():
    bl = cloth("#1f3f8a", weave=1400, sheen=1.); g = gold(rough=.2)
    o = [lathe([(0, 0), (.34, 0), (.34, .03), (0, .03)], cloth("#2a4c9e", weave=900, sheen=1.), 64, 0, (0, 0, .64), (H, 0, 0), flute=22, fdepth=.12)]
    o += [lathe([(0, 0), (.2, 0), (.2, .04), (0, .05)], paint("#efe6cc", .6), 48, 0, (0, -.02, .64), (H, 0, 0))]
    o += [box(.11, .02, .5, bl, (x, .01, .05), .004, (0, a, 0)) for x, a in ((-.08, .18), (.08, -.18))]
    o += [plate([[(x - .055, .05), (x + .055, .05), (x + .055, 0), (x, .04), (x - .055, 0)]], .02, bl, .002) for x in (-.17, .17)]
    o += [textobj("1ST", .11, .02, g, (0, -.05, .64), (H, 0, 0))]
    return o


# ---------------------------------------------------------------- the harvest
@item("acorn", "Acorn", .06)
def _():
    n = lathe([(0, 0), (.12, .03), (.28, .2), (.33, .42), (.3, .56), (0, .56)], paint("#9a6a2c", .3, .1, coat=.5), 40, 5)
    cap = lathe([(0, .74), (.18, .72), (.34, .64), (.37, .54), (.3, .5), (0, .52)], wood("#6b4a28", "Z", .9, f=3), 40, 3)
    return [n, cap, cyl(.03, .14, wood("#5a3a1e", "Z"), (0, 0, .72))]


@item("maple_leaf", "Red maple leaf", .16, wall=True, lie=(-H, 0, 0))
def _(): return [plate([leafshape()], .012, leafmat("#a8180c", "#d0601a"), 0), tube(V([(0, .05), (.02, -.18)]), .014, wood("#7a3a1c", "Z"))]


@item("oak_leaf", "Oak leaf", .15, wall=True, lie=(-H, 0, 0))
def _(): return [plate([leafshape("oak")], .012, leafmat("#7a3e10", "#b06a1c"), 0), tube(V([(0, .06), (0, -.12)]), .013, wood("#6b4422", "Z"))]


@item("gourd", "Striped gourd", .16, lie=(0, H, 0))
def _():
    b = NB("gourd"); v = b.coord(); sx = b.n("SeparateXYZ", Vector=b.n("TexCoord").outputs["Object"]); ang = b.math("ARCTAN2", sx.outputs[1], sx.outputs[0])
    stripe = b.ramp(b.math("SINE", b.math("MULTIPLY", ang, 8)), [(.35, (0,)), (.5, (1,))]); n = b.noise(v, 4, 4, .6)
    b.bsdf(Base_Color=b.mix(stripe, hx("#e9c83a"), hx("#3f7a32")), Roughness=.35, Coat_Weight=.5, Normal=b.bump(n, .1, .01)); m = b.m
    o = [lathe([(0, 0), (.22, .02), (.32, .16), (.3, .34), (.18, .5), (.11, .66), (.1, .82), (.06, .94), (0, .96)], m, 48, 5)]
    return o + [tube(V([(0, .92), (.04, 1.02), (.1, 1.06)]), .035, wood("#5a5a2a", "Z", .7))]


@item("candy_corn", "Candy corn", .07)
def _():
    m = [paint(c, .3, .05, coat=.6) for c in ("#f6d34a", "#f08a1c", "#f4efe4")]
    def w(z): return .3 * (1 - z) + .04
    bands = ((0, .36), (.36, .7), (.7, .97)); o = []
    for (z0, z1), mm in zip(bands, m): o.append(plate([smoothp2([(-w(z0), z0), (w(z0), z0), (w(z1), z1), (-w(z1), z1)], 2)], .32, mm, .05))
    return o


@item("caramel_apple", "Caramel apple", .18)
def _():
    o = apple_body("#b8241a", "#d8462a", loc=(0, 0, 0), r=.32)
    car = lathe([(0, .62), (.24, .6), (.32, .42), (.33, .28), (.36, .12), (.3, .04), (0, .02)], paint("#b0681e", .12, .1, coat=1.), 48, 5)
    nuts = ball(.03, paint("#d8b07a", .6, .4), (0, 0, -50), seg=8)
    o += [car] + [dup(nuts, (.33 * cos(a) * (.95 + .05 * sin(5 * a)), .33 * sin(a), .12 + .2 * abs(sin(3 * a)))) for a in [k * .41 for k in range(40)]]
    return o + [cyl(.025, .55, wood("#d8b57a", "Z", .4), (0, 0, .5))]


@item("apple", "Red apple", .09)
def _(): return apple_body("#b81e1a", "#d84a22") + [at(plate([[(x * .25, y * .5) for x, y in leafshape("x")]], .012, leafmat("#4a6a24", "#6f8f30"), 0), (.08, 0, .9), (H + .4, .9, .4))]


@item("pear", "Pear", .12)
def _():
    m = paint("#b8b03a", .45, .1, coat=.3, dirt=.5)
    return [lathe([(0, 0), (.22, .02), (.34, .14), (.36, .3), (.27, .46), (.17, .6), (.15, .74), (.1, .86), (0, .9)], m, 48, 5), tube(V([(0, .86), (.02, .98), (.06, 1.04)]), .022, wood("#4a2c14", "Z"))]


@item("corn_cob", "Ear of corn", .22, lie=(0, H, 0))
def _():
    k = paint("#e8b02a", .3, .3, coat=.4); hu = cloth("#d8c48a", "#bfa66a", weave=200, stripes=30, axis=2)
    o = [lathe([(0, 0), (.1, .04), (.13, .2), (.13, .7), (.08, .92), (0, .96)], paint("#d89a1e", .5), 32, 4)]
    kern = ball(.032, k, (0, 0, -50), (1, .8, 1.15), seg=8)
    for row in range(16):
        a = row * 2 * pi / 16
        for j in range(22):
            z = .08 + j * .038; r = .13 * min(1, (1 - abs(z - .48) / .5) * 1.6) if z > .7 else .13
            o.append(dup(kern, (r * cos(a + j * .1), r * sin(a + j * .1), z)))
    o += [plate([smoothp2([(-.02, 0), (.16, .1), (.2, .5), (.1, .8), (.02, .4)], 3)], .01, hu, 0, -.1)]
    o += [at(plate([smoothp2([(-.02, 0), (.16, .1), (.2, .5), (.1, .8), (.02, .4)], 3)], .01, hu, 0), (0, .02, -.02), (0, 0, pi))]
    return o


@item("straw_hat", "Straw hat", .3, wall=True)
def _():
    s = cloth("#d8b46a", "#b8924a", weave=160, stripes=40, axis=0); band = cloth("#8a2a1c", weave=800)
    return [lathe([(0, 0), (.5, 0), (.5, .02), (.29, .04), (.27, .3), (.2, .38), (0, .4)], s, 64, 4), lathe([(.282, .06), (.276, .14), (.29, .14)], band, 64)]


@item("candy_pail", "Pumpkin candy pail", .18)
def _():
    o = pumpkin_body(.46, .62, "#f07a14", ribs=0, stem=False)
    o += [lathe([(.3, .58), (.33, .66), (.31, .66), (.28, .6)], paint("#d8640e", .3), 48)]
    k = paint("#1a120c", .4)
    o += [plate([[(-.22, .4), (-.1, .4), (-.16, .5)]], .02, k, 0, -.48), plate([[(.1, .4), (.22, .4), (.16, .5)]], .02, k, 0, -.48)]
    o += [plate([smoothp2([(-.24, .26), (-.1, .18), (0, .16), (.1, .18), (.24, .26), (0, .22)], 3)], .02, k, 0, -.47)]
    o += [tube([(-.32, 0, .58), (-.3, 0, .9), (0, 0, 1.0), (.3, 0, .9), (.32, 0, .58)], .018, paint("#1a1a1a", .3))]
    return o


@item("wrapped_candy", "Wrapped candy", .08, lie=(0, 0, 0))
def _():
    c = R.choice(("#c81e3a", "#e8862a", "#5b2f8f", "#2a8a4a")); m = paint(c, .15, .05, coat=1.)
    o = [at(ball(1, m), (0, 0, .2), s=(.3, .22, .2))]
    o += [at(lathe([(0, 0), (.04, 0), (.16, .26), (.0, .28)], m, 24, 2, flute=8, fdepth=.3), (s * .26, 0, .2), (0, s * H, 0)) for s in (-1, 1)]
    return o


@item("cider_jug", "Cider jug", .24)
def _():
    m = ceramic("#c9a06a", .3, speckle=.4); t = ceramic("#6b3a1c", .2)
    o = [lathe([(0, 0), (.28, 0), (.36, .1), (.38, .36), (.3, .58), (.12, .72), (.1, .86), (.12, .9), (0, .9)], m, 56, 4)]
    o += [lathe([(.1, .72), (.12, .84), (.125, .9), (.1, .9)], t, 40), cyl(.085, .1, wood("#8a6a44", "Z", .7), (0, 0, .88))]
    o += [tube(V([(.12, .76), (.26, .78), (.32, .66), (.3, .52)]), .035, m)]
    return o


@item("honey_dipper", "Honey dipper", .16, lie=(-H * .9, 0, .3))
def _():
    w = wood("#c89a5a", "Z", .35, 0.07); o = [lathe([(0, 0), (.04, 0), (.05, .55), (.04, 1), (0, 1)], w, 24, 2)]
    o += [lathe([(0, .05), (.12, .07), (.13, .12), (.1, .14), (.13, .17), (.1, .2), (.13, .23), (.1, .26), (.12, .3), (.06, .33), (0, .34)], w, 32)]
    o += [lathe([(0, .02), (.135, .06), (.14, .2), (.13, .3), (0, .3)], glass("#d8901a", .05), 32, 3)]
    return o


@item("pie_server", "Pie server", .24, lie=(-H, 0, 0))
def _():
    s = silver(rough=.15); return [plate([smoothp2([(0, 0), (.16, .26), (.12, .4), (-.12, .4), (-.16, .26)], 2)], .015, s, .004), tube(V([(0, .38), (0, .55)]), .02, s), plate([smoothp2([(-.05, .55), (.05, .55), (.06, 1), (-.06, 1)], 2)], .05, wood("#3a1d10", "Z", .3), .01)]


@item("pincushion", "Tomato pincushion", .09)
def _():
    m = cloth("#c8281e", weave=900, sheen=.6)
    o = [lathe([(0, 0), (.3, .02), (.46, .18), (.48, .3), (.4, .44), (.1, .5), (0, .48)], m, 48, 5, flute=8, fdepth=.08)]
    o += [at(extrude([[(x * .4, y * .4) for x, y in star(5, .5, .18)]], .02, cloth("#3a6a24", weave=800)), (0, 0, .48))]
    hd = [paint(c, .2, coat=1.) for c in ("#e8e0cc", "#1f4fa8", "#e3ac2a", "#2a8a4a")]
    for i in range(9):
        a = i * 2.3; r = .2 + .1 * (i % 2); p = (r * cos(a), r * sin(a), .42); d = Vector(p).normalized()
        o += [tube([p, tuple(Vector(p) + d * .2 + Vector((0, 0, .08)))], .006, silver()), ball(.03, hd[i % 4], tuple(Vector(p) + d * .22 + Vector((0, 0, .09))), seg=10)]
    return o


@item("yarn_ball", "Ball of yarn", .1)
def _():
    c = R.choice(("#b8302a", "#d8862a", "#4a6a8a", "#6a8a3a")); m = knit(c)
    o = [ball(.42, m, (0, 0, .42), seg=32)]
    for k in range(10):
        a = k * .63
        o.append(ring(.425, .03, m, (0, 0, .42), (a, a * 1.7, 0)))
    o += [tube([(.3, -.1, .1), (.6, -.2, .02), (.9, -.1, .01)], .025, m)]
    w = wood("#d8b57a", "Z", .3); o += [cyl(.025, 1.0, w, (-.2, .1, .1), (.3, .9, 0)), cyl(.025, 1.0, w, (.1, .1, .1), (.3, -.9, .4))]
    return o


@item("school_bell", "School bell", .2)
def _():
    b = brass(rough=.18); w = wood("#3a1d10", "Z", .25)
    o = [lathe([(0, .02), (.42, 0), (.45, .04), (.38, .12), (.26, .36), (.2, .5), (.08, .56), (0, .56)], b, 64, 4)]
    o += [lathe([(0, .54), (.08, .56), (.1, .66), (.06, .76), (.09, .9), (.06, 1), (0, 1)], w, 32, 4), ball(.06, b, (0, 0, .06))]
    return o


@item("abacus", "Abacus", .22)
def _():
    w = wood("#8a5a2c", "X", .4, 0.12); wz = wood("#8a5a2c", "Z", .4, 0.12); r = silver(rough=.3)
    o = [box(1, .1, .07, w, (0, 0, 0), .01), box(1, .1, .07, w, (0, 0, .73), .01), box(.07, .1, .8, wz, (-.465, 0, 0), .01), box(.07, .1, .8, wz, (.465, 0, 0), .01)]
    cols = [paint(c, .3, coat=.5) for c in ("#c8281e", "#e3ac2a", "#1f4fa8", "#2a8a4a", "#e8862a")]
    for j in range(5):
        z = .14 + j * .13; o.append(cyl(.008, .86, r, (-.43, 0, z), (0, H, 0)))
        bead = at(ball(1, cols[j], seg=16), (0, 0, -50), s=(.04, .045, .045))
        for i in range(8): o.append(dup(bead, (-.33 + i * .07 + (.25 if i > 4 - j % 3 else 0), 0, z)))
    return o


@item("pencil", "Pencil", .17, lie=(0, H, .4))
def _():
    y = paint("#e8b81e", .3, coat=.6)
    return [lathe([(0, 0), (.035, .03), (.05, .1)], wood("#e0b88a", "Z", .5), 6, 0, (0, 0, -.02)), lathe([(0, 0), (.015, .02)], paint("#222222"), 6, 0, (0, 0, -.02)), cyl(.05, .78, y, (0, 0, .08), steps=6), cyl(.053, .07, silver(rough=.3), (0, 0, .86)), cyl(.05, .07, paint("#e88a8a", .7), (0, 0, .93))]


@item("lunch_pail", "Lunch pail", .2)
def _():
    m = metal("#3a6a4a", .3, .3, 2); s = silver(rough=.3)
    return [box(1, .6, .55, m, (0, 0, 0), .05), box(1, .6, .2, metal("#2f5a3e", .3, .3, 2), (0, 0, .55), .08), tube([(-.25, 0, .75), (-.2, 0, .95), (.2, 0, .95), (.25, 0, .75)], .025, s), box(.1, .04, .1, s, (0, -.31, .5), .01)]


@item("seed_packet", "Seed packet", .13, wall=True, lie=(-H, 0, 0))
def _(): return [box(.7, .03, 1, image("seed_packet.png", .8), (0, 0, 0), .006)]


@item("watering_can", "Watering can", .24)
def _():
    m = metal("#5a7a6a", .35, .5, 2)
    o = [lathe([(0, 0), (.3, 0), (.32, .02), (.32, .6), (.28, .66), (0, .66)], m, 48)]
    o += [tube([(.28, 0, .1), (.55, 0, .45), (.75, 0, .72)], .045, m, radii=[1.2, .9, .8]), lathe([(0, 0), (.06, 0), (.1, .1), (0, .1)], m, 24, 0, (.76, 0, .72), (0, -.7, 0))]
    o += [tube([(-.28, 0, .5), (-.42, 0, .65), (-.32, 0, .86), (0, 0, .82), (.12, 0, .66)], .03, m)]
    return o


@item("corn_doll", "Corn husk doll", .2)
def _():
    hu = cloth("#d8c48a", "#c4a86a", weave=160, stripes=40, axis=2); tie = cloth("#8a2a1c", weave=900)
    o = [lathe([(0, 0), (.34, 0), (.24, .3), (.12, .55), (.13, .58), (0, .6)], hu, 32, 3, flute=9, fdepth=.12)]
    o += [ball(.13, hu, (0, 0, .73), seg=20), lathe([(0, .62), (.15, .64), (.17, .78), (.14, .88), (0, .9)], hu, 24, 2, flute=6, fdepth=.1)]
    o += [ring(.12, .02, tie, (0, 0, .58)), ring(.08, .015, tie, (0, 0, .63))]
    o += [tube([(-.1, 0, .5), (-.3, 0, .42), (-.36, 0, .3)], .045, hu), tube([(.1, 0, .5), (.3, 0, .42), (.36, 0, .3)], .045, hu)]
    return o


@item("pinwheel", "Pinwheel", .26)
def _():
    o = [cyl(.02, .62, wood("#e8e0cc", "Z", .4), (0, .03, 0))]; c = ("#c8281e", "#e3ac2a", "#1f4fa8", "#2a8a4a")
    for i in range(4):
        a = i * H + .3; q = [(0, .72), (.36 * cos(a), .72 + .36 * sin(a)), (.36 * cos(a + .8) * .9, .72 + .36 * sin(a + .8) * .9)]
        o.append(plate([q], .008, paint(c[i], .5, coat=.3), 0, -.01 * i))
    o.append(cyl(.035, .05, paint("#e8e0cc"), (0, -.05, .72), (H, 0, 0)))
    return o


@item("kazoo", "Kazoo", .12, lie=(0, H, 0))
def _():
    m = paint("#c8281e", .2, coat=1.); s_ = silver(rough=.15)
    return [lathe([(0, 0), (.13, 0), (.13, .72), (.06, 1), (0, 1)], m, 32, 0, (0, 0, 0)), cyl(.075, .1, s_, (0, -.04, .45), (H, 0, 0)), ring(.132, .012, s_, (0, 0, .12)), ring(.132, .012, s_, (0, 0, .7))]


@item("cinnamon", "Cinnamon sticks", .1, lie=(0, H, 0))
def _():
    m = wood("#8a4a22", "Z", .8, f=4); o = []
    for x, y in ((-.1, 0), (.1, 0), (0, .15)): o.append(lathe([(.07, 0), (.08, 1), (.065, 1), (.055, 0)], m, 20, 0, (x, y, 0)))
    return o + [ring(.2, .025, cloth("#c8281e", weave=900), (0, .05, .5))]


@item("cider_donut", "Cider donut", .09, lie=(0, 0, 0))
def _():
    d = paint("#b0702a", .7, .6, 2); s = paint("#f0e6d4", .9, .5)
    o = [at(ring(.3, .19, d), (0, 0, .19), s=(1, 1, .9))]
    sug = ball(.02, s, (0, 0, -50), seg=6)
    for i in range(140):
        a = i * 2.399; rr = .3 + .17 * cos(i * 1.7); o.append(dup(sug, (rr * cos(a), rr * sin(a), .19 + .17 * abs(sin(i * 1.7)) * .9)))
    return o


@item("measuring_spoons", "Measuring spoons", .15, lie=(-H, 0, 0))
def _():
    s = silver(rough=.18); o = [ring(.08, .02, s, (0, 0, 1), (H, 0, 0))]
    for i, r in enumerate((.18, .14, .11, .08)):
        a = -.5 + i * .33; base = (sin(a) * .25, -.02 * i, .7 * cos(a))
        o += [tube([(0, 0, .95), base], .02, s), at(lathe([(0, 0), (r, .01), (r * 1.05, .06), (r * .98, .06), (0, .02)], s, 32), base, (a, 0, 0))]
    return o


@item("egg", "Brown egg", .06)
def _(): return [lathe([(0, 0), (.25, .04), (.36, .24), (.34, .52), (.2, .82), (0, .9)], paint("#c8925a", .5, .2, dirt=.15), 40, 5)]


@item("milk_can", "Cream can", .2)
def _():
    m = silver(rough=.3, tarnish=.5)
    return [lathe([(0, 0), (.34, 0), (.36, .04), (.36, .56), (.22, .74), (.16, .8), (.18, .9), (.2, .92), (0, .94)], m, 56, 3), ring(.36, .02, m, (0, 0, .3)), tube([(-.34, 0, .62), (-.44, 0, .68), (-.34, 0, .74)], .025, m), tube([(.34, 0, .62), (.44, 0, .68), (.34, 0, .74)], .025, m), lathe([(0, .92), (.21, .92), (.2, 1), (0, 1.02)], m, 40)]


@item("birdhouse", "Birdhouse", .2)
def _():
    w = paint("#c8ae7a", .6, .3, chips=.3); r = paint("#8a2a1c", .5, .3, chips=.3)
    o = [box(.6, .5, .6, w, (0, 0, 0), .01), cyl(.1, .02, paint("#1a120c"), (0, -.26, .38), (H, 0, 0)), cyl(.02, .14, wood("#6b4422"), (0, -.3, .24), (H, 0, 0))]
    o += [box(.48, .62, .04, r, (-.18, 0, .7), .01, (0, -.72, 0)), box(.48, .62, .04, r, (.18, 0, .7), .01, (0, .72, 0))]
    o += [plate([[(-.3, .6), (.3, .6), (0, .88)]], .5, w, .005, -.25)]
    return o


@item("owl", "Owl figurine", .14)
def _():
    m = ceramic("#8a6a44", .3, speckle=.5); e = gloss("#e8a01e", .1); k = gloss("#120d0a")
    o = [blob([(0, 0, .35, .3, .26, .36), (0, 0, .78, .26, .22, .22), (-.16, -.02, .98, .06, .05, .1), (.16, -.02, .98, .06, .05, .1)], m, .03, it=8)]
    o += [ball(.1, ceramic("#efe2c4"), (s * .11, -.18, .8), (1, .5, 1)) for s in (-1, 1)] + [ball(.06, e, (s * .11, -.22, .8), (1, .5, 1)) for s in (-1, 1)] + [ball(.03, k, (s * .11, -.25, .8), (1, .5, 1)) for s in (-1, 1)]
    o += [lathe([(0, 0), (.04, 0), (0, .1)], gloss("#c88a2a"), 12, 0, (0, -.22, .66), (H + .3, 0, 0))]
    o += [at(ball(1, ceramic("#6b4a2a"), seg=20), (s * .25, -.05, .4), (0, s * .3, 0), (.08, .16, .26)) for s in (-1, 1)]
    return o


@item("squirrel", "Squirrel figurine", .14)
def _():
    m = ceramic("#a8622a", .3, speckle=.3)
    o = [blob([(0, 0, .3, .2, .18, .28), (0, -.05, .66, .15, .14, .15), (-.08, -.05, .82, .04, .03, .07), (.08, -.05, .82, .04, .03, .07), (0, .22, .5, .16, .14, .3, (-.4, 0, 0)), (0, .3, .85, .14, .14, .2, (.5, 0, 0))], m, .03, it=8)]
    o += [ball(.03, gloss("#120d0a"), (s * .07, -.18, .7)) for s in (-1, 1)] + [ball(.07, ceramic("#7a4a22"), (0, -.2, .5), (1, .7, .9))]
    return o


@item("fox_mask", "Fox mask", .2, wall=True, lie=(-H, 0, 0))
def _():
    o_ = paint("#d8621e", .6, .3); w = paint("#f0e6d4", .7, .2); k = paint("#1a120c", .5)
    o = [plate([smoothp2([(-.5, .55), (-.4, 1), (-.15, .62), (.15, .62), (.4, 1), (.5, .55), (.3, .2), (0, 0), (-.3, .2)], 3)], .05, o_, .01)]
    o += [plate([[(-.36, .4), (-.06, .3), (0, .04), (-.2, .2)]], .055, w, .005), plate([[(.36, .4), (.06, .3), (0, .04), (.2, .2)]], .055, w, .005)]
    o += [at(cyl(.07, .06, paint("#0a0a0a", .9), (0, 0, 0), (H, 0, 0)), (s * .2, -.03, .55), (H, 0, 0), (1.3, 1, .8)) for s in (-1, 1)]
    o += [ball(.05, gloss("#120d0a"), (0, -.04, .06)), plate([[(-.32, .88), (-.4, .98), (-.24, .72)]], .056, k, .004), plate([[(.32, .88), (.4, .98), (.24, .72)]], .056, k, .004)]
    return o + [tube([(-.48, .02, .55), (-.6, .1, .6)], .006, cloth("#efe6d2"))]


@item("duck_decoy", "Duck decoy", .26)
def _():
    w = wood("#8a6a44", "X", .4); g = paint("#2a5a3a", .3, coat=.4); b = paint("#d8a01e", .3)
    o = [blob([(0, 0, .2, .42, .22, .2), (.32, 0, .5, .14, .12, .15), (-.38, 0, .24, .1, .1, .07)], paint("#7a5a3a", .5, .3), .03, it=8)]
    o += [ball(.155, g, (.32, 0, .52), (1.02, .9, 1.02)), lathe([(0, 0), (.05, 0), (.03, .16), (0, .17)], b, 16, 0, (.44, 0, .48), (0, H + .3, 0))]
    o += [ball(.025, gloss("#120d0a"), (.38, s * .11, .58)) for s in (-1, 1)] + [ring(.16, .02, paint("#efe6d2"), (.24, 0, .4), (0, H * .5, 0))]
    return o


@item("scarf", "Plaid scarf", .3)
def _():
    m = cloth("#a8281e", "#2a3a5a", weave=300, stripes=12, axis=0)
    o = [box(1, .4, .07, m, (0, 0, 0), .03), box(.96, .38, .07, m, (.01, .01, .07), .03, (0, 0, .03)), box(.9, .36, .07, m, (.03, -.01, .14), .03, (0, 0, -.04))]
    o += [tube([(-.48, -.12, .1), (-.52, -.16, .05), (-.56, -.15, .0)], .025, m), tube([(.48, .14, .2), (.56, .18, .12), (.62, .16, .0)], .025, m)]
    return o + [box(.012, .012, .07, m, (-.5 - .006 * i, -.18 + .03 * i, -.02), 0, (0, .5, 0)) for i in range(12)]


@item("knit_hat", "Knit hat", .18)
def _():
    m = knit("#d8862a", "#efe6d2", stripes=6)
    return [lathe([(0, 0), (.42, 0), (.44, .2), (.42, .5), (.3, .8), (0, .88)], m, 48, 4), lathe([(.43, 0), (.46, .02), (.46, .18), (.43, .2)], knit("#8a2a1c"), 48), ball(.16, knit("#efe6d2"), (0, 0, .94), seg=20)]


@item("sunflower", "Sunflower", .22, wall=True)
def _():
    pet = paint("#e8a812", .5, .1); pet2 = paint("#d8901a", .5, .1); c = paint("#3a2010", .8, .8, 3)
    o = [at(cyl(.22, .08, c, (0, 0, 0), bev=.03), (0, -.04, .62), (H, 0, 0))]
    def petal(a, r0, L, w):
        q = [(0, 0), (w, L * .45), (0, L), (-w, L * .45)]; q = smoothp2(q, 3)
        return [(r0 * cos(a) + x * cos(a - H) + y * cos(a), .62 + r0 * sin(a) + x * sin(a - H) + y * sin(a)) for x, y in q]
    for i in range(24):
        a = i * 2 * pi / 24; o.append(plate([petal(a, .18, .24, .06)], .01, pet if i % 2 else pet2, 0, .01 * (i % 2)))
    o += [tube([(0, .04, .4), (.02, .04, 0)], .035, paint("#4a6a24", .6))]
    o += [at(plate([[(x * .3, y * .3) for x, y in leafshape("x")]], .01, leafmat("#4a6a24", "#6f8f30"), 0), (.08, .05, .1), (H, -.9, 0))]
    return o


@item("mushroom", "Toadstool", .08)
def _():
    cap = paint("#c8321c", .3, .1, coat=.5); st = paint("#efe6d2", .7, .2)
    o = [lathe([(0, 0), (.16, 0), (.12, .2), (.12, .5), (0, .5)], st, 32, 3), lathe([(0, .46), (.44, .44), (.48, .52), (.36, .78), (0, .86)], cap, 48, 5)]
    dot = at(ball(1, paint("#f4efe4", .6), seg=10), (0, 0, -50), s=(.05, .05, .02))
    for i in range(12):
        a = i * 2.4; r = .1 + .25 * ((i * 7) % 5) / 5; z = .86 - (r / .44) ** 2 * .36
        o.append(dup(dot, (r * cos(a), r * sin(a), z)))
    return o


@item("fair_ticket", "Fair ticket", .1, wall=True, lie=(-H, 0, 0))
def _(): return [box(1, .012, .46, image("fair_ticket.png", .85), bev=0)]
