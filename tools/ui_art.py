"""Menu pictures, the confetti overlay, glass texture, icon, installer pictures and store covers, all made from the renders.
usage: python3 ui_art.py <renders> <logo_raw.png> <assets> <installer/assets> <store>"""
import sys, os, math, random, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
SRC, LOGO, A, INST, STORE = sys.argv[1:6]; rng = np.random.default_rng(5); [os.makedirs(d, exist_ok=True) for d in (A + "/art", INST, STORE)]
def noise(w, h, s, o=5):
    out = np.zeros((h, w), np.float32); a = 1
    for i in range(o): k = max(2, int(s / 2 ** i)); out += a * cv2.resize(rng.random((h // k + 3, w // k + 3), np.float32), (w, h), interpolation=cv2.INTER_CUBIC); a *= .55
    out -= out.min(); return out / out.max()
vista = Image.open(SRC + "/vista.png").convert("RGB").resize((1920, 1080), 3); vista.save(A + "/art/vista.jpg", quality=92); fw = Image.open(SRC + "/vista_fw.png").convert("RGB")
# --- a burst of confetti that covers the picture
w, h = 1600, 900; r = random.Random(3); lay = Image.new("RGBA", (w, h), (12, 18, 40, 150)); cols = ("#c81e3a", "#1f4fa8", "#e3ac2a", "#5b2f8f", "#17908f", "#efe8da", "#e0663a")
for pas in range(3):
    top = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(top)
    for i in range(1500):
        x, y, s, a = r.uniform(-20, w + 20), r.uniform(-20, h + 20), r.uniform(13, 26) * (.8 + .2 * pas), r.uniform(0, 6.28); k = r.uniform(.35, 1); c = tuple(int(int(r.choice(cols).lstrip("#")[j:j + 2], 16) * 1) for j in (0, 2, 4)); f = r.uniform(.62, 1.15); c = tuple(min(255, int(v * f)) for v in c)
        q = [(x + (px * math.cos(a) - py * k * math.sin(a)) * s, y + (px * math.sin(a) + py * k * math.cos(a)) * s) for px, py in ((-.7, -.45), (.7, -.45), (.7, .45), (-.7, .45))]; d.polygon(q, fill=c + (255,))
    sh = Image.new("RGBA", (w, h)); sh.paste((0, 0, 0, 255), (3, 5), top.getchannel("A")); sh = sh.filter(ImageFilter.GaussianBlur(3)); sh.putalpha(sh.getchannel("A").point(lambda v: v // 2)); lay = Image.alpha_composite(Image.alpha_composite(lay, sh), top)
lay.quantize(200).save(A + "/art/confetti.png")
# --- table, frame, shade
Image.open(SRC + "/desk.png").convert("RGB").save(A + "/art/desk.jpg", quality=91); ImageEnhance.Brightness(Image.open(SRC + "/wood.png").convert("RGB").crop((0, 90, 1920, 990)).resize((1920, 1080), 3)).enhance(1.25).save(A + "/art/wood.jpg", quality=92); Image.open(SRC + "/street.png").convert("RGB").save(A + "/art/street.jpg", quality=90)
s = np.zeros((270, 480, 4), np.uint8); y, x = np.mgrid[0:270, 0:480] / np.array([270, 480]).reshape(2, 1, 1); s[..., 0], s[..., 1], s[..., 2] = 4, 7, 22; s[..., 3] = np.clip(60 + 150 * np.clip((y - .4) * 1.6, 0, 1) ** 1.2 + 90 * (abs(x - .5) * 2) ** 2.4, 0, 215); Image.fromarray(s).save(A + "/art/shade.png")
# --- rippled art glass, tinted by the game
n = noise(900, 1080, 150, 6); m = cv2.GaussianBlur(n, (0, 0), 3); gx, gy = np.gradient(m); v = 200 + (gx + gy) * 4200 + 34 * (noise(900, 1080, 420, 3) - .5); bub = np.zeros((1080, 900), np.float32)
for i in range(260): cv2.circle(bub, (int(rng.uniform(0, 900)), int(rng.uniform(0, 1080))), int(rng.uniform(1, 4)), float(rng.uniform(20, 60)), 1, cv2.LINE_AA)
Image.fromarray((v + bub).clip(95, 255).astype(np.uint8)).convert("RGB").save(A + "/art/glasstex.jpg", quality=92)
# --- the logo with a soft shadow
L = np.asarray(Image.open(LOGO)).astype(np.float32); al = L[..., 3] / 255; shd = cv2.GaussianBlur(al, (0, 0), 14) * .85; fa = al + shd * (1 - al); rgb = (L[..., :3] * al[..., None] + np.array([4, 7, 20]) * (shd * (1 - al))[..., None]) / np.maximum(fa, 1e-4)[..., None]; logo = Image.fromarray(np.dstack([rgb, fa * 255]).clip(0, 255).astype(np.uint8)); logo = logo.crop(logo.getbbox()); logo.save(A + "/art/logo.png")
# --- icon: the star over the clock tower
def icon(n=1024):
    k = fw.width / 1920; q = int(560 * k); cx = fw.width // 2; b = fw.crop((cx - q // 2, int(130 * k), cx + q // 2, int(130 * k) + q)).resize((n, n), 3); b = ImageEnhance.Brightness(b).enhance(1.05).convert("RGBA")
    m = Image.new("L", (n * 2, n * 2), 0); ImageDraw.Draw(m).rounded_rectangle((8, 8, 2 * n - 8, 2 * n - 8), 400, fill=255); m = m.resize((n, n), 3); im = Image.alpha_composite(b, Image.new("RGBA", (n, n), (6, 12, 40, 70)))
    raw = Image.open(LOGO); W_, H_ = raw.size; e = raw.crop((int(W_ * .405), 0, int(W_ * .595), int(H_ * .47))); e = e.crop(e.getbbox()); r_ = int(n * .92); e = e.resize((int(e.width * r_ / e.height), r_), 3); px, py = (n - e.width) // 2, (n - r_) // 2
    yy, xx = np.mgrid[0:n, 0:n]; g = np.exp(-np.hypot(xx - n / 2, yy - n / 2) / (n * .19)); im = Image.fromarray(np.dstack([(np.asarray(im)[..., :3] + g[..., None] * np.array([255, 190, 90]) * .95).clip(0, 255), np.full((n, n), 255)]).astype(np.uint8))
    sh = Image.new("RGBA", (n, n)); sh.paste((0, 0, 0, 190), (px + 12, py + 18), e.getchannel("A")); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14))); lay = Image.new("RGBA", (n, n)); lay.paste(e, (px, py)); im = Image.alpha_composite(im, lay)
    im = np.asarray(im).copy(); edge = np.asarray(m) ; im[..., 3] = edge; o = Image.fromarray(im); ImageDraw.Draw(o).rounded_rectangle((10, 10, n - 10, n - 10), 194, outline=(224, 178, 92, 255), width=16); return o
ic = icon(); ic.save("icon-1024.png"); [ic.resize((s, s), 1).save(A + f"/art/icon_{s}.png") for s in (16, 32, 48, 256)]; ic.resize((256, 256), 1).save(INST + "/midnightlane.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
# --- covers for the launcher, and the installer's pictures
def cover(b, w, h, cx, lw, ly, dark=.5):
    b = b.convert("RGB"); k = max(w / b.width, h / b.height); b = b.resize((int(b.width * k + 1), int(b.height * k + 1)), 3); x = int(np.clip(b.width * cx - w / 2, 0, b.width - w)); y = (b.height - h) // 2; b = b.crop((x, y, x + w, y + h)); g = np.asarray(b).astype(np.float32); t = np.linspace(0, 1, h)[:, None, None]; g *= 1 - dark * np.clip((t - .5) * 2.4, 0, 1); b = Image.fromarray(g.astype(np.uint8))
    if lw: l = logo.resize((lw, int(logo.height * lw / logo.width)), 3); b.paste(l, (int(ly[0] * w - lw / 2), int(ly[1] * h - l.height / 2)), l)
    return b
cover(fw, 480, 600, .5, 440, (.5, .8), .85).save(STORE + "/cover.jpg", quality=92); P = A + "/art/still_rooftop.jpg"; hero = cover(Image.open(P) if os.path.exists(P) else fw, 1600, 540, .5, 0, (0, 0), .0); hero.save(STORE + "/hero.jpg", quality=92); ic.resize((256, 256), 1).save(STORE + "/icon.png")
for s, (a, b) in {100: (164, 314), 150: (246, 459), 200: (328, 604)}.items(): cover(fw, a, b, .5, int(a * .93), (.5, .82), .8).save(INST + f"/wizard-midnightlane-{s}.bmp"); ic2 = ic.resize((55 * s // 100,) * 2, 1); bg = Image.new("RGB", ic2.size, "white"); bg.paste(ic2, (0, 0), ic2); bg.save(INST + f"/small-midnightlane-{s}.bmp")
