"""Scene state, surfaces and shared furniture."""
import sys, json, time; sys.path.insert(0, ".")
from props import *
import props, items
import numpy as np
from math import sin, cos
H = pi / 2
from bpy_extras.object_utils import world_to_camera_view as wcv

class S:
    surf = []; obst = []; hid = []; scale = 1.12
def top(x0, x1, y0, y1, z, w=1., hmax=.5): S.surf.append(dict(k="top", x0=x0, x1=x1, y0=y0, y1=y1, z=z, w=w, hmax=hmax))
def wall(x0, x1, z0, z1, y=0, w=1.): S.surf.append(dict(k="wall", x0=x0, x1=x1, z0=z0, z1=z1, y=y, w=w))
def put(gr, x, y, z, yaw=0, r=None):
    g, rad = gr[0], gr[1]; g.root.location = (x, y, z); g.root.rotation_euler = (g.root.rotation_euler.x, g.root.rotation_euler.y, yaw); S.obst.append((x, y, z, r if r is not None else rad)); return g
def free(x, y, z, r, k=1.): return all(abs(z - oz) > .25 or math.hypot(x - ox, y - oy) > (r + o) * k for ox, oy, oz, o in S.obst)
def fill(x0, x1, y0, y1, z, makers, n, yaw=.6, k=.95):
    for _ in range(n):
        m = R.choice(makers); gr = m(); r = gr[1]
        for t in range(40):
            x, y = u(x0 + r, max(x0 + r, x1 - r)), u(y0 + r * .8, max(y0 + r * .8, y1 - r * .8))
            if free(x, y, z, r, k): put(gr, x, y, z, u(-yaw, yaw)); break
        else:
            for o in gr[0].meshes(): bpy.data.objects.remove(o)
def shelf(x0, x1, y0, y1, z, mat, t=.025): box(x1 - x0, y1 - y0, t, mat, ((x0 + x1) / 2, (y0 + y1) / 2, z - t), .004)
def deco(n): return lambda: vase() if n in props.AVOID else (lambda g: (g, max(g.size.x, g.size.y) * g.scale / 2))(items.build(n))
def bstack(n=3): return lambda: bookstack(n)[:2]
wallmat = lambda t, rx, ry: image(t + ".png", .85, .12, repeat=(rx, ry), age=.35)

def flame(loc, h, r, power=14):
    b = NB("flame"); z = b.n("SeparateXYZ", Vector=b.n("TexCoord").outputs["Generated"]).outputs[2]
    e = b.n("Emission", Color=b.ramp(z, [(0, hx("#ff5a10")), (.35, hx("#ff8a20")), (.8, hx("#ffb040"))]), Strength=power); tr = b.n("BsdfTransparent"); lw = b.n("LayerWeight", Blend=.35)
    k = b.math("MULTIPLY", b.math("POWER", b.math("SUBTRACT", 1., lw.outputs[1]), 1.6), b.ramp(z, [(.0, (.5,)), (.2, (1,)), (1, (.15,))])); mx = b.n("MixShader", Fac=k); b.t.links.new(tr.outputs[0], mx.inputs[1]); b.t.links.new(e.outputs[0], mx.inputs[2]); b.t.links.new(mx.outputs[0], b.out.inputs[0])
    pts = [(loc[0] + .02 * sin(i * 1.3 + loc[0] * 40), loc[1], loc[2] + h * i / 6) for i in range(7)]; o = tube(pts, r, b.m, radii=[.5, 1, .95, .75, .5, .25, .04], bres=8); o.visible_shadow = False; return o

def bookcase(x0, x1, y, zs, mat, d=.28, htop=2.5, fillp=.62, cl=None):
    for x in (x0, x1): box(.03, d, htop, wood("#3d2012", "Z", .35, .3), (x, y - d / 2, 0), .004)
    box(x1 - x0, .012, htop, wood("#351b0f", "Z", .5), ((x0 + x1) / 2, y - .006, 0))
    for i, z in enumerate(zs):
        shelf(x0 + .015, x1 - .015, y - d, y - .01, z, mat); hh = (zs[i + 1] if i + 1 < len(zs) else htop) - z - .04; w = x1 - x0; x = x0 + .03
        while x < x1 - .1:
            if R.random() < fillp: b = min(x1 - .02, x + u(.16, .42)); books(x, b, y - d + .03, z, min(.25, hh)); S.obst.append(((x + b) / 2, y - d / 2, z, (b - x) / 2)); x = b + .01
            else:
                g = R.choice(cl or [jar, tin, candle_off, bstack(2), vase, vase])(); x += g[1]; 
                if x + g[1] < x1 - .02: put(g, x, y - d * .5, z, u(-.4, .4)); x += g[1] + u(.02, .14)
                else: [bpy.data.objects.remove(o) for o in g[0].meshes()]; break
        top(x0 + .05, x1 - .05, y - d + .02, y - .07, z, .55 * w, hh)
