"""Autumn scenery for Maple Lane Finds: trees in fall color, pumpkins, smiling jack-o'-lanterns, hay, corn and friends."""
from props import *
import props
from items_fall import pumpkin_body, leafshape, leafmat, apple_body, smoothp2, plate
H = pi / 2
FALL = (("#a8200e", "#c8401a"), ("#c85a12", "#e08a1c"), ("#d8a01a", "#e8c040"), ("#8a3a10", "#b0581c"), ("#6a7a2a", "#94902a"))
_clump = {}


def foliage(pal):
    """one clump of autumn leaves as a mesh; trees are made of many linked copies"""
    if pal in _clump: return _clump[pal]
    r = random.Random(hash(pal) % 1000); bm = bmesh.new()
    for i in range(1400):
        p = Vector((r.gauss(0, .3), r.gauss(0, .3), r.gauss(0, .24)))
        if p.length > .6: p *= .6 / p.length
        n = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.2, 1))).normalized(); s = n.cross(Vector((r.random(), r.random(), r.random()))).normalized() * .016; t = n.cross(s).normalized() * .019
        f = bm.faces.new([bm.verts.new(x) for x in (p - s - t, p + s - t, p + s + t, p - s + t)]); f.material_index = i % 3
    me = bpy.data.meshes.new("clump"); bm.to_mesh(me); bm.free()
    for k in range(3):
        a, b = pal[k % len(pal)] if isinstance(pal[0], tuple) else (pal[0], pal[-1])
        me.materials.append(leafmat(a, b))
    _clump[pal] = me; return me


def tree(h=4., loc=(0, 0, 0), seed=1, pal=None, lod=1., spread=.42, bare=0.):
    """a broad leafy tree in fall color: a trunk, a few limbs, and clumps of leaves on their ends"""
    r = random.Random(seed); pal = pal or tuple(r.sample(FALL, 3)); me = foliage(pal); root = link(bpy.data.objects.new("tree", None)); root.location = loc
    bk = wood("#4a3626", "Z", .9, f=.5)
    t = tube([(0, 0, 0), (r.uniform(-.05, .05) * h, 0, h * .35), (r.uniform(-.08, .08) * h, 0, h * .6)], .045 * h, bk, radii=[1.3, 1, .75]); t.parent = root
    tips = []
    for i in range(int(7 * lod) + 3):
        a = r.uniform(0, 2 * pi); z0 = h * r.uniform(.35, .6); L = h * spread * r.uniform(.6, 1.1); e = Vector((cos(a) * L, sin(a) * L * .7, z0 + h * r.uniform(.2, .45)))
        b = tube([(0, 0, z0), tuple((Vector((0, 0, z0)) + e) / 2 + Vector((0, 0, h * .05))), tuple(e)], .016 * h, bk, radii=[1, .7, .4]); b.parent = root; tips.append(e)
    tips.append(Vector((0, 0, h * .9)))
    for e in tips:
        for j in range(int(5 * lod) + 2):
            if r.random() < bare: continue
            o = bpy.data.objects.new("cl", me); link(o); o.parent = root; s = h * r.uniform(.2, .3)
            o.location = e + Vector((r.gauss(0, h * .12), r.gauss(0, h * .08), r.gauss(0, h * .08))); o.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)); o.scale = (s, s, s * .85)
    return root


def pumpkin(r=.15, loc=(0, 0, 0), yaw=0, c=None, k=1.):
    c = c or R.choice(("#d8620e", "#e07414", "#c85a0c", "#e8881c", "#d86a10", "#eadcc0" if R.random() < .1 else "#d8620e"))
    g = Group(*pumpkin_body(1, .86 * k, c, ribs=R.choice((8, 10, 12)), stem=True), name="pumpkin"); g.place(loc, yaw, r); S_obst(loc, r); return g


def S_obst(loc, r):
    try:
        import scenes_util; scenes_util.S.obst.append((loc[0], loc[1], loc[2], r))
    except Exception: pass


