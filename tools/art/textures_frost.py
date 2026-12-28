"""Printed things (papers, labels, wallpaper, rugs, pictures), drawn with cairo for the 3D scenes."""
import cairocffi as cairo, math, random, os
OUT = os.environ.get("MLF_TEX", "/tmp/mlf_tex"); os.makedirs(OUT, exist_ok=True)
pi = math.pi
def h(c): c = c.lstrip("#"); return tuple(int(c[i:i+2], 16)/255 for i in (0, 2, 4))
class T:
    def __init__(s, name, w, hh, bg="#e9dcc0"):
        s.name, s.w, s.h = name, w, hh; s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, hh); s.c = cairo.Context(s.sf); s.c.set_source_rgb(*h(bg)); s.c.paint()
    def col(s, c, a=1): s.c.set_source_rgba(*h(c), a); return s
    def text(s, t, x, y, size, font="serif", bold=False, it=False, al="c", c=None):
        k = s.c; k.select_font_face(font, cairo.FONT_SLANT_ITALIC if it else 0, 1 if bold else 0); k.set_font_size(size)
        if c: s.col(c)
        e = k.text_extents(t); lim = (s.w if s.w < 1000 else s.w/2)-90
        if e[2] > lim: size *= lim/e[2]; k.set_font_size(size); e = k.text_extents(t)
        k.move_to(x - (e[4]/2 if al == "c" else e[4] if al == "r" else 0), y); k.show_text(t)
    def rect(s, x, y, w, hh, fill=None, stroke=None, lw=3):
        s.c.rectangle(x, y, w, hh)
        if fill: s.col(fill); s.c.fill_preserve() if stroke else s.c.fill()
        if stroke: s.col(stroke); s.c.set_line_width(lw); s.c.stroke()
    def circ(s, x, y, r, fill=None, stroke=None, lw=3):
        s.c.new_path(); s.c.arc(x, y, r, 0, 2*pi)
        if fill: s.col(fill); s.c.fill_preserve() if stroke else s.c.fill()
        if stroke: s.col(stroke); s.c.set_line_width(lw); s.c.stroke()
    def line(s, pts, c, lw=2):
        s.c.new_path(); s.c.move_to(*pts[0]); [s.c.line_to(*p) for p in pts[1:]]; s.col(c); s.c.set_line_width(lw); s.c.stroke()
    def curl(s, x, y, r, a, turns, c, lw, d=1):
        s.c.new_path()
        for i in range(60):
            t = i/59; rr = r*(1-t*.85); aa = a+d*turns*2*pi*t; px, py = x+rr*math.cos(aa), y+rr*math.sin(aa)
            (s.c.line_to if i else s.c.move_to)(px, py)
        s.col(c); s.c.set_line_width(lw); s.c.stroke()
    def scribble(s, x0, y0, w, rows, dy, c="#33291f", lw=1.6, rnd=None):
        r = rnd or random.Random(4)
        for j in range(rows):
            x = x0; y = y0+j*dy; end = x0+w*(1 if j < rows-1 else .5)
            while x < end:
                wl = r.uniform(22, 70)
                s.c.new_path(); s.c.move_to(x, y)
                t = 0
                while t < wl:
                    s.c.curve_to(x+t+2, y-r.uniform(4, 14), x+t+5, y-r.uniform(2, 10), x+t+6, y+r.uniform(-1, 2)); t += 6
                s.col(c); s.c.set_line_width(lw); s.c.stroke(); x += wl+10
    def save(s): s.sf.write_to_png(os.path.join(OUT, s.name+".png"))

def damask(name, bg, fg, n=512):
    t = T(name, n, n, bg); c = t.c
    for ox, oy in ((0, 0), (n/2, n/2), (n, 0), (0, n), (n, n), (-n/2, n/2), (n/2, -n/2)):
        c.save(); c.translate(ox, oy); c.scale(n/512, n/512)
        for m in (1, -1):
            c.save(); c.scale(m, 1)
            for (x, y, r, a, tt, d) in ((38, 90, 34, pi, 1.1, -1), (52, 10, 46, pi, 1.2, 1), (40, -70, 30, pi, 1.1, -1), (20, -120, 18, pi, 1, 1)): t.curl(x, y, r, a, tt, fg, 6, d)
            for k in range(5):
                c.save(); c.translate(0, 150-k*18); c.rotate(-.5-k*.22); c.scale(1, .38); c.new_path(); c.arc(34, 0, 32, 0, 2*pi); t.col(fg); c.fill(); c.restore()
            c.restore()
        c.save(); c.scale(.55, 1); t.circ(0, -30, 26, fg); c.restore(); t.circ(0, -168, 8, fg); t.circ(0, 178, 6, fg); c.restore()
    t.save()

