"""The eight story locations of Maple Lane Finds. Each builds a diorama: back wall at y=0, floor toward the camera."""
from scenes_util import *
from scenes_util import np, sin, cos
from props_fall import *
import props_fall as pf

WARM = "#fff0d8"
def tin_(): return tin()
def jug_(): import items; return deco("cider_jug")()


def crate_(w=.5, d=.34, h=.3, kinds=("red",), label=None):
    def mk():
        g = crate_apples(w, d, h, kinds, label); return g, max(w, d) / 2
    return mk


# ================================================================ 1. the cider mill, morning
def mill():
    bw = wood("#6b4630", "Z", .8, worn=.45, vary=.5); bh = wood("#5a3a26", "X", .8, worn=.4); dk = wood("#3a2416", "Z", .7)
    planks_wall(7.8, 4.0, .02, bw, .21, gap=.006, d=.03); [box(7.8, .06, .14, bh, (0, -.02, z), .01) for z in (.0, 2.95)]
    floor(7.6, 3.8, wood("#6a4a30", "X", .7, worn=.45), .2)
    for x in (-2.55, 2.55): box(.18, .2, 4.0, dk, (x, -.1, 0), .01)
    box(7.8, .22, .2, dk, (0, -.1, 2.75), .01); [box(.16, 3.6, .2, dk, (x, -1.7, 3.35), .01) for x in (-3.2, -1.1, 1.1, 3.2)]
    window(1.0, 1.05, (-1.55, -.02, 1.25), wood("#4a3020", "Z", .6, worn=.4), "vista.png", 2.4, (2, 3), snowy=False, crop=(.6, .8, .1, .1))
    # the press: two posts, a beam, a great wooden screw and a slatted basket over the tray
    px = -.15; pw = wood("#5a3a22", "Z", .55, worn=.35); pwx = wood("#5a3a22", "X", .55, worn=.35); ir = iron(rough=.55)
    box(1.6, .7, .14, pwx, (px, -.85, 0), .02); [box(.18, .18, 2.0, pw, (px + s * .66, -.85, .14), .02) for s in (-1, 1)]; box(1.7, .26, .26, pwx, (px, -.85, 2.0), .02)
    tube([(px, -.85, 2.0), (px, -.85, 1.1)], .06, wood("#7a5232", "Z", .5), smooth=False); [ring(.075, .012, wood("#6a4428", "Z", .5), (px, -.85, 1.12 + .06 * i)) for i in range(14)]
    box(1.1, .1, .06, wood("#7a5232", "X", .5), (px, -.85, 1.12), .01); box(1.0, .9, .1, wood("#6a4a2e", "X", .6, worn=.4), (px, -.85, .55), .02)
    lathe([(0, 0), (.36, 0), (.36, .42), (0, .42)], wood("#8a6438", "Z", .6), 20, 0, (px, -.85, .65), flute=20, fdepth=.04); [ring(.37, .012, ir, (px, -.85, .7 + .3 * i)) for i in range(2)]
    tube([(px - .95, -.85, 1.45), (px - .66, -.85, 1.42), (px + .66, -.85, 1.42), (px + .95, -.85, 1.45)], .03, wood("#8a6438", "X", .4)); S.obst.append((px, -.85, 0, .9))
    box(.2, .18, .4, wood("#7a5232", "Z", .6), (px + .45, -1.35, 0), .01); put(barrel(.2, .48), px + .5, -1.4, .0)
    # shelves of jars and jugs, coat on its peg, dried corn and a lantern
    for z in (1.5, 1.92): shelf(.75, 2.35, -.28, -.02, z, wood("#7a5232", "X", .6, worn=.3), .035)
    fill(.77, 2.33, -.26, -.04, 1.5, [jar, jar, tin, lambda: (lambda g: (g, .07))(Group(*pf.apple_body("#b81e1a", "#d84a22", r=.04), name="ap")), jar, bottle], 10, .3); fill(.77, 2.33, -.26, -.04, 1.92, [jar, tin, jar, bottle, lambda: bookstack(2)[:2]], 9, .3)
    cyl(.02, .1, dk, (1.6, -.05, 1.38), (H, 0, 0)); frame(.42, .56, "poster_fair.png", (1.62, -.02, .62), "#4a3020", gilt=False, fw=.02)
    for x in (-2.25, -.9, 2.25): [stalk(.55, (x + .04 * i, -.06, 2.42), random.Random(i), 0.) for i in range(-2, 3)]
    hanging_lantern((.95, -.6, 2.72), 1.6, .4)
    # workbench at the right
    bz = .88; box(1.5, .62, .06, wood("#7a5232", "X", .5, worn=.4), (1.75, -.85, bz - .06), .01); [box(.08, .08, bz - .06, dk, (x, y, 0), .006) for x in (1.08, 2.42) for y in (-.6, -1.1)]; shelf(1.05, 2.45, -1.12, -.58, .3, wood("#6a4428", "X", .6))
    fill(1.03, 2.47, -1.14, -.58, bz, [jar, tin, lambda: crate(.28, .22, .14), lambda: wbasket(.13, .12), lambda: papers_("ledger", 1, .2), bottle], 8, .5)
    # crates of apples and bushels on the floor
    for (x, y, k, lab, yaw) in ((-1.85, -1.25, ("red",), "crate_mac", .1), (-1.25, -1.6, ("pink",), "crate_cort", -.15), (-1.95, -1.95, ("russet",), "crate_russ", .2), (.7, -2.0, ("gold", "red", "russet", "pink"), "crate_gold", -.1)):
        crate_apples(.52, .36, .3, k, lab, (x, y, 0), yaw)
    crate_apples(.52, .36, .3, ("red",), "crate_mac", (-1.85, -1.25, .32), -.05)
    put(sack(.2, .42, "#b79c6c"), 1.4, -1.6, 0, .3); put(barrel(.21, .52), 2.2, -1.65, 0); put(wbasket(.2, .22), -.6, -1.9, 0); pf.apples_in(-.6, -1.9, .16, .3, .3, 14, ("red", "pink"))
    fallen(-2.4, 2.4, -2.3, -1.0, 0, 50, .05)
    top(.8, 2.3, -.26, -.06, 1.5, .8, .3); top(.8, 2.3, -.26, -.06, 1.92, .7, .3); top(1.05, 2.45, -1.1, -.62, bz, 1.6, .35); top(1.1, 2.4, -1.1, -.62, .3, .6, .4)
    top(-2.4, 2.4, -2.3, -1.15, 0, 3., .4); top(px - .5, px + .5, -1.25, -.55, .65, .4, .3); top(-1.75, -1.15, -.13, -.03, 1.2, .2, .2)
    top(-2.1, -1.6, -1.4, -1.1, .62, .4, .3); top(1.9, 2.5, -1.85, -1.45, .52, .3, .3)
    wall(-2.4, -2.1, .3, 2.3, .0, .6); wall(-1.0, .5, 2.1, 2.6, .0, .5); wall(.8, 2.4, 2.1, 2.6, .0, .5); wall(.8, 1.35, .3, 1.4, .0, .4); wall(2.0, 2.4, .3, 1.4, .0, .3)
    area((-1.55, -.1, 1.8), (.3, -1.8, .5), 1.4, 70, "#ffe2b0", 1.2); area((0, -4.5, 3.2), (0, -.4, 1.), 3.2, 40, WARM); area((2.8, -2.5, 2.5), (0, -.8, .6), 1.5, 14, "#b8c8ff"); world("#c8b8a0", .25)
    camera((0, -6.2, 2.25), (0, -.6, 1.05), 34)