FACES = ("smile", "grin", "happy", "wink")
def jack(r=.16, loc=(0, 0, 0), yaw=0, face=None, power=1.4, lit=True, light=True):
    """a jack-o'-lantern with a big friendly smile, glowing from inside"""
    face = face or R.choice(FACES); c = "#e07414"
    o = pumpkin_body(1, .84, c, ribs=10)
    gl = glow("#ffb040", 6 * power) if lit else paint("#1a0c04", .8); rim = paint("#f0a040", .5)
    def cut(poly, z=0):
        return [plate([poly], .03, rim, 0, -.985), plate([[(x * .93, (y - .42) * .93 + .42) for x, y in poly]], .03, gl, 0, -1.0)]
    eye = {"smile": lambda s: [(s * .18, .5), (s * .4, .5), (s * .29, .64)], "grin": lambda s: smoothp2([(s * .16, .48), (s * .4, .48), (s * .4, .58), (s * .28, .66), (s * .16, .58)], 2),
           "happy": lambda s: smoothp2([(s * .16, .52), (s * .28, .62), (s * .4, .52), (s * .28, .56)], 2), "wink": lambda s: ([(s * .18, .5), (s * .4, .5), (s * .29, .64)] if s < 0 else smoothp2([(.16, .55), (.4, .55), (.4, .58), (.16, .58)], 1))}[face]
    for s in (-1, 1): o += cut(eye(s))
    o += cut([(-.05, .38), (.05, .38), (0, .46)])
    mouth = smoothp2([(-.48, .3), (-.3, .2), (0, .14), (.3, .2), (.48, .3), (.3, .14), (.12, .1), (.08, .16), (-.04, .08), (-.16, .12), (-.3, .08)], 3)
    o += cut(mouth)
    g = Group(*o, name="jack"); g.place(loc, yaw, r); S_obst(loc, r)
    if lit and light: point((loc[0], loc[1], loc[2] + r * .4), 2.2 * power * r / .16, "#ff9a3a", r * .4)
    return g


def haybale(w=.9, d=.5, h=.45, loc=(0, 0, 0), yaw=0):
    st = cloth("#c8a456", "#a8843a", weave=90, stripes=90, axis=0); g = [box(w, d, h, st, (0, 0, 0), .06)]
    tw = cloth("#8a6a3a", weave=400); g += [box(.012, d + .006, h + .006, tw, (x, 0, -.003), .002) for x in (-w * .28, w * .28)]
    rr = random.Random(int(abs(loc[0]) * 100 + loc[1] * 10)); sm = paint("#d8b462", .7, .3)
    for i in range(int(w * 60)):
        x = rr.uniform(-w / 2, w / 2); y = rr.choice((-d / 2, d / 2)) * rr.uniform(.6, 1); z = h + rr.uniform(-.02, .01)
        g.append(tube([(x, y, z), (x + rr.uniform(-.06, .06), y + rr.uniform(-.04, .04), z + rr.uniform(.0, .05))], .003, sm, smooth=False, bres=1))
    gg = Group(*g, name="hay"); gg.place(loc, yaw, 1); S_obst((loc[0], loc[1], loc[2]), max(w, d) * .55); return gg


def stalk(h, loc, rr, haze=0.):
    """one dry cornstalk with tapering leaves and a tassel"""
    m = cloth(mix_("#c8a85a", "#d8cfa0", haze), "#a88a40", weave=120, stripes=30, axis=2); lf = leafmat(mix_("#b89a4a", "#d8cfa0", haze), mix_("#d8be6a", "#e0d8b0", haze))
    o = [tube([loc, (loc[0] + rr.uniform(-.04, .04), loc[1], loc[2] + h * .5), (loc[0] + rr.uniform(-.08, .08), loc[1] + rr.uniform(-.05, .05), loc[2] + h)], .012 * h / 2.2, m, radii=[1.4, 1, .5], bres=2, res=4)]
    for j in range(9):
        z = loc[2] + h * (.12 + .085 * j); a = rr.uniform(0, 2 * pi); L = h * rr.uniform(.24, .36); d = Vector((cos(a), sin(a), 0))
        p0 = Vector((loc[0], loc[1], z)); p1 = p0 + d * L * .5 + Vector((0, 0, L * .3)); p2 = p0 + d * L + Vector((0, 0, -L * .1))
        side = d.cross(Vector((0, 0, 1))).normalized() * .045 * h / 2.2
        bm = bmesh.new(); pts = []
        for k in range(9):
            t = k / 8; q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2; w = sin(pi * min(t, .95)) ** .6
            pts.append((bm.verts.new(q - side * w), bm.verts.new(q + side * w)))
        for k in range(8): bm.faces.new((pts[k][0], pts[k + 1][0], pts[k + 1][1], pts[k][1]))
        o.append(finish(bm, lf, angle=180))
    return o


