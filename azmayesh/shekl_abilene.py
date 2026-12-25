from __future__ import annotations

import json
import math
import os
import sys

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, INJA)

from drsynth.halghe import ejraye_halghe
from drsynth.madel import MAHALLI, Senario, marja_natije_jaryan
from drsynth.payeha import PAYEHA
from drsynth.shabake import MASIR_VAGHEI, nemune_zoo
from ghalam import (ABI, ABI_KAM, ABI_MIAN, BANAFSH, GHERMEZ, GHERMEZ_KAM, KAHROBA, KAMRANG, KHAKI, KHAKI_KAM, KHAT, KHAT_KAM, SABZ, SABZ_KAM,
                    SEFID, SIAH, azarakhsh, dayere, ghofl, hale, jabe, khat_rast, kontroler, masir, matn, panel, satrha, separ, zakhire, zarbdar)

AMRIKA = [(-124.7, 48.4), (-123.1, 48.2), (-122.8, 49.0), (-95.2, 49.0), (-94.6, 48.7), (-91.4, 48.1), (-88.4, 48.3), (-84.9, 46.9), (-84.6, 46.5),
          (-83.5, 45.9), (-82.5, 45.3), (-82.4, 43.0), (-83.1, 42.1), (-82.7, 41.7), (-79.0, 42.7), (-79.0, 43.3), (-76.8, 43.6), (-76.3, 44.2),
          (-75.0, 45.0), (-71.5, 45.0), (-70.3, 45.9), (-69.2, 47.5), (-67.8, 47.1), (-67.8, 45.7), (-67.0, 44.9), (-69.0, 44.0), (-70.2, 43.6),
          (-70.8, 42.8), (-70.0, 41.8), (-71.2, 41.5), (-73.6, 41.0), (-74.0, 39.8), (-74.9, 38.9), (-75.2, 38.0), (-76.0, 36.9), (-75.5, 35.3),
          (-76.6, 34.6), (-78.0, 33.9), (-79.2, 33.2), (-81.0, 32.0), (-81.4, 30.7), (-80.5, 28.4), (-80.0, 26.8), (-80.4, 25.2), (-81.2, 25.2),
          (-81.8, 26.1), (-82.7, 27.6), (-82.7, 28.9), (-84.0, 30.1), (-85.3, 29.7), (-86.5, 30.4), (-88.0, 30.3), (-89.6, 30.2), (-89.2, 29.1),
          (-91.0, 29.2), (-93.8, 29.7), (-95.0, 29.1), (-97.2, 27.7), (-97.2, 25.9), (-99.1, 26.4), (-99.5, 27.5), (-101.4, 29.8), (-103.2, 29.0),
          (-104.5, 29.7), (-106.5, 31.8), (-108.2, 31.8), (-108.2, 31.3), (-111.1, 31.3), (-114.8, 32.5), (-117.1, 32.5), (-118.4, 33.8),
          (-120.6, 34.6), (-121.9, 36.6), (-122.5, 37.8), (-123.8, 39.3), (-124.4, 40.4), (-124.1, 43.0), (-124.0, 46.2)]
JAYE_NAM = {"Seattle": (20, 0, "start"), "Sunnyvale": (10, -26, "start"), "Los Angeles": (-16, 45, "start"), "Denver": (2.5, -24, "middle"), "Kansas City": (-5.5, -19, "middle"),
            "Houston": (14, 24, "start"), "Indianapolis": (14, 36, "start"), "Atlanta": (15, 6, "start"), "Washington DC": (14, 9, "start"),
            "Chicago": (0, -16, "middle"), "New York": (4, -15, "middle")}
JAYE_NAM_B = {"Sunnyvale": (7, -35, "start"), "Kansas City": (-5.5, -23, "middle")}
KHAK = "#EEF3F8"
AGHAB = 8.5


def barchasb(x, y, nam, vazn, lenger, zir):
    t = matn(x, y, nam, 15.5, SIAH, vazn, lenger)
    hashie = [t.replace(f'fill="{SIAH}"', f'fill="none" stroke="{rang}" stroke-width="4" stroke-linejoin="round"', 1) for rang in (SEFID, KHAK)]
    return f'{hashie[0]}<g clip-path="url(#{zir})">{hashie[1]}</g>{t}'


def nam_peyvand(nemune, u, v):
    return frozenset(nemune.etelaat["barchasb"][q] for q in (u, v))


