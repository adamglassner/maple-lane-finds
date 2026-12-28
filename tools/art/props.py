"""Furniture, greenery, snow and clutter for the scenes (metres)."""
from lib import *
import lib
from math import sin, cos
H = pi / 2
R = random.Random(7)
AVOID = set()
SEE = []          # glass that shouldn't block the item masks

def see(o): SEE.append(o); return o
def u(a, b): return R.uniform(a, b)

# ---------------------------------------------------------------- greenery
_spray = {}
def spray(snowy=False, c="#16331f", c2="#2f5a35", L=.42, dense=1.):
    """one fir branch as a mesh; trees and garlands are made of many linked copies"""
    key = (snowy, c, L, dense)
    if key in _spray: return _spray[key]
    r = random.Random(3); bm = bmesh.new()
    def twig(p, d, ln, w):
        n = int(ln / .006 * dense); up = Vector((0, 0, 1)); side = d.cross(up).normalized(); up2 = side.cross(d).normalized()
        for i in range(n):
            q = p + d * ln * (i / n); a = r.uniform(0, 2 * pi); nd = (d * r.uniform(.5, 1.) + (side * cos(a) + up2 * sin(a)) * 1.).normalized(); l = .034 * r.uniform(.7, 1.15) * (1 - .4 * i / n)
            s = nd.cross(Vector((r.random(), r.random(), r.random()))).normalized() * .0019
            bm.faces.new([bm.verts.new(x) for x in (q - s, q + s, q + nd * l + s * .5, q + nd * l - s * .5)]).material_index = 1 if (snowy and sin(a) > .1 and r.random() < .75) else 0
        s = side * w; t = up2 * w; e = p + d * ln
        for v in ((-s - t, s - t), (s - t, s + t), (s + t, -s + t), (-s + t, -s - t)): bm.faces.new([bm.verts.new(x) for x in (p + v[0], p + v[1], e + v[1] * .3, e + v[0] * .3)]).material_index = 2
    twig(Vector(), Vector((0, 1, 0)), L, .004)
    for i in range(9):
        t = .12 + i * .09
        for s in (-1, 1): twig(Vector((0, L * t, 0)), Vector((s * .8, .75, r.uniform(-.12, .1))).normalized(), L * .5 * (1 - t * .75), .002)
    me = bpy.data.meshes.new("spray"); bm.to_mesh(me); bm.free()
    for m in (leaf(c, c2), snow(4), wood("#4a3222", "Y", .8)): me.materials.append(m)
    _spray[key] = me; return me

def fir(h=2., loc=(0, 0, 0), snowy=True, seed=1, lod=1., wide=.36, col=("#16331f", "#2f5a35")):
    r = random.Random(seed); me = spray(snowy, *col, dense=.7 if snowy else 1.); root = link(bpy.data.objects.new("fir", None)); root.location = loc; t = lathe([(0, 0), (.02 * h, 0), (.011 * h, h * .5), (.002 * h, h * 1.02), (0, h * 1.03)], wood("#4a3222", "Z", .8), 16); t.parent = root
    n = int(15 * lod * (.6 + h * .2)); tips = []
    for i in range(n):
        f = i / n; z = h * (.09 + .88 * f); rad = h * wide * (1 - f) ** .85 + .05; k = max(4, int((15 - 9 * f) * (.6 + .4 * lod)))
        for j in range(k):
            a = 2 * pi * j / k + i * 1.3 + r.uniform(-.2, .2); s = rad / .42 * r.uniform(.82, 1.12)
            o = bpy.data.objects.new("sp", me); link(o); o.parent = root; tilt = -.28 + .75 * f + r.uniform(-.1, .1)
            o.location = (0, 0, z); o.rotation_euler = Euler((tilt, r.uniform(-.3, .3), a - H)); o.scale = (s * 1.15, s, s)
            tips.append((Vector((cos(a) * cos(tilt), sin(a) * cos(tilt), sin(tilt))) * rad * .92 + Vector((0, 0, z)), a, f))
    return root, tips