def candle_off(): return candle(lit=False)
def vase():
    c = R.choice(("#2d4a5c", "#7a2a1c", "#d8cdb8", "#3a4a38", "#8a6a3a")); r = u(.045, .07); h = u(.14, .24); return Group(lathe([(0, 0), (r * .6, 0), (r, h * .35), (r * .85, h * .62), (r * .35, h * .82), (r * .5, h), (r * .42, h), (r * .28, h * .82), (0, h * .5)], ceramic(c, .15, speckle=.2), 48, 6), name="vase"), r

# ---------------------------------------------------------------- New Year's trimmings
PARTY = ("#c81e3a", "#1f4fa8", "#e3ac2a", "#5b2f8f", "#17908f", "#e8e2d4")
def balloons(x, y, z, n, spread=.2, tie=None, cols=PARTY, rr=(.095, .14), k=1.):
    for i in range(n):
        a = i * 2.4; q = spread * math.sqrt((i + .4) / n); r = u(*rr); p = Vector((x + q * cos(a), y + q * sin(a) * .6, z + u(-.12, .16) * k)); m = paint(R.choice(cols), .1, 0, coat=1.)
        o = lathe([(0, -1.16), (.12, -1.1), (.5, -.86), (.88, -.35), (1, .15), (.86, .62), (.5, .93), (0, 1.04)], m, 40, 5, p, (u(-.15, .15), u(-.15, .15), 0), r); lathe([(0, .05), (.03, 0), (.06, -.08), (0, -.05)], m, 12, 0, p + Vector((0, 0, -1.16 * r)), s=r * 1.6)
        if tie: tube([tuple(p + Vector((0, 0, -1.18 * r))), tuple(Vector(tie) * .5 + p * .5 + Vector((u(-.05, .05), 0, -.1))), tie], .0022, paint("#e8e2d4"), bres=1)
def confetti(x0, x1, y0, y1, z, n=160, s=.014, cols=PARTY):
    src = [box(s, s * .7, .0006, paint(c, .35), (0, 0, -40), 0) for c in cols]
    for i in range(n): dup(R.choice(src), (u(x0, x1), u(y0, y1), z + .002 + u(0, .004)), (u(-.35, .35), u(-.35, .35), u(0, 6)))
def streamer(p, L, c, r=.035, turns=7, w=.018):
    """a curled paper ribbon hanging down"""
    bm = bmesh.new(); N = turns * 16; vs = []
    for i in range(N + 1): t = i / N; a = t * turns * 2 * pi; q = r * (.5 + .7 * t); vs.append((bm.verts.new((q * cos(a), q * sin(a), -L * t)), bm.verts.new((q * cos(a), q * sin(a), -L * t - w))))
    for i in range(N): bm.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
    return at(finish(bm, paint(c, .35), angle=180), p, (0, 0, u(0, 6)))
def hang(p0, p1, sag, t): p = Vector(p0).lerp(Vector(p1), t); p.z -= sag * 4 * t * (1 - t); return p
def bunting(p0, p1, n=12, sag=.12, s=.13, cols=PARTY):
    tube([tuple(hang(p0, p1, sag, i / 14)) for i in range(15)], .004, cloth("#e8e2d4"))
    for i in range(n): p = hang(p0, p1, sag, (i + .5) / n); plate([[(-s * .45, 0), (s * .45, 0), (0, -s)]], .003, cloth(cols[i % len(cols)], weave=1500), 0).location = p; 
def festoon(p0, p1, n=14, sag=.15, power=26, r=.016, cols=("#ffc873",), lit=0):
    tube([tuple(hang(p0, p1, sag, i / 16)) for i in range(17)], .004, paint("#15171c"))
    for i in range(n):
        p = hang(p0, p1, sag, (i + .5) / n); cyl(.008, .022, paint("#15171c"), tuple(p + Vector((0, 0, -.022))), steps=10); ball(r, glow(cols[i % len(cols)], power), p + Vector((0, 0, -.022 - r)), (1, 1, 1.2), seg=12)
        if lit and i % lit == 0: point(p + Vector((0, -.05, -.08)), .8, "#ffb868", .05)
def bulbs(pts, r=.017, power=24, c="#ffc873"):
    s = ball(r, glow(c, power), (0, 0, -40), seg=12); [dup(s, p) for p in pts]