MILL = "ledger oil_can wrench hammer horseshoe funnel pulley cowbell thermos tape_measure padlock watch spectacles cider_jug honey_dipper corn_cob gourd acorn pear straw_hat scarf owl squirrel duck_decoy watering_can whistle harmonica rain_boot trowel screwdriver".split()


# ================================================================ 3. the schoolhouse
def schoolhouse():
    cl = paint("#d8d2b8", .6, .08, dirt=.04, chips=0.); wain = wood("#7a5636", "Z", .5, 0.07); tr = wood("#5a3a22", "X", .5)
    box(7.8, .05, 4.0, cl, (0, .03, 0), 0); planks_wall(7.8, 1.0, .0, wain, .13, gap=.004, d=.02); moulding(-3.9, 3.9, -.02, 1.0, tr); box(7.8, .1, .12, tr, (0, -.05, 3.0), .01)
    floor(7.6, 3.8, wood("#8a6440", "X", .6, worn=.35), .16)
    # blackboard with the spelling bee, the stopped clock, the old map
    box(2.2, .04, 1.1, wood("#4a3020", "X", .5), (0, -.01, 1.15), .01); box(2.06, .05, .96, image("chalk.png", .9, .02, age=.1), (0, -.02, 1.22), 0); box(2.2, .14, .05, wood("#4a3020", "X", .5), (0, -.08, 1.12), .008)
    wallclock(.17, (0, -.03, 2.55), "clock_a", "#3a1d10"); frame(.9, .6, "map_farm.png", (-1.75, -.02, 1.55), "#4a3020", gilt=False, fw=.025); flag_ = None
    window(.8, 1.2, (2.15, -.01, 1.15), wood("#efe6d2", "Z", .4), "vista.png", 2.2, (2, 4), snowy=False, crop=(.5, .8, .3, .1))
    # the seed cabinet: thirty-six drawers
    cx = -1.75; box(.9, .36, 1.0, wood("#6a4428", "Z", .5, 0.07), (cx, -.2, 0), .01); box(.94, .38, .03, wood("#5a3a22", "X", .5), (cx, -.2, 1.0), .006)
    for i in range(6):
        for j in range(6):
            x = cx - .375 + i * .15; z = .1 + j * .14; box(.14, .02, .13, wood("#8a5a34", "X", .5, 0.1), (x, -.39, z), .006); cyl(.012, .02, brass(), (x, -.41, z + .065), (H, 0, 0))
    # teacher's desk, stove and the rows of children's desks
    tx = -.95; box(1.3, .7, .05, wood("#6a4428", "X", .5, 0.07), (tx, -1.0, .76), .01); box(1.25, .66, .72, wood("#5a3a22", "Z", .5, 0.07), (tx, -1.0, .04), .01); S.obst.append((tx, -1.0, 0, .7))
    put((lambda g: (g, .07))(Group(*pf.apple_body("#b81e1a", "#d84a22", r=.045), name="ap")), tx + .45, -.85, .81)
    sx = 1.75; ir = iron(rough=.5); lathe([(0, 0), (.24, 0), (.26, .2), (.3, .5), (.26, .82), (.18, .9), (0, .92)], ir, 40, 3, (sx, -.6, .12)); [box(.05, .05, .14, ir, (sx + a * .16, -.6 + b * .16, 0)) for a in (-1, 1) for b in (-1, 1)]; cyl(.07, 2.1, ir, (sx, -.6, 1.0)); box(.16, .02, .12, ember(), (sx, -.9, .3), .01); point((sx, -1.0, .35), 6, "#ff8a30", .1); S.obst.append((sx, -.6, 0, .35))
    def desk(x, y, k=.8):
        w = wood("#8a5a34", "X", .45, 0.1); box(.7 * k, .46 * k, .04, w, (x, y, .66 * k), .008, (.12, 0, 0)); box(.7 * k, .44 * k, .14 * k, wood("#6a4428", "X", .5), (x, y, .52 * k), .008); [box(.04, .04, .52 * k, ir, (x + a * .3 * k, y + b * .18 * k, 0), .004) for a in (-1, 1) for b in (-1, 1)]
        box(.6 * k, .3 * k, .04, w, (x, y - .45 * k, .4 * k), .006); box(.6 * k, .04, .36 * k, w, (x, y - .62 * k, .42 * k), .006); S.obst.append((x, y, 0, .42 * k)); top(x - .3 * k, x + .3 * k, y - .18 * k, y + .18 * k, .7 * k, .7, .25); top(x - .28 * k, x + .28 * k, y - .58 * k, y - .32 * k, .44 * k, .25, .25)
    for i, x in enumerate((-1.6, -.4, .8)): desk(x, -1.95)
    put(crate(.4, .3, .22), 2.3, -1.7, 0, .2); put(wbasket(.18, .18), 1.6, -1.55, 0)
    bookcase(.85, 1.55, -.02, (1.1, 1.45, 1.8), wood("#6a4428", "X", .5), .28, 2.1, .6)
    put(deco("globe")() if "globe" not in props.AVOID else vase(), -.3, -.85, .81) if False else None
    fallen(-2.4, 2.4, -2.6, -1.3, 0, 18, .05)
    top(tx - .6, tx + .6, -1.3, -.72, .81, 1.6, .3); top(cx - .44, cx + .44, -.36, -.06, 1.03, .8, .4); top(-.9, .9, -.15, -.02, 1.17, .4, .12); top(1.8, 2.5, -.12, -.05, 1.08, .2, .2)
    top(-2.4, 2.4, -2.8, -2.25, 0, 1.8, .4); top(-2.4, 2.4, -1.5, -1.2, 0, 1.0, .4); top(1.2, 2.4, -1.0, -.4, 0, .5, .4)
    wall(-2.3, -1.2, 1.1, 1.5, -.004, .3); wall(-1.1, 1.1, 2.3, 2.9, -.004, .4); wall(-2.4, -2.2, 1.1, 2.4, -.004, .3); wall(-1.2, -.8, 1.1, 2.3, -.004, .3); wall(.8, 1.7, 2.2, 2.8, -.004, .4)
    area((2.15, -.3, 1.8), (-.4, -1.9, .5), 1.3, 60, "#ffecc8", 1.2); area((-.4, -4.4, 3.1), (0, -.4, 1.), 3.2, 44, WARM); world("#b8c0c8", .28); camera((0, -6.0, 2.15), (0, -.6, 1.08), 34)
