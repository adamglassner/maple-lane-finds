"""Maple Lane Finds art toolkit: materials and modelling helpers on top of Blender (bpy, Cycles)."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler

pi = math.pi
ITEM = False          # True while building small props: keeps bump detail in proportion
_mats = {}
TEXDIR = os.environ.get("MLF_TEX", "/tmp/mlf_tex")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


# ------------------------------------------------------------------ materials
class NB:
    """tiny node builder"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        try: s.m.use_nodes = True
        except Exception: pass
        s.t = s.m.node_tree
        s.t.nodes.clear()
        s.out = s.t.nodes.new("ShaderNodeOutputMaterial")

    def n(s, typ, **kw):
        nd = s.t.nodes.new("ShaderNode" + typ)
        for k, v in kw.items():
            if k.startswith("_"): setattr(nd, k[1:], v)
            else: s.set(nd, k, v)
        return nd

    def set(s, nd, key, v):
        sock = nd.inputs[int(key[1:])] if key[0] == "i" and key[1:].isdigit() else nd.inputs[key.replace("_", " ")]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], sock)
        else: sock.default_value = v

    def coord(s, kind="Object", scale=(1, 1, 1), loc=(0, 0, 0), rnd=False):
        c = s.n("TexCoord").outputs[kind]
        if rnd:   # every object gets its own piece of the pattern
            oi = s.n("ObjectInfo").outputs["Random"]
            mul = s.n("VectorMath", _operation="SCALE"); mul.inputs[0].default_value = (37, 71, 53); s.t.links.new(oi, mul.inputs["Scale"])
            add = s.n("VectorMath", _operation="ADD"); s.t.links.new(c, add.inputs[0]); s.t.links.new(mul.outputs[0], add.inputs[1])
            c = add.outputs[0]
        mp = s.n("Mapping"); s.t.links.new(c, mp.inputs["Vector"])
        mp.inputs["Scale"].default_value = scale; mp.inputs["Location"].default_value = loc
        return mp.outputs[0]

    def noise(s, vec, scale, detail=4, rough=.55, dist=0):
        return s.n("TexNoise", Vector=vec, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist).outputs[0]

    def ramp(s, fac, stops):
        r = s.n("ValToRGB"); s.t.links.new(fac, r.inputs[0])
        e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position = p; el.color = (*c[:3], 1) if len(c) >= 3 else (c[0],) * 3 + (1,)
        return r.outputs[0]

    def mix(s, fac, a, b, mode="MIX"):
        m = s.t.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = mode
        for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
            elif isinstance(v, (tuple, list)): sock.default_value = (*v[:3], 1)
            else: sock.default_value = v
        return m.outputs[2]

    def math(s, op, a, b=0.0):
        m = s.n("Math", _operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, m.inputs[i])
            else: m.inputs[i].default_value = v
        return m.outputs[0]

    def bump(s, h, strength=.3, dist=.01, normal=None):
        b = s.n("Bump", Strength=strength, Distance=dist * (.12 if ITEM else 1), Height=h)
        if normal: s.t.links.new(normal, b.inputs["Normal"])
        return b.outputs[0]

    def rnd(s):
        return s.n("ObjectInfo").outputs["Random"]

    def bsdf(s, **kw):
        p = s.n("BsdfPrincipled", **kw)
        s.t.links.new(p.outputs[0], s.out.inputs[0])
        return p


def hx(c):
    """'#rrggbb' -> linear rgb"""
    if not isinstance(c, str): return tuple(c)
    c = c.lstrip("#")
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(int(c[i:i + 2], 16) / 255) for i in (0, 2, 4))


def shade(c, k): return tuple(min(1, x * k) for x in hx(c))


def cached(fn):
    def w(*a, **k):
        key = (fn.__name__, ITEM, repr(a), repr(sorted(k.items())))
        if key not in _mats: _mats[key] = fn(*a, **k)
        return _mats[key]
    return w