def edge(x0, x1, z0, z1, y, step):
    nx, nz = int((x1 - x0) / step), int((z1 - z0) / step); return [(x0 + (x1 - x0) * i / nx, y, z) for i in range(nx + 1) for z in (z0, z1)] + [(x, y, z0 + (z1 - z0) * i / nz) for i in range(1, nz) for x in (x0, x1)]
def ember():
    b = NB("ember"); c = b.n("TexCoord").outputs["Object"]; ln = b.n("VectorMath", _operation="LENGTH"); b.t.links.new(c, ln.inputs[0]); r_ = b.math("ADD", b.math("MULTIPLY", ln.outputs["Value"], 4.2), b.math("MULTIPLY", b.math("SUBTRACT", b.noise(b.coord(), 14, 5, .6), .5), .7)); e = b.n("Emission", Color=b.ramp(r_, [(0, hx("#ffe08a")), (.35, hx("#ff9a30")), (.75, hx("#e8480c")), (1, hx("#5a1404"))]), Strength=2.6); b.t.links.new(e.outputs[0], b.out.inputs[0]); return b.m
def sign(txt, size, loc, m=None, d=.02): return textobj(txt, size, d, m or gold(rough=.25), loc, (H, 0, 0))
def pendant(x, y, z, c="#1c3560", power=18, r=.16): lathe([(.03, .1), (.05, .08), (r, .0), (r - .008, .0), (.04, .07)], paint(c, .25, coat=.6), 48, 0, (x, y, z)); ball(.035, glow("#ffdca0", 34), (x, y, z - .005)); cyl(.003, 1.2, paint("#111111"), (x, y, z + .1)); point((x, y, z - .07), power, "#ffc98a", .05)
def paperstar(x, y, z, s, m, hang_=.6):
    """a folded five-pointed star on a thread"""
    bm = bmesh.new(); v = [bm.verts.new((px, 0, pz)) for px, pz in star(5, .5, .2)]; a, b = bm.verts.new((0, -.13, 0)), bm.verts.new((0, .13, 0))
    for i in range(10): bm.faces.new((v[i], v[(i + 1) % 10], a)); bm.faces.new((v[(i + 1) % 10], v[i], b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); at(finish(bm, m, False), (x, y, z), (0, 0, u(-.4, .4)), s); cyl(.0015, hang_, paint("#d8d2c4"), (x, y, z + s * .5), steps=6)
def table(x, y, r=.32, z=.72, c="#efe9dc", over=None):
    lathe([(0, z), (r, z), (r + .008, z - .01)], cloth(c, weave=900), 72); o = bpy.context.scene.collection.objects[-1]; o.location = (x, y, 0)
    lathe([(r + .008, z - .01), (r + .03, z * .6), (r + .05, .02)], cloth(over or c, weave=900), 96, 5, (x, y, 0), flute=14, fdepth=.05, angle=180); S.obst.append((x, y, 0, r + .06))
def glassware(tall=True):
    """a tumbler of soda, usually with a striped straw"""
    g = glass("#f6fbff"); h = .13 if tall else .085; c = R.choice(("#e8862a", "#d8455a", "#7fae3a", "#e3b43a")); o = [lathe([(0, 0), (.028, 0), (.034, h), (.031, h), (.026, .008), (0, .008)], g, 32, 0), lathe([(0, .01), (.0255, .01), (.0295, h * .74), (0, h * .74)], paint(c, .05, coat=1.), 28)]
    if tall: o += [at(Group([cyl(.0045, .017, gloss("#c8202e" if k % 2 else "#f4efe4"), (0, 0, .017 * k), steps=10) for k in range(11)]).root, (-.008, 0, .02), (0, .13, 0))]
    return Group(o, name="glass"), .042
def pitcher(): return Group(lathe([(0, 0), (.06, 0), (.075, .05), (.06, .14), (.045, .19), (.055, .22), (.051, .22), (.042, .19), (.055, .14), (.068, .05), (0, .008)], glass("#f4fbff"), 48, 3), lathe([(0, .01), (.06, .012), (.066, .05), (.055, .12), (0, .12)], paint("#d78f22", .05, coat=1.), 40, 3), tube([(.05, 0, .2), (.11, 0, .19), (.11, 0, .09), (.068, 0, .07)], .008, glass("#f4fbff")), name="pitcher"), .1
def cake(tiers=3, r=.17, h=.11, c="#efe6da"):
    """a frosted cake with piped edges and gold stars"""
    o = [lathe([(0, 0), (r * 1.18, 0), (r * 1.2, .012), (0, .014)], silver(rough=.15), 56)]; z = .014; m = ceramic(c, .35); b = ceramic("#1f3d78", .3)
    for t in range(tiers):
        q = r * (1 - .27 * t); o.append(lathe([(0, z), (q, z), (q, z + h - .01), (q - .01, z + h), (0, z + h)], m, 64)); n = int(q * 150); s = ball(.011, m if t % 2 else b, (0, 0, -40), seg=10); o += [dup(s, (q * cos(a), q * sin(a), z + .008)) for a in [k * 2 * pi / n for k in range(n)]]; bpy.data.objects.remove(s)
        o += [at(extrude([star(5, .022, .01)], .004, gold()), (q * sin(a) * 1.005, -q * cos(a) * 1.005, z + h * .55), (H, 0, a)) for a in [k * pi / 4 for k in range(-2, 3)]]; z += h
    return Group(o, name="cake"), r * 1.2
def loaf(): m = paint(R.choice(("#a8642a", "#8f4f1e", "#bd7a38")), .6, .5, 2, .4); return Group(at(ball(1, m, seg=28), (0, 0, .045), s=(u(.09, .13), .055, .05)), name="loaf"), .1
def gears(n, R_, m, teeth, loc, rot=(H, 0, 0), w=.05): o = extrude([gearpoly(R_, teeth, R_ * .1), circ(R_ * .1)] + [[(r * cos(a0 + k), r * sin(a0 + k)) for r, k in [(R_ * .24, -.2)] + [(R_ * .74, -.42 + .084 * i) for i in range(11)] + [(R_ * .24, .2)]] for a0 in [i * 2 * pi / n for i in range(n)]], w, m, .004); return at(o, loc, rot)
def midnight_star(loc, s=1., lit=True, power=9):
    """the star itself: a gold frame, twelve cut-glass points, and a warm heart"""
    fr = gold(rough=.16); o = [ball(.16, glow("#ffe2a0", power * .9 if lit else .02) if lit else glass("#f0e6cf", .1), (0, 0, 0)), ring(.24, .014, fr, (0, 0, 0), (H, 0, 0)), ring(.24, .014, fr), ring(.24, .014, fr, rot=(0, H, 0))]
    for i in range(12):
        a = i * pi / 6; L = .62 if i % 3 == 0 else .44 if i % 2 == 0 else .36; w = .075; b = NB("gp"); gl = b.n("BsdfGlass", Color=(*hx(("#ffe9b8", "#bfe4ff", "#ffd0c0")[i % 3]), 1), Roughness=.04); em = b.n("Emission", Color=(*hx(("#ffcf70", "#8fd0ff", "#ff9a80")[i % 3]), 1), Strength=power * .22 if lit else 0); mx = b.n("AddShader"); b.t.links.new(gl.outputs[0], mx.inputs[0]); b.t.links.new(em.outputs[0], mx.inputs[1]); b.t.links.new(mx.outputs[0], b.out.inputs[0])
        p = lathe([(0, .17), (w, .27), (0, L)], b.m, 4, angle=5, s=(1, .6, 1)); p.rotation_euler = (0, a, 0); o.append(p); q = tube([(0, 0, .17), (w * .99, 0, .27), (0, 0, L)], .005, fr, smooth=False); q.rotation_euler = (0, a, 0); q2 = tube([(0, 0, .17), (-w * .99, 0, .27), (0, 0, L)], .005, fr, smooth=False); q2.rotation_euler = (0, a, 0); o += [q, q2, ball(.014, fr, (L * sin(a), 0, L * cos(a)), seg=12)]
    g = Group(o, name="star"); g.place(loc, 0, s)
    if lit: point((loc[0], loc[1] - .35 * s, loc[2]), 30 * s, "#ffcf80", .12)
    return g
def backdrop(x, y, z, w, h, tex="vista_fw.png", power=1.2, crop=(1, 1, 0, 0)):
    b = NB("back"); v = b.coord("UV", scale=(crop[0], crop[1], 1), loc=(crop[2], crop[3], 0)); im = b.n("TexImage", Vector=v); im.image = bpy.data.images.load(os.path.join(TEXDIR, tex), check_existing=True); e = b.n("Emission", Color=im.outputs[0], Strength=power); b.t.links.new(e.outputs[0], b.out.inputs[0]); return box(w, .01, h, b.m, (x, y, z), 0)
def stool(x, y, h=.5, c="#8a1d28"): b = silver(rough=.2); cyl(.15, .06, leather(c, 2), (x, y, h), bev=.02); lathe([(0, 0), (.16, 0), (.14, .02), (.025, .04), (.022, h)], b, 40, 0, (x, y, 0)); S.obst.append((x, y, 0, .17)); S.obst.append((x, y, h, .15))
from items import plate, gloss, foil, flat, smoothp2
