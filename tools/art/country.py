"""Harlow County in the fall: rolling farmland, trees in color, a red barn. Seen outside windows, behind the outdoor
scenes, and in frames and photographs. usage: python3 country.py [width] [day|dusk|night]"""
import sys; sys.path.insert(0, ".")
from props_fall import *
from mathutils import noise
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1600; T = sys.argv[2] if len(sys.argv) > 2 else "day"
reset(); setup(W, W * 9 // 16, 40 if W > 1000 else 20, exposure={"day": .1, "dusk": .3, "night": .9}[T])


def hgt(x, y):
    v = Vector((x * .02, y * .02, 1.3)); far = max(0, (y - 60) / 80)
    return noise.fractal(v, 1., 2., 4) * 3.5 + far ** 1.2 * (18 + 10 * noise.fractal(Vector((x * .015, y * .015, 4)), .9, 2.1, 5)) - 2.5 * math.exp(-((x + sin(y * .05) * 14) / 9) ** 2)


# patchwork fields: grass, stubble, plowed earth and pumpkin rows, chosen by a big noise
b = NB("fields"); v = b.coord("Object"); sx = b.n("SeparateXYZ", Vector=v); cell = b.n("TexVoronoi", Vector=b.coord("Object", (.035, .035, .035)))
k = cell.outputs["Color"]; ks = b.n("SeparateXYZ", Vector=k); pick = ks.outputs[0]; n = b.noise(v, .4, 5, .6); fine = b.noise(v, 6, 4, .6)
rows = b.ramp(b.math("SINE", b.math("MULTIPLY", sx.outputs[0], 3.)), [(.0, (0,)), (1., (1,))])
c1 = b.mix(b.ramp(n, [(.3, (0,)), (.7, (1,))]), hx("#6a7a32"), hx("#8a8a3a")); c2 = b.mix(rows, hx("#b89a52"), hx("#d8b866")); c3 = b.mix(rows, hx("#5a3a22"), hx("#7a5232")); c4 = b.mix(b.ramp(fine, [(.6, (0,)), (.63, (1,))]), hx("#5a6a2a"), hx("#e0741a"))
col = b.mix(b.ramp(pick, [(.55, (0,)), (.56, (1,))]), c1, c2); col = b.mix(b.ramp(pick, [(.78, (0,)), (.79, (1,))]), col, c3); col = b.mix(b.ramp(pick, [(.9, (0,)), (.91, (1,))]), col, c4)
edge = b.n("TexVoronoi", Vector=b.coord("Object", (.035, .035, .035)), _feature="DISTANCE_TO_EDGE").outputs[0]; col = b.mix(b.ramp(edge, [(.0, (.6,)), (.012, (0,))]), col, hx("#4a5a2a"))
b.bsdf(Base_Color=col, Roughness=.9, Normal=b.bump(fine, .4, .05)); terrain(320, 260, hgt, 360, b.m, (0, 115, 0))

# trees: a few shared shapes instanced across the hills, thick along the hedgerows and on the far ridges
src = [tree(6 + i * 1.3, (0, 0, -300), i + 1, lod=.6) for i in range(6)]; colls = []
for i, r0 in enumerate(src):
    c = bpy.data.collections.new("t%d" % i)
    def mv(o):
        bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); [mv(ch) for ch in o.children]
    mv(r0); r0.location = (0, 0, 0); colls.append(c)
r = random.Random(4); placed = 0; tries = 0
while placed < 620 and tries < 40000:
    tries += 1; y = r.uniform(30, 210); x = r.uniform(-.8, .8) * (y + 30)
    cl = noise.noise(Vector((x * .04, y * .04, 9))); hedge = abs(((x * .7 + y * .3) % 34) - 17) < 1.6
    if not (cl > .25 or hedge or y > 120 and cl > -.2): continue
    if abs(x + sin(y * .05) * 14) < 5: continue
    e = bpy.data.objects.new("i", None); e.instance_type = "COLLECTION"; e.instance_collection = r.choice(colls); link(e); e.location = (x, y, hgt(x, y) - .2); s = r.uniform(.6, 1.1); e.scale = (s, s, s * r.uniform(.85, 1.15)); e.rotation_euler = (0, 0, r.uniform(0, 6)); placed += 1