@cached
def wood(c="#7a4a26", axis="X", rough=.45, coat=0., vary=.35, f=1., worn=.0):
    b = NB("wood"); c = hx(c)
    st = {"X": (1.1, 14, 14), "Y": (14, 1.1, 14), "Z": (14, 14, 1.1)}[axis]
    v = b.coord(scale=tuple(x * f for x in st), rnd=True)
    big = b.noise(v, .8, 3, .5, 1.2)
    rings = b.math("FRACT", b.math("MULTIPLY", big, 7))
    fine = b.noise(b.coord(scale=tuple(x * f * (1 if x < 2 else 5) for x in st), rnd=True), 2.2, 5, .7)
    col = b.ramp(big, [(.25, shade(c, .45)), (.5, c), (.75, shade(c, 1.45))])
    col = b.mix(b.math("MULTIPLY", rings, .38), col, shade(c, .4))
    col = b.mix(b.ramp(fine, [(.35, (.75,)), (.62, (0,))]), col, shade(c, .28))
    hsv = b.n("HueSaturation", Color=col); b.t.links.new(b.math("ADD", b.math("MULTIPLY", b.rnd(), 2 * vary), 1 - vary), hsv.inputs["Value"])
    col = hsv.outputs[0]
    dirt = b.noise(b.coord(rnd=True), 2.4 * f, 6, .65)
    if worn: col = b.mix(b.ramp(dirt, [(.45, (0,)), (.7, (worn,))]), col, (.35, .32, .28))
    r = b.ramp(b.math("ADD", b.math("MULTIPLY", fine, .5), b.math("MULTIPLY", dirt, .5)), [(.3, (rough * .65,)), (.7, (min(1, rough * 1.4),))])
    b.bsdf(Base_Color=col, Roughness=r, Coat_Weight=coat, Coat_Roughness=.12, Normal=b.bump(fine, .35, .004))
    return b.m


@cached
def paint(c, rough=.5, bump=.12, f=1., dirt=.25, coat=0., chips=0., under="#6b4a2c"):
    b = NB("paint"); c = hx(c)
    v = b.coord(rnd=True)
    n = b.noise(v, 3 * f, 5, .6); fine = b.noise(v, 45 * f, 5, .6)
    col = b.mix(b.ramp(n, [(.35, (dirt,)), (.65, (0,))]), c, shade(c, .5))
    if chips: col = b.mix(b.ramp(b.noise(v, 7 * f, 5, .75), [(.6 - chips * .1, (0,)), (.62, (1,))]), col, hx(under))
    b.bsdf(Base_Color=col, Roughness=b.ramp(n, [(.3, (rough * .75,)), (.7, (min(1, rough * 1.25),))]), Coat_Weight=coat, Coat_Roughness=.08,
           Normal=b.bump(fine, bump, .003))
    return b.m


@cached
def metal(c="#b5893c", rough=.25, tarnish=.5, f=1., dark="#2a1c0c", hammered=0.):
    b = NB("metal"); c = hx(c)
    v = b.coord(rnd=True)
    n = b.noise(v, 4 * f, 5, .65); fine = b.noise(v, 30 * f, 6, .7)
    k = b.ramp(n, [(.42, (0,)), (.72, (tarnish,))])
    col = b.mix(k, c, b.mix(.5, hx(dark), c))
    r = b.ramp(b.math("ADD", b.math("MULTIPLY", n, .6), b.math("MULTIPLY", fine, .4)), [(.35, (rough * .6,)), (.65, (min(1, rough * 1.9),))])
    nm = b.bump(fine, .12, .002)
    if hammered:
        vo = b.n("TexVoronoi", Vector=v, Scale=9 * f); nm = b.bump(vo.outputs[0], hammered, .02, nm)
    b.bsdf(Base_Color=col, Metallic=1., Roughness=r, Normal=nm)
    return b.m


def brass(**k): return metal(**{**dict(c="#c99a45", rough=.24), **k})
def gold(**k): return metal(**{**dict(c="#e8b84f", rough=.18, tarnish=.2), **k})
def copper(**k): return metal(**{**dict(c="#c0683f", rough=.25), **k})
def silver(**k): return metal(**{**dict(c="#c9c6bf", rough=.2, tarnish=.45, dark="#26221e"), **k})
def iron(**k): return metal(**{**dict(c="#3b3a3c", rough=.45, tarnish=.6, dark="#3a2015"), **k})