def yek_panel(a, x0, harf, onvan, rang, nemune, siasat, t, masirha, sharh):
    gereh = json.load(open(os.path.join(MASIR_VAGHEI, "Abilene.json"), encoding="utf8"))["gereh"]
    def ja(lon, lat):
        return x0 + 11 + (lon + 125) * 7.75, 64 + (49.6 - lat) * 10.1
    xy = {i: ja(g["lon"], g["lat"]) for i, g in enumerate(gereh)}
    a.append(jabe(x0, 6, 488, 412, SEFID, KHAT_KAM, 14, 1.6))
    marz = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in (ja(*q) for q in AMRIKA)) + " Z"
    a.append(f'<defs><clipPath id="khak_{harf}"><path d="{marz}"/></clipPath></defs><path d="{marz}" fill="{KHAK}" stroke="{KHAT_KAM}" stroke-width="1.6" stroke-linejoin="round"/>')
    a.append(panel(x0 + 14, 40, harf, onvan, 21, rang))
    for l, (u, v) in enumerate(nemune.peyvandha):
        if l in nemune.darmaraz:
            a.append(hale(*xy[u], *xy[v], 16))
    for l, (u, v) in enumerate(nemune.peyvandha):
        sanjagh = nemune.sanjaghpazir(l) and siasat.sanjagh.get(l, [False] * len(nemune.T))[t]
        a.append(khat_rast(*xy[u], *xy[v], SABZ if sanjagh else "#8FA0B4", 5.4 if sanjagh else 3, None if nemune.tozi_kelid[l] == MAHALLI else "7 6"))
    for l, (u, v) in enumerate(nemune.peyvandha):
        if nemune.sanjaghpazir(l) and siasat.sanjagh.get(l, [False] * len(nemune.T))[t]:
            q, paeen = {frozenset({"Seattle", "Denver"}): (0.72, 0), frozenset({"Sunnyvale", "Denver"}): (0.5, 0.8)}.get(nam_peyvand(nemune, u, v), (0.5, -1.2))
            a.append(ghofl(xy[u][0] * (1 - q) + xy[v][0] * q, xy[u][1] * (1 - q) + xy[v][1] * q + paeen, 0.7))
    for mahfuz, rah in masirha:
        for u, v in zip(rah, rah[1:]):
            (x1, y1), (x2, y2) = xy[u], xy[v]
            d = math.hypot(x2 - x1, y2 - y1)
            ex, ey, nx, ny = (x2 - x1) / d, (y2 - y1) / d, -(y2 - y1) / d, (x2 - x1) / d
            p, q = (x1 + 11 * ex + 8 * nx, y1 + 11 * ey + 8 * ny), (x2 - 12 * ex + 8 * nx, y2 - 12 * ey + 8 * ny)
            khamidegi = 22 if nam_peyvand(nemune, u, v) == {"Sunnyvale", "Denver"} else 17
            k = ((x1 + x2) / 2 + khamidegi * nx, (y1 + y2) / 2 + khamidegi * ny)
            z = AGHAB / math.dist(k, q)
            q = (q[0] - (q[0] - k[0]) * z, q[1] - (q[1] - k[1]) * z)
            a.append(masir(f"M{p[0]:.1f} {p[1]:.1f} Q{k[0]:.1f} {k[1]:.1f} {q[0]:.1f} {q[1]:.1f}", ABI if mahfuz else GHERMEZ, 3.6, None, "n_abi" if mahfuz else "n_gh"))
    for v, (x, y) in xy.items():
        ghadimi, jadid = v in nemune.ghadimi, siasat.artegha[v][t]
        a.append(dayere(x, y, 9.5, KHAKI if ghadimi else (SABZ_KAM if jadid else SEFID), SIAH if ghadimi else (SABZ if jadid else KHAT), 2.8))
        nam = nemune.etelaat["barchasb"][v]
        dx, dy, lenger = JAYE_NAM_B.get(nam, JAYE_NAM[nam]) if harf == "b" else JAYE_NAM[nam]
        a.append(barchasb(x + dx, y + dy, nam.replace(" DC", ""), 700 if ghadimi else 400, lenger, f"khak_{harf}"))
        if v in nemune.etelaat["mahalha"]:
            a.append(kontroler(x - 1, y - 57, 0.62))
    for harf_h, l in (("A", 1), ("B", 6)):
        u, v = nemune.peyvandha[l]
        q = 0.4 if harf_h == "A" else 0.42
        x, y = xy[u][0] * (1 - q) + xy[v][0] * q, xy[u][1] * (1 - q) + xy[v][1] * q
        a.append(zarbdar(x, y, 8) if harf_h == "A" else azarakhsh(x, y, 1.15))
        a.append(dayere(x + 24, y - 3, 11.5, GHERMEZ, SEFID, 1.8) + matn(x + 24, y + 3, harf_h, 16, SEFID, 700, "middle"))
    for i, (harf_h, khob, neveshte) in enumerate(sharh):
        x = x0 + 12 + i * 235
        a.append(jabe(x, 340, 229, 68, ABI_KAM if khob else GHERMEZ_KAM, ABI_MIAN if khob else "#EFB9BB", 10, 1.4))
        a.append(dayere(x + 19, 358, 11.5, GHERMEZ, SEFID, 1.8) + matn(x + 19, 364, harf_h, 16, SEFID, 700, "middle"))
        a.append(separ(x + 19, 389, 0.52, ABI) if khob else ghofl(x + 19, 389, 0.74, GHERMEZ, True))
        a.append(satrha(x + 37, 358.5, neveshte, 15.4, SIAH, 20))