SCHOOL = "slate school_bell abacus pencil lunch_pail inkwell fountain_pen globe compass magnifier spectacles apple paper_plane paper_crane yoyo marble spinning_top chess_knight die domino playing_card kite harmonica whistle button scissors paintbrush acorn pinecone maple_leaf owl metronome hourglass".split()


# ================================================================ 4. the pie shop
def pieshop():
    box(7.8, .05, 4.0, brick("#e4d8c4", "#a8a294", .8), (0, .03, 0), 0); box(7.8, .1, .14, wood("#5a3a22", "X", .5), (0, -.05, 2.95), .01); floor(7.6, 3.8, image("checker.png", .25, .03, coat=.3, repeat=(1, 1), age=.2), .48)
    w = wood("#8a5a34", "X", .4, 0.07); tl = paint("#2f5a3e", .35, coat=.4)
    for z in (1.42, 1.8): shelf(-2.35, -.55, -.26, 0, z, w, .03); shelf(.75, 2.35, -.26, 0, z, w, .03)
    for x in (-2.25, -1.45, -.65, .85, 1.55, 2.25): [tube([(x, -.02, z - .18), (x, -.2, z - .03)], .009, iron(), smooth=False) for z in (1.42, 1.8)]
    def pietin(): return Group(lathe([(0, 0), (.1, 0), (.125, .03), (.13, .035), (.115, .03), (0, .008)], silver(rough=.35), 40), name="tin"), .13
    def bowl(): c = R.choice(("#2f5a3e", "#c8641e", "#e9e2d2", "#8a1f1a")); return Group(lathe([(0, 0), (.05, 0), (.06, .01), (.12, .1), (.125, .1), (.112, .1), (.05, .014), (0, .012)], ceramic(c), 56, 3), name="bowl"), .125
    def pie_(): g = Group(*pie(.12), name="pie"); return g, .13
    fill(-2.33, -.57, -.24, -.03, 1.42, [jar, jar, tin, pietin], 12, .3); fill(-2.33, -.57, -.24, -.03, 1.8, [tin, jar, bowl, pietin], 11, .3); fill(.77, 2.33, -.24, -.03, 1.42, [pie_, jar, tin, pie_], 9, .4); fill(.77, 2.33, -.24, -.03, 1.8, [tin, jar, bowl, pietin], 10, .3)
    frame(.5, .7, "poster_fair.png", (.1, -.02, 1.35), "#5a3318", gilt=False, fw=.025); sign("ABBOTT'S PIES", .2, (.1, -.03, 2.3), paint("#8a1f1a", .35), .02)
    # oven and range
    ox = 1.6; cr = paint("#efe6d2", .3, coat=.6); box(1.35, .66, .9, cr, (ox, -.34, 0), .02); box(1.4, .7, .04, iron(rough=.35), (ox, -.34, .9), .01); [box(.56, .03, .5, paint("#e4dac4", .3, coat=.6), (ox + s * .32, -.675, .2), .02) for s in (-1, 1)]; [box(.36, .02, .26, ember(), (ox + s * .32, -.688, .33), .01) for s in (-1, 1)]; [tube([(ox + s * .32 - .2, -.7, .64), (ox + s * .32 - .2, -.74, .64), (ox + s * .32 + .2, -.74, .64), (ox + s * .32 + .2, -.7, .64)], .012, silver(), smooth=False) for s in (-1, 1)]; [ring(.1, .008, iron(), (ox + x, -.32, .945)) for x in (-.4, 0, .4)]; S.obst.append((ox, -.4, 0, .75))
    # the counter, lined with pies
    tz = .9; tx0, tx1 = -2.05, .8; box(tx1 - tx0, .8, .06, stone("#d8d0c0", .5, False), ((tx0 + tx1) / 2, -.62, tz - .06), .012); box(tx1 - tx0 - .12, .66, tz - .07, tl, ((tx0 + tx1) / 2, -.6, .01), .01); [box(.38, .02, .3, paint("#3a6a4a", .35, coat=.4), (tx0 + .3 + i * .43, -.94, z), .012) for i in range(6) for z in (.1, .46)]
    for x, y in ((-1.75, -.5), (-1.3, -.42), (-.85, -.52), (-.35, -.44), (.15, -.5), (.55, -.44)): pie(.13, (x, y, tz))
    put(bowl(), -1.6, -.85, tz); fill(tx0 + .05, tx1 - .05, -.99, -.7, tz, [pietin, bowl, jar, lambda: wbasket(.12, .11)], 6, .4); ball(.2, paint("#efe8da", .95, .4), (-1.0, -.85, tz), (1, .7, .02))
    for x in (-2.2, 2.3): pumpkin(.16, (x, -1.35, 0), .3)
    pumpkin(.12, (1.05, -.65, 0), -.2); crate_apples(.5, .34, .28, ("red", "gold"), "crate_mac", (-2.05, -1.9, 0), .2); put(sack(.2, .44, "#cfc3a4"), 1.3, -1.6, 0, .2); stool(.95, -1.3, .5, "#8a1f1a")
    put(barrel(.19, .48), 2.15, -1.95, 0)
    for p0, p1 in (((-2.7, -.35, 2.66), (0, -.4, 2.66)), ((0, -.4, 2.66), (2.7, -.35, 2.66))): bunting(p0, p1, 17, .12, .13, ("#a8281e", "#d8862a", "#e3b02f", "#5a7a2a", "#7a4a22"))
    pendant(-1.8, -1., 2.38, "#2f5a3e", 17); pendant(1.75, -1., 2.38, "#2f5a3e", 17); fallen(-2.3, 2.3, -2.4, -1.1, 0, 26, .05)
    top(tx0 + .05, tx1 - .05, -1.0, -.68, tz, 3.2, .32); top(-1.9, 1.9, -2.3, -1.15, 0, 2.4, .4); [top(a + .04, b - .04, -.25, -.06, z, .55, .28) for a, b in ((-2.35, -.6), (.8, 2.35)) for z in (1.42, 1.8)]; top(ox - .6, ox + .6, -.66, -.5, .945, .5, .3)
    wall(.82, 2.2, 2.05, 2.5, -.004, .5); wall(-.5, .6, 1.0, 1.3, -.004, .3); wall(-2.3, -.6, 2.05, 2.5, -.004, .4)
    area((-.4, -4.3, 3.2), (0, 0, 1), 3, 50, WARM); area((3.2, -2.4, 2.4), (0, -.5, .8), 1.2, 14, "#c8d8ff"); world("#b8b0a0", .28); camera((0, -5.9, 2.2), (0, -.5, 1.12), 34)
