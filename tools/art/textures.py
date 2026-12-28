"""Printed things (papers, labels, wallpaper, carpets, signs, pictures), drawn with cairo for the 3D scenes."""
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


def deco(name, bg, fg, n=512):
    """art-deco fan wallpaper"""
    t = T(name, n, n, bg); c = t.c
    for row in range(-1, 6):
        for k in range(-1, 5):
            x, y = k*n/4+(row % 2)*n/8, row*n/8+n/8
            c.new_path(); c.arc(x, y, n/8, 0, 2*pi); t.col(bg); c.fill()
            for r, w in ((n/8, 4), (n/10.5, 2), (n/15, 2), (n/26, 5)): t.circ(x, y, r, None, fg, w)
            for a in range(9): q = pi+pi*a/8; t.line([(x+n/26*math.cos(q), y+n/26*math.sin(q)), (x+n/8*math.cos(q), y+n/8*math.sin(q))], fg, 1.6)
    t.save()
def carpet(name, a, b, d, e):
    t = T(name, 1200, 800, a)
    for m, c, lw in ((16, b, 12), (44, d, 8), (70, e, 30), (100, d, 6)): t.rect(m, m, 1200-2*m, 800-2*m, None, c, lw)
    for cx in (330, 600, 870):
        for k in range(12):
            q = k*pi/6; t.c.new_path(); t.c.move_to(cx, 400); t.c.line_to(cx+240*math.cos(q-.13), 400+240*math.sin(q-.13)); t.c.line_to(cx+270*math.cos(q), 400+270*math.sin(q)); t.c.line_to(cx+240*math.cos(q+.13), 400+240*math.sin(q+.13)); t.c.close_path(); t.col((b, d)[k % 2], .8); t.c.fill()
        for r, c in ((70, d), (52, a), (34, e)): t.circ(cx, 400, r, c)
    t.save()
def clockface(name, style=0, bg="#f1e8d2", hands=(10, 9), ink="#1b1a22", brand="PORT ELLERY"):
    t = T(name, 512, 512, bg); c = 256; t.circ(c, c, 246, None, ink, 7)
    for i in range(60): a = i*pi/30; r = 214 if i % 5 else 196; t.line([(c+230*math.cos(a), c+230*math.sin(a)), (c+r*math.cos(a), c+r*math.sin(a))], ink, 3 if i % 5 else 9)
    if style != 2:
        for i, s in enumerate("XII I II III IV V VI VII VIII IX X XI".split() if style else "12 1 2 3 4 5 6 7 8 9 10 11".split()): a = i*pi/6-pi/2; t.text(s, c+158*math.cos(a), c+158*math.sin(a)+17, 48 if not style else 38, "sans" if not style else "serif", True, c=ink)
    t.text(brand, c, 192, 18, "sans", c=ink); hh, mm = hands
    for a, L, w in (((hh+mm/60)*pi/6-pi/2, 104, 17), (mm*pi/30-pi/2, 172, 10)): t.line([(c-28*math.cos(a), c-28*math.sin(a)), (c+L*math.cos(a), c+L*math.sin(a))], ink, w)
    t.circ(c, c, 14, "#b3232a"); t.save()
def starpoly(t, x, y, R, r, n, col, a0=-pi/2):
    t.c.new_path()
    for i in range(2*n): q = R if i % 2 == 0 else r; t.c.line_to(x+q*math.cos(a0+i*pi/n), y+q*math.sin(a0+i*pi/n))
    t.c.close_path(); t.col(col); t.c.fill()
def wavy(t, y0, y1, step, c, x0=0, x1=None):
    for y in range(int(y0), int(y1), step): t.line([(x, y+6*math.sin(x/16)) for x in range(x0, (x1 or t.w)+1, 6)], c, 2)