@cached
def glass(c="#ffffff", rough=.0, thin=False):
    b = NB("glass"); c = hx(c)
    if thin:   # window glass: no refraction noise, cheap to trace
        tr = b.n("BsdfTransparent", Color=(*c, 1)); gl = b.n("BsdfGlossy", Roughness=.02)
        mx = b.n("MixShader", Fac=.07); b.t.links.new(tr.outputs[0], mx.inputs[1]); b.t.links.new(gl.outputs[0], mx.inputs[2])
        b.t.links.new(mx.outputs[0], b.out.inputs[0]); return b.m
    g = b.n("BsdfGlass", Color=(*c, 1), Roughness=rough, IOR=1.45)
    # let light through so glass things cast soft shadows, not black ones
    lp = b.n("LightPath"); tr = b.n("BsdfTransparent", Color=(*c, 1))
    mx = b.n("MixShader", Fac=lp.outputs["Is Shadow Ray"]); b.t.links.new(g.outputs[0], mx.inputs[1]); b.t.links.new(tr.outputs[0], mx.inputs[2])
    b.t.links.new(mx.outputs[0], b.out.inputs[0])
    return b.m


@cached
def ceramic(c="#efe9dc", rough=.12, f=1., speckle=0.):
    b = NB("ceramic"); c = hx(c); v = b.coord(rnd=True)
    col = b.mix(b.ramp(b.noise(v, 3 * f), [(.3, (.25,)), (.7, (0,))]), c, shade(c, .75))
    if speckle: col = b.mix(b.ramp(b.noise(v, 60 * f, 2), [(.62, (0,)), (.68, (speckle,))]), col, (.08, .05, .03))
    b.bsdf(Base_Color=col, Roughness=rough, Coat_Weight=.6, Coat_Roughness=.05, Subsurface_Weight=.05, Subsurface_Scale=.01, Normal=b.bump(b.noise(v, 6 * f, 3), .06, .004))
    return b.m


@cached
def cloth(c, c2=None, f=1., weave=220, sheen=.4, stripes=0, axis=0):
    b = NB("cloth"); c = hx(c); v = b.coord(rnd=False)
    w1 = b.n("TexWave", _wave_type="BANDS", _bands_direction="X", Vector=v, Scale=weave * f / 6).outputs[0]
    w2 = b.n("TexWave", _wave_type="BANDS", _bands_direction="Z", Vector=v, Scale=weave * f / 6).outputs[0]
    h = b.math("MULTIPLY", w1, w2)
    col = b.mix(b.ramp(b.noise(v, 5 * f, 5, .6), [(.3, (.45,)), (.7, (0,))]), c, shade(c, .5))
    if c2 is not None:
        sp = b.n("SeparateXYZ", Vector=v)
        s1 = b.ramp(b.math("FRACT", b.math("MULTIPLY", sp.outputs[axis], stripes * f)), [(.5, (0,)), (.52, (1,))])
        col = b.mix(s1, col, hx(c2))
    b.bsdf(Base_Color=col, Roughness=.9, Sheen_Weight=sheen, Sheen_Roughness=.4, Normal=b.bump(b.math("ADD", h, b.noise(v, 14 * f)), .4, .004))
    return b.m


@cached
def knit(c, c2=None, f=1., stripes=0):
    """chunky knitted wool"""
    b = NB("knit"); c = hx(c); v = b.coord()
    sp = b.n("SeparateXYZ", Vector=v)
    x = b.math("MULTIPLY", sp.outputs[0], 60 * f); z = b.math("MULTIPLY", sp.outputs[2], 60 * f)
    zig = b.math("ABSOLUTE", b.math("SUBTRACT", b.math("FRACT", b.math("DIVIDE", x, 6.283)), .5))
    a = b.math("ABSOLUTE", b.math("SINE", b.math("DIVIDE", x, 2)))
    d = b.math("ABSOLUTE", b.math("SINE", b.math("ADD", z, b.math("MULTIPLY", zig, 6))))
    h = b.math("MULTIPLY", b.math("POWER", a, .5), b.math("POWER", d, .5))
    base = c
    if c2 is not None:
        base = b.mix(b.ramp(b.math("FRACT", b.math("MULTIPLY", sp.outputs[2], stripes * f)), [(.6, (0,)), (.62, (1,))]), c, hx(c2))
    col = b.mix(b.ramp(h, [(.0, (.8,)), (.5, (0,))]), base, shade(c, .25))
    b.bsdf(Base_Color=col, Roughness=.95, Sheen_Weight=.6, Normal=b.bump(b.math("ADD", h, b.math("MULTIPLY", b.noise(v, 90 * f, 4), .3)), .8, .012))
    return b.m