PIESHOP = "recipe_tin rolling_pin whisk measuring_cup measuring_spoons ladle oven_mitt pepper_mill egg_timer cider_donut cupcake croissant cheese lemon pear egg honey_dipper cinnamon pie_server teacup teapot spoon salt_shaker kettle milk_bottle caramel_apple candy_corn wrapped_candy alarm_clock cookie_cutter".split()


# ================================================================ 5. Clara's sewing room
def sewingroom():
    box(7.8, .05, 4.0, wallmat("wall_cream", 11, 6), (0, .03, 0), 0); w = wood("#6a3a20", "X", .4, 0.1); wz = wood("#5a3018", "Z", .4, 0.1)
    planks_wall(7.8, .9, .0, wood("#5a3a22", "Z", .4, 0.07), .14); moulding(-3.9, 3.9, -.02, .9, w); moulding(-3.9, 3.9, -.03, 2.92, w, .12, .07)
    floor(7.6, 3.8, wood("#6b4426", "X", .5, worn=.2), .14); box(3.8, 2.2, .01, image("rug_red.png", .9, .3, age=.2), (0, -1.5, .002), 0)
    window(1.0, 1.25, (-1.6, -.01, 1.1), wood("#efe6d2", "Z", .4), "vista.png", 2.2, (2, 3), snowy=False, crop=(.6, .8, .25, .1))
    curtain(.55, 1.5, (-2.25, -.06, 1.0), cloth("#a8281e", "#efe2c4", weave=300, stripes=14, axis=0), 6, .03); curtain(.55, 1.5, (-.95, -.06, 1.0), cloth("#a8281e", "#efe2c4", weave=300, stripes=14, axis=0), 6, .03)
    # bolts of fabric on tall shelves
    for z in (.95, 1.35, 1.75, 2.15): shelf(.45, 2.35, -.32, 0, z, w, .03)
    for x in (.45, 2.35): box(.04, .32, 2.25, wz, (x, -.16, 0), .006)
    C = ("#a8281e", "#d8862a", "#e3b02f", "#5a7a2a", "#7a4a22", "#2a3a5a", "#efe2c4", "#c8641e", "#6a2a3a", "#3a5a4a")
    for z in (.95, 1.35, 1.75, 2.15):
        x = .5
        while x < 2.25: t = u(.06, .1); box(t, .28, u(.22, .32), cloth(R.choice(C), weave=400, sheen=.5), (x + t / 2, -.16, z), .01); x += t + .004
    frame(.6, .8, "quilt_b.png", (-.1, -.02, 1.45), "#5a3018", gilt=False, fw=.03)
    wallclock(.14, (-.1, -.03, 2.55), "clock2", "#4a2312")
    # the quilting frame with Clara's quilt, and her chair
    qz = .7; box(2.2, 1.0, .02, image("quilt_a.png", .9, .3, age=.15), (-.45, -1.05, qz), .004)
    for s in (-1, 1): box(2.5, .08, .08, w, (-.45, -1.05 + s * .55, qz - .04), .01); [box(.06, .06, qz - .04, wz, (-.45 + a * 1.2, -1.05 + s * .55, 0), .005) for a in (-1, 1)]
    S.obst.append((-.45, -1.05, 0, 1.0))
    armchair((1.55, -1.25, 0), -.4, "#5a2a3a")
    # sewing table with a treadle machine
    tx = 1.75; box(.9, .5, .04, w, (tx, -.55, .74), .008); [box(.04, .04, .74, iron(), (tx + a * .4, -.55 + b * .2, 0), .004) for a in (-1, 1) for b in (-1, 1)]; ring(.18, .015, iron(), (tx, -.55, .3), (0, H, 0))
    k = gloss("#141414"); box(.5, .2, .06, k, (tx, -.55, .78), .02); box(.08, .18, .3, k, (tx + .2, -.55, .84), .02); box(.4, .14, .08, k, (tx, -.55, 1.08), .03); box(.06, .1, .14, k, (tx - .18, -.55, .94), .01); cyl(.06, .03, silver(), (tx + .27, -.55, 1.06), (0, H, 0))
    put(wbasket(.2, .18), -2.2, -1.6, 0); put(wbasket(.16, .14), .65, -1.85, 0, .4); put(crate(.4, .3, .22, "#8a6a44"), 2.3, -1.95, 0, .3)
    blanket(.8, .6, .12, (1.55, -1.25, .42), cloth("#d8862a", "#a8281e", weave=300, stripes=8, axis=1), 3)
    plant(.24); bpy.context.scene.collection.objects[-1]; put(lamp_oil(.34, True, 2.5), -.95, -.85, .74) if False else None
    put(lamp_oil(.34, True, 2.5), tx - .3, -.5, .78)
    for i, c in enumerate(("#a8281e", "#d8862a", "#5a7a2a")): pumpkin(.1 - .015 * i, (-2.45 + .2 * i, -.45, 1.04 if False else 0), .3 * i)
    top(.5, 2.3, -.3, -.04, .95, .7, .35); top(.5, 2.3, -.3, -.04, 1.35, .7, .35); top(.5, 2.3, -.3, -.04, 1.75, .6, .35); top(-1.5, .6, -1.5, -.6, qz + .02, 2.6, .3); top(tx - .42, tx + .42, -.78, -.34, .78, .7, .3)
    top(-2.4, 2.4, -2.4, -1.65, 0, 2.2, .4); top(-2.1, -1.1, -.13, -.05, 1.12, .3, .2); top(1.25, 1.85, -1.5, -1.0, .52, .5, .3)
    wall(-.5, .3, 1.05, 2.3, -.004, .4); wall(-2.4, -2.2, .95, 2.4, -.004, .2); wall(-.85, -.6, .95, 2.4, -.004, .2); wall(-2.4, .3, 2.45, 2.9, -.004, .3)
    area((-1.6, -.3, 1.8), (.4, -1.8, .4), 1.4, 64, "#ffe6c0", 1.2); area((.4, -4.3, 3.2), (0, -.4, 1.), 3.2, 40, WARM); world("#c0b0a8", .26); camera((0, -5.9, 2.15), (0, -.55, 1.05), 34)