def papers():
    t = T("newspaper", 900, 1200, "#ddd3ba"); t.text("The Port Ellery Beacon", 450, 96, 76, bold=True, c="#1d1712"); t.line([(30, 122), (870, 122)], "#1d1712", 4); t.text("JANUARY 1, 1968      ·      TEN CENTS", 450, 152, 24, c="#1d1712"); t.line([(30, 166), (870, 166)], "#1d1712", 2)
    t.text("MIDNIGHT STAR MISSING", 450, 250, 66, bold=True, c="#1d1712"); t.text("Thousands Count Down to an Empty Tower", 450, 310, 40, c="#1d1712"); R = random.Random(5)
    t.rect(330, 350, 520, 330, "#3b3a40"); t.rect(550, 390, 80, 290, "#8f897c"); starpoly(t, 590, 380, 26, 10, 5, "#ddd3ba")
    for i in range(14): x = 335+i*38; q = R.uniform(40, 140); t.rect(x, 680-q, 34, q, "#6b665c") if abs(x-580) > 50 else None
    for x, y0, n in ((40, 350, 52), (330, 710, 28), (600, 710, 28)):
        for j in range(n): t.line([(x, y0+j*16), (x+R.uniform(225, 255), y0+j*16)], "#4a4235", 5)
    t.save()
    t = T("letter", 700, 900, "#e9e2cf"); t.text("Midnight Lane", 640, 80, 34, it=True, al="r", c="#1f2c4a"); t.scribble(60, 160, 570, 14, 44, c="#1f2c4a", rnd=random.Random(2)); t.text("Addie", 560, 830, 56, it=True, c="#1f2c4a"); t.save()
    t = T("map", 1200, 800, "#d9d5bd"); t.c.new_path(); t.c.move_to(0, 520); [t.c.line_to(x, 520+60*math.sin(x/170)+30*math.sin(x/61)) for x in range(0, 1201, 10)]; t.c.line_to(1200, 800); t.c.line_to(0, 800); t.c.close_path(); t.col("#7fa3ad"); t.c.fill(); R = random.Random(8)
    for i in range(12): t.line([(40+i*105, 30), (60+i*100, 500)], "#9a8a63", 5)
    for i in range(6): t.line([(20, 60+i*78), (1180, 50+i*82)], "#9a8a63", 5)
    t.line([(300, 60), (560, 500)], "#a3352a", 12); t.text("MIDNIGHT LANE", 330, 40, 30, bold=True, c="#a3352a"); t.text("PORT ELLERY HARBOR", 620, 690, 58, bold=True, c="#2c4650"); t.rect(16, 16, 1168, 768, None, "#33302a", 6); t.save()
    t = T("music", 700, 900, "#ece4cf"); t.text("Midnight Lane", 350, 84, 50, it=True, c="#1d1712"); t.text("Waltz  ·  W. Lindqvist", 350, 122, 24, c="#1d1712"); R = random.Random(3)
    for j in range(7):
        y = 175+j*100
        for k in range(5): t.line([(50, y+k*11), (650, y+k*11)], "#3a3026", 1.6)
        for i in range(14): x = 90+i*40; yy = y+R.randrange(0, 9)*5.5; t.c.save(); t.c.translate(x, yy); t.c.scale(1, .75); t.circ(0, 0, 7, "#1d1712"); t.c.restore(); t.line([(x+6, yy), (x+6, yy-34)], "#1d1712", 2)
    t.save()
    t = T("ledger", 900, 640, "#e8e0c8"); R = random.Random(9); t.line([(450, 0), (450, 640)], "#8d7a58", 8)
    for y in range(70, 620, 27): t.line([(20, y), (880, y)], "#90a6ac", 1.5)
    for y in range(92, 600, 27):
        for x in (30, 480): t.scribble(x, y-3, 200, 1, 10, rnd=R); t.text("%d.%02d" % (R.randrange(2, 90), R.randrange(100)), x+335, y-4, 19, c="#33291f")
    t.save()
    t = T("calendar", 720, 820, "#f3ecdb"); t.rect(0, 0, 720, 170, "#a81e2a"); t.text("DECEMBER", 360, 112, 88, bold=True, c="#f7efdc"); t.text("31", 360, 620, 430, bold=True, c="#1c1a22"); t.text("NEW YEAR'S EVE", 360, 760, 58, c="#a81e2a", bold=True); t.save()
    t = T("invite_env", 1000, 680, "#e6d9ba"); t.rect(22, 22, 956, 636, None, "#b98f3a", 6); t.rect(790, 60, 140, 170, "#26487f"); starpoly(t, 860, 140, 52, 22, 5, "#f0dc9a"); t.circ(700, 150, 74, None, "#5a4b40", 5); t.text("DEC 28", 700, 146, 28, "sans", True, c="#5a4b40"); t.text("1968", 700, 180, 28, "sans", True, c="#5a4b40"); wavy(t, 110, 200, 22, "#5a4b40", 400, 620)
    t.text("Mr. Walter Lindqvist", 420, 400, 62, it=True, c="#1f2c4a"); t.text("Midnight Lane", 420, 480, 52, it=True, c="#1f2c4a"); t.text("Port Ellery", 420, 550, 52, it=True, c="#1f2c4a"); t.save()
    t = T("stamp_star", 200, 250, "#efe6d2"); t.rect(16, 16, 168, 218, "#26487f"); starpoly(t, 100, 110, 62, 26, 5, "#f0dc9a"); t.text("6¢", 100, 216, 34, bold=True, c="#efe6d2"); t.save()
    t = T("record_label", 400, 400, "#a8222e"); t.circ(200, 200, 190, None, "#f0dfae", 5); t.text("ELLERY RECORDS", 200, 100, 30, "sans", True, c="#f0dfae"); t.text("Midnight Lane", 200, 300, 36, it=True, c="#f0dfae"); t.text("45 RPM", 200, 340, 22, "sans", c="#f0dfae"); t.save()
    t = T("ruler", 800, 180, "#e9bf35"); [t.line([(i*20, 0), (i*20, 90 if i % 5 == 0 else 50)], "#17140f", 4) for i in range(41)]; [t.text(str(i+1), 100*i+100, 150, 52, "sans", True, c="#17140f") for i in range(8)]; t.save()
    t = T("popbox", 800, 400, "#efe8d8"); [t.rect(i*50, 0, 25, 400, "#b81e28") for i in range(16)]; [(t.circ(100+200*k, 210, 72, "#efe8d8"), t.text("POP", 100+200*k, 205, 44, "sans", True, c="#b81e28"), t.text("CORN", 100+200*k, 245, 40, "sans", True, c="#b81e28")) for k in range(4)]; t.save()
    t = T("clapper", 1000, 660, "#131316"); [t.line([(0, y), (1000, y)], "#e8e4da", 5) for y in (200, 330, 460)]; t.line([(500, 330), (500, 660)], "#e8e4da", 5)
    for s, x, y, z in (("PRODUCTION", 160, 60, 32), ("The Last Waltz at Midnight", 500, 160, 64), ("DIRECTOR", 130, 240, 30), ("G. ALDANE", 500, 300, 56), ("SCENE  12", 230, 420, 60), ("TAKE  31", 740, 420, 60), ("DEC 31", 230, 590, 70), ("NIGHT", 740, 590, 70)): t.text(s, x, y, z, "sans", c="#e8e4da")
    t.save()
    t = T("globe", 1024, 512, "#2f7a96"); R = random.Random(21); c = t.c
    for cx, cy, w, hh in ((220, 170, 90, 80), (290, 330, 50, 90), (520, 150, 60, 40), (545, 290, 65, 95), (690, 160, 150, 80), (850, 360, 60, 36), (500, 500, 500, 20)):
        c.new_path()
        for i in range(40): a = i*pi/20; k = R.uniform(.72, 1.15); c.line_to(cx+w*k*math.cos(a), cy+hh*k*math.sin(a))
        c.close_path(); t.col(R.choice(("#c9b25a", "#8fa857", "#c98f4a"))); c.fill_preserve(); t.col("#5a4a26"); c.set_line_width(2); c.stroke()
    for i in range(13): t.line([(i*85.3, 0), (i*85.3, 512)], "#1c4a5c", 1)
    for i in range(7): t.line([(0, i*85.3), (1024, i*85.3)], "#1c4a5c", 1)
    t.save()