def mix_(a, b, t):
    A, B = hx(a), hx(b); return "#%02x%02x%02x" % tuple(int(255 * (A[i] * (1 - t) + B[i] * t)) for i in range(3))


def cornrow(x0, x1, y, h=2.3, step=.16, seed=1, haze=0., jitter=.06):
    rr = random.Random(seed); x = x0
    while x < x1: stalk(h * rr.uniform(.88, 1.06), (x + rr.uniform(-.03, .03), y + rr.uniform(-jitter, jitter), 0), rr, haze); x += step * rr.uniform(.7, 1.2)


def cornshock(h=1.6, loc=(0, 0, 0), seed=3):
    rr = random.Random(seed); o = []
    for i in range(26):
        a = rr.uniform(0, 2 * pi); b = rr.uniform(.08, .26) * h / 1.6; base = (loc[0] + cos(a) * b, loc[1] + sin(a) * b, loc[2]); top = (loc[0] + cos(a) * .05, loc[1] + sin(a) * .05, loc[2] + h * rr.uniform(.85, 1.05))
        o.append(tube([base, ((base[0] + top[0]) / 2, (base[1] + top[1]) / 2, loc[2] + h * .5), top], .014, cloth("#c8a85a", "#a88a40", weave=120, stripes=30, axis=2), radii=[1.2, 1, .5], bres=2, res=4))
    o.append(ring(.14 * h / 1.6, .02, rope_mat(), (loc[0], loc[1], loc[2] + h * .55)))
    for j in range(10):
        a = rr.uniform(0, 2 * pi); p = Vector((loc[0], loc[1], loc[2] + h * rr.uniform(.55, .95))); d = Vector((cos(a), sin(a), rr.uniform(.4, 1.2))).normalized()
        o.append(tube([tuple(p), tuple(p + d * h * .2), tuple(p + d * h * .32 + Vector((0, 0, -h * .1)))], .006, leafmat("#c8a85a", "#d8be6a"), radii=[1, .7, .2], bres=1))
    S_obst(loc, .3 * h / 1.6); return o


def rope_mat(): return cloth("#b59468", "#8a6c44", weave=600, stripes=60, axis=2)


def mums(loc, c="#c8501a", r=.22, pot=True):
    o = []
    if pot: o.append(lathe([(0, 0), (r * .7, 0), (r * .95, r * 1.1), (r * 1.0, r * 1.12), (0, r * 1.1)], ceramic("#a8582a", .5, speckle=.3), 40, 0, loc))
    z0 = loc[2] + (r * 1.08 if pot else 0); rr = random.Random(int(abs(loc[0]) * 77 + abs(loc[1]) * 31)); fl = [paint(mix_(c, "#ffffff", k), .6, .3) for k in (0, .12, .25)]
    o.append(at(ball(1, leafmat("#2f4a22", "#4a6a2a"), seg=20), (loc[0], loc[1], z0 + r * .25), s=(r * 1.05, r * 1.05, r * .62)))
    src = [at(ball(1, m, seg=8), (0, 0, -60), s=(.022, .022, .014)) for m in fl]
    for i in range(int(260 * (r / .22) ** 2)):
        a = rr.uniform(0, 2 * pi); el = rr.uniform(0, H); p = (loc[0] + cos(a) * cos(el) * r * 1.06, loc[1] + sin(a) * cos(el) * r * 1.06, z0 + r * .25 + sin(el) * r * .64)
        k = r / .22; o.append(dup(rr.choice(src), p, (rr.uniform(0, 3), rr.uniform(0, 3), 0), (.022 * k, .022 * k, .014 * k)))
    S_obst(loc, r * 1.05); return o


def fallen(x0, x1, y0, y1, z, n=200, s=.05, pal=None):
    """leaves scattered on the ground"""
    pal = pal or ("#a8200e", "#c85a12", "#d8a01a", "#8a3a10", "#b0581c")
    src = [at(extrude([[(x * .5, y * .5 - .25) for x, y in leafshape("maple" if i % 2 else "oak")]], .004, leafmat(c, mix_(c, "#e8c060", .3))), (0, 0, -70)) for i, c in enumerate(pal)]
    for i in range(n): dup(R.choice(src), (u(x0, x1), u(y0, y1), z + .002 + u(0, .006)), (u(-.25, .25), u(-.25, .25), u(0, 6)), s * u(.7, 1.3))