SEWING = "thimble thread scissors button pincushion yarn_ball knit_hat scarf mitten spectacles magnifier locket ring music_box teacup hand_mirror comb pearls fan umbrella cane wristwatch butterfly photograph letter candlestick hourglass owl corn_doll teddy perfume".split()



# ================================================================ outdoor helpers
def sky_back(tex, power=1.1, z0=-1.2, h=10, y=9., w=26, crop=(1, 1, 0, 0)): return backdrop(0, y, z0, w, h, tex, power, crop)
def ground(mat, y0=8.5, y1=-4.5, w=22): box(w, y0 - y1, .02, mat, (0, (y0 + y1) / 2, -.02), 0)
def sun(rot, energy, c): w = bpy.data.lights.new("sun", "SUN"); w.energy = energy; w.angle = .04; w.color = hx(c); o = link(bpy.data.objects.new("sun", w)); o.rotation_euler = rot; return o
def gourd_(): import items; g = items.build("gourd", R.random() < .5); g.root.scale = (g.scale * u(.8, 1.1),) * 3; return g, .08


# ================================================================ 2. the farm stand, a bright October morning
def farmstand():
    sky_back("vista.png", 1.15, crop=(.75, .6, .12, .38)); ground(dirt(.6, "#7a5a3a")); box(22, 5, .02, grass(.5), (0, 5.2, -.01), 0)
    fallen(-3.4, 3.4, -2.6, 1.5, 0, 260, .06)
    # the stand: posts, a shingled roof, a low back wall and stepped tables
    w = wood("#8a6a48", "Z", .8, worn=.5); wx = wood("#8a6a48", "X", .8, worn=.5); rf = paint("#5a3a2a", .7, .4)
    for x in (-1.75, 1.75): [box(.12, .12, 2.4, w, (x, y, 0), .01) for y in (-.2, .7)]
    box(3.8, 1.3, .06, rf, (0, .25, 2.45), .01, (-.22, 0, 0)); [box(3.84, .02, .04, paint("#4a2e22", .7), (0, .25 - .55 + .11 * i, 2.45 + .12 * (5 - i) * .22), .004, (-.22, 0, 0)) for i in range(11)]
    box(3.4, .26, .5, wood("#6a4a30", "X", .7, worn=.4), (0, -.42, 2.12), .01); box(3.2, .3, .38, image("sign_stand.png", .8, age=.3), (0, -.45, 2.18), 0)
    planks_wall(3.4, 1.0, .72, wood("#7a5a3a", "Z", .8, worn=.4), .16, x0=-1.7)
    for z, y in ((.62, -.05), (.9, .35)): box(3.4, .5, .04, wx, (0, y, z), .01); [box(.06, .06, z, w, (x, y, 0)) for x in (-1.6, 0, 1.6)]
    for x in (-1.15, -.35, .45, 1.2): crate_apples(.5, .34, .2, (R.choice(("red", "pink", "gold", "russet")),), R.choice(("crate_mac", "crate_cort", "crate_russ")), (x, .35, .94), u(-.1, .1))
    fill(-1.6, 1.6, -.28, .18, .66, [gourd_, gourd_, lambda: (Group(*pumpkin_body(1, .7, "#e8a02a", 8), name="pk").place((0, 0, 0), 0, .09), .1), lambda: wbasket(.16, .14)], 14, .8)
    # pumpkins on hay, mums, corn shocks, a wagon wheel of a sign
    for (x, y) in ((-2.6, -.7), (2.55, -.6)): haybale(1.0, .55, .46, (x, y, 0), u(-.15, .15)); haybale(.9, .5, .42, (x + .1, y + .1, .46), u(-.15, .15))
    for x in (-2.9, -2.5, -2.2): pumpkin(u(.12, .17), (x, -.7, .9), u(-.4, .4))
    for x in (2.25, 2.6, 2.9): pumpkin(u(.12, .17), (x, -.6, .86), u(-.4, .4))
    for x, y, r in ((-1.0, -1.35, .24), (-.45, -1.7, .18), (.6, -1.5, .26), (1.3, -1.25, .17), (-2.0, -1.65, .2), (2.1, -1.8, .22), (.05, -2.25, .14), (1.8, -2.4, .16)): pumpkin(r, (x, y, 0), u(-.6, .6))
    for x, y, c in ((-1.95, -.55, "#c8501a"), (-1.6, -.85, "#e3b02f"), (1.95, -.45, "#a8281e"), (1.55, -.9, "#d8862a")): mums((x, y, 0), c, .2)
    for x in (-1.75, 1.75): cornshock(1.7, (x, -.05, 0), int(x * 10))
    box(.6, .04, .8, paint("#2a3430", .8), (2.55, -1.25, .55), .01); [box(.05, .05, .9, w, (2.55 + s * .25, -1.23, 0)) for s in (-1, 1)]; box(.5, .05, .6, image("recipe.png", .9), (2.55, -1.28, .65), 0)
    put(barrel(.2, .5), -2.85, -1.55, 0); put(crate(.42, .3, .24), -2.4, -2.2, 0, .3); put(wbasket(.18, .18), 2.75, -2.15, 0); pf.apples_in(2.75, -2.15, .14, .28, .28, 12, ("red",))
    t = tree(4.6, (-4.0, 1.4, 0), 7, lod=1.2); t = tree(4.0, (4.2, 1.8, 0), 9, lod=1.2); tree(3.2, (-6, 4, 0), 3); tree(3.5, (6.2, 4.5, 0), 5)
    top(-1.6, 1.6, -.28, .16, .66, 2.6, .35); top(-3.1, -2.1, -.9, -.5, .88, .7, .3); top(2.05, 3.05, -.8, -.4, .84, .7, .3); top(-3.2, 3.2, -2.6, -1.0, 0, 3.4, .4)
    top(-2.6, -2.05, -2.35, -2.05, .24, .3, .25); top(-3.05, -2.65, -1.7, -1.4, .5, .3, .3); top(-1.6, 1.6, .2, .5, .92, .8, .25)
    wall(-1.55, 1.55, .9, 1.55, .71, .8); wall(2.3, 2.8, .62, 1.3, -1.28, .3)
    sun((1.0, .1, -.65), 3.6, "#ffe6c0"); area((0, -4.5, 3.5), (0, 0, 1), 4, 30, WARM); world("#a8c0e0", .7); camera((0, -6.0, 1.95), (0, -.4, 1.05), 34)