def rug(name, a, b, d, e):
    t = T(name, 1200, 800, a)
    for i, (m, c, lw) in enumerate(((18, b, 10), (40, d, 26), (74, e, 6), (90, b, 40), (128, d, 8))): t.rect(m, m, 1200-2*m, 800-2*m, None, c, lw)
    for x in range(100, 1101, 40):
        for y in (90, 710): t.c.save(); t.c.translate(x, y); t.c.rotate(pi/4); t.rect(-9, -9, 18, 18, e); t.rect(-4, -4, 8, 8, a); t.c.restore()
    for y in range(110, 700, 40):
        for x in (90, 1110): t.c.save(); t.c.translate(x, y); t.c.rotate(pi/4); t.rect(-9, -9, 18, 18, e); t.rect(-4, -4, 8, 8, a); t.c.restore()
    R = random.Random(3)
    for cx in (330, 600, 870):
        for k, c in ((150, b), (120, d), (92, a), (62, e), (30, b)):
            t.c.new_path()
            for i in range(32):
                r = k*(1 if i % 2 else .82); an = 2*pi*i/32; (t.c.line_to if i else t.c.move_to)(cx+r*math.cos(an)*.85, 400+r*math.sin(an)*1.2)
            t.c.close_path(); t.col(c); t.c.fill()
    for _ in range(90):
        x, y = R.uniform(160, 1040), R.uniform(160, 640); 
        for i in range(5): t.circ(x+7*math.cos(i*1.257), y+7*math.sin(i*1.257), 4.5, R.choice((d, e, b)))
    t.save()

def clockface(name, roman=True, bg="#f1e6cc", hands=(10, 9), sec=True):
    t = T(name, 512, 512, bg); c = 256
    t.circ(c, c, 250, None, "#241a12", 6); t.circ(c, c, 232, None, "#241a12", 2)
    for i in range(60):
        a = i*pi/30; r = 218 if i % 5 else 208; t.line([(c+232*math.cos(a), c+232*math.sin(a)), (c+r*math.cos(a), c+r*math.sin(a))], "#241a12", 2 if i % 5 else 6)
    for i, s in enumerate("XII I II III IV V VI VII VIII IX X XI".split() if roman else "12 1 2 3 4 5 6 7 8 9 10 11".split()):
        a = i*pi/6-pi/2; t.c.save(); t.c.translate(c+172*math.cos(a), c+172*math.sin(a)); t.c.rotate(a+pi/2 if roman else 0); t.text(s, 0, 16, 42, bold=True, c="#1d150e"); t.c.restore()
    t.text("E. HARTWELL", c, 180, 22, c="#3a2c1c"); t.text("Frosted Lane", c, 345, 19, it=True, c="#3a2c1c")
    hh, mm = hands
    for a, L, w in (((hh+mm/60)*pi/6-pi/2, 110, 13), (mm*pi/30-pi/2, 178, 8)): t.line([(c-28*math.cos(a), c-28*math.sin(a)), (c+L*math.cos(a), c+L*math.sin(a))], "#15100c", w)
    t.circ(c, c, 12, "#15100c"); t.save()