def garland(pts, n=60, s=.42, snowy=False, seed=2, lights=0, berries=0, power=30.):
    n = int(n * 2.4)
    r = random.Random(seed); me = spray(snowy); P = [Vector(p) for p in pts]; L = len(P) - 1; out = []
    def pos(t): t *= L; i = min(L - 1, int(t)); return P[i].lerp(P[i + 1], t - i), (P[i + 1] - P[i]).normalized()
    for i in range(n):
        p, d = pos((i + r.random()) / n); o = bpy.data.objects.new("g", me); link(o); o.location = p - d * .06
        o.rotation_euler = ((d * (1 if r.random() < .5 else -1) + Vector((r.uniform(-.6, .6), r.uniform(-1., .1), r.uniform(-.5, .5)))).normalized()).to_track_quat("Y", "Z").to_euler(); k = s * r.uniform(.7, 1.1); o.scale = (k,) * 3; out.append(o)
    for i in range(lights):
        p, d = pos((i + .5) / lights); q = p + Vector((r.uniform(-.04, .04), -.07 + r.uniform(-.02, .02), r.uniform(-.05, .05))); at(ball(.009, glow("#ffc070", power), seg=10), q)
    for i in range(berries):
        p, d = pos(r.random()); q = p + Vector((r.uniform(-.05, .05), -.06 + r.uniform(-.03, .02), r.uniform(-.05, .05))); at(ball(.011, paint("#8f1016", .12, coat=1), seg=12), q)
    return out

# ---------------------------------------------------------------- snow
def snowlump(w, d, h, loc=(0, 0, 0), rot=(0, 0, 0), seed=1, amp=.35, mat=None):
    """a soft drift with rounded edges"""
    from mathutils import noise
    nx = max(6, int(w / .025)); ny = max(6, int(d / .025)); nx, ny = min(nx, 160), min(ny, 160); bm = bmesh.new(); g = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x, y = (i / nx - .5) * w, (j / ny - .5) * d; e = min(1, min(w / 2 - abs(x), d / 2 - abs(y)) / max(.02, min(h * 1.3, min(w, d) * .5))); e = max(0, e); prof = math.sqrt(max(0, 1 - (1 - e) ** 2))
            nn = noise.noise(Vector((x * 5 + seed * 7, y * 5, seed))) * .6 + noise.noise(Vector((x * 16, y * 16 + seed * 3, seed))) * .25
            wob = 1 + .06 * noise.noise(Vector((x * 9, y * 9, seed * 2.)))
            row.append(bm.verts.new((x * wob, y * wob, h * prof * (1 + amp * nn))))
        g.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    return at(finish(bm, mat or snow(2), angle=180), loc, rot)