FARMSTAND = "pocketknife sunflower mushroom acorn pinecone maple_leaf oak_leaf corn_doll birdhouse watering_can seed_packet egg milk_can kite yoyo pinwheel spinning_top teddy umbrella trowel magnifier binoculars compass horseshoe cowbell harmonica butterfly honey_dipper mitten scarf coin".split()


# ================================================================ 6. the Harvest Fair at dusk
def fair():
    sky_back("vista_dusk.png", 1.0, crop=(.75, .55, .12, .42)); ground(dirt(.6, "#6b4a30")); fallen(-3.4, 3.4, -2.6, 1.0, 0, 160, .06)
    for i in range(160): x, y = u(-3.4, 3.4), u(-2.6, 1.5); tube([(x, y, .002), (x + u(-.08, .08), y + u(-.05, .05), .004)], .004, cloth("#d8b462", weave=200), smooth=False, bres=1)
    # booths with striped awnings
    def booth(x, c, title, goods):
        w = wood("#8a6a48", "Z", .7, worn=.4); [box(.1, .1, 2.2, w, (x + a * .95, y, 0), .01) for a in (-1, 1) for y in (-.2, .5)]
        for i in range(10):
            col = c if i % 2 == 0 else "#f0e6d4"; box(.2, 1.0, .02, cloth(col, weave=700), (x - .9 + i * .2, -.05, 2.25), 0, (.35, 0, 0)); lathe([(0, 0), (.1, 0)], cloth(col, weave=700), 12, 0, (x - .9 + i * .2, -.52, 2.07), (H, 0, 0), s=(1, .6, 1))
        box(2.0, .5, .05, wood("#6a4a30", "X", .7), (x, -.1, .86), .01); box(1.9, .45, .86, cloth(c, "#f0e6d4", weave=300, stripes=10, axis=0), (x, -.1, 0), .01); box(1.7, .06, .3, image(title + ".png", .8), (x, -.5, 2.3), 0, (.35, 0, 0))
        fill(x - .9, x + .9, -.32, .12, .91, goods, 9, .6); top(x - .9, x + .9, -.33, .1, .91, 1.4, .3); S.obst.append((x, -.1, 0, 1.0))
    def pie_(): return Group(*pie(.11), name="pie"), .12
    booth(-2.05, "#a8281e", "sign_pies", [pie_, pie_, lambda: (Group(*pf.apple_body("#b81e1a", "#d84a22", r=.045), name="ap"), .06), jar])
    booth(2.05, "#1f3f8a", "sign_fair", [lambda: wbasket(.13, .12), jar, tin, lambda: (Group(*pumpkin_body(1, .7, "#e07414", 10), name="pk").place((0, 0, 0), 0, .1), .11)])
    # the jack-o'-lantern contest on a long table, every one smiling
    tw = wood("#7a5a3a", "X", .7); box(2.0, .6, .05, tw, (0, -.35, .74), .01); box(2.02, .62, .01, cloth("#f0e6d4", "#a8281e", weave=300, stripes=20, axis=0), (0, -.35, .79), 0); [box(.06, .06, .74, tw, (a * .9, -.35 + b * .25, 0)) for a in (-1, 1) for b in (-1, 1)]
    for i, x in enumerate((-.75, -.25, .25, .75)): jack(u(.14, .18), (x, -.3, .8), u(-.15, .15), FACES[i % 4], 1.3)
    S.obst.append((0, -.35, 0, 1.0)); box(1.4, .04, .3, image("poster_lantern.png", .8), (0, .05, 1.35), 0)
    for x, y in ((-1.1, -1.4), (1.15, -1.3), (-.2, -1.95)): haybale(.9, .5, .44, (x, y, 0), u(-.2, .2))
    for x, y in ((-1.3, -1.4), (-.9, -1.45), (1.05, -1.3)): pumpkin(u(.12, .16), (x, y, .44), u(-.5, .5))
    for x, y, r in ((-2.9, -1.4, .26), (-2.5, -1.9, .18), (2.8, -1.7, .24), (2.4, -2.2, .16), (.6, -2.4, .14)): pumpkin(r, (x, y, 0), u(-.6, .6))
    for x, y in ((-3.0, -.6), (3.0, -.5)): jack(.2, (x, y, 0), u(-.2, .2), None, 1.6)
    mums((1.7, -1.05, 0), "#c8501a", .2); mums((-1.75, -1.05, 0), "#e3b02f", .2)
    # string lights over everything
    festoon((-3.6, -1.2, 2.9), (0, -1.4, 3.0), 18, .25, 30, .02, ("#ffc873", "#ffb050"), 3); festoon((0, -1.4, 3.0), (3.6, -1.2, 2.9), 18, .25, 30, .02, ("#ffc873", "#ffb050"), 3)
    tree(4.2, (-4.4, 1.6, 0), 11, lod=1.1); tree(4.4, (4.5, 1.8, 0), 12, lod=1.1)
    top(-.95, .95, -.62, -.08, .8, 1.4, .3); top(-3.2, 3.2, -2.6, -.9, 0, 3.2, .4)
    for x, y in ((-1.1, -1.4), (1.15, -1.3), (-.2, -1.95)): top(x - .4, x + .4, y - .2, y + .2, .46, .5, .25)
    wall(-.65, .65, 1.2, 1.7, .03, .4); wall(-3.0, -1.15, 2.25, 2.55, -.53, .3); wall(1.1, 3.0, 2.25, 2.55, -.53, .3)
    sun((1.35, .1, -.9), 1.2, "#ff9a60"); area((0, -4.5, 3.4), (0, 0, 1), 4, 26, "#ffd8b0"); area((-3, -3, 3), (0, 0, .8), 3, 18, "#8a8ac8"); world("#6a6a98", .45); camera((0, -6.0, 1.95), (0, -.4, 1.05), 34)