def papers():
    t = T("newspaper", 900, 1200, "#ddd0b2"); t.text("The Alder Falls Courier", 450, 96, 74, bold=True, c="#1d1712"); t.line([(30, 122), (870, 122)], "#1d1712", 4); t.text("DECEMBER 24, 1962      ·      FIVE CENTS", 450, 152, 24, c="#1d1712"); t.line([(30, 166), (870, 166)], "#1d1712", 2)
    t.text("BELL FUND VANISHES", 450, 250, 74, bold=True, c="#1d1712"); t.text("Clockmaker Missing in Blizzard", 450, 310, 44, c="#1d1712")
    R = random.Random(5)
    t.rect(330, 350, 520, 330, "#6b6250"); t.rect(350, 520, 480, 140, "#b9ad93"); t.rect(500, 420, 160, 200, "#3a3429"); t.rect(560, 370, 40, 60, "#3a3429")
    for x, y0, n in ((40, 350, 52), (330, 710, 28), (600, 710, 28)):
        for j in range(n): t.line([(x, y0+j*16), (x+R.uniform(225, 255), y0+j*16)], "#4a4235", 5)
    t.save()
    t = T("letter", 700, 900, "#ecdfc2"); t.text("Frosted Lane", 640, 80, 34, it=True, al="r", c="#2b2118"); t.scribble(60, 160, 570, 14, 44, rnd=random.Random(2)); t.text("Edith", 560, 830, 56, it=True, c="#2b2118"); t.save()
    t = T("map", 1200, 800, "#dccba0"); R = random.Random(8)
    for k in range(9): t.line([(x, 90*k+40*math.sin(x/90+k)+R.uniform(-4, 4)) for x in range(0, 1201, 12)], "#a98e5e", 2)
    t.line([(x, 420+120*math.sin(x/210)) for x in range(0, 1201, 10)], "#5d7f92", 16); t.line([(0, 200), (330, 330), (700, 300), (1200, 560)], "#7b3b26", 7); t.line([(600, 0), (560, 400), (640, 800)], "#7b3b26", 5)
    for _ in range(40): x, y = R.uniform(60, 1140), R.uniform(60, 740); t.rect(x, y, 12, 12, "#4a3a26")
    t.text("ALDER FALLS", 780, 200, 64, bold=True, c="#33261a"); t.text("and vicinity, 1948", 780, 246, 32, it=True, c="#33261a"); t.rect(16, 16, 1168, 768, None, "#33261a", 6); t.save()
    t = T("timetable", 700, 1000, "#1d2b27"); t.text("DEPARTURES", 350, 90, 64, bold=True, c="#e7d9b0"); 
    for i, (a, b, d) in enumerate((("6:15", "Millbrook", "1"), ("7:40", "Granite Pass", "2"), ("9:05", "St. Albans", "1"), ("11:30", "White River", "2"), ("2:10", "Montpelier", "1"), ("4:55", "Millbrook", "2"), ("7:20", "Boston", "1"), ("9:47", "HELD: SNOW", "–"))):
        y = 190+i*96; t.line([(40, y+30), (660, y+30)], "#6d7a64", 2); t.text(a, 60, y, 44, al="l", c="#e7d9b0"); t.text(b, 220, y, 44, al="l", c="#e7d9b0"); t.text(d, 640, y, 44, al="r", c="#e7d9b0")
    t.save()
    t = T("music", 700, 900, "#ebe0c6"); t.text("Silent Night", 350, 90, 52, it=True, c="#1d1712"); R = random.Random(3)
    for j in range(7):
        y = 160+j*100
        for k in range(5): t.line([(50, y+k*11), (650, y+k*11)], "#3a3026", 1.6)
        for i in range(14): x = 90+i*40; yy = y+R.randrange(0, 9)*5.5; t.c.save(); t.c.translate(x, yy); t.c.scale(1, .75); t.circ(0, 0, 7, "#1d1712"); t.c.restore(); t.line([(x+6, yy), (x+6, yy-34)], "#1d1712", 2)
    t.save()
    t = T("ledger", 900, 640, "#e8dcbd"); R = random.Random(9); t.line([(450, 0), (450, 640)], "#8d7a58", 8)
    for y in range(70, 620, 27): t.line([(20, y), (880, y)], "#90a6ac", 1.5)
    for x in (300, 380, 750, 830): t.line([(x, 30), (x, 620)], "#b4574a", 2)
    for y in range(92, 600, 27):
        for x in (30, 480): t.scribble(x, y-3, 200, 1, 10, rnd=R); t.text("%d.%02d" % (R.randrange(2, 90), R.randrange(100)), x+335, y-4, 19, c="#33291f")
    t.save()