def grass(f=1.):
    b = NB("grass"); v = b.coord(); n = b.noise(v, 2 * f, 5, .6); fine = b.noise(v, 90 * f, 3, .5)
    col = b.mix(b.ramp(n, [(.3, (0,)), (.7, (1,))]), hx("#5a6a2a"), hx("#8a8a3a")); col = b.mix(b.ramp(fine, [(.55, (0,)), (.7, (.6,))]), col, hx("#a8963e"))
    b.bsdf(Base_Color=col, Roughness=.85, Normal=b.bump(fine, .5, .01)); return b.m


def dirt(f=1., c="#6b4a2c"):
    b = NB("dirt"); v = b.coord(); n = b.noise(v, 3 * f, 5, .6); fine = b.noise(v, 60 * f, 4, .6)
    b.bsdf(Base_Color=b.mix(b.ramp(n, [(.3, (0,)), (.7, (1,))]), hx(c), shade(c, .7)), Roughness=.9, Normal=b.bump(fine, .5, .006)); return b.m


def railfence(x0, x1, y, h=1.0, step=2.2, mat=None, seed=1):
    m = mat or wood("#8a7a64", "X", .9, worn=.5); mz = wood("#7a6a54", "Z", .9, worn=.5); rr = random.Random(seed); x = x0
    while x < x1:
        box(.1, .1, h, mz, (x, y, 0), .01, (0, rr.uniform(-.04, .04), 0))
        if x + step <= x1 + .01:
            for z in (h * .45, h * .85): box(step + .1, .07, .09, m, (x + step / 2, y + rr.uniform(-.02, .02), z + rr.uniform(-.03, .03)), .02, (rr.uniform(-.03, .03), 0, rr.uniform(-.03, .03)))
        x += step


def scarecrow(loc, s=1., yaw=0):
    """a friendly scarecrow in a straw hat and a plaid shirt, with a stitched-on smile"""
    import items
    sh = cloth("#a8281e", "#3a2a1a", weave=260, stripes=10, axis=0); pa = cloth("#3a4a6a", weave=300); bur = cloth("#c8a870", weave=160); st = cloth("#d8b462", "#b8924a", weave=100, stripes=60, axis=2)
    o = [cyl(.03, 1.9, wood("#6b4a2c", "Z"), (0, .05, 0)), cyl(.025, 1.1, wood("#6b4a2c", "Z"), (-.55, .05, 1.45), (0, H, 0))]
    o += [blob([(0, 0, 1.25, .26, .16, .3), (-.3, 0, 1.45, .2, .1, .1), (.3, 0, 1.45, .2, .1, .1), (-.5, 0, 1.44, .1, .09, .09), (.5, 0, 1.44, .1, .09, .09)], sh, .03, it=6)]
    o += [blob([(-.11, 0, .75, .1, .1, .3), (.11, 0, .75, .1, .1, .3), (0, 0, .98, .22, .14, .1)], pa, .03, it=6)]
    o += [ball(.18, bur, (0, 0, 1.72), (1, .9, 1.05))]
    k = paint("#1a120c", .6); o += [ball(.022, k, (sx * .065, -.16, 1.76), (1, .4, 1)) for sx in (-1, 1)]
    o += [tube([(-.09, -.155, 1.67), (0, -.17, 1.63), (.09, -.155, 1.67)], .006, k)] + [tube([(x, -.17, 1.66), (x, -.175, 1.64)], .004, k, smooth=False) for x in (-.06, -.03, 0, .03, .06)]
    o += [ball(.03, paint("#d86a5a", .7), (sx * .1, -.15, 1.68), (1, .4, .8)) for sx in (-1, 1)]
    for i in range(16):
        a = i * 2 * pi / 16; p = (sx_ := (-.62 if i % 2 else .62), 0, 1.44); o.append(tube([p, (p[0] + .12 * (1 if p[0] > 0 else -1), .08 * cos(a), 1.44 + .08 * sin(a))], .006, st, bres=1))
    o.append(ring(.06, .012, rope_mat(), (0, 0, 1.55)))
    g = Group(*o, name="scarecrow"); g.place(loc, yaw, s)
    hat = items.build("straw_hat"); hat.root.location = (loc[0], loc[1], loc[2] + 1.84 * s); hat.root.scale = (hat.scale * s * 1.6,) * 3; hat.root.rotation_euler = (0, .12, yaw)
    S_obst(loc, .5 * s); return g


