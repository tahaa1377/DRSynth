from __future__ import annotations

import json
import os

from ghalam import (GHERMEZ, KAHROBA, KAMRANG, KHAT, KHAT_KAM, RISHE, SABZ, SEFID, SIAH, dayere, jabe, khat_rast, matn, panel,
                    zakhire)


def ba_hale(neveshte):
    return neveshte.replace("<text ", '<text stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round" paint-order="stroke" ', 1)


def shekl_moghayese():
    d = json.load(open(os.path.join(RISHE, "natayej", "kholase_moshabeh.json")))
    W, H = 1000, 470
    a = [jabe(6, 6, 440, 458, SEFID, KHAT_KAM, 14, 1.6), jabe(456, 6, 538, 458, SEFID, KHAT_KAM, 14, 1.6)]
    a.append(panel(20, 38, "a", "What stays exposed or breaks", 20, GHERMEZ))
    x0, y0, pw, ph = 74, 402, 348, 330

    def ja(x, y):
        return x0 + x / 7.0 * pw, y0 - y / 100.0 * ph

    for y in (0, 25, 50, 75, 100):
        a.append(khat_rast(x0, ja(0, y)[1], x0 + pw, ja(0, y)[1], "#E3E9F0", 1.4, sar="butt") + (matn(x0 - 14, ja(0, y)[1] + 6, str(y), 16.5, KAMRANG, 400, "end") if y else ""))
    for x in range(8):
        a.append(matn(ja(x, 0)[0], y0 + 28, str(x), 16.5, KAMRANG, 400, "middle"))
    a.append(khat_rast(x0, y0, x0 + pw, y0, KHAT, 2, sar="butt") + khat_rast(x0, y0, x0, y0 - ph, KHAT, 2, sar="butt"))
    a.append(matn(x0 + pw / 2, y0 + 51, "pairs that one benign fault disconnects, %", 17, KAMRANG, 400, "middle"))
    a.append(matn(28, y0 - ph / 2, "committed pairs open to downgrade, %", 17, KAMRANG, 400, "middle", -90))
    x, y = ja(0, 0)
    a.append(f'<path d="M{x} {y} m0 -46 a46 46 0 0 1 46 46 L{x} {y} Z" fill="{SABZ}" opacity="0.14"/>')
    barha = {"OPP": (15, 7, "start"), "STATIC": (12, 28, "middle"), "DEPEND": (-14, 6, "end"), "LINK": (-14, 6, "end"), "PIN": (4, -16, "middle")}
    for nam in ("OPP", "DEPEND", "STATIC", "LINK", "PIN", "GATE", "GREEDY"):
        x, y = ja(d[nam]["ghat"], d[nam]["afsha"])
        rang = GHERMEZ if d[nam]["afsha"] > 1 else KAHROBA
        a.append(dayere(x, y, 9, rang, SEFID, 2))
        if nam in barha:
            dx, dy, lenger = barha[nam]
            a.append(ba_hale(matn(x + dx, y + dy, nam, 18, rang, 700, lenger)))
    xg, yg = ja(d["GREEDY"]["ghat"], 0)
    xt, yt = ja(d["GATE"]["ghat"], 0)
    a.append(khat_rast(xg + 4, yg - 11, xg + 34, yg - 52, KAHROBA, 1.8) + matn(xg + 38, yg - 52, "GREEDY", 18, KAHROBA, 700))
    a.append(khat_rast(xt + 1, yt - 12, xt + 24, yt - 84, KAHROBA, 1.8) + ba_hale(matn(xt + 28, yt - 86, f"GATE, misses {d['GATE']['dir']:.1f} %", 18, KAHROBA, 700)))
    x, y = ja(0, 0)
    a.append(f'<g transform="translate({x},{y})"><path d="M0 -15 L4.4 -4.8 L15 -4 L6.8 3 L9.4 13.6 L0 7.8 L-9.4 13.6 L-6.8 3 L-15 -4 L-4.4 -4.8 Z" fill="{SABZ}" stroke="#FFFFFF" stroke-width="2"/></g>')
    a.append(khat_rast(x + 2, y - 18, x + 12, y - 128, SABZ, 1.8) + matn(x + 16, y - 130, "DRSynth, at the origin", 18, SABZ, 700))
    a.append(panel(470, 38, "b", "What 160 instances receive", 20, SABZ))
    radif = [("OPP", "default behavior"), ("DEPEND", "dependency order"), ("STATIC", "upgraded paths only"), ("LINK", "pinned links"),
             ("PIN", "all channels pinned"), ("GATE", "staged gates"), ("GREEDY", "expert heuristic"), ("DRSynth", "this paper")]
    n1, n2 = d["shodani"], d["nashodani"]
    gx, tul = 652, 326
    for i, (nam, sharh) in enumerate(radif):
        yy = 60 + i * 42
        manam = nam == "DRSynth"
        a.append(matn(470, yy + 14, nam, 17.5, SABZ if manam else SIAH, 700) + matn(470, yy + 33, sharh, 16, KAMRANG))
        xx = gx
        dorost = d[nam]["dorost"]
        for tedad, rang, rang_matn in ((dorost, SABZ, SEFID), (n1 - dorost, "#E9A3A6", SIAH), (n2, KAHROBA if manam else "#9AA7B8", SEFID if manam else SIAH)):
            if tedad:
                w = tul * tedad / (n1 + n2)
                a.append(f'<rect x="{xx:.1f}" y="{yy + 3}" width="{w:.1f}" height="29" fill="{rang}" stroke="#FFFFFF" stroke-width="2"/>')
                if w > 26:
                    a.append(matn(xx + w / 2, yy + 24, str(tedad), 17, rang_matn, 700, "middle"))
                xx += w
        if 0 < tul * dorost / (n1 + n2) <= 26:
            a.append(f'<rect x="{gx - 1}" y="{yy + 4}" width="{tul * dorost / (n1 + n2) + 1:.1f}" height="27" fill="{SABZ}"/>' + matn(gx - 7, yy + 24, str(dorost), 17, SABZ, 700, "end"))
    y = 414
    for xx, yy, rang, nam in ((470, y, SABZ, "correct plan"), (600, y, "#E9A3A6", "wrong plan, no warning"), (470, y + 28, "#9AA7B8", "conflict, no warning"),
                              (650, y + 28, KAHROBA, "conflict proved and explained")):
        a.append(f'<rect x="{xx}" y="{yy - 13}" width="15" height="15" rx="3.5" fill="{rang}"/>' + matn(xx + 21, yy, nam, 16.5, KAMRANG))
    zakhire("shekl_moghayese", W, H, a, panelha={"a": (0, 0, 451, H), "b": (451, 0, 549, H)})


if __name__ == "__main__":
    shekl_moghayese()