@cached
def leather(c="#5a2e18", f=1.):
    b = NB("leather"); c = hx(c); v = b.coord(rnd=True)
    vo = b.n("TexVoronoi", Vector=v, Scale=70 * f, _feature="DISTANCE_TO_EDGE").outputs[0]
    n = b.noise(v, 4 * f, 5, .65)
    col = b.mix(b.ramp(n, [(.4, (0,)), (.7, (.6,))]), c, shade(c, 2.2))
    b.bsdf(Base_Color=col, Roughness=b.ramp(n, [(.3, (.35,)), (.7, (.65,))]), Normal=b.bump(b.math("ADD", b.math("MULTIPLY", vo, 1.5), n), .3, .004))
    return b.m


@cached
def snow(f=1., tint="#eef3fb"):
    b = NB("snow"); v = b.coord()
    n = b.noise(v, 6 * f, 5, .62); g = b.noise(v, 160 * f, 3, .8)
    sparkle = b.ramp(b.noise(v, 420 * f, 0), [(.74, (0,)), (.78, (1,))])
    b.bsdf(Base_Color=b.mix(b.ramp(n, [(.3, (.3,)), (.7, (0,))]), hx(tint), shade(tint, .86)), Roughness=b.math("SUBTRACT", .75, b.math("MULTIPLY", sparkle, .6)),
           Subsurface_Weight=.35, Subsurface_Radius=(.03, .05, .08), Subsurface_Scale=.4,
           Normal=b.bump(b.math("ADD", n, b.math("MULTIPLY", g, .12)), .5, .03))
    return b.m


@cached
def brick(c="#8a3f2c", mortar="#a59a8c", f=1., painted=False, coord="Object", snowy=0., rot=(pi / 2, 0, 0)):
    b = NB("brick"); tc = b.n("TexCoord").outputs[coord]
    mp = b.n("Mapping", Vector=tc); mp.inputs["Rotation"].default_value = rot
    v0 = mp.outputs[0]
    dn = b.n("TexNoise", Vector=v0, Scale=14., Detail=4.)
    off = b.n("VectorMath", _operation="SCALE", Scale=.012); b.t.links.new(dn.outputs["Color"], off.inputs[0])
    v = b.n("VectorMath", _operation="ADD"); b.t.links.new(v0, v.inputs[0]); b.t.links.new(off.outputs[0], v.inputs[1])
    br = b.n("TexBrick", Vector=v.outputs[0], Color1=(*shade(c, .65), 1), Color2=(*shade(c, 1.35), 1), Mortar=(*hx(mortar), 1), Scale=1.,
             Mortar_Size=.007 / f, Mortar_Smooth=.4, Bias=-.1, Brick_Width=.215 / f, Row_Height=.072 / f)
    n = b.noise(v0, 9, 5, .7); fine = b.noise(v0, 60, 6, .7)
    col = b.mix(b.ramp(n, [(.35, (.75,)), (.65, (0,))]), br.outputs[0], shade(c, .3), "MIX")
    col = b.mix(b.ramp(fine, [(.55, (0,)), (.8, (.35,))]), col, (.5, .45, .4))
    h = b.math("SUBTRACT", b.math("MULTIPLY", b.math("ADD", n, fine), .22), br.outputs[1])
    b.bsdf(Base_Color=col, Roughness=.88, Normal=b.bump(h, .9, .014))
    return b.m


