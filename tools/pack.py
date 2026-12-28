"""Turns the raw renders into the game's assets.
usage: python3 pack.py <renders folder> <assets folder> [place ...]
For every hidden thing it cuts a sprite, and a soft-edged patch of the empty scene that makes the thing (and its shadow
and glints) disappear when it's found."""
import sys, json, os, numpy as np, cv2
from PIL import Image
SRC, OUT = sys.argv[1], sys.argv[2]; places = sys.argv[3:] or "mill farmstand schoolhouse pieshop sewingroom fair maze orchard".split()
# things with look-alikes in the scenery stay as scenery: asking for them would be unfair
TWINS = {}
def closest(a, g):
    """the most telling little square of a sprite, for close-up searches: well filled, with some detail in it"""
    h, w = a.shape; n = int(max(26, .44 * max(w, h))); best = (-1, 0, 0); st = max(2, n // 9)
    for y in range(min(0, h - n), max(0, h - n) + 1, st):
        for x in range(min(0, w - n), max(0, w - n) + 1, st):
            s = (slice(max(0, y), y + n), slice(max(0, x), x + n)); m = a[s]; f = m.sum() / n / n
            if m.any(): best = max(best, (min(f, .85) * (6 + float(g[s][m > 0].std())), x, y))
    return [int(best[1]), int(best[2]), n]
for p in places:
    full = cv2.imread(f"{SRC}/{p}.png")[:, :, :3]; clean = cv2.imread(f"{SRC}/{p}_clean.png")[:, :, :3]; ids = np.asarray(Image.open(f"{SRC}/{p}_id.png")).copy(); meta = [m for m in json.load(open(f"{SRC}/{p}.json")) if m["name"] not in TWINS.get(p, ())]; H, W = ids.shape
    d = f"{OUT}/places/{p}"; os.makedirs(d, exist_ok=True); keep = {m["id"] for m in meta}
    for f in os.listdir(d): os.remove(f"{d}/{f}")
    raw = ids.copy(); ids[~np.isin(ids, list(keep))] = 0
    diff = cv2.GaussianBlur(np.abs(full.astype(np.int16) - clean).max(2).astype(np.float32), (0, 0), 2.2)
    # which thing is each pixel closest to?
    inv = (raw == 0).astype(np.uint8); dist, lab = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); lut = np.zeros(lab.max() + 1, np.uint8); lut[lab[raw > 0]] = raw[raw > 0]; near = lut[lab]
    cv2.imwrite(f"{d}/scene.jpg", full, [cv2.IMWRITE_JPEG_QUALITY, 93, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); things = []; left = 0
    for m in meta:
        i = m["id"]; x0, y0, x1, y1 = m["box"]; mask = (ids == i).astype(np.uint8); r = int(max(60, .8 * max(x1 - x0, y1 - y0))); X0, Y0, X1, Y1 = max(0, x0 - r), max(0, y0 - r), min(W, x1 + r), min(H, y1 + r); sl = (slice(Y0, Y1), slice(X0, X1))
        # sprite with a soft edge
        px0, py0, px1, py1 = max(0, x0 - 3), max(0, y0 - 3), min(W, x1 + 3), min(H, y1 + 3); a = cv2.GaussianBlur(mask[py0:py1, px0:px1].astype(np.float32), (0, 0), .8); a = np.clip((a - .25) * 1.7, 0, 1); cv2.imwrite(f"{d}/{m['name']}_s.png", np.dstack([full[py0:py1, px0:px1], (a * 255).astype(np.uint8)]))
        # eraser: the thing itself, plus nearby shadow and shine that belongs to it
        core = cv2.dilate(mask[sl], np.ones((9, 9), np.uint8)); mine = (near[sl] == i) | (core > 0); fall = np.clip(1 - (dist[sl] - r * .55) / (r * .45), 0, 1); s = np.clip((diff[sl] - 2.5) / 5, 0, 1) * mine * fall
        s = cv2.GaussianBlur(cv2.dilate(s.astype(np.float32), np.ones((7, 7))), (0, 0), 4); al = np.maximum(np.clip(s, 0, 1), cv2.GaussianBlur(core.astype(np.float32), (0, 0), 1.4)); al[mask[sl] > 0] = 1
        other = (raw[sl] > 0) & (raw[sl] != i); al[other] = 0                       # never wipe a neighbour
        ys, xs = np.nonzero(al > .02); a0, b0, a1, b1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; al = al[b0:b1, a0:a1]; q = clean[sl][b0:b1, a0:a1].copy(); q[al <= .004] = 0
        cv2.imwrite(f"{d}/{m['name']}_e.png", np.dstack([q, (al * 255).astype(np.uint8)])); things.append(dict(close=closest(mask[py0:py1, px0:px1], cv2.cvtColor(full[py0:py1, px0:px1], cv2.COLOR_BGR2GRAY)), id=i, name=m["name"], label=m["label"], box=[px0, py0, px1, py1], erase=[int(X0 + a0), int(Y0 + b0), int(X0 + a1), int(Y0 + b1)]))
    Image.fromarray(ids).save(f"{d}/ids.png", optimize=False); json.dump(things, open(f"{d}/things.json", "w"))
    cv2.imwrite(f"{OUT}/art/still_{p}.jpg", cv2.resize(full, (1920, 1080), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90]); b = cv2.resize(full, (640, 360), interpolation=cv2.INTER_AREA); cv2.imwrite(f"{OUT}/art/blur_{p}.jpg", cv2.GaussianBlur(b, (0, 0), 5), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(p, W, H, len(things), "things", sum(os.path.getsize(f"{d}/{f}") for f in os.listdir(d)) // 1024, "KB", min((int((ids == t["id"]).sum()), t["name"]) for t in things))