FAIR = "blue_ribbon fair_ticket pinwheel kazoo candy_corn caramel_apple wrapped_candy lollipop popcorn pretzel cider_donut balloon_dog kite yoyo teddy trophy medal megaphone cowbell horseshoe straw_hat fox_mask sunflower corn_cob harmonica whistle camera binoculars rubber_duck spinning_top".split()


# ================================================================ 7. the middle of the corn maze, by lantern
def maze():
    sky_back("vista_night.png", .55, crop=(.9, .6, .05, .38)); ground(dirt(.5, "#4a3826")); fallen(-3.4, 3.4, -2.6, 1.0, 0, 140, .06)
    for y, x0, x1, sd in ((1.3, -4.5, 4.5, 1), (1.6, -4.5, 4.5, 2), (1.9, -4.5, 4.5, 3)): cornrow(x0, x1, y, 2.6, .13, sd)
    for k, x in enumerate((-2.9, -3.2, -3.5, 2.9, 3.2, 3.5)):
        rr = random.Random(40 + k); y = -2.4
        while y < 1.2: stalk(2.5 * rr.uniform(.88, 1.06), (x + rr.uniform(-.05, .05), y, 0), rr); y += .17 * rr.uniform(.7, 1.2)
    # the stump with the game on top
    sw = wood("#6a4a30", "Z", .9, f=.6); lathe([(0, 0), (.62, 0), (.58, .1), (.52, .5), (.5, .62), (0, .62)], sw, 48, 3, (0, -.7, 0), flute=14, fdepth=.04); cyl(.5, .02, wood("#a8845a", "X", .5, f=.4), (0, -.7, .62))
    for r in (.12, .24, .36, .46): ring(r, .004, wood("#7a5a3a", "X", .6), (0, -.7, .64))
    S.obst.append((0, -.7, 0, .62))
    scarecrow((-1.75, .4, 0), 1.0, .25)
    for x, y in ((1.7, -.3), (-1.0, -1.9)): haybale(.9, .5, .44, (x, y, 0), u(-.25, .25))
    for x, y in ((2.2, -1.6), (-2.2, -1.2), (1.2, -2.2)): pumpkin(u(.13, .17), (x, y, 0), u(-.5, .5))
    pumpkin(.12, (1.5, -.3, .44)); jack(.15, (1.9, -.35, .44), .2, "smile", 1.2)
    w = wood("#6a5a44", "Z", .8, worn=.5)
    for x, y in ((-1.05, -.2), (1.05, -.1), (2.35, -1.0)): box(.08, .08, 1.5, w, (x, y, 0)); box(.3, .04, .04, w, (x + .12, y, 1.45)); hanging_lantern((x + .25, y, 1.45), 2.2, .12)
    box(.8, .04, .3, wood("#8a6a48", "X", .7, worn=.4), (-.95, -.24, 1.0), .01); sign("THIS WAY", .1, (-.95, -.27, 1.15), paint("#f0e6d4", .5), .01)
    put(wbasket(.18, .16), .9, -1.4, 0, .3); put(crate(.42, .3, .22), -2.1, -2.2, 0, .4)
    top(-.5, .5, -1.15, -.25, .64, 1.4, .3); top(-3.0, 3.0, -2.6, -.9, 0, 3.4, .4); top(1.3, 2.1, -.5, -.1, .46, .5, .25); top(-1.4, -.6, -2.1, -1.7, .46, .5, .25); top(-2.6, 2.6, -.8, .6, 0, 1.4, .4)
    wall(-1.3, -.6, 1.02, 1.18, -.26, .2)
    area((-3, -2, 5), (0, 0, 0), 4, 30, "#6a80c8"); area((0, -4.5, 3.2), (0, 0, 1), 3, 14, "#ffb070"); world("#1a2448", .55); camera((0, -6.0, 1.9), (0, -.4, 1.0), 34)
MAZE = "skeleton_key acorn pinecone oak_leaf maple_leaf mushroom owl squirrel corn_doll scarf mitten knit_hat compass watch whistle flashlight candy_pail wrapped_candy candy_corn fox_mask kite yoyo rain_boot umbrella harmonica magnifier coin button fair_ticket spectacles".split()


