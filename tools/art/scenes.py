"""The story locations. usage: python3 scenes.py <scene> <width> <spp> <outdir> [draft]"""
from scenes_util import *
from scenes_util import wcv, np, sin, cos

from places import *
from places import PLACES

# ================================================================ hiding things
def idpass(path, w, statics=True):
    sc = bpy.context.scene; vl = bpy.context.view_layer; keep = [(o, o.hide_render) for o in bpy.data.objects]
    m = bpy.data.materials.get("IDM")
    if not m: b = NB("IDM"); e = b.n("Emission", Color=b.n("ObjectInfo").outputs["Color"], Strength=1.); b.t.links.new(e.outputs[0], b.out.inputs[0]); m = b.m
    ids = {}
    for i, h in enumerate(S.hid):
        for o in h["g"].meshes(): ids[o.name] = i + 1
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.hide_render = True
        if o.type != "MESH": continue
        k = ids.get(o.name, 0); o.color = ((k % 16) / 15, (k // 16) / 15, 1. if k else 0, 1)
        if k == 0 and (not statics or o in SEE): o.hide_render = True
    vl.material_override = m; c = sc.cycles; old = (c.samples, c.use_denoising, c.use_adaptive_sampling, sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure, sc.render.resolution_x, sc.render.resolution_y, c.pixel_filter_type, sc.world.node_tree.nodes["Background"].inputs[1].default_value)
    c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; sc.view_settings.look = "None"; sc.view_settings.view_transform = "Raw"; sc.view_settings.exposure = 0; sc.render.resolution_x = w; sc.render.resolution_y = w * 9 // 16; c.pixel_filter_type = "BOX"; c.filter_width = .01; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0; sc.render.dither_intensity = 0
    render(path)
    vl.material_override = None; c.samples, c.use_denoising, c.use_adaptive_sampling = old[:3]; sc.view_settings.view_transform = old[3]; sc.view_settings.look = old[4]; sc.view_settings.exposure = old[5]; sc.render.resolution_x, sc.render.resolution_y = old[6:8]; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.5; sc.world.node_tree.nodes["Background"].inputs[1].default_value = old[9]
    for o, h in keep: o.hide_render = h
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB")).astype(int); ids_ = np.where(a[..., 2] > 200, np.rint(a[..., 0] / 17).astype(int) + 16 * np.rint(a[..., 1] / 17).astype(int), 0); Image.fromarray(ids_.astype(np.uint8)).save(path); return ids_

def hide(h):
    """find h a new spot"""
    nm = h["name"]; info = items.REG[nm]; tot = [s for s in S.surf if s["w"] > 0]
    for t in range(400):
        s = R.choices(tot, [q["w"] for q in tot])[0]; sc = S.scale * u(.88, 1.1)
        if s["k"] == "wall":
            if not info["wall"]: continue
            g = h["up"]; k = g.scale * sc; W, HH = g.size.x * k, g.size.z * k
            if s["x1"] - s["x0"] < W or s["z1"] - s["z0"] < HH * .9: continue
            x, z = u(s["x0"] + W / 2, s["x1"] - W / 2), u(s["z0"], max(s["z0"], s["z1"] - HH)); r = max(W, HH) * .5
            if not all(abs(y - s["y"]) > .3 or math.hypot(x - a, z + HH / 2 - b) > (r + q) * .95 for a, b, y, q in S.wobst): continue
            loc = (x, s["y"] - g.size.y * k / 2 - .004, z); tilt = u(-.25, .25); g2 = g; rot = (0, tilt, 0); ob = ("w", (x, z + HH / 2, s["y"], r))
        else:
            g = h["ly"] if (h["ly"] and R.random() < .6) else h["up"]; k = g.scale * sc; r = max(g.size.x, g.size.y) * k / 2; mn = min(g.size.x, g.size.y) * k / 2
            if g.size.z * k > s["hmax"] or s["y1"] - s["y0"] < mn * 1.6 or s["x1"] - s["x0"] < 2 * r: continue
            x, y = u(s["x0"] + r, s["x1"] - r), u(s["y0"] + mn * .8, max(s["y0"] + mn * .8, s["y1"] - mn * .8)); rr = (r + mn) / 2
            if not free(x, y, s["z"], rr, .84): continue
            z = s["z"] + (S.g(x, y) - s["z"] - .008 if hasattr(S, "g") and s["z"] == .06 else 0); loc = (x, y, z + .001); rot = (0, 0, u(-.7, .7) if s["y1"] - s["y0"] > .25 else u(-.25, .25)); g2 = g; ob = ("t", (x, y, s["z"], rr))
        cam = bpy.context.scene.camera; cc = wcv(bpy.context.scene, cam, Vector(loc) + Vector((0, 0, g2.size.z * k / 2)))
        if not (.035 < cc.x < .965 and .05 < cc.y < .95): continue
        for q in (h["up"], h["ly"]):
            if q: q.root.location = (0, 0, -50)
        g2.root.location = loc; g2.root.rotation_euler = rot; g2.root.scale = (k,) * 3; h["g"] = g2; h["ob"] = ob; (S.wobst if ob[0] == "w" else S.obst).append(ob[1]); return True
    return False
def unhide(h):
    if h.get("ob"): (S.wobst if h["ob"][0] == "w" else S.obst).remove(h["ob"][1]); h["ob"] = None

def main():
    name = sys.argv[1]; W = int(sys.argv[2]); spp = int(sys.argv[3]); out = sys.argv[4]; draft = len(sys.argv) > 5; os.makedirs(out, exist_ok=True)
    reset(); fn, names, seed, ex = PLACES[name]; R.seed(seed); setup(W, W * 9 // 16, spp, exposure=ex); props.AVOID.update(names); S.scale = 1.0; fn(); [q.update(w=q["w"] * .55) for q in S.surf if q["k"] == "wall"]; bpy.context.scene.camera.data.lens *= .945; S.wobst = []; t0 = time.time()
    for n in names:
        up = items.build(n); ly = items.build(n, True) if items.REG[n]["lie"] else None; h = dict(name=n, up=up, ly=ly, g=up); S.hid.append(h)
        if not hide(h): print("no room", n)
    for it in range(30):
        a = idpass("/tmp/id_%s.png" % name, 1280); f = idpass("/tmp/idf_%s.png" % name, 1280, False); bad = []
        for i, h in enumerate(S.hid):
            v = (a == i + 1).sum(); w = max(1, (f == i + 1).sum()); need = 150
            h["vis"] = v / w; h["px"] = int(v)
            ys, xs = np.nonzero(a == i + 1)
            edge = len(xs) and (xs.min() < 8 or xs.max() > 1271 or ys.min() < 8 or ys.max() > 711 - 8)
            if v < need or v / w < .42 or edge: bad.append(h)
        print("pass", it, "to move:", [(h["name"], h["px"], round(h["vis"], 2)) for h in bad], flush=True)
        if not bad: break
        for h in bad: unhide(h)
        for h in bad: hide(h)
    good = [h for h in S.hid if h not in bad]
    [print('LEFT OUT', h['name']) for h in bad]; print("scene ready", round(time.time() - t0), "s; objects", len(bpy.data.objects))
    ids = idpass(out + "/%s_id.png" % name, W); meta = []
    for i, h in enumerate(S.hid):
        ys, xs = np.nonzero(ids == i + 1)
        if h in good and len(xs): meta.append(dict(id=i + 1, name=h["name"], label=items.REG[h["name"]]["label"], box=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], px=int(len(xs)), vis=round(float(h["vis"]), 2)))
    json.dump(meta, open(out + "/%s.json" % name, "w"), indent=1)
    t = time.time(); render(out + "/%s.png" % name); print("full", round(time.time() - t))
    if draft: return
    for h in S.hid:
        for o in h["g"].meshes(): o.hide_render = True
    t = time.time(); render(out + "/%s_clean.png" % name); print("clean", round(time.time() - t))
main()