LABS = (("lab_a", "#1c3f6b", "COCOA", "Harbor Brand"), ("lab_b", "#8a1d28", "CHERRIES", "In Syrup"), ("lab_c", "#e0b13e", "BUTTER TOFFEE", "Port Ellery"), ("lab_d", "#e9e0c8", "CAKE FLOUR", "Twice Sifted"), ("lab_e", "#1f6f6c", "SEA SALT", "Coarse"), ("lab_f", "#5b2f7a", "PLUM JAM", "Teller & Co."), ("lab_g", "#d3702a", "MARMALADE", "Bitter Orange"), ("lab_h", "#23262e", "MOLASSES", "Dark"), ("lab_i", "#c9d6d2", "BAKING SODA", "Pure"), ("lab_j", "#97402a", "CINNAMON", "Ground"))
def labels():
    for n, bg, a, b in LABS:
        dark = sum(h(bg)) < 1.7; fg = "#f3e4bd" if dark else "#23304a"; t = T(n, 1024, 420, bg)
        for ox in (0, 512):
            t.rect(ox+18, 18, 476, 384, None, fg, 5); starpoly(t, ox+256, 92, 44, 18, 5, fg)
            for s in (-1, 1): [t.line([(ox+256+s*70, 92+q), (ox+256+s*210, 92+q)], fg, 3) for q in (-14, 0, 14)]
            t.text(a, ox+256, 222, 70 if len(a) < 8 else 54 if len(a) < 11 else 42, "sans", True, c=fg); t.text(b, ox+256, 282, 36, it=True, c=fg); t.rect(ox+18, 330, 476, 34, fg); t.text("PORT ELLERY", ox+256, 356, 24, "sans", True, c=bg)
        t.save()
