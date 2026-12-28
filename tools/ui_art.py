"""Menu pictures, falling leaves, sky lanterns, the gust-of-leaves overlay, icon, installer pictures and store covers,
all made from the renders. usage: python3 ui_art.py <renders> <logo_raw.png> <assets> <installer/assets> <store>"""
import sys, os, math, random, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
SRC, LOGO, A, INST, STORE = sys.argv[1:6]; rng = np.random.default_rng(5); [os.makedirs(d, exist_ok=True) for d in (A + "/art", INST, STORE)]
def src(*names):
    for n in names:
        if os.path.exists(f"{SRC}/{n}.png"): return Image.open(f"{SRC}/{n}.png").convert("RGB")
    raise SystemExit("missing render: " + names[0])
night = src("orchard_clean", "orchard"); day = src("farmstand_clean", "farmstand")
# the menu: the orchard on the night of the Lantern Walk, with nothing hidden in it
ImageEnhance.Brightness(night.resize((1920, 1080), Image.LANCZOS)).enhance(1.08).save(A + "/art/vista.jpg", quality=92)

# --- leaves, drawn flat with a little shading and veins
MAPLE = [(0, 1), (.12, .72), (.32, .86), (.3, .62), (.6, .7), (.48, .48), (.62, .4), (.36, .3), (.4, .16), (.12, .22), (.04, 0)]
MAPLE = MAPLE + [(-x, y) for x, y in reversed(MAPLE[:-1])]
OAK = [(0, 1), (.1, .88), (.2, .9), (.18, .76), (.3, .7), (.22, .56), (.32, .48), (.2, .38), (.26, .26), (.12, .2), (.06, .04)]
OAK = OAK + [(-x, y) for x, y in reversed(OAK)]
BIRCH = [(math.sin(t) * .34 * (1 - .25 * math.cos(t)), .5 - .5 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 40)]
def leaf(shape, c1, c2, n=128, seed=0):
    r = random.Random(seed); k = 4; N = n * k; im = Image.new("RGBA", (N, N)); d = ImageDraw.Draw(im)
    P = [(N / 2 + x * N * .78, N * .9 - y * N * .8) for x, y in shape]; d.polygon(P, fill=c1 + (255,))
    a = np.asarray(im).astype(np.float32); yy, xx = np.mgrid[0:N, 0:N] / N; t = np.clip((xx - .2) * .8 + (1 - yy) * .4 + .15 * np.sin(xx * 9 + seed), 0, 1)[..., None]
    a[..., :3] = a[..., :3] * (1 - t) + np.array(c2, np.float32) * t; a[..., :3] *= (.86 + .14 * rng.random((N, N))[..., None] ** .2)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); vc = tuple(int(v * .7) for v in c1) + (130,); base = (N / 2, N * .9)
    d.line([(N / 2, N * .98), (N / 2, N * .9 - .8 * N * .95)], fill=vc, width=k * 2)
    for x, y in shape[2::5]: d.line([(N / 2, N * .9 - y * N * .3), (N / 2 + x * N * .6, N * .9 - y * N * .66)], fill=vc, width=k)
    im = im.resize((n, n), Image.LANCZOS); return im.rotate(r.uniform(-20, 20), Image.BICUBIC)