def labels():
    for n, bg, a, b in (("lab_tea", "#23493c", "DARJEELING", "Fine Black Tea"), ("lab_coffee", "#6e2419", "COFFEE", "Fresh Roasted"), ("lab_oats", "#c79a3f", "ROLLED OATS", "Alder Falls Mill"), ("lab_soap", "#d9d2bd", "PINE SOAP", "Pure & Gentle"),
                        ("lab_cocoa", "#4a2416", "COCOA", "Dutch Process"), ("lab_sardine", "#1f4f6b", "SARDINES", "In Olive Oil"), ("lab_syrup", "#7c4a1c", "MAPLE SYRUP", "Grade A Amber"), ("lab_flour", "#e9e1cc", "FLOUR", "Stone Ground"), ("lab_mint", "#2c6a5d", "PEPPERMINT", "Old Fashioned"), ("lab_tonic", "#33284a", "TONIC", "Dr. Abel's")):
        dark = sum(h(bg)) < 1.7; fg = "#f2e3bd" if dark else "#4a1d12"; t = T(n, 1024, 420, bg)
        for ox in (0, 512):
            t.rect(ox+18, 18, 476, 384, None, fg, 5); t.rect(ox+30, 30, 452, 360, None, fg, 2); sz = 74 if len(a) < 7 else 54 if len(a) < 10 else 46
            t.text(a, ox+256, 200, sz, bold=True, c=fg); t.text(b, ox+256, 256, 34, it=True, c=fg); t.text("· EST. 1889 ·", ox+256, 330, 26, c=fg); t.curl(ox+130, 100, 34, 0, 1, fg, 4); t.curl(ox+382, 100, 34, pi, 1, fg, 4, -1); t.circ(ox+256, 96, 18, fg)
        t.save()
    t = T("stamp", 200, 250, "#efe6d2"); t.rect(18, 18, 164, 214, "#8c2f24"); t.circ(100, 110, 52, "#e9d6b0"); t.text("4¢", 100, 216, 34, bold=True, c="#efe6d2"); t.text("★", 100, 132, 60, "DejaVu Sans", c="#8c2f24"); t.save()
    t = T("card", 250, 350, "#f3ecdb"); t.text("Q", 34, 58, 54, bold=True, c="#a3201c"); t.text("♥", 34, 100, 44, "DejaVu Sans", c="#a3201c"); t.text("♥", 125, 230, 150, "DejaVu Sans", c="#a3201c"); t.save()
    t = T("compass", 400, 400, "#efe4c8")
    for i in range(16):
        a = i*pi/8; r = 150 if i % 4 == 0 else 110 if i % 2 == 0 else 70; t.c.new_path(); t.c.move_to(200+r*math.sin(a), 200-r*math.cos(a)); t.c.line_to(200+18*math.sin(a+.5), 200-18*math.cos(a+.5)); t.c.line_to(200+18*math.sin(a-.5), 200-18*math.cos(a-.5)); t.c.close_path(); t.col("#23303c" if i % 2 == 0 else "#a33a26"); t.c.fill()
    for s, x, y in (("N", 200, 44), ("S", 200, 392), ("E", 378, 214), ("W", 22, 214)): t.text(s, x, y, 40, bold=True, c="#23303c")
    t.circ(200, 200, 194, None, "#23303c", 5); t.save()
    t = T("ticket", 500, 230, "#d9b56a"); t.rect(16, 16, 468, 198, None, "#5a2a17", 5); t.text("GRANITE PASS R.R.", 250, 70, 38, bold=True, c="#5a2a17"); t.text("ADMIT ONE", 250, 130, 48, bold=True, c="#5a2a17"); t.text("No. 1224", 250, 186, 34, c="#a3201c"); t.save()
    t = T("matchbox", 400, 240, "#a3301f"); t.rect(14, 14, 372, 212, None, "#f0dfae", 5); t.text("NORTH STAR", 200, 90, 50, bold=True, c="#f0dfae"); t.text("SAFETY MATCHES", 200, 200, 32, c="#f0dfae"); t.text("★", 200, 156, 54, "DejaVu Sans", c="#f0dfae"); t.save()
    t = T("roman", 256, 256, "#e6c77a"); t.save()

def photo():
    """an old photograph printed from the rendered valley (run after vista.py)"""
    from PIL import Image, ImageOps, ImageFilter
    v = Image.open(os.path.join(OUT, "vista.png")).convert("L"); w, hh = v.size; v = v.crop((int(w*.5), int(hh*.3), int(w*.8), int(hh*.83))).resize((900, 720), 3).filter(ImageFilter.GaussianBlur(1))
    v = ImageOps.colorize(ImageOps.autocontrast(v, 2), "#2a1c10", "#efe0bd", "#94784f"); p = Image.new("RGB", (1000, 800), "#e8dcc2"); p.paste(v, (50, 40)); p.save(os.path.join(OUT, "photo.png"))
    # travel posters: photographic prints of the same valley
    src = Image.open(os.path.join(OUT, "vista.png")).convert("RGB")
    for n, box_, tint, lines, bg in (("poster_train", (.02, .05, .34, .93), None, (("ALDER FALLS", 640, 64, True), ("by the Granite Pass Line", 700, 34, False), ("DAILY FROM BOSTON", 800, 40, True)), "#1d2f3d"), ("poster_skate", (.45, .1, .77, .98), None, (("WINTER CARNIVAL", 640, 58, True), ("Skating, sleighs and cocoa", 700, 34, False), ("ALDER POND, DEC. 22", 800, 42, True)), "#5d1f19")):
        im = src.crop((int(w*box_[0]), int(hh*box_[1]), int(w*box_[2]), int(hh*box_[3]))); r = 540/im.width; im = im.resize((540, int(im.height*r)), 3).crop((0, 0, 540, 520))
        t = T(n, 600, 860, bg)
        for (q, y, z, b) in lines: t.text(q, 300, y, z, bold=b, c="#efe0bd")
        t.rect(18, 18, 564, 824, None, "#efe0bd", 4); t.save(); a = Image.open(os.path.join(OUT, n+".png")).convert("RGB"); a.paste(ImageOps.autocontrast(im, 1), (30, 34)); a.save(os.path.join(OUT, n+".png"))