def signs():
    t = T("chalk", 900, 640, "#1d2422"); t.text("TODAY", 450, 90, 70, bold=True, c="#ece6d4")
    for i, (a, b) in enumerate((("Midnight Cake", "4.50"), ("Star Cookies", "1.25"), ("Soft Pretzels", "2.00"), ("Hot Cocoa", "2.50"), ("Open till the count of ten", ""))): t.text(a, 60, 200+i*92, 52, it=True, al="l", c="#ece6d4"); t.text(b, 840, 200+i*92, 52, it=True, al="r", c="#e3b75a")
    t.save()
    t = T("bigcal", 700, 900, "#f1ead9"); t.rect(0, 0, 700, 330, "#1c3560"); starpoly(t, 350, 165, 120, 50, 5, "#e8c465"); t.text("DECEMBER", 350, 400, 58, bold=True, c="#a81e2a")
    for i in range(31): x, y = 70+((i+4) % 7)*93, 480+((i+4)//7)*82; t.text(str(i+1), x, y, 38, "sans", c="#26262e")
    t.circ(70+(34 % 7)*93, 480+(34//7)*82-13, 36, None, "#a81e2a", 6); t.save()
    t = T("notice", 600, 800, "#efe7d2"); t.text("POSTAL NOTICE", 300, 90, 56, bold=True, c="#a81e2a"); t.text("Last collection", 300, 170, 44, c="#23262e"); t.text("DEC. 31  ·  5 PM", 300, 240, 56, "sans", True, c="#23262e"); [t.line([(60, y), (540-(y % 90), y)], "#6b655a", 6) for y in range(310, 740, 34)]; t.save()
    t = T("deed", 700, 900, "#e6dabb"); t.text("DEED", 350, 120, 90, bold=True, c="#23262e"); t.text("Harbor Company to the Lane, 1905", 350, 180, 32, it=True, c="#23262e"); t.scribble(70, 260, 560, 11, 44, rnd=random.Random(6)); t.circ(560, 800, 54, "#a81e2a"); starpoly(t, 560, 800, 34, 14, 8, "#d8a050"); t.save()
    t = T("roman", 256, 256, "#e6c77a"); t.save()
    t = T("bunting", 512, 512, "#1c3f86"); [t.rect(0, i*128, 512, 64, "#b3202c") for i in range(4)]; t.save()
    t = T("morning", 960, 640, "#cfd9e6"); g = cairo.LinearGradient(0, 0, 0, 640); g.add_color_stop_rgb(0, *h("#9fbbdc")); g.add_color_stop_rgb(.6, *h("#f1e3cf")); g.add_color_stop_rgb(1, *h("#f7d9b4")); t.c.set_source(g); t.c.paint(); R = random.Random(4)
    for row, c in enumerate(("#a9b3c4", "#8390a6", "#5d6a80")):
        x = 0
        while x < 960: w = R.uniform(40, 100); q = R.uniform(150, 330)-row*50; t.rect(x, 560-q, w, q+100, c); x += w
    t.save()
    t = T("tile_check", 512, 512, "#e7e3d8"); [t.rect(i*64, j*64, 64, 64, "#22303c") for i in range(8) for j in range(8) if (i+j) % 2]; t.save()

FW = ["#ffcf6a", "#ff6a5a", "#6ad0ff", "#c08aff", "#7dffb0", "#ff9ad0", "#fff2c8"]
def burst(c, x, y, R, col, r, dens=1.):
    """one firework: glowing trails that droop a little"""
    q = h(col); n = int(r.randrange(38, 60)*dens); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_operator(cairo.OPERATOR_ADD)
    for i in range(n):
        a = 2*pi*i/n+r.uniform(-.06, .06); L = R*r.uniform(.72, 1.05); K = 22; px, py = x, y
        for k in range(1, K+1):
            t = k/K; d = L*(1-(1-t)**2.2); nx, ny = x+d*math.cos(a), y+d*math.sin(a)+R*.24*t*t
            if t > .22: v = (t-.2)/.8; c.set_source_rgba(*[min(1, z*.8+.25*v) for z in q], .10+.62*v**2); c.set_line_width(max(.8, R*.012*(.5+v))); c.move_to(px, py); c.line_to(nx, ny); c.stroke()
            px, py = nx, ny
        g = cairo.RadialGradient(px, py, 0, px, py, R*.045); g.add_color_stop_rgba(0, 1, 1, .95, .95); g.add_color_stop_rgba(.3, *q, .6); g.add_color_stop_rgba(1, *q, 0); c.set_source(g); c.arc(px, py, R*.045, 0, 2*pi); c.fill()
    g = cairo.RadialGradient(x, y, 0, x, y, R*1.5); g.add_color_stop_rgba(0, *q, .13); g.add_color_stop_rgba(1, *q, 0); c.set_source(g); c.arc(x, y, R*1.5, 0, 2*pi); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
def pictures():
    """fireworks over the rendered city: windows, frames, posters and postcards (run after city.py)"""
    from PIL import Image, ImageOps, ImageFilter, ImageEnhance, ImageChops
    B1 = ((300, 215, 185, 0), (745, 150, 150, 2), (1255, 150, 180, 1), (1620, 230, 170, 3), (985, 60, 70, 6), (1470, 80, 95, 4), (110, 110, 105, 5), (1820, 110, 110, 0), (560, 250, 80, 1), (1400, 300, 70, 6))
    B2 = ((420, 250, 190, 1), (960, 200, 235, 0), (1480, 240, 195, 2), (180, 160, 120, 3), (700, 120, 110, 4), (1230, 110, 105, 5), (1750, 170, 125, 6))
    def show(name, bursts, seed):
        v = Image.open(os.path.join(OUT, name+".png")).convert("RGB"); W, H_ = v.size; r = random.Random(seed); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H_); c = cairo.Context(s); c.set_source_rgb(0, 0, 0); c.paint(); k = W/1920
        for x, y, R, col in bursts: burst(c, x*k, y*k, R*k, FW[col], r)
        s.write_to_png("/tmp/_fw.png"); f = Image.open("/tmp/_fw.png").convert("RGB"); hz = int(H_*HORIZON); refl = ImageOps.flip(f.crop((0, 0, W, hz))).resize((W, H_-hz)).filter(ImageFilter.GaussianBlur(9*k)); refl = ImageEnhance.Brightness(refl).enhance(.42); lay = Image.new("RGB", (W, H_)); lay.paste(f, (0, 0)); lay.paste(refl, (0, hz)); a = ImageChops.add(v, lay); a.save(os.path.join(OUT, name+"_fw.png")); return a
    if os.path.exists(os.path.join(OUT, "vista2.png")): show("vista2", B2, 7)
    a = show("vista", B1, 12); W, H_ = a.size
    p = a.crop((int(W*.3), int(H_*.02), int(W*.3)+int(H_*.98*1.25), H_)).resize((1000, 800), 3); q = Image.new("RGB", (1000, 680), "#efe8d8"); q.paste(p.resize((950, 760), 3).crop((0, 60, 950, 690)), (25, 25)); t = T("_pc", 1000, 680, "#000000"); t.text("Greetings from Port Ellery", 500, 620, 58, it=True, bold=True, c="#ffe9ae"); t.save(); q = ImageChops.lighter(q, Image.open(os.path.join(OUT, "_pc.png")).convert("RGB")); q.save(os.path.join(OUT, "postcard.png"))
    g = ImageOps.colorize(ImageOps.autocontrast(p.convert("L"), 1), "#17120f", "#f1e6ca", "#94826a"); z = Image.new("RGB", (1000, 800), "#e8dfca"); z.paste(g.resize((900, 720), 3), (50, 40)); z.save(os.path.join(OUT, "photo.png"))
    for n, x0, lines, bg in (("poster_ball", .36, (("NEW YEAR'S EVE", 640, 62, True), ("at the Grand Meridian", 700, 36, False), ("W. LINDQVIST & ORCHESTRA", 790, 36, True)), "#16284e"), ("poster_film", .02, (("THE LAST WALTZ", 640, 60, True), ("in glorious color", 700, 36, False), ("ALL WEEK AT THE BIJOU", 790, 38, True)), "#6b1620"), ("poster_lane", .6, (("MIDNIGHT LANE", 640, 60, True), ("Bring in the year with us", 700, 36, False), ("STAR FALLS AT TWELVE", 790, 40, True)), "#1d4a4c")):
        im = a.crop((int(W*x0), 0, int(W*x0)+int(H_*.92*540/520), int(H_*.92))).resize((540, 520), 3); t = T(n, 600, 860, bg); [t.text(q, 300, y, zz, bold=b, c="#f2dfae") for (q, y, zz, b) in lines]; t.rect(18, 18, 564, 824, None, "#e0b75a", 5); t.save(); b = Image.open(os.path.join(OUT, n+".png")).convert("RGB"); b.paste(im, (30, 34)); b.save(os.path.join(OUT, n+".png"))
HORIZON = .81

if __name__ == "__main__":
    deco("wall_navy", "#16233f", "#8a7440"); deco("wall_teal", "#1d4346", "#a08a50"); deco("wall_plum", "#3a1f38", "#9a7a4c"); deco("wall_cream", "#d8cbaa", "#b39b62")
    carpet("rug_navy", "#17264a", "#b48a3c", "#d8c48c", "#7a1f2a"); carpet("rug_plum", "#4a1a34", "#c39a4a", "#e0cfa0", "#1f3a5a")
    clockface("clock1", 0, hands=(11, 52)); clockface("clock2", 1, "#ece0c4", (11, 40)); clockface("clock3", 2, "#dfe6e6", (11, 55), brand=""); clockface("clock4", 1, "#f4eedd", (11, 58)); clockface("clock9", 0, hands=(9, 2)); clockface("clock_a", 0, "#f6f1e2", (6, 30), brand=""); clockface("clock_b", 2, "#1a2440", (10, 9), "#f0e2b8", "")
    papers(); labels(); signs()
    from PIL import Image
    for n in ("cinema", "bakery"): Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "inside_"+n+".jpg")).save(os.path.join(OUT, "inside_"+n+".png"))
    if os.path.exists(os.path.join(OUT, "vista.png")): pictures()
