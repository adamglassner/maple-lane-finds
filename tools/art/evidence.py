"""Close-up portraits of objects for story pages, achievements and buttons. usage: python3 evidence.py <out folder> [name ...]"""
import sys; sys.path.insert(0, ".")
from items import *
from items import REG
OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True); names = sys.argv[2:] or "ledger pocketknife slate recipe_tin thimble blue_ribbon skeleton_key gold_apple owl pincushion school_bell sunflower candy_pail corn_cob lantern acorn maple_leaf".split()
for n in names:
    reset(); setup(512, 512, 40, exposure=1.); sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    g = build(n); k = 1 / max(g.size); g.root.scale = (k,) * 3; g.root.rotation_euler = (0, {"pocketknife": .5, "skeleton_key": .7, "corn_cob": .8, "school_bell": 0}.get(n, 0), {"ledger": .15, "slate": .1, "maple_leaf": 0, "blue_ribbon": 0}.get(n, .25)); bpy.context.view_layer.update()
    vs = [o.matrix_world @ Vector(c) for o in g.meshes() for c in o.bound_box]; c = Vector([(min(v[i] for v in vs) + max(v[i] for v in vs)) / 2 for i in range(3)]); h = c.z
    area((-1.6, -2, h + 1.9), c, 1.1, 110, "#ffe0b8"); area((2, -1, h + .7), c, 1., 34, "#a9c4ff"); area((0, 1.6, h + 2), c, .8, 50, "#fff0dc"); world("#8c94a4", .6)
    camera((c.x, c.y - 5, h + 1.1), c, 36 * 5.1 / 1.2); render(OUTD + "/ev_%s.png" % n)