lit = T != "day"
def barn(x, y, s, rot):
    z = hgt(x, y) - .2; rd = paint("#8a2418", .7, .3); wt = paint("#e8e0cc", .6); rf = paint("#3a3a3c", .6)
    g = [box(8, 12, 5, rd), extrude([[(-4.4, 0), (4.4, 0), (2.6, 2.4), (0, 3.4), (-2.6, 2.4)]], 12.4, rf, 0, (0, 6.2, 5), (H, 0, 0)), extrude([[(-4, 0), (4, 0), (2.4, 2.2), (0, 3.1), (-2.4, 2.2)]], 12.02, rd, 0, (0, 6.01, 5), (H, 0, 0))]
    g += [box(3, .1, 3.6, wt, (0, -6.02, 0)), box(2.7, .12, 3.3, rd, (0, -6.05, .15)), box(.12, .14, 3.4, wt, (0, -6.1, .1), 0, (0, .7, 0)), box(.12, .14, 3.4, wt, (0, -6.1, .1), 0, (0, -.7, 0))]
    if lit: g += [box(1.2, .1, 1, glow("#ffb050", 8), (0, -6.06, 5.6), 0)]
    g += [lathe([(0, 0), (2.2, 0), (2.2, 11), (1.6, 12.4), (0, 12.8)], paint("#a8a8a0", .4, coat=.2), 32, 0, (6.5, 2, 0)), lathe([(0, 12), (2.3, 11.2), (0, 13.4)], paint("#5a6a7a", .3), 32, 0, (6.5, 2, 0))]
    Group(g).place((x, y, z), rot, s)
def house(x, y, s, rot):
    z = hgt(x, y) - .2; wt = paint("#ece4d2", .6); rf = paint("#4a3a34", .6); g = [box(7, 5, 4.4, wt), extrude([[(-3.9, 0), (3.9, 0), (0, 2.8)]], 5.4, rf, 0, (0, 2.7, 4.4), (H, 0, 0)), box(.8, .8, 3, brick(f=.6), (2, 1, 5))]
    for wx in (-2.2, 0, 2.2):
        for wz in (1, 2.8): g += [box(.9, .1, 1.1, glow("#ffb860", 7) if lit and (wx + wz) % 2 else paint("#2a3442", .2), (wx, -2.52, wz), 0), box(1.1, .12, 1.3, wt, (wx, -2.5, wz - .1), 0)]
    g += [box(7.6, 2, .2, wt, (0, -3.4, 2.4)), box(1.1, .1, 2, paint("#2a4a3a", .4), (0, -2.55, 0))] + [box(.18, .18, 2.4, wt, (px, -4.3, 0)) for px in (-3.4, -1.1, 1.1, 3.4)]
    Group(g).place((x, y, z), rot, s)
    if lit: point((x, y - 5 * s, z + 2), 80 * s, "#ffa040", .6)
barn(-14, 46, 1.0, .35); house(9, 38, 1.0, -.25); barn(26, 92, 1.2, -.3); house(-30, 104, 1.2, .3); house(4, 140, 1.4, 0)
# split-rail fences and the road
fm = wood("#8a7a64", "X", .9, worn=.5)
for k in range(30):
    y = 16 + k * 3.1; x = -8 - sin(y * .05) * 14
    box(.2, .2, 1.3, fm, (x, y, hgt(x, y) - .2)); box(.15, 3.2, .16, fm, (x, y + 1.55, hgt(x, y) + .55)); box(.15, 3.2, .16, fm, (x, y + 1.55, hgt(x, y) + 1.05))
# sky
SK = {"day": ([(.25, hx("#f4d8b0")), (.45, hx("#c8d8e8")), (.7, hx("#8ab0d8")), (.98, hx("#5a88c0"))], "#fff4e0", 1.1, "#ffe0b0", 3.2, (1.0, 0, -.9), "#a8c0e0", .9),
      "dusk": ([(.25, hx("#ffb070")), (.4, hx("#f08a6a")), (.6, hx("#a06a8a")), (.95, hx("#3a3a6a"))], "#ffd0a0", 1.0, "#ff9a5a", 1.6, (1.45, 0, -.6), "#8a7aa8", .45),
      "night": ([(.25, hx("#2a3458")), (.45, hx("#1c2648")), (.7, hx("#121a36")), (.98, hx("#0a1028"))], "#c8d0e8", .35, "#a8b8e0", .5, (.8, 0, .6), "#3a4a7a", .25)}[T]
b = NB("sky"); g = b.n("TexCoord").outputs["UV"]; sp = b.n("SeparateXYZ", Vector=g); cl = b.noise(b.coord("UV", (3, 9, 1)), 2.6, 8, .6)
col = b.mix(b.ramp(cl, [(.5, (0,)), (.78, (.65 if T != "night" else .25,))]), b.ramp(sp.outputs[1], SK[0]), hx(SK[1])); e = b.n("Emission", Color=col, Strength=SK[2]); b.t.links.new(e.outputs[0], b.out.inputs[0])
box(700, 1, 260, b.m, (0, 260, -30), 0)
if T == "night":
    ball(5, glow("#f4f0e0", 4), (40, 255, 70)); bs = ball(.18, glow("#ffffff", 6), (0, 0, -200), seg=6)
    for i in range(500): dup(bs, (r.uniform(-340, 340), 258, r.uniform(20, 220)))
w = bpy.data.lights.new("sun", "SUN"); w.energy = SK[4]; w.angle = .05; w.color = hx(SK[3]); o = link(bpy.data.objects.new("sun", w)); o.rotation_euler = SK[5]; world(SK[6], SK[7])
camera((0, -10, 15), (0, 80, 4), 30); render("/tmp/vista%s.png" % ("" if T == "day" else "_" + T))