@cached
def stone(c="#8d8a84", f=1., blocks=True, rot=(pi / 2, 0, 0)):
    b = NB("stone"); tc = b.n("TexCoord").outputs["Object"]
    mp = b.n("Mapping", Vector=tc); mp.inputs["Rotation"].default_value = rot; v = mp.outputs[0]
    n = b.noise(v, 5 * f, 6, .68); fine = b.noise(v, 40 * f, 5, .7)
    col = b.ramp(n, [(.3, shade(c, .5)), (.55, hx(c)), (.75, shade(c, 1.35))])
    h = b.math("ADD", b.math("MULTIPLY", n, .7), b.math("MULTIPLY", fine, .25))
    if blocks:
        dn = b.n("TexNoise", Vector=v, Scale=5., Detail=5.)
        off = b.n("VectorMath", _operation="SCALE", Scale=.05); b.t.links.new(dn.outputs["Color"], off.inputs[0])
        vv = b.n("VectorMath", _operation="ADD"); b.t.links.new(v, vv.inputs[0]); b.t.links.new(off.outputs[0], vv.inputs[1])
        br = b.n("TexBrick", Vector=vv.outputs[0], Color1=(.6, .6, .6, 1), Color2=(1.1, 1.05, 1, 1), Mortar=(.22, .2, .18, 1), Scale=1., Mortar_Size=.012, Mortar_Smooth=.6,
                 Brick_Width=.46 / f, Row_Height=.21 / f)
        col = b.mix(1., col, br.outputs[0], "MULTIPLY")
        h = b.math("SUBTRACT", h, br.outputs[1])
    b.bsdf(Base_Color=col, Roughness=.9, Normal=b.bump(h, .9, .025))
    return b.m


@cached
def image(path, rough=.8, bump=.05, coord="UV", tint=None, repeat=(1, 1), metal_=0., age=.25, coat=0.):
    b = NB("img"); v = b.coord(coord, scale=(repeat[0], repeat[1], 1))
    im = b.n("TexImage", Vector=v); im.image = bpy.data.images.load(os.path.join(TEXDIR, path), check_existing=True)
    ob = b.coord(rnd=True); n = b.noise(ob, 5, 5, .65)
    col = b.mix(b.ramp(n, [(.35, (age,)), (.7, (0,))]), im.outputs[0], (.18, .11, .05), "MIX")
    if tint: col = b.mix(1., col, hx(tint), "MULTIPLY")
    b.bsdf(Base_Color=col, Roughness=rough, Metallic=metal_, Coat_Weight=coat, Coat_Roughness=.1, Normal=b.bump(b.noise(ob, 70, 5), bump, .003))
    return b.m


@cached
def glow(c="#ffb45a", power=10.):
    b = NB("glow"); e = b.n("Emission", Color=(*hx(c), 1), Strength=power); b.t.links.new(e.outputs[0], b.out.inputs[0]); return b.m


@cached
def glowbulb(c="#ffb45a", power=10.):
    """seen by the camera and in reflections; real light comes from lamps, so no noise"""
    return glow(c, power)


@cached
def wax(c="#f1e6cd"):
    b = NB("wax"); v = b.coord(rnd=True)
    b.bsdf(Base_Color=(*hx(c), 1), Roughness=.42, Subsurface_Weight=.5, Subsurface_Radius=(.6, .3, .15), Subsurface_Scale=.02 * (.3 if ITEM else 1), Normal=b.bump(b.noise(v, 6), .2, .006))
    return b.m


@cached
def leaf(c="#1d3b22", c2="#355c2e", rough=.5):
    b = NB("leaf"); col = b.mix(b.rnd(), hx(c), hx(c2))
    b.bsdf(Base_Color=b.mix(b.ramp(b.noise(b.coord(), 9), [(.4, (.5,)), (.7, (0,))]), col, shade(c, .5)), Roughness=rough)
    return b.m


# ------------------------------------------------------------------ geometry
def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def mkobj(me, mat=None, name="o"):
    o = bpy.data.objects.new(name, me)
    if mat is not None and len(me.materials) == 0: me.materials.append(mat)
    return link(o)


def finish(bm, mat, smooth=True, angle=40, name="o"):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(angle))
    return mkobj(me, mat, name)