COLS = [((178, 34, 18), (226, 96, 24)), ((214, 100, 20), (240, 170, 40)), ((222, 168, 34), (246, 214, 90)), ((150, 64, 26), (196, 110, 40)), ((120, 52, 24), (176, 96, 44))]
for i, (s, c) in enumerate(((MAPLE, COLS[0]), (OAK, COLS[1]), (MAPLE, COLS[2]), (BIRCH, COLS[3]))): leaf(s, *c, 96, i).save(A + f"/art/leaf_{i}.png")
# --- a gust of leaves over the whole picture
w, h = 1600, 900; r = random.Random(3); lay = Image.new("RGBA", (w, h), (40, 20, 8, 120))
bank = [leaf(r.choice((MAPLE, MAPLE, OAK, BIRCH)), *r.choice(COLS), 96, j) for j in range(40)]
for pas in range(3):
    top = Image.new("RGBA", (w, h))
    for i in range(380):
        l = bank[r.randrange(len(bank))]; s = int(r.uniform(46, 96) * (.8 + .15 * pas)); l = l.resize((s, int(s * r.uniform(.45, 1))), Image.LANCZOS).rotate(r.uniform(0, 360), Image.BICUBIC, expand=True)
        top.alpha_composite(l, (int(r.uniform(-60, w)), int(r.uniform(-60, h))))
    sh = Image.new("RGBA", (w, h)); sh.paste((0, 0, 0, 255), (4, 7), top.getchannel("A")); sh = sh.filter(ImageFilter.GaussianBlur(4)); sh.putalpha(sh.getchannel("A").point(lambda v: v // 2))
    lay = Image.alpha_composite(Image.alpha_composite(lay, sh), top)
lay.save(A + "/art/gust.png", optimize=True)
# --- a paper sky lantern, lit from inside
n = 4; W_, H_ = 96 * n, 128 * n; im = Image.new("RGBA", (W_, H_)); m = Image.new("L", (W_, H_)); ImageDraw.Draw(m).polygon([(W_ * .12, H_ * .06), (W_ * .88, H_ * .06), (W_ * .72, H_ * .86), (W_ * .28, H_ * .86)], fill=255)
m = m.filter(ImageFilter.GaussianBlur(n * 2)); yy, xx = np.mgrid[0:H_, 0:W_] / np.array([H_, W_]).reshape(2, 1, 1); g = np.exp(-((xx - .5) ** 2 * 6 + (yy - .78) ** 2 * 3))
col = np.dstack([235 + 20 * g, 110 + 110 * g, 30 + 110 * g ** 2]) * (.62 + .38 * g[..., None]); ribs = (np.abs(np.sin(xx * math.pi * 5)) > .985)[..., None]; col = col * np.where(ribs, .82, 1)
im = Image.fromarray(np.dstack([col.clip(0, 255), np.asarray(m)]).astype(np.uint8)); ImageDraw.Draw(im).rectangle((W_ * .3, H_ * .84, W_ * .7, H_ * .88), fill=(90, 50, 20, 255))
im.resize((96, 128), Image.LANCZOS).save(A + "/art/sky_lantern.png")
# --- the shade under menus
s = np.zeros((270, 480, 4), np.uint8); y, x = np.mgrid[0:270, 0:480] / np.array([270, 480]).reshape(2, 1, 1); s[..., 0], s[..., 1], s[..., 2] = 20, 10, 4; s[..., 3] = np.clip(60 + 150 * np.clip((y - .4) * 1.6, 0, 1) ** 1.2 + 90 * (abs(x - .5) * 2) ** 2.4, 0, 215); Image.fromarray(s).save(A + "/art/shade.png")
# --- the logo with a soft shadow
L = np.asarray(Image.open(LOGO)).astype(np.float32); al = L[..., 3] / 255; shd = cv2.GaussianBlur(al, (0, 0), 14) * .85; fa = al + shd * (1 - al); rgb = (L[..., :3] * al[..., None] + np.array([20, 10, 4]) * (shd * (1 - al))[..., None]) / np.maximum(fa, 1e-4)[..., None]; logo = Image.fromarray(np.dstack([rgb, fa * 255]).clip(0, 255).astype(np.uint8)); logo = logo.crop(logo.getbbox()); logo.save(A + "/art/logo.png")
# --- icon: the copper maple leaf over the lantern-lit orchard
def icon(n=1024):
    k = night.width / 1920; q = int(700 * k); cx = night.width // 2; b = night.crop((cx - q // 2, int(80 * k), cx + q // 2, int(80 * k) + q)).resize((n, n), 3); b = ImageEnhance.Brightness(b).enhance(.9).convert("RGBA")
    m = Image.new("L", (n * 2, n * 2), 0); ImageDraw.Draw(m).rounded_rectangle((8, 8, 2 * n - 8, 2 * n - 8), 400, fill=255); m = m.resize((n, n), 3); im = Image.alpha_composite(b, Image.new("RGBA", (n, n), (30, 14, 4, 90)))
    raw = Image.open(LOGO); W_, H_ = raw.size; e = raw.crop((int(W_ * .42), 0, int(W_ * .58), int(H_ * .45))); e = e.crop(e.getbbox()); e = Image.merge("RGBA", (*ImageEnhance.Color(e.convert("RGB")).enhance(1.6).split(), e.getchannel("A"))); r_ = int(n * .8); e = e.resize((int(e.width * r_ / e.height), r_), 3); px, py = (n - e.width) // 2, (n - r_) // 2
    yy, xx = np.mgrid[0:n, 0:n]; g = np.exp(-np.hypot(xx - n / 2, yy - n / 2) / (n * .2)); im = Image.fromarray(np.dstack([(np.asarray(im)[..., :3] + g[..., None] * np.array([255, 170, 70]) * .8).clip(0, 255), np.full((n, n), 255)]).astype(np.uint8))
    sh = Image.new("RGBA", (n, n)); sh.paste((0, 0, 0, 190), (px + 12, py + 18), e.getchannel("A")); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14))); lay = Image.new("RGBA", (n, n)); lay.paste(e, (px, py)); im = Image.alpha_composite(im, lay)
    im = np.asarray(im).copy(); im[..., 3] = np.asarray(m); o = Image.fromarray(im); ImageDraw.Draw(o).rounded_rectangle((10, 10, n - 10, n - 10), 194, outline=(224, 160, 80, 255), width=16); return o