# ================================================================ 8. the old orchard on Halloween night
def orchard():
    sky_back("vista_night.png", .6, crop=(.62, .37, 0, .63)); ground(grass(.5)); fallen(-3.4, 3.4, -2.6, 2.0, 0, 300, .06)
    # two crooked old trees, heavy with gold
    bk = wood("#4a3626", "Z", .9, f=.5); gold_ = [p for p in pf.apple_src("gold")]
    for (tx, sd, lean) in ((-1.3, 3, .35), (1.4, 8, -.3)):
        rr = random.Random(sd); base = Vector((tx, .9, 0)); top_ = base + Vector((lean, 0, 1.4))
        tube([tuple(base), tuple(base + Vector((lean * .3, 0, .7))), tuple(top_)], .16, bk, radii=[1.3, 1, .8])
        for i in range(6):
            a = -pi / 2 + rr.uniform(-1.3, 1.3) + (0 if i % 2 else pi); L = rr.uniform(1.0, 1.6); e = top_ + Vector((cos(a) * L, sin(a) * L * .5, rr.uniform(.1, .7)))
            tube([tuple(top_), tuple((top_ + e) / 2 + Vector((0, 0, .25))), tuple(e)], .06, bk, radii=[1, .6, .3])
            for j in range(2):
                o = bpy.data.objects.new("cl", foliage((("#6a7a2a", "#94902a"), ("#8a8a2a", "#b0a03a"), ("#c8901e", "#e0b040")))); link(o); o.location = e + Vector((rr.gauss(0, .25), rr.gauss(0, .15) + .1, rr.gauss(0, .15))); o.scale = (.72, .72, .6); o.rotation_euler = (rr.uniform(0, 6),) * 3
            for j in range(10): [dup(p, tuple(e + Vector((rr.gauss(0, .38), rr.gauss(0, .15) - .32, rr.gauss(0, .2) - .2))), None, .11) for p in gold_]
        S.obst.append((tx, .9, 0, .4))
    # stone wall with jack-o'-lanterns along it
    st = stone("#8a8478", .8, False)
    for i in range(30): x = -3.6 + i * .25; box(u(.22, .3), .4, u(.16, .22), st, (x, 1.7, 0), .04, (0, 0, u(-.1, .1))); box(u(.2, .28), .36, u(.14, .2), st, (x + .12, 1.7, .2), .04, (0, 0, u(-.1, .1))); box(u(.2, .3), .36, u(.12, .16), st, (x, 1.7, .38), .04)
    for i, x in enumerate((-3.0, -2.2, -.4, .5, 2.4, 3.1)): jack(u(.13, .16), (x, 1.62, .52), u(-.2, .2), FACES[i % 4], 1.2)
    for i, (x, y) in enumerate(((-.55, -.9), (.55, -.95), (-.6, -1.7), (.65, -1.75), (-.7, -2.4), (.7, -2.45))): jack(u(.15, .19), (x, y, 0), (.5 if x < 0 else -.5), FACES[i % 4], 1.4)
    # lanterns hung between the trees, a garden cart with quilts, and the cider table
    for x in (-2.6, -.1, 2.7): hanging_lantern((x, .2, 2.4), 2.5, .3)
    tube([(-3.2, .2, 2.5), (-1.3, .2, 2.3), (0, .2, 2.45), (1.4, .2, 2.3), (3.2, .2, 2.5)], .006, rope_mat())
    cw = wood("#7a5a3a", "X", .7, worn=.4); box(1.0, .6, .3, cw, (-2.3, -.9, .35), .02); [cyl(.28, .05, iron(), (-2.3 + s * .52, -.9, .3), (0, H, 0)) for s in (-1, 1)]; tube([(-1.8, -.9, .55), (-1.3, -1.0, .7)], .02, cw)
    blanket(.95, .58, .2, (-2.3, -.9, .62), cloth("#a8281e", "#e3b02f", weave=200, stripes=9, axis=0), 5); blanket(.7, .45, .12, (-2.35, -.95, .78), cloth("#2a3a5a", "#d8862a", weave=200, stripes=7, axis=1), 6); S.obst.append((-2.3, -.9, 0, .6))
    tz = .76; box(1.4, .7, .05, cw, (2.2, -.9, tz - .05), .01); [box(.06, .06, tz - .05, cw, (2.2 + a * .62, -.9 + b * .28, 0)) for a in (-1, 1) for b in (-1, 1)]; box(1.42, .72, .01, cloth("#a8281e", "#efe2c4", weave=300, stripes=14, axis=0), (2.2, -.9, tz), 0)
    pie(.12, (1.85, -.85, tz + .01)); pie(.11, (2.5, -1.0, tz + .01)); S.obst.append((2.2, -.9, 0, .75))
    for x, y in ((-2.9, -2.0), (2.9, -2.2)): haybale(.9, .5, .44, (x, y, 0), u(-.25, .25))
    for x, y, r in ((-1.6, -2.2, .2), (1.7, -2.0, .17), (-3.2, -1.0, .15), (3.2, -1.3, .16)): pumpkin(r, (x, y, 0), u(-.5, .5))
    tree(4.0, (-4.6, 2.6, 0), 15, lod=1.1); tree(4.2, (4.7, 2.8, 0), 16, lod=1.1)
    top(-2.75, -1.85, -1.15, -.65, .82, .6, .25); top(1.55, 2.85, -1.2, -.6, tz + .01, 1.2, .3); top(-3.2, 3.2, -2.6, -1.0, 0, 3.2, .4); top(-3.4, 3.4, 1.52, 1.85, .52, 1.0, .3)
    top(-3.3, -2.5, -2.2, -1.8, .46, .4, .25); top(2.5, 3.3, -2.4, -2.0, .46, .4, .25); top(-2.4, 2.4, -.6, 1.4, 0, 1.6, .4)
    area((-3, -2, 5), (0, 0, 0), 4, 34, "#6a80c8"); area((0, -4.5, 3.2), (0, 0, 1), 3, 18, "#ffb070"); world("#1a2448", .6); camera((0, -6.0, 1.95), (0, -.4, 1.1), 34)
ORCHARD = "gold_apple candy_pail wrapped_candy candy_corn caramel_apple lollipop fox_mask knit_hat scarf mitten owl squirrel acorn pinecone maple_leaf birdhouse watering_can cider_jug pear teddy kite pinwheel kazoo flashlight binoculars compass harmonica sunflower corn_doll horseshoe mushroom oak_leaf seed_packet".split()


PLACES = {"mill": (mill, MILL, 11, 1.1), "farmstand": (farmstand, FARMSTAND, 22, .55), "schoolhouse": (schoolhouse, SCHOOL, 33, 1.1), "pieshop": (pieshop, PIESHOP, 44, 1.0),
          "sewingroom": (sewingroom, SEWING, 55, 1.15), "fair": (fair, FAIR, 66, 1.0), "maze": (maze, MAZE, 77, 1.3), "orchard": (orchard, ORCHARD, 88, 1.3)}