def at(o, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    o.location = loc; o.rotation_euler = rot
    o.scale = (s, s, s) if not isinstance(s, (tuple, list)) else s
    return o


def box(w, d, h, mat, loc=(0, 0, 0), bev=.006, rot=(0, 0, 0), seg=2, base=True):
    """w,d,h box; loc is the centre of its bottom (or its centre with base=False)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    uv = bm.loops.layers.uv.new()
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    if base: bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    zc = h / 2 if base else 0
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            p = l.vert.co
            if abs(n.y) > .5: l[uv].uv = ((p.x if n.y < 0 else -p.x) / w + .5, (p.z - zc) / h + .5)
            elif abs(n.x) > .5: l[uv].uv = ((p.y if n.x > 0 else -p.y) / d + .5, (p.z - zc) / h + .5)
            else: l[uv].uv = (p.x / w + .5, (p.y if n.z > 0 else -p.y) / d + .5)
    bev = min(bev, min(w, d, h) * .45)
    if bev > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, profile=.5, affect="EDGES")
    return at(finish(bm, mat, angle=50), loc, rot)


def smoothp(pts, n=6):
    """Catmull-Rom through profile points; a point given as (r,z,1) stays a hard corner"""
    out = []; P = [p[:2] for p in pts]; hard = [len(p) > 2 for p in pts]
    for i in range(len(P) - 1):
        p1, p2 = P[i], P[i + 1]
        p0 = P[i - 1] if i > 0 and not hard[i] else p1
        p3 = P[i + 2] if i + 2 < len(P) and not hard[i + 1] else p2
        for k in range(n):
            t = k / n
            out.append(tuple(max(0, .5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3)) if j == 0 else
                             .5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(P[-1]); return out


def lathe(prof, mat, steps=48, smooth=0, loc=(0, 0, 0), rot=(0, 0, 0), s=1, angle=35, flute=0, fdepth=.05):
    if smooth: prof = smoothp(prof, smooth)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); rings = []
    for p in prof:
        r, z = p[:2]
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new(((r * (1 + (fdepth * math.cos(flute * 2 * pi * k / steps) if flute else 0))) * math.cos(2 * pi * k / steps),
                                        (r * (1 + (fdepth * math.cos(flute * 2 * pi * k / steps) if flute else 0))) * math.sin(2 * pi * k / steps), z)) for k in range(steps)])
    L = len(rings)
    for i in range(L - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(steps):
            k2 = (k + 1) % steps
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: vs = (a[0], b[k2], b[k])
            elif len(b) == 1: vs = (a[k], a[k2], b[0])
            else: vs = (a[k], a[k2], b[k2], b[k])
            f = bm.faces.new(vs)
            for l in f.loops:
                kk = k + 1 if (l.vert in (a[k2 % len(a)], b[k2 % len(b)])) and not (l.vert in (a[k % len(a)], b[k % len(b)])) else k
                l[uv].uv = (kk / steps, (i if l.vert in a else i + 1) / (L - 1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return at(finish(bm, mat, angle=angle), loc, rot, s)


def cyl(r, h, mat, loc=(0, 0, 0), rot=(0, 0, 0), bev=.0, steps=40):
    b = min(bev, r * .5, h * .4)
    prof = [(0, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h), (0, h)] if b > 0 else [(0, 0), (r, 0), (r, h), (0, h)]
    return lathe(prof, mat, steps, loc=loc, rot=rot)


def ball(r, mat, loc=(0, 0, 0), s=1, rot=(0, 0, 0), seg=32):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    return at(finish(bm, mat, angle=180), loc, rot, s)


def _tomesh(o, mat, angle=40, name="o"):
    link(o); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(mat)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(angle))
    return mkobj(me, None, name)


def tube(pts, r, mat, closed=False, smooth=True, res=8, loc=(0, 0, 0), rot=(0, 0, 0), s=1, bres=5, radii=None):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = bres; cu.resolution_u = res; cu.use_fill_caps = True
    if smooth:
        sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
            if radii: sp.points[i].radius = radii[i]
        sp.order_u = min(4, len(pts)); sp.use_endpoint_u = not closed
    else:
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
            if radii: sp.points[i].radius = radii[i]
    sp.use_cyclic_u = closed
    return at(_tomesh(bpy.data.objects.new("t", cu), mat, 60), loc, rot, s)


def ring(R, r, mat, loc=(0, 0, 0), rot=(0, 0, 0), s=1, steps=48, a0=0, a1=2 * pi):
    if a1 - a0 > 6.28:
        bm = bmesh.new(); vs = []
        for i in range(steps):
            a = 2 * pi * i / steps
            vs.append([bm.verts.new(((R + r * math.cos(2 * pi * j / 12)) * math.cos(a), (R + r * math.cos(2 * pi * j / 12)) * math.sin(a), r * math.sin(2 * pi * j / 12))) for j in range(12)])
        for i in range(steps):
            for j in range(12): bm.faces.new((vs[i][j], vs[(i + 1) % steps][j], vs[(i + 1) % steps][(j + 1) % 12], vs[i][(j + 1) % 12]))
        return at(finish(bm, mat, angle=180), loc, rot, s)
    pts = [(R * math.cos(a0 + (a1 - a0) * i / 24), R * math.sin(a0 + (a1 - a0) * i / 24), 0) for i in range(25)]
    return tube(pts, r, mat, smooth=False, loc=loc, rot=rot, s=s)


def extrude(polys, depth, mat, bev=.0, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    """flat shape in XY (outer polygon + holes) given thickness; stands on z=0"""
    cu = bpy.data.curves.new("e", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = max(0, depth / 2 - bev); cu.bevel_depth = bev; cu.bevel_resolution = 2
    for poly in polys:
        sp = cu.splines.new("POLY"); sp.points.add(len(poly) - 1); sp.use_cyclic_u = True
        for i, p in enumerate(poly): sp.points[i].co = (p[0], p[1], 0, 1)
    o = _tomesh(bpy.data.objects.new("e", cu), mat, 40)
    o.data.transform(Matrix.Translation((0, 0, depth / 2)))
    return at(o, loc, rot, s)


def blob(balls, mat, res=.04, loc=(0, 0, 0), rot=(0, 0, 0), s=1, it=14):
    """organic shape: ellipsoids (x,y,z, rx,ry,rz[, (rot)]) fused into one skin and smoothed"""
    bm = bmesh.new()
    for b in balls:
        m = Matrix.Translation(b[:3]) @ (Euler(b[6]).to_matrix().to_4x4() if len(b) > 6 else Matrix()) @ Matrix.Diagonal((*b[3:6], 1))
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1, matrix=m)
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("b", me)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = res * .55; r.use_smooth_shade = True
    k = o.modifiers.new("s", "SMOOTH"); k.factor = .5; k.iterations = it
    return at(_tomesh(o, mat, 180), loc, rot, s)


def textobj(txt, size, depth, mat, loc=(0, 0, 0), rot=(0, 0, 0), font=None, align="CENTER"):
    cu = bpy.data.curves.new("x", "FONT"); cu.body = txt; cu.size = size; cu.extrude = depth / 2; cu.align_x = align; cu.align_y = "CENTER"
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    return at(_tomesh(bpy.data.objects.new("x", cu), mat, 30), loc, rot)


def circ(R, n=48, cx=0, cy=0, a0=0): return [(cx + R * math.cos(a0 + 2 * pi * i / n), cy + R * math.sin(a0 + 2 * pi * i / n)) for i in range(n)]


def star(n, R, r, a0=pi / 2): return [((R if i % 2 == 0 else r) * math.cos(a0 + pi * i / n), (R if i % 2 == 0 else r) * math.sin(a0 + pi * i / n)) for i in range(2 * n)]


def gearpoly(R, teeth, depth=None):
    d = depth or R * .16; out = []
    for i in range(teeth):
        a = 2 * pi * i / teeth; w = 2 * pi / teeth
        for r, k in ((R - d, -.32), (R, -.18), (R, .18), (R - d, .32)): out.append((r * math.cos(a + k * w), r * math.sin(a + k * w)))
    return out


def dup(o, loc=None, rot=None, s=None):
    n = o.copy(); link(n)
    if loc is not None: n.location = loc
    if rot is not None: n.rotation_euler = rot
    if s is not None: n.scale = (s, s, s) if not isinstance(s, (tuple, list)) else s
    return n


class Group:
    """several objects moved as one"""
    def __init__(s, *objs, name="g"):
        s.objs = [o for o in _flat(objs)]; s.name = name
        s.root = bpy.data.objects.new(name, None); link(s.root)
        for o in s.objs:
            if o.parent is None: o.parent = s.root

    def bounds(s):
        bpy.context.view_layer.update()
        inv = s.root.matrix_world.inverted()
        lo = Vector((1e9,) * 3); hi = -lo
        for o in s.meshes():
            m = np.array(inv @ o.matrix_world); a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a)
            if not len(a): continue
            p = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; a0, a1 = p.min(0), p.max(0)
            for k in range(3): lo[k] = min(lo[k], a0[k]); hi[k] = max(hi[k], a1[k])
        return lo, hi

    def meshes(s):
        out = []
        def rec(o):
            if o.type == "MESH": out.append(o)
            for c in o.children: rec(c)
        rec(s.root); return out

    def rest(s, tilt=(0, 0, 0)):
        """bake a tilt, then put the bottom centre on the origin"""
        R = Euler(tilt).to_matrix().to_4x4()
        for o in s.root.children: o.matrix_basis = R @ o.matrix_basis
        lo, hi = s.bounds(); c = Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
        for o in s.root.children: o.matrix_basis = c @ o.matrix_basis
        s.size = hi - lo
        return s

    def place(s, loc, yaw=0, scale=1):
        s.root.location = loc; s.root.rotation_euler = (0, 0, yaw); s.root.scale = (scale,) * 3; return s

    def copy(s):
        g = Group(name=s.name)
        def rec(o, par):
            n = o.copy(); link(n); n.parent = par; n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
            for c in o.children: rec(c, n)
        for c in s.root.children: rec(c, g.root)
        g.size = getattr(s, "size", None); return g


def _flat(x):
    for i in x:
        if isinstance(i, (list, tuple)): yield from _flat(i)
        elif isinstance(i, Group): yield i.root
        elif i is not None: yield i


# ------------------------------------------------------------------ light, camera, render
def area(loc, target, size, power, c="#ffffff", size_y=None, cam=False, spread=pi):
    l = bpy.data.lights.new("a", "AREA"); l.energy = power; l.color = hx(c); l.size = size; l.spread = spread
    if size_y: l.shape = "RECTANGLE"; l.size_y = size_y
    o = link(bpy.data.objects.new("a", l)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = cam; return o


def point(loc, power, c="#ffb060", r=.03):
    l = bpy.data.lights.new("p", "POINT"); l.energy = power; l.color = hx(c); l.shadow_soft_size = r
    o = link(bpy.data.objects.new("p", l)); o.location = loc; o.visible_camera = False; return o


def spot(loc, target, power, c="#ffffff", angle=60, blend=.6, r=.05):
    l = bpy.data.lights.new("s", "SPOT"); l.energy = power; l.color = hx(c); l.spot_size = math.radians(angle); l.spot_blend = blend; l.shadow_soft_size = r
    o = link(bpy.data.objects.new("s", l)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def world(c="#ffffff", power=.1):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    if not w.node_tree.nodes.get("World Output"):
        out = w.node_tree.nodes.new("ShaderNodeOutputWorld"); w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = (*hx(c), 1); bg.inputs[1].default_value = power


def camera(loc, target, lens=35, shift=(0, 0)):
    c = bpy.data.cameras.new("c"); c.lens = lens; c.sensor_width = 36; c.shift_x, c.shift_y = shift
    o = link(bpy.data.objects.new("c", c)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o; return o


def setup(w=2560, h=1440, spp=96, exposure=0., look="AgX - Medium High Contrast", bounces=6):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles
    c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    try: c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"
    except Exception: pass
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 12
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.blur_glossy = 1.; c.use_light_tree = True
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100
    s.view_settings.view_transform = "AgX"; s.view_settings.look = look; s.view_settings.exposure = exposure
    s.render.use_persistent_data = True


def render(path):
    s = bpy.context.scene; s.render.image_settings.file_format = "PNG"; s.render.filepath = path; bpy.ops.render.render(write_still=True)