def sakhtan():
    nemune = nemune_zoo("Abilene", bazr=1)
    t = 5
    opp = PAYEHA["OPP"](nemune)
    drs = ejraye_halghe(nemune, ba_tashkhis=False).siasat
    A, B = Senario(dastdad=frozenset({1})), Senario(kharab=frozenset({6}))
    f0, f3 = nemune.jaryanha[0], nemune.jaryanha[3]

    def rah(siasat, f, senario):
        resid, i, mahfuz = marja_natije_jaryan(nemune, siasat, f, t, senario)
        assert resid
        return mahfuz, f.masirha_gereh[i]

    a = []
    do = [rah(opp, f3, A), rah(opp, f0, B)]
    yek_panel(a, 6, "a", "Opportunistic plan, phase 5", GHERMEZ, nemune, opp, t, do,
              [("A", False, ["The disrupted handshake", "falls back to classical", "keys, vector V1."]),
               ("B", False, ["The flow fails over", "through legacy", "Indianapolis, vector V2."])])
    se = [rah(drs, f3, A), rah(drs, f0, B)]
    yek_panel(a, 506, "b", "DRSynth plan, phase 5", SABZ, nemune, drs, t, se,
              [("A", True, ["The pinned link fails", "closed. The flow takes", "protected links."]),
               ("B", True, ["The backups avoid the", "legacy switch. The flow", "stays protected."])])
    y = 446
    a.append(dayere(20, y - 6, 8, SABZ_KAM, SABZ, 2.6) + matn(36, y, "upgraded switch", 16.5, KAMRANG))
    a.append(dayere(20, y + 22, 8, KHAKI, SIAH, 2.6) + matn(36, y + 28, "legacy switch", 16.5, KAMRANG))
    a.append(hale(200, y - 6, 226, y - 6, 15) + matn(242, y, "exposed link", 16.5, KAMRANG))
    a.append(khat_rast(196, y + 22, 232, y + 22, "#8FA0B4", 3, "7 6") + matn(242, y + 28, "controller-keyed link", 16.5, KAMRANG))
    a.append(khat_rast(432, y - 6, 470, y - 6, SABZ, 5.4) + ghofl(451, y - 7, 0.6) + matn(480, y, "pinned link", 16.5, KAMRANG))
    a.append(kontroler(451, y + 23.5, 0.44) + matn(480, y + 28, "controller site", 16.5, KAMRANG))
    a.append(khat_rast(628, y - 6, 665 - AGHAB, y - 6, GHERMEZ, 3.6, None, "n_gh") + matn(676, y, "classical path after the event", 16.5, KAMRANG))
    a.append(khat_rast(628, y + 22, 665 - AGHAB, y + 22, ABI, 3.6, None, "n_abi") + matn(676, y + 28, "protected path after the event", 16.5, KAMRANG))
    zakhire("shekl4_abilene", 1000, 486, a)
    return {"opp": [q[0] for q in do], "drs": [q[0] for q in se]}


if __name__ == "__main__":
    print(sakhtan())
