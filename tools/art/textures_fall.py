"""Printed things for Maple Lane Finds: labels, packets, tickets, posters, quilts and papers (cairo)."""
import cairocffi as cairo, math, random, os
from textures_frost import T, h, OUT
pi = math.pi
INK = "#2b2118"


def leaf(t, x, y, s, c, a=0):
    k = t.c; k.save(); k.translate(x, y); k.rotate(a); k.scale(s, s); k.new_path()
    P = [(0, -1), (.12, -.72), (.32, -.86), (.3, -.62), (.6, -.7), (.48, -.48), (.62, -.4), (.36, -.3), (.4, -.16), (.12, -.22), (.04, 0)]
    P = P + [(-x_, y_) for x_, y_ in reversed(P[:-1])]
    k.move_to(*P[0]); [k.line_to(*p) for p in P[1:]]; k.close_path(); t.col(c); k.fill(); k.restore()


def apple(t, x, y, r, c, leafc="#4a6a24"):
    t.circ(x - r * .35, y, r * .8, c); t.circ(x + r * .35, y, r * .8, c); t.circ(x, y + r * .15, r * .85, c)
    t.line([(x, y - r * .6), (x + r * .15, y - r * 1.15)], "#4a2c14", max(2, r * .15)); leaf(t, x + r * .45, y - r * .95, r * .45, leafc, 1.9)


def labels():
    t = T("lab_ledger", 400, 200, "#e8dcbd"); t.rect(10, 10, 380, 180, None, "#4a2414", 5); t.text("PELL'S", 200, 80, 52, bold=True, c="#4a2414"); t.text("Pressings 1966 to", 200, 140, 30, it=True, c="#4a2414"); t.save()
    t = T("tin_apples", 1024, 512, "#2f5a3e")
    R = random.Random(3)
    for i in range(26): apple(t, R.uniform(30, 990), R.uniform(30, 480), R.uniform(26, 44), R.choice(("#b8241a", "#d8462a", "#e3b02f")))
    t.rect(330, 170, 360, 170, "#efe2c4", "#8a1f1a", 6); t.text("RECIPES", 510, 255, 62, bold=True, c="#8a1f1a"); t.text("J. Abbott", 510, 310, 38, it=True, c="#8a1f1a"); t.save()
    t = T("slate_horse", 600, 300, "#2a2e30"); w = "#d8d8cc"
    t.c.set_line_cap(1)
    for pts in ([(160, 200), (190, 120), (300, 110), (420, 120), (460, 80), (500, 70), (520, 100), (470, 140), (440, 200)], [(200, 200), (190, 270)], [(240, 205), (245, 275)], [(380, 205), (370, 270)], [(420, 200), (430, 268)], [(160, 140), (110, 200), (120, 230)]): t.line(pts, w, 7)
    t.text("my horse Pepper", 300, 290, 26, it=True, c=w); t.save()
    t = T("seed_packet", 700, 1000, "#efe2c4"); t.rect(20, 20, 660, 960, None, "#3a5a2a", 8); t.text("DELGADO", 350, 120, 70, bold=True, c="#3a5a2a"); t.text("FARM SEEDS", 350, 190, 44, c="#3a5a2a")
    t.circ(350, 500, 220, "#e88a1c"); [t.line([(350 + 220 * math.cos(a), 500 + 220 * math.sin(a) * .9), (350, 500)], "#c8640e", 6) for a in [k * pi / 5 for k in range(10)]]
    t.rect(330, 250, 40, 70, "#4a6a24"); t.text("Sugar Pumpkin", 350, 820, 60, it=True, c="#8a2a1c"); t.text("Net Wt. 2 Gr.  ·  10¢", 350, 900, 34, c="#3a5a2a"); t.save()
    t = T("fair_ticket", 600, 276, "#e8b04a"); t.rect(14, 14, 572, 248, None, "#6b2a14", 5); t.text("HARLOW COUNTY FAIR", 300, 80, 38, bold=True, c="#6b2a14"); t.text("ADMIT ONE", 300, 160, 64, bold=True, c="#6b2a14"); t.text("No. 1889", 300, 230, 32, c="#1f3f8a"); t.save()