def terrain(w, d, fn, n=160, mat=None, loc=(0, 0, 0)):
    bm = bmesh.new(); g = [[bm.verts.new(((i / n - .5) * w, (j / n - .5) * d, fn((i / n - .5) * w + loc[0], (j / n - .5) * d + loc[1]))) for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    return at(finish(bm, mat or snow(1), angle=180), loc)

def icicles(x0, x1, y, z, n=30, L=.12):
    m = glass("#e6f2ff", .03)
    for i in range(n): l = L * u(.25, 1) ; see(lathe([(.0, 0), (.004, -l * .15 + 0), (.009, -.0)][::-1] if False else [(0, -l), (.0025, -l * .7), (.008, 0), (0, .004)], m, 8, 3, (u(x0, x1), y + u(-.01, .01), z)))

# ---------------------------------------------------------------- rooms
def planks_wall(w, h, y, mat, pw=.12, x0=None, z0=0, gap=.004, d=.02):
    x0 = -w / 2 if x0 is None else x0; n = int(w / pw)
    for i in range(n): box(pw - gap, d, h, mat, (x0 + pw * (i + .5), y, z0), .003, seg=1)
def floor(w, d, mat, pw=.14, y0=0, z=0):
    n = int(d / pw)
    box(w + 1, d + .6, .01, paint("#0d0a08", .9), (0, y0 - d / 2, z - .045), 0)      # dark under the boards, so no light shows between them
    for j in range(n):
        x = -w / 2 - u(0, 1.2)
        while x < w / 2: L = u(1.1, 2.2); box(L - .003, pw - .003, .02, mat, (x + L / 2, y0 - pw * (j + .5), z - .02), .002, seg=1); x += L
def moulding(x0, x1, y, z, mat, h=.09, d=.05):
    p = [(0, 0), (d, 0), (d, h * .15), (d * .55, h * .35), (d * .7, h * .6), (d * .25, h * .85), (d * .2, h), (0, h)]; o = extrude([[(-a, b) for a, b in p]], x1 - x0, mat, .001); return at(o, (x0, y, z), (H, 0, H))

def window(w, h, loc, frame, bg="vista.jpg", power=1.5, panes=(3, 4), snowy=True, depth=.12, tint=None, crop=(1, 1, 0, 0)):
    x, y, z = loc
    b = lib.NB("win"); v = b.coord("UV", scale=(crop[0], crop[1], 1), loc=(crop[2], crop[3], 0)); im = b.n("TexImage", Vector=v); im.image = bpy.data.images.load(os.path.join(TEXDIR, bg), check_existing=True)
    e = b.n("Emission", Color=im.outputs[0], Strength=power); b.t.links.new(e.outputs[0], b.out.inputs[0]); box(w, .004, h, b.m, (x, y - .008, z), 0)
    for s in (-1, 1): box(.09, depth, h + .16, frame, (x + s * (w / 2 + .035), y, z - .08), .008); box(.03, .05, h, frame, (x + s * (w / 2 + .0), y - .04, z), .004)
    box(w + .2, depth + .01, .1, frame, (x, y, z + h), .008); box(w + .26, depth + .1, .04, frame, (x, y - .03, z - .05), .01); box(w, .05, .03, frame, (x, y - .03, z - .01))
    for i in range(1, panes[0]): box(.022, .03, h, frame, (x - w / 2 + w * i / panes[0], y - .03, z), .004)
    for j in range(1, panes[1]): box(w, .03, .022 if j != panes[1] // 2 else .045, frame, (x, y - .03, z + h * j / panes[1] - .011), .004)
    see(box(w, .004, h, frost(), (x, y - .016, z), 0))
    if snowy: snowlump(w, .05, .07, (x, y - .025, z + .015), seed=4)

@lib.cached
def frost():
    b = NB("frost"); tr = b.n("BsdfTransparent"); df = b.n("BsdfTranslucent", Color=(.8, .88, 1, 1)); gl = b.n("BsdfGlossy", Roughness=.03)
    c = b.n("TexCoord").outputs["UV"]; sp = b.n("SeparateXYZ", Vector=c)
    fx = b.math("ABSOLUTE", b.math("SUBTRACT", sp.outputs[0], .5)); fy = b.math("ABSOLUTE", b.math("SUBTRACT", sp.outputs[1], .5)); e = b.math("MAXIMUM", fx, fy)
    vo = b.n("TexVoronoi", Vector=b.coord(scale=(30, 30, 30)), _feature="DISTANCE_TO_EDGE").outputs[0]
    k = b.math("ADD", e, b.math("MULTIPLY", b.noise(b.coord(), 14, 8, .75), .35)); fac = b.ramp(k, [(.6, (.015,)), (.8, (.7,))])
    m1 = b.n("MixShader", Fac=fac); b.t.links.new(tr.outputs[0], m1.inputs[1]); b.t.links.new(df.outputs[0], m1.inputs[2]); m2 = b.n("MixShader", Fac=.05); b.t.links.new(m1.outputs[0], m2.inputs[1]); b.t.links.new(gl.outputs[0], m2.inputs[2]); b.t.links.new(m2.outputs[0], b.out.inputs[0]); return b.m

def curtain(w, h, loc, mat, folds=7, amp=.03, gather=0.):
    bm = bmesh.new(); nx, nz = 120, 30; g = []
    for j in range(nz + 1):
        t = j / nz; pinch = 1 - gather * math.exp(-((t - .38) / .2) ** 2); g.append([bm.verts.new((((i / nx - .5) * w) * pinch - gather * w * .5 * (1 - pinch) * 0, amp * sin(i / nx * folds * 2 * pi + .4 * sin(t * 3)) * (1.15 - .4 * t), t * h)) for i in range(nx + 1)])
    for j in range(nz):
        for i in range(nx): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    return at(finish(bm, mat, angle=180), loc)

# ---------------------------------------------------------------- clutter: every maker returns (Group, radius)
BOOKC = ["#5a1f1a", "#1f3327", "#23304a", "#5b3b1d", "#3a2030", "#6e5a34", "#2a2622", "#7a3a20", "#40503a", "#823327"]
def book(h=None, t=None, d=None, c=None):
    h = h or u(.17, .25); t = t or u(.022, .05); d = d or h * .7; c = c or R.choice(BOOKC); m = leather(c, 3) if R.random() < .6 else cloth(c, weave=900); g = gold(rough=.3, tarnish=.6)
    o = [box(.004, d, h, m, (-t / 2 + .002, 0, 0), .0015), box(.004, d, h, m, (t / 2 - .002, 0, 0), .0015), lathe([(0, 0), (t * .52, 0), (t * .52, h), (0, h)], m, 24, s=(1, .3, 1), loc=(0, -d / 2 + .003, 0)), box(t - .006, d - .012, h - .01, paint("#d6c8a4", .9, f=8), (0, .002, .005), .001)]
    for z in R.choice(((.15, .2, .8, .85), (.12, .88), (.3, .5, .7), (.1, .14, .62, .9))): o.append(box(t * .8, .002, .003, g, (0, -d / 2 - t * .125, h * z), 0))
    if R.random() < .7: o.append(box(t * .62, .002, h * .16, g if R.random() < .3 else paint("#1a1410"), (0, -d / 2 - t * .13, h * .64), 0))
    return Group(o, name="book"), h, t, d
def books(x0, x1, yfront, z, hmax=.25, lean=True):
    x = x0
    while x < x1 - .02:
        g, h, t, d = book(h=u(hmax * .68, hmax)); 
        if x + t > x1: [bpy.data.objects.remove(o) for o in g.objs]; break
        g.root.location = (x + t / 2, yfront + d / 2 + u(0, .012), z); x += t + .001
def bookstack(n=3):
    gs = []; z = 0
    for i in range(n): g, h, t, d = book(h=u(.18, .24)); g.root.rotation_euler = (0, H, u(-.25, .25) + H * 0); g.root.location = (-h / 2, 0, z + t / 2); z += t + .001; gs.append(g)
    return Group(gs, name="stack"), .13, z

LABS = ["lab_" + c for c in "abcdefghij"]
def tin(lab=None, r=None, h=None):
    r = r or u(.045, .07); h = h or r * u(1.7, 2.6); m = silver(rough=.35); l = image((lab or R.choice(LABS)) + ".png", .35, .03, coat=.3, age=.45)
    return Group(lathe([(r, .004), (r, h - .02)], l, 48, rot=(0, 0, u(0, 6))), lathe([(0, 0), (r, 0), (r + .001, .004), (r, .005)], m, 48), lathe([(r, h - .021), (r + .003, h - .019), (r + .003, h), (r - .004, h + .002), (r - .012, h - .002), (0, h - .002)], m, 48), name="tin"), r
def jar(fill=None, r=None, h=None, lid=True):
    r = r or u(.045, .065); h = h or r * u(2., 2.8); g = glass("#f1faf8"); o = [lathe([(0, 0), (r * .95, 0), (r, r * .1), (r, h * .78), (r * .72, h * .9), (r * .72, h)], g, 40, 0), cyl(r * .78, h * .1, silver(rough=.3) if R.random() < .6 else wood("#a97c4a"), (0, 0, h * .95), bev=.003)]
    k = fill or R.choice(("candy", "beans", "jam", "button")); rr = random.Random(R.random())
    if k == "jam": o.append(lathe([(0, .004), (r * .92, .005), (r * .94, h * .7), (0, h * .71)], paint(R.choice(("#5a0d12", "#8a4a10", "#3a0f2a", "#a8741c")), .1, coat=1), 32))
    else:
        cs = {"candy": ("#8f141a", "#d8cdb8", "#1f5a3a", "#b5842a"), "beans": ("#3a2012", "#4a2a18"), "button": ("#23304a", "#7a6a4a", "#6a1c1a", "#d6cbb2")}[k]; br = r * (.24 if k != "beans" else .15); src = {c: None for c in cs}
        for z in range(int(h * .72 / (br * 1.5))):
            for ring_ in ((.72, int(2 * pi * r * .72 / (br * 1.9))), (.3, 3)):
                for a in range(ring_[1]):
                    c = rr.choice(cs); aa = 2 * pi * a / ring_[1] + z * .7; p = (r * ring_[0] * cos(aa), r * ring_[0] * sin(aa), br + z * br * 1.5)
                    if src[c] is None: src[c] = ball(br, paint(c, .2, coat=.6), p, (1, 1, .7), seg=12); o.append(src[c])
                    else: o.append(dup(src[c], p, (rr.uniform(0, 3), rr.uniform(0, 3), 0)))
    return Group(o, name="jar"), r
def bottle(c=None, h=None):
    c = c or R.choice(("#3f6a3a", "#7a4a1a", "#3a5a78", "#d8e8e4", "#5a7a5a")); h = h or u(.18, .28); r = h * u(.13, .18); o = [lathe([(0, .004), (r * .9, 0), (r, r * .15), (r, h * .55), (r * .8, h * .66), (r * .34, h * .76), (r * .32, h * .93), (r * .42, h * .94), (r * .42, h * .98), (r * .3, h)], glass(c), 40, 4), cyl(r * .3, h * .08, wood("#b08a5a", "X", .9), (0, 0, h * .95))]
    if R.random() < .6: o.append(lathe([(r * 1.005, h * .14), (r * 1.005, h * .44)], image(R.choice(LABS) + ".png", .8, age=.6), 40, rot=(0, 0, u(0, 6))))
    return Group(o, name="bottle"), r
def candle(h=None, r=None, lit=True, hold=True, power=.5, c="#efe2c4"):
    h = h or u(.07, .16); r = r or u(.022, .034); o = [lathe([(0, 0), (r, 0), (r * 1.01, h * .5), (r, h * .97), (r * .8, h), (r * .5, h * .975), (0, h * .97)], wax(c), 32, 3)]; z0 = 0
    if hold: o.append(lathe([(0, -.012), (r * 1.9, -.012), (r * 2.1, .0), (r * 1.95, -.002), (0, -.004)], brass(), 40)); z0 = .012
    for i in range(3): a = u(0, 6); o.append(ball(r * .22, wax(c), (r * cos(a), r * sin(a), h * u(.5, .85)), (1, 1, 3), seg=10))
    o.append(tube([(0, 0, h * .96), (.001, 0, h + .008)], .0014, paint("#120c08"), smooth=False)); g = Group(o, name="candle")
    if lit:
        f = lathe([(0, 0), (.0055, .009), (.0065, .016), (.003, .031), (0, .042)], glow("#ff9a3c", 28), 16, 3, (0, 0, h + .004)); f.parent = g.root; f.visible_shadow = False; l = point((0, 0, h + .03), power, "#ff9540", .012); l.parent = g.root
    for o in g.root.children: o.location.z += z0
    return g, r * 2.1
def crate(w=.36, d=.26, h=.2, c="#9a7348"):
    m = wood(c, "X", .8, worn=.4); o = [box(w, d, .012, m)]
    for k in range(3):
        z = .008 + k * h / 3
        for s in (-1, 1): o += [box(w, .012, h / 3 - .008, m, (0, s * d / 2, z), .002, seg=1), box(.012, d - .012, h / 3 - .008, wood(c, "Y", .8, worn=.4), (s * (w / 2 - .006), 0, z), .002, seg=1)]
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(box(.025, .02, h, wood(c, "Z", .8, worn=.4), (sx * (w / 2 - .02), sy * (d / 2 - .012), 0), .002))
    return Group(o, name="crate"), max(w, d) / 2
def wbasket(r=.14, h=.13, handle=True):
    m = wood("#a8763f", "X", .7); o = []; rows = int(h / .013)
    for i in range(rows): t = i / rows; o.append(tube([((r * (.8 + .2 * t)) * (1 + .03 * (1 if (k + i) % 2 else -1)) * cos(2 * pi * k / 28), (r * (.8 + .2 * t)) * (1 + .03 * (1 if (k + i) % 2 else -1)) * sin(2 * pi * k / 28), .008 + i * .013) for k in range(28)], .0072, m, closed=True, res=3, bres=2))
    o += [ring(r, .011, m, (0, 0, h)), cyl(r * .8, .01, m)]
    if handle: o.append(ring(r, .009, m, (0, 0, h), (H, 0, 0), a0=0, a1=pi))
    return Group(o, name="basket"), r
def gift(w=None, d=None, h=None, c=None, rib=None):
    w = w or u(.14, .26); d = d or u(.12, .2); h = h or u(.08, .17); c = c or R.choice(("#6a1218", "#1c3a2a", "#c8b48a", "#243654", "#8a6a3a")); rib = rib or R.choice(("#c9a24a", "#e6dcc6", "#7a1016")); p = paint(c, .32, .3, 3, coat=.3); m = cloth(rib, weave=900, sheen=.8)
    o = [box(w, d, h, p, bev=.004), box(w + .003, .022, h + .003, m, bev=.001), box(.022, d + .003, h + .003, m, bev=.001)]
    for i in range(6): a = i * pi / 3 + .3; o.append(at(ring(.026, .0075, m, s=(1, .55, 1), steps=24), (.028 * cos(a), .028 * sin(a), h + .016), (0, -.5, a)))
    o.append(ball(.013, m, (0, 0, h + .015))); return Group(o, name="gift"), max(w, d) / 2
def papers_(tex=None, n=1, w=.2):
    t = tex or R.choice(("letter", "music", "ledger", "newspaper", "map")); asp = {"letter": 1.286, "music": 1.286, "ledger": .71, "newspaper": 1.333, "map": .667}[t]; o = []
    for i in range(n): p = box(w, w * asp, .0012, image((t if i == n - 1 else "letter") + ".png", .85, age=.4), (u(-.01, .01), u(-.01, .01), i * .0014), 0, (0, 0, u(-.2, .2))); o.append(p)
    return Group(o, name="paper"), w * .5
def suitcase(w=.5, d=.18, h=.34, c="#6b3f22"):
    m = leather(c, 1.5); b = brass(rough=.35); o = [box(w, d, h, m, bev=.02, seg=4), box(w + .004, .006, h - .0, leather("#3a2012", 2), bev=.002), box(w + .006, d * .92, .006, b, (0, 0, h * .5) if False else (0, 0, .02), .002)]
    for x in (-.3, .3): o += [box(.03, d + .012, h + .008, leather("#3a2012", 2), (x * w, 0, -.002), .004), box(.036, .01, .03, b, (x * w, -d / 2 - .007, h * .72), .004)]
    for sx in (-1, 1):
        for z in (.0, h - .05): o.append(box(.05, d + .008, .052, leather("#4a2a18", 2), (sx * (w / 2 - .023), 0, z), .015))
    o.append(tube([(-.07, 0, h), (-.065, 0, h + .035), (.065, 0, h + .035), (.07, 0, h)], .009, leather("#3a2012", 2))); return Group(o, name="case"), w / 2
def frame(w, h, tex, loc, c="#8a6528", rot=(0, 0, 0), fw=.035, gilt=True, tint=None):
    m = gold(rough=.32, tarnish=.7) if gilt else wood(c, "X", .35, .4); o = [box(w, .006, h, image(tex, .4, .12, tint=tint, coat=.25), (0, 0, 0), 0)]
    for s in (-1, 1): o += [box(fw, .03, h + fw * 2, m, (s * (w / 2 + fw / 2), 0, -fw), .01, seg=3), box(w, .03, fw, m, (0, 0, h if s > 0 else -fw), .01, seg=3), box(.008, .012, h, m, (s * (w / 2 - .004), -.012, 0), .003), box(w, .012, .008, m, (0, -.012, h - .008 if s > 0 else 0), .003)]
    g = Group(o, name="frame"); g.root.location = loc; g.root.rotation_euler = rot; return g
def disc(tex, r):
    import items; return items.disc(tex, r)
def wallclock(r, loc, tex="clock1", c="#5b2d17"):
    x, y, z = loc; return Group(lathe([(0, 0), (r * 1.22, 0), (r * 1.24, .02), (r * 1.12, .05), (r * 1.03, .04), (r * 1., .02)], wood(c, "X", .25, .7), 64, rot=(H, 0, 0)), at(disc(tex, r), (0, -.018, 0)), ring(r * 1.01, r * .035, brass(), (0, -.035, 0), (H, 0, 0)), see(lathe([(0, .05), (r, .042)], glass(thin=True), 48, rot=(H, 0, 0))), name="clock").place(loc)
def mantelclock(w=.24, h=.3, tex="clock2", c="#4a2312"):
    m = wood(c, "X", .22, .8); b = brass(); r = w * .33; arch = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .55)] + [(w / 2 * cos(a * pi / 20), h * .55 + h * .42 * sin(a * pi / 20)) for a in range(1, 20)] + [(-w / 2, h * .55)]
    return Group(at(extrude([arch], .11, m, .008), (0, .055, .02), (H, 0, 0)), box(w * 1.2, .14, .022, m, bev=.006), at(disc(tex, r), (0, -.06, h * .56)), ring(r * 1.03, r * .07, b, (0, -.06, h * .56), (H, 0, 0)), box(w * .5, .006, h * .12, b, (0, -.058, h * .1), .002), name="mclock"), w * .6
def cuckoo(loc, s=1.):
    w = wood("#4a2a16", "Z", .5); g = Group(box(.2, .1, .22, w, (0, 0, 0), .006), extrude([[(-.17, .0), (0, .15), (.17, .0), (.14, -.02), (0, .1), (-.14, -.02)]], .15, wood("#3a1f10", "X", .5), .004, (0, .07, .21), (H, 0, 0)), at(disc("clock3", .065), (0, -.054, .09)), ring(.068, .006, wood("#c9a066"), (0, -.053, .09), (H, 0, 0)), box(.05, .01, .05, wood("#241208"), (0, -.052, .165), .002), [tube([(x, -.02, 0), (x, -.02, -l)], .0018, brass(), smooth=False) for x, l in ((-.05, .22), (.05, .34))], [cyl(.013, .07, brass(), (x, -.02, -l - .07), bev=.004) for x, l in ((-.05, .22), (.05, .34))], at(cyl(.028, .005, brass()), (0, -.03, -.19), (H, 0, 0)), box(.006, .003, .19, brass(), (0, -.03, -.18)), name="cuckoo"); return g.place(loc, 0, s)
def plant(h=.2):
    g = []; m = paint("#1f4a2a", .35, coat=.2); m2 = paint("#8f1218", .4)
    for i in range(16): a = i * 2.4; el = .3 + .9 * (i / 16); L = h * (.6 - .2 * i / 16); lf = extrude([[(0, 0), (L * .28, L * .4), (0, L), (-L * .28, L * .4)]], .001, m2 if i > 6 else m, 0); lf.location = (0, 0, h * .55 + h * .02 * i); lf.rotation_euler = (el - .5, 0, a); g.append(lf)
    g += [ball(.008, gold(), (cos(i * 2.) * .012, sin(i * 2.) * .012, h * .95), seg=8) for i in range(4)]; pot = lathe([(0, 0), (.05, 0), (.068, .1), (.076, .1), (.076, .118), (.062, .118), (.06, .1), (0, .1)], paint("#8a4a2c", .85), 40); return Group(pot, g, name="plant"), .1
def lamp_oil(h=.34, lit=True, power=3.):
    b = brass(); g = Group(lathe([(0, 0), (.07, 0), (.075, .01), (.03, .03), (.02, .07), (.05, .1), (.065, .13), (.05, .165), (.025, .18), (.03, .19), (0, .19)], b, 48, 4), lathe([(.026, .185), (.045, .22), (.042, .25), (.024, .3), (.022, h)], see(ball(.001, glass("#fff4e0"))).data.materials[0], 40, 5), name="lamp")
    if lit: f = lathe([(0, .2), (.008, .21), (.009, .225), (0, .25)], glow("#ffa24a", 40), 16, 3); f.parent = g.root; l = point((0, 0, .235), power, "#ff9f4d", .02); l.parent = g.root
    return g, .08
def rope(pts, r=.01, c="#b59468"): return tube(pts, r, cloth(c, "#8a6c44", weave=600, stripes=60, axis=2))
def blanket(w, d, h, loc, mat, seed=1): return snowlump(w, d, h, loc, seed=seed, amp=.8, mat=mat)
def armchair(loc, yaw, c="#5a2420"):
    m = cloth(c, weave=500, sheen=.8); w = wood("#3d1c0f", "Z", .3, .6); P = [box(.62, .58, .2, m, (0, 0, .2), .05, seg=5), box(.5, .5, .15, m, (0, -.05, .37), .06, seg=6), box(.62, .16, .75, m, (0, .28, .3), .07, seg=6, rot=(-.12, 0, 0))] + [box(.14, .58, .4, m, (s * .31, -.02, .2), .06, seg=6) for s in (-1, 1)] + [lathe([(0, 0), (.018, 0), (.03, .1), (.022, .2)], w, 20, 3, (x, y, 0)) for x in (-.28, .28) for y in (-.24, .3)] + [ball(.014, brass(), (.12 * i, .185 - .0, .85 - .12 * abs(i % 2)), seg=12) for i in (-1, 0, 1)]; return Group(P, name="chair").place(loc, yaw)
def barrel(r=.2, h=.5):
    m = wood("#7a5230", "Z", .7, worn=.4); i = iron(rough=.55); o = [lathe([(0, h * .97), (r * .84, h * .97)], wood("#7a5230", "X", .7), 40)]
    for k in range(18): a = 2 * pi * k / 18; 
    o.append(lathe([(0, 0), (r * .86, 0), (r, h * .5), (r * .86, h), (r * .82, h), (r * .82, h * .95)], m, 72, 5, flute=18, fdepth=.012)); return Group(o, [lathe([(q * r, z - .016), (q * r + .004, z - .016), (q * r + .004, z + .016), (q * r, z + .016)], i, 48) for q, z in ((.93, h * .1), (.985, h * .3), (.985, h * .7), (.93, h * .9))], name="barrel"), r
def sack(r=.14, h=.26, c="#b79c6c", txt=None): return Group(blob([(0, 0, h * .3, r, r * .75, h * .3), (0, 0, h * .55, r * .9, r * .65, h * .28), (0, 0, h * .8, r * .4, r * .32, h * .12), (0, 0, h * .95, r * .5, r * .4, h * .06)], cloth(c, weave=260), .03), ring(r * .4, .008, rope([(0, 0, 0), (0, 0, .01), (0, 0, .02), (0, 0, .03)]).data.materials[0], (0, 0, h * .86), s=(1, .8, 1)), name="sack"), r
def tool(kind, loc, s=1., yaw=0):
    if kind in AVOID: return None      # never show a twin of something the player is hunting
    import items; g = items.build(kind); g.root.location = loc; g.root.scale = (g.scale * s,) * 3; g.root.rotation_euler = (0, yaw, 0); return g
