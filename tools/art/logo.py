"""The title in gold and copper letters, with a maple leaf. usage: python3 logo.py <font.ttf> <out.png>"""
import sys; sys.path.insert(0, ".")
from scenes_util import *
from items_fall import leafshape, leafmat
reset(); setup(1600, 640, 64, exposure=1.05); sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
def word(t, size, y, m, d=.05, sp=1.04):
    cu = bpy.data.curves.new("x", "FONT"); cu.body = t; cu.size = size; cu.extrude = d; cu.bevel_depth = size * .014; cu.bevel_resolution = 4; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = sp; cu.font = bpy.data.fonts.load(os.path.abspath(sys.argv[1]), check_existing=True); cu.resolution_u = 24
    from lib import _tomesh
    return at(_tomesh(bpy.data.objects.new("x", cu), m, 30), (0, y, 0))
g_ = gold(rough=.17, tarnish=.22); cu_ = leafmat("#6e1404", "#9a3208")
word("Maple Lane", .5, .04, g_); word("FINDS", .22, -.42, silver(rough=.16, tarnish=.15), sp=1.35)
for s in (-1, 1): [box(.8 - .16 * k, .01, .02, g_, (s * (1.02 - .08 * k), -.38 - .045 * k, 0), .003) for k in range(3)]
# a copper maple leaf over the title, with a gold vein, and little rules either side of it
L = [(x * .36, (y - .5) * .36) for x, y in leafshape("maple")]; extrude([L], .05, cu_, .012, (0, .62, 0))
[tube([(0, .62 - .17, .06), (0, .62 + .14, .06)], .007, g_, smooth=False)] + [tube([(0, .6, .06), (s * .13, .6 + .1 * k, .06)], .005, g_, smooth=False) for s in (-1, 1) for k in (.2, 1)]
tube([(0, .62 - .16, .03), (0, .62 - .27, .03)], .012, cu_, smooth=False)
for s in (-1, 1): [box(.62 - .15 * k, .009, .02, g_, (s * (.66 - .05 * k), .6 + .04 * (k - 1), 0), .003) for k in range(3)]
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 4.; o = link(bpy.data.objects.new("c", c)); o.location = (0, -.5, 10); o.rotation_euler = (Vector((0, .17, 0)) - Vector((0, -.5, 10))).to_track_quat("-Z", "Y").to_euler(); sc.camera = o
area((-1.5, 2., 3), (0, 0, 0), 1.4, 170, "#ffe6c0"); area((2.5, -1.5, 2.5), (0, 0, 0), 1.2, 60, "#ffc090"); area((0, 1.2, 4), (0, 0, 0), .5, 40, "#ffffff"); world("#8a7a68", .5); render(os.path.abspath(sys.argv[2]))
# one glyph of the font leaves a hairline spur under the M: wipe it
from PIL import Image; import numpy as np
a = np.asarray(Image.open(os.path.abspath(sys.argv[2]))).copy(); a[437:505, 290:370, 3] = 0; Image.fromarray(a).save(os.path.abspath(sys.argv[2]))