def quilt(name, n=8, seed=1, size=1024):
    """a pieced harvest quilt: squares of half-triangles in fall colors"""
    t = T(name, size, size, "#efe2c4"); R = random.Random(seed); s = size / n
    C = ("#a8281e", "#d8862a", "#e3b02f", "#5a7a2a", "#7a4a22", "#efe2c4", "#2a3a5a", "#c8641e")
    for i in range(n):
        for j in range(n):
            x, y = i * s, j * s; a, b = R.choice(C), R.choice(C); k = t.c
            k.new_path(); k.move_to(x, y); k.line_to(x + s, y); k.line_to(x, y + s); k.close_path(); t.col(a); k.fill()
            k.new_path(); k.move_to(x + s, y); k.line_to(x + s, y + s); k.line_to(x, y + s); k.close_path(); t.col(b); k.fill()
            t.rect(x, y, s, s, None, "#f4ead2", 3)
    t.save()


def papers():
    t = T("newspaper", 900, 1200, "#ddd0b2"); t.text("The Harlow County Herald", 450, 96, 70, bold=True, c="#1d1712"); t.line([(30, 122), (870, 122)], "#1d1712", 4); t.text("OCTOBER 22, 1971      ·      TEN CENTS", 450, 152, 24, c="#1d1712"); t.line([(30, 166), (870, 166)], "#1d1712", 2)
    t.text("THE GOLD IS GONE", 450, 250, 80, bold=True, c="#1d1712"); t.text("County Clears Old Orchard", 450, 310, 44, c="#1d1712")
    R = random.Random(5); t.rect(330, 350, 520, 330, "#6b6250"); t.circ(590, 470, 120, "#3a3429"); t.rect(570, 520, 40, 140, "#3a3429")
    for x, y0, n in ((40, 350, 52), (330, 710, 28), (600, 710, 28)):
        for j in range(n): t.line([(x, y0 + j * 16), (x + R.uniform(225, 255), y0 + j * 16)], "#4a4235", 5)
    t.save()
    t = T("letter", 700, 900, "#ecdfc2"); t.text("Maple Lane", 640, 80, 34, it=True, al="r", c=INK); t.scribble(60, 160, 570, 14, 44, rnd=random.Random(2)); t.text("A.", 560, 830, 56, it=True, c=INK); t.save()
    t = T("recipe", 700, 450, "#f4ead2"); [t.line([(30, y), (670, y)], "#a8c0c8", 2) for y in range(110, 440, 40)]; t.line([(30, 80), (670, 80)], "#c85a4a", 3); t.text("Apple Butter", 350, 60, 40, it=True, c=INK); t.scribble(40, 140, 600, 7, 40, rnd=random.Random(6)); t.save()
    t = T("chalk", 1024, 640, "#2a3430"); w = "#e8e6dc"
    t.text("Spelling Bee", 512, 110, 80, it=True, c=w); R = random.Random(9)
    for i, word in enumerate(("harvest", "orchard", "scarecrow", "cider", "pumpkin", "lantern")): t.text("%d. %s" % (i + 1, word), 120 + (i // 3) * 420, 240 + (i % 3) * 110, 56, al="l", c=w)
    t.save()
    t = T("map_farm", 1200, 800, "#dccba0"); R = random.Random(8)
    for k in range(9): t.line([(x, 90 * k + 40 * math.sin(x / 90 + k) + R.uniform(-4, 4)) for x in range(0, 1201, 12)], "#a98e5e", 2)
    t.line([(x, 520 + 90 * math.sin(x / 210)) for x in range(0, 1201, 10)], "#5d7f92", 14); t.line([(0, 200), (330, 330), (700, 300), (1200, 380)], "#7b3b26", 7)
    for _ in range(26): x, y = R.uniform(60, 1140), R.uniform(60, 740); t.circ(x, y, 10, "#5a7a2a")
    t.text("HARLOW COUNTY", 780, 160, 60, bold=True, c="#33261a"); t.text("and the Maple Lane farms, 1952", 780, 206, 30, it=True, c="#33261a"); t.rect(16, 16, 1168, 768, None, "#33261a", 6); t.save()
    t = T("calendar_oct", 600, 700, "#f1e8d2"); t.rect(0, 0, 600, 150, "#c8641e"); t.text("OCTOBER", 300, 105, 80, bold=True, c="#f8ecd0")
    for d in range(31):
        x, y = 60 + (d + 3) % 7 * 80, 220 + (d + 3) // 7 * 95; t.text(str(d + 1), x, y, 38, c="#a8281e" if d == 30 else INK)
        if d == 30: t.circ(x, y - 12, 34, None, "#a8281e", 4)
    t.save()


def signs():
    for n, bg, a, b in (("sign_mill", "#6b2a14", "PELL'S CIDER MILL", "SWEET CIDER · DONUTS · APPLES"), ("sign_stand", "#2f5a3e", "DELGADO FARM STAND", "PUMPKINS · GOURDS · CORN"), ("sign_pies", "#8a1f1a", "ABBOTT'S PIES", "SINCE 1946"), ("sign_fair", "#1f3f8a", "HARVEST FAIR", "HARLOW COUNTY · SINCE 1889")):
        t = T(n, 1400, 300, bg); t.rect(16, 16, 1368, 268, None, "#efe2c4", 8); t.text(a, 700, 150, 120, bold=True, c="#f8ecd0"); t.text(b, 700, 240, 46, c="#f8ecd0"); t.save()
    for n, a, b, c in (("crate_mac", "MACOUN", "PELL ORCHARD", "#a8281e"), ("crate_cort", "CORTLAND", "PELL ORCHARD", "#6b2a14"), ("crate_gold", "MAPLE LANE GOLD", "PELL ORCHARD", "#c8901e"), ("crate_russ", "RUSSET", "PELL ORCHARD", "#5a3a1e")):
        t = T(n, 800, 300, "#c8a06a"); t.text(a, 400, 150, 90, bold=True, c=c); t.text(b, 400, 240, 44, c=c); apple(t, 90, 140, 50, c); apple(t, 710, 140, 50, c); t.save()
    t = T("poster_fair", 600, 860, "#efe2c4"); t.rect(18, 18, 564, 824, None, "#6b2a14", 6); t.text("HARVEST", 300, 140, 110, bold=True, c="#a8281e"); t.text("FAIR", 300, 260, 120, bold=True, c="#c8641e")
    R = random.Random(2)
    for i in range(12): leaf(t, R.uniform(60, 540), R.uniform(330, 640), R.uniform(30, 60), R.choice(("#a8281e", "#d8862a", "#e3b02f")), R.uniform(0, 6))
    t.text("Pie Contest · Hayrides · Calf Barn", 300, 720, 34, c="#6b2a14"); t.text("October 30 & 31", 300, 790, 44, bold=True, c="#2f5a3e"); t.save()
    t = T("poster_lantern", 600, 860, "#1f2440"); t.rect(18, 18, 564, 824, None, "#e3b02f", 6); t.text("LANTERN", 300, 150, 100, bold=True, c="#e3b02f"); t.text("WALK", 300, 260, 110, bold=True, c="#e88a1c")
    for i, (x, y) in enumerate(((150, 450), (300, 520), (450, 450))): t.circ(x, y, 70, "#e88a1c"); t.rect(x - 10, y - 90, 20, 25, "#4a6a24")
    t.text("Halloween at Dusk · All Welcome", 300, 760, 36, c="#efe2c4"); t.save()


if __name__ == "__main__":
    labels(); papers(); signs()
    for i, n in enumerate(("quilt_a", "quilt_b", "quilt_c")): quilt(n, 8, i + 2)