def rose(name="rose", n=1600):
    """the chapel's stained-glass window (also used by the ring puzzle)"""
    t = T(name, n, n, "#0c0b10"); c = t.c; c.translate(n/2, n/2); c.scale(n/1000, n/1000); R = random.Random(12)
    lead = "#0b0a0e"
    def seg(r0, r1, a0, a1, col):
        c.new_path(); c.arc(0, 0, r1, a0, a1); c.arc_negative(0, 0, r0, a1, a0); c.close_path()
        g = cairo.RadialGradient(0, 0, r0*.8, 0, 0, r1*1.05); q = h(col); k = R.uniform(.8, 1.15); g.add_color_stop_rgb(0, *(min(1, x*k*1.25+.04) for x in q)); g.add_color_stop_rgb(1, *(x*k*.75 for x in q)); c.set_source(g); c.fill_preserve(); t.col(lead); c.set_line_width(8); c.stroke()
    def petal(a, r0, r1, w, col):
        c.save(); c.rotate(a); c.new_path(); c.move_to(r0, 0); c.curve_to(r0+(r1-r0)*.3, -w, r1-(r1-r0)*.15, -w, r1, 0); c.curve_to(r1-(r1-r0)*.15, w, r0+(r1-r0)*.3, w, r0, 0); c.close_path()
        g = cairo.LinearGradient(r0, 0, r1, 0); q = h(col); g.add_color_stop_rgb(0, *(min(1, x*1.35+.05) for x in q)); g.add_color_stop_rgb(1, *(x*.8 for x in q)); c.set_source(g); c.fill_preserve(); t.col(lead); c.set_line_width(8); c.stroke(); c.restore()
    B, B2, Rr, Go, Gr, Pu, Wh = "#1c4fa3", "#3f86d8", "#b3201f", "#e8a92c", "#1f7a4d", "#5b2f8f", "#dfe9f2"
    for i in range(48): seg(405, 480, i*pi/24, (i+1)*pi/24, (B, Rr, B, Go)[i % 4] if i % 12 else Wh)
    for i in range(24): seg(300, 405, i*pi/12, (i+1)*pi/12, (B2, B)[i % 2])
    for i in range(12): petal(i*pi/6+pi/12, 308, 398, 26, (Go, Gr, Rr)[i % 3]); 
    for i in range(16): seg(190, 300, i*pi/8, (i+1)*pi/8, (Pu, B)[i % 2])
    for i in range(8): petal(i*pi/4+pi/8, 196, 294, 34, (Wh, Go)[i % 2])
    for i in range(12): seg(90, 190, i*pi/6, (i+1)*pi/6, (Rr, "#7d1322")[i % 2])
    for i in range(6): petal(i*pi/3, 94, 186, 28, (Go, Wh)[i % 2])
    t.circ(0, 0, 90, B, lead, 10)
    c.new_path()
    for i in range(16): r = 78 if i % 4 == 0 else 48 if i % 2 == 0 else 20; a = i*pi/8-pi/2; (c.line_to if i else c.move_to)(r*math.cos(a), r*math.sin(a))
    c.close_path(); t.col("#ffe9a8"); c.fill_preserve(); t.col(lead); c.set_line_width(6); c.stroke()
    for r in (90, 190, 300, 405, 484): t.circ(0, 0, r, None, lead, 14)
    t.save()

def checker():
    t = T("checker", 512, 512, "#e8dcc0")
    for i in range(8):
        for j in range(8):
            if (i+j) % 2: t.rect(i*64, j*64, 64, 64, "#3c2417")
    t.save()

if __name__ == "__main__":
    damask("wall_green", "#2f4a3d", "#3f5f4d"); damask("wall_red", "#5d2320", "#743230"); damask("wall_blue", "#3a4a5c", "#4b5e72"); damask("wall_cream", "#c9b78f", "#b8a478")
    rug("rug_red", "#6d1f1c", "#1f2a44", "#c59a55", "#e3d2a8"); rug("rug_blue", "#22334f", "#6d1f1c", "#b98f52", "#d9c8a2")
    clockface("clock1"); clockface("clock2", False, "#e8dcc0", (3, 40)); clockface("clock3", True, "#d8c9a5", (9, 47)); clockface("clock4", True, "#f4efe2", (6, 12))
    papers(); labels(); rose(); checker()
    if os.path.exists(os.path.join(OUT, "vista.png")): photo()