def hanging_lantern(loc, power=1., chain=.3):
    import items
    g = items.build("lantern"); k = g.scale * 1.4; g.root.scale = (k,) * 3; g.root.location = (loc[0], loc[1], loc[2] - g.size.z * k); cyl(.003, chain, iron(), (loc[0], loc[1], loc[2]))
    point((loc[0], loc[1] - .05, loc[2] - g.size.z * k * .5), 6 * power, "#ffb060", .03); return g


def pie(r=.13, loc=(0, 0, 0), kind=None):
    kind = kind or R.choice(("lattice", "top", "pumpkin")); cr = paint("#c8904a", .7, .5, 2); o = [lathe([(0, 0), (r * .82, 0), (r * 1.02, r * .3), (r * 1.06, r * .34), (r * .95, r * .34), (0, r * .3)], cr, 48, 0, loc)]
    z = loc[2] + r * .3
    if kind == "pumpkin": o.append(lathe([(0, 0), (r * .95, 0), (r * .94, .006), (0, .008)], paint("#b8621e", .4, .1, coat=.5), 48, 0, (loc[0], loc[1], z)))
    elif kind == "top": o.append(at(ball(1, cr, seg=32), (loc[0], loc[1], z - r * .05), s=(r * .98, r * .98, r * .18)))
    else:
        o.append(lathe([(0, 0), (r * .95, 0), (r * .94, .006), (0, .01)], paint("#8a1a1a", .3, .2, coat=.6), 48, 0, (loc[0], loc[1], z)))
        for i in range(-3, 4):
            L = 2 * math.sqrt(max(0, r * r * .9 - (i * r * .26) ** 2))
            if L > .01: box(L, .018 * r / .13, .012, cr, (loc[0] + i * r * .26, loc[1], z + .006), .004, (0, 0, H)); box(L, .018 * r / .13, .012, cr, (loc[0], loc[1] + i * r * .26, z + .012), .004)
    o.append(ring(r * 1.0, .016 * r / .13, cr, (loc[0], loc[1], z + .004)))
    S_obst(loc, r * 1.06); return o


_apsrc = {}
def apple_src(k):
    cols = {"red": ("#b81e1a", "#d84a22"), "green": ("#7aa030", "#a8c040"), "gold": ("#d89412", "#eab52a"), "russet": ("#9a5a2a", "#b8783a"), "pink": ("#a82a1a", "#d8782a")}
    if k not in _apsrc:
        ps = apple_body(*cols[k], freckle=1. if k == "gold" else 0.)
        for p in ps: p.location = (0, 0, -80)
        _apsrc[k] = ps
    return _apsrc[k]


def apples_in(x, y, z, w, d, n, kinds=("red",), r=.04):
    rr = random.Random(int(abs(x) * 51 + abs(y) * 13 + z * 7))
    for i in range(n):
        loc = (x + rr.uniform(-w / 2 + r, w / 2 - r), y + rr.uniform(-d / 2 + r, d / 2 - r), z + rr.uniform(0, r * .7)); rot = (rr.uniform(-.4, .4), rr.uniform(-.4, .4), rr.uniform(0, 6))
        for p in apple_src(kinds[i % len(kinds)]): dup(p, loc, rot, r / .5)


def crate_apples(w=.5, d=.34, h=.3, kinds=("red",), label=None, loc=(0, 0, 0), yaw=0):
    o = [box(w, d, .02, wood("#9a7348", "X", .6, worn=.3), (0, 0, 0), .004)]
    for zz in (.02, h * .5):
        for s in (-1, 1): o += [box(w, .015, h * .4, wood("#a88050", "X", .6, worn=.3), (0, s * (d / 2 - .008), zz), .003), box(.015, d, h * .4, wood("#a88050", "Z", .6, worn=.3), (s * (w / 2 - .008), 0, zz), .003)]
    if label: o.append(box(w * .7, .002, h * .3, image(label + ".png", .8, age=.4), (0, -d / 2 - .002, h * .55), 0))
    g = Group(*o, name="crate"); g.place(loc, yaw, 1); S_obst(loc, max(w, d) * .55)
    if kinds:
        c, s_ = cos(yaw), sin(yaw); apples_in(loc[0], loc[1], loc[2] + h * .62, w * abs(c) + d * abs(s_), d * abs(c) + w * abs(s_), int(w * d * 520), kinds)
    return g