ic = icon(); ic.save("icon-1024.png"); [ic.resize((s, s), 1).save(A + f"/art/icon_{s}.png") for s in (16, 32, 48, 256)]; ic.resize((256, 256), 1).save(INST + "/maplelane.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
# --- covers for the launcher, and the installer's pictures
def cover(b, w, h, cx, lw, ly, dark=.5, cy=.5):
    b = b.convert("RGB"); k = max(w / b.width, h / b.height); b = b.resize((int(b.width * k + 1), int(b.height * k + 1)), Image.LANCZOS); x = int(np.clip(b.width * cx - w / 2, 0, b.width - w)); y = int(np.clip(b.height * cy - h / 2, 0, b.height - h)); b = b.crop((x, y, x + w, y + h)); g = np.asarray(b).astype(np.float32); t = np.linspace(0, 1, h)[:, None, None]; g *= 1 - dark * np.clip((t - .5) * 2.4, 0, 1); b = Image.fromarray(g.clip(0, 255).astype(np.uint8))
    if lw: l = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS); b.paste(l, (int(ly[0] * w - lw / 2), int(ly[1] * h - l.height / 2)), l)
    return b
cover(night, 480, 600, .5, 440, (.5, .8), .85).save(STORE + "/cover.jpg", quality=92); cover(day, 1600, 540, .5, 0, (0, 0), .0, .55).save(STORE + "/hero.jpg", quality=92); ic.resize((256, 256), 1).save(STORE + "/icon.png")
for s, (a, b) in {100: (164, 314), 150: (246, 459), 200: (328, 604)}.items():
    cover(night, a, b, .5, int(a * .93), (.5, .82), .8).save(INST + f"/wizard-maplelane-{s}.bmp"); ic2 = ic.resize((55 * s // 100,) * 2, 1); bg = Image.new("RGB", ic2.size, "white"); bg.paste(ic2, (0, 0), ic2); bg.save(INST + f"/small-maplelane-{s}.bmp")
print("ui art done")
