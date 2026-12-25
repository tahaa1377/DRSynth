from __future__ import annotations

import math
import os
import re
import subprocess

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
POOSHE = os.path.join(RISHE, "nemudarha")
AGHAB = 7.5

FONT = "'Liberation Sans', Arial, 'DejaVu Sans', sans-serif"
RIAZI = "'Liberation Serif', 'Times New Roman', 'DejaVu Serif', serif"

SIAH = "#111111"
KAMRANG = "#333333"
KHAT = "#8A8A8A"
KHAT_KAM = "#BDBDBD"
SEFID = "#FFFFFF"
ABR = "#FBFBFB"
KHAKI, KHAKI_KAM = "#666666", "#F2F2F2"
SABZ, SABZ_KAM, SABZ_MIAN, SABZ_KHAT = "#2E7D32", "#DCEBD8", "#A5CB9A", "#7FAE6B"
GHERMEZ, GHERMEZ_KAM, GHERMEZ_KHAT = "#B5302B", "#F8D7D3", "#BF6059"
ABI, ABI_KAM, ABI_MIAN, ABI_KHAT = "#2F5C9B", "#DCE8F8", "#A9C0E2", "#6F8FBF"
BANAFSH, BANAFSH_KAM, BANAFSH_KHAT = "#6E4A8E", "#E6DCEC", "#9778AB"
NARENJI, NARENJI_KAM, NARENJI_KHAT = "#C46A00", "#FDE7CC", "#D49A3A"
KAHROBA, KAHROBA_KAM, KAHROBA_KHAT = "#8F6400", "#FFF3CF", "#D0B25A"
FIROZE, FIROZE_KAM, FIROZE_KHAT = "#17727C", "#D3ECEE", "#5BA0A8"
KEREM, KEREM_KHAT = "#FFF8EF", "#7A7A7A"
KHATHA = {ABI: ABI_KHAT, SABZ: SABZ_KHAT, GHERMEZ: GHERMEZ_KHAT, BANAFSH: BANAFSH_KHAT, NARENJI: NARENJI_KHAT,
          KAHROBA: KAHROBA_KHAT, FIROZE: FIROZE_KHAT, KHAKI: KHAKI, KAMRANG: KHAKI, SIAH: KHAKI}


def gozar(neveshte):
    return neveshte.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tikkeha(neveshte, andaze):
    khoruji, dy = [], 0.0
    for tikke in re.findall(r"\$[^$]*\$|\*\*[^*]+\*\*|[^$*]+|\*", neveshte):
        if tikke.startswith("$"):
            baghi = tikke[1:-1]
            for q in re.findall(r"_\{[^}]*\}|\^\{[^}]*\}|_.|\^.|[^_^]+", baghi):
                if q[0] in "_^":
                    andis = q[2:-1] if q[1] == "{" else q[1:]
                    jabeja = 0.26 * andaze if q[0] == "_" else -0.38 * andaze
                    khoruji.append(f'<tspan font-family="{RIAZI}" font-style="italic" font-size="{andaze * 0.72:.1f}" '
                                   f'dy="{jabeja - dy:.1f}">{gozar(andis)}</tspan>')
                    dy = jabeja
                else:
                    for w in re.findall(r"[A-Za-z\u0370-\u03FF\u2032]+|[^A-Za-z\u0370-\u03FF\u2032]+", q):
                        kaj = ' font-style="italic"' if re.match(r"[A-Za-z\u03B1-\u03C9]", w) else ""
                        khoruji.append(f'<tspan font-family="{RIAZI}"{kaj} font-size="{andaze * 1.06:.1f}" dy="{-dy:.1f}">{gozar(w)}</tspan>')
                        dy = 0.0
        elif tikke.startswith("**") and len(tikke) > 4:
            khoruji.append(f'<tspan font-weight="700" dy="{-dy:.1f}">{gozar(tikke[2:-2])}</tspan>')
            dy = 0.0
        else:
            khoruji.append(f'<tspan dy="{-dy:.1f}">{gozar(tikke)}</tspan>')
            dy = 0.0
    return "".join(khoruji)


def matn(x, y, neveshte, andaze=18, rang=SIAH, vazn=400, lenger="start", charkhesh=None, kaj=False, hale_sefid=0):
    charkh = f' transform="rotate({charkhesh} {x} {y})"' if charkhesh else ""
    sabk = ' font-style="italic"' if kaj else ""
    zir = f' stroke="#FFFFFF" stroke-width="{hale_sefid}" paint-order="stroke" stroke-linejoin="round"' if hale_sefid else ""
    dakhel = tikkeha(neveshte, andaze) if ("$" in neveshte or "**" in neveshte) else gozar(neveshte)
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{andaze}" font-weight="{vazn}" fill="{rang}" '
            f'text-anchor="{lenger}" xml:space="preserve"{charkh}{sabk}{zir}>{dakhel}</text>')


def satrha(x, y, fehrest, andaze=18, rang=SIAH, gam=None, lenger="start", vazn=400):
    gam = gam or andaze * 1.28
    return "\n".join(matn(x, y + i * gam, s, andaze, rang, vazn, lenger) for i, s in enumerate(fehrest))


def jabe(x, y, w, h, por=SEFID, khat=KHAT, gerd=4, zekhamat=1.6, khatchin=None, tireh=1.0, saye=False):
    dash = f' stroke-dasharray="{khatchin}"' if khatchin else ""
    zir = f'<rect x="{x + 3:.1f}" y="{y + 3.4:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{gerd}" fill="#000000" opacity="0.16"/>' if saye else ""
    return zir + (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{gerd}" fill="{por}" stroke="{khat}" '
                  f'stroke-width="{zekhamat}"{dash} opacity="{tireh}"/>')


def zarf(x, y, w, h, onvan=None, por=KEREM, khat=KEREM_KHAT, andaze=19, gerd=20, khatchin=None, dy=29):
    return jabe(x, y, w, h, por, khat, gerd, 1.5, khatchin) + (matn(x + w / 2, y + dy, onvan, andaze, SIAH, 700, "middle") if onvan else "")


def khane(x, y, w, h, neveshteha, por=SEFID, khat=KHAKI, andaze=17, vazn=400, gerd=3, saye=False, gam=None, zekhamat=1.6):
    gam = gam or andaze * 1.24
    y0 = y + h / 2 - (len(neveshteha) - 1) * gam / 2 + andaze * 0.35
    return jabe(x, y, w, h, por, khat, gerd, zekhamat, saye=saye) + satrha(x + w / 2, y0, neveshteha, andaze, SIAH, gam, "middle", vazn)


def zir_onvan(x, y, harf, onvan, andaze=20):
    return matn(x, y, f"({harf}) {onvan}", andaze, SIAH, 400, "middle")


def _hamvar(toul, d, g):
    n = max(1, int((toul + g + 0.5) // (d + g)))
    z = toul / (n * d + (n - 1) * g)
    return f"{d * z:.2f} {g * z:.2f}"


def khat_rast(x1, y1, x2, y2, rang=SIAH, zekhamat=2.0, khatchin=None, nok=None, tireh=1.0, sar="round"):
    if nok:
        toul = math.hypot(x2 - x1, y2 - y1)
        x2, y2 = x2 - (x2 - x1) / toul * AGHAB, y2 - (y2 - y1) / toul * AGHAB
        khatchin = _hamvar(toul - AGHAB, *map(float, khatchin.split())) if khatchin else None
    dash = f' stroke-dasharray="{khatchin}"' if khatchin else ""
    m = f' marker-end="url(#{nok})"' if nok else ""
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" fill="none" stroke="{rang}" stroke-width="{zekhamat}" '
            f'stroke-linecap="{sar}"{dash}{m} opacity="{tireh}"/>')


def khat_chin(x1, y1, x2, y2, rang=SIAH, zekhamat=2.0, d=9, g=7):
    return khat_rast(x1, y1, x2, y2, rang, zekhamat, _hamvar(math.hypot(x2 - x1, y2 - y1), d, g))


def _aghab(d):
    dastoorha = [(h, [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", b)]) for h, b in re.findall(r"([MLHVCQ])([^MLHVCQ]*)", d)]
    x = y = 0.0
    for h, v in dastoorha:
        ghabl = (x, y) if len(v) < 4 else (v[-4], v[-3])
        x, y = (v[-1], y) if h == "H" else (x, v[-1]) if h == "V" else v[-2:]
    toul = math.hypot(x - ghabl[0], y - ghabl[1])
    x, y = x - (x - ghabl[0]) / toul * AGHAB, y - (y - ghabl[1]) / toul * AGHAB
    dastoorha[-1] = (h, [x] if h == "H" else [y] if h == "V" else v[:-2] + [x, y])
    return " ".join(h + " ".join(f"{q:.2f}" for q in v) for h, v in dastoorha)


def masir(d, rang=SIAH, zekhamat=2.0, khatchin=None, nok=None, por="none", tireh=1.0):
    dash = f' stroke-dasharray="{khatchin}"' if khatchin else ""
    m = f' marker-end="url(#{nok})"' if nok else ""
    return (f'<path d="{_aghab(d) if nok else d}" fill="{por}" stroke="{rang}" stroke-width="{zekhamat}" stroke-linecap="round" '
            f'stroke-linejoin="round"{dash}{m} opacity="{tireh}"/>')


def taghsim(x1, x2, y):
    return khat_rast(x1, y, x2, y, "#444444", 1.5, "5 5", sar="butt")


def nokha():
    ajza = []
    for nam, rang in (("n_kam", KAMRANG), ("n_abi", ABI), ("n_gh", GHERMEZ), ("n_sb", SABZ), ("n_kah", KAHROBA),
                      ("n_ban", BANAFSH), ("n_nar", NARENJI), ("n_fir", FIROZE), ("n_siah", SIAH)):
        ajza.append(f'<marker id="{nam}" viewBox="0 0 12 10" refX="{11 - AGHAB / 1.25:g}" refY="5" markerUnits="userSpaceOnUse" markerWidth="15" markerHeight="12.5" '
                    f'orient="auto-start-reverse"><path d="M0 0L12 5L0 10L3.2 5z" fill="{rang}"/></marker>')
    for nam, r1, r2 in (("g_jolo", "#C9CED6", "#9AA3AF"), ("g_baghal", "#8B94A1", "#6A7380"), ("g_rooh", "#EEF1F4", "#D3D8DE"),
                        ("g_sjolo", "#A9D3A0", "#7DB873"), ("g_sbaghal", "#6BA262", "#4F8747"), ("g_srooh", "#E0F1DB", "#BFE0B7"),
                        ("g_kjolo", "#D9DDE3", "#AEB6C1"), ("g_kbaghal", "#8E97A4", "#5F6874"), ("g_krooh", "#F2F4F6", "#DDE1E6")):
        ajza.append(f'<linearGradient id="{nam}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{r1}"/><stop offset="1" stop-color="{r2}"/></linearGradient>')
    return "<defs>" + "".join(ajza) + "</defs>"


HASHUR = {"h_gh": ("#F2BDB8", "#C97068", 1), "h_kh": ("#D9DDE2", "#A3AAB5", -1), "h_kah": ("#F5D98C", "#C79A22", 0),
          "h_nar": ("#F7CD9B", "#D08A2E", -1)}


def mile(x, y, w, h, por, khat="#444444"):
    ajza = []
    if por in HASHUR:
        por, rang, jahat = HASHUR[por]
        khotut = []
        if jahat == 0:
            yy = y + 5
            while yy < y + h - 1:
                khotut.append(f"M{x:.1f} {yy:.1f} H{x + w:.1f}")
                yy += 7
        else:
            c = 6.0
            while c < w + h:
                u1, u2 = max(0.0, c - h), min(w, c)
                v1, v2 = c - u1, c - u2
                if jahat < 0:
                    v1, v2 = h - v1, h - v2
                khotut.append(f"M{x + u1:.1f} {y + v1:.1f} L{x + u2:.1f} {y + v2:.1f}")
                c += 9
        ajza.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{por}"/><path d="{" ".join(khotut)}" stroke="{rang}" stroke-width="1.2" fill="none"/>')
        por = "none"
    return "".join(ajza) + f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{por}" stroke="{khat}" stroke-width="1.1"/>'


def dayere(x, y, r, por=SEFID, khat=SIAH, zekhamat=1.8):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{por}" stroke="{khat}" stroke-width="{zekhamat}"/>'


def shomare(x, y, n, r=13, andaze=16, por=SEFID, khat=SIAH, rang=SIAH):
    return dayere(x, y, r, por, khat, 1.6) + matn(x, y + andaze * 0.36, str(n), andaze, rang, 700, "middle")


def neshane(x, y, neveshte, khat=GHERMEZ, por=SEFID, andaze=16, pahna=None):
    pahna = pahna or len(neveshte) * andaze * 0.62 + 12
    return (jabe(x - pahna / 2, y - andaze * 0.72, pahna, andaze * 1.44, por, khat, 3, 1.6)
            + matn(x, y + andaze * 0.36, neveshte, andaze, SIAH, 700, "middle"))


def svich(x, y, halat="jadid", s=1.0, barchasb=None, andaze=17):
    j, b, r, khat = {"jadid": ("g_sjolo", "g_sbaghal", "g_srooh", "#39702F"), "ghadimi": ("g_jolo", "g_baghal", "g_rooh", "#4D5561"),
                     "khonsa": ("g_jolo", "g_baghal", "g_rooh", "#4D5561")}[halat]
    por = 24 if barchasb is not None else 15
    w, dx, dy = 44, 11, 11
    x0, y0 = -(w + dx) / 2, -(por + dy) / 2 + dy
    z = 1.5 / s if s < 1 else 1.5
    ajza = [f'<path d="M{x0 + 3} {y0 + por + 3} h{w} l{dx} {-dy} v3 l{-dx} {dy} h{-w} z" fill="#000000" opacity="0.18"/>',
            f'<path d="M{x0} {y0} l{dx} {-dy} h{w} l{-dx} {dy} z" fill="url(#{r})" stroke="{khat}" stroke-width="{z:.2f}" stroke-linejoin="round"/>',
            f'<path d="M{x0 + w} {y0} l{dx} {-dy} v{por} l{-dx} {dy} z" fill="url(#{b})" stroke="{khat}" stroke-width="{z:.2f}" stroke-linejoin="round"/>',
            f'<path d="M{x0} {y0} h{w} v{por} h{-w} z" fill="url(#{j})" stroke="{khat}" stroke-width="{z:.2f}" stroke-linejoin="round"/>']
    cx, cy = x0 + (w + dx) / 2, y0 - dy / 2
    for a, c, sm in ((-3.6, 1.8, -1), (3.6, -1.8, 1)):
        yy = cy + c
        x1, x2 = cx + a - 9 * sm, cx + a + 9 * sm
        ajza.append(f'<path d="M{x1:.1f} {yy:.1f} H{x2 - 3 * sm:.1f}" stroke="{khat}" stroke-width="1.7"/><path d="M{x2 + 1.6 * sm:.1f} {yy:.1f} l{-5.4 * sm:.1f} -2.6 v5.2 z" fill="{khat}"/>')
    if barchasb is None:
        for i in range(4):
            ajza.append(f'<rect x="{x0 + 5 + i * 6.6:.1f}" y="{y0 + 5}" width="4.4" height="5" fill="{khat}" opacity="0.85"/>')
        ajza.append(f'<circle cx="{x0 + 34}" cy="{y0 + 7.5}" r="1.7" fill="#FFFFFF"/><circle cx="{x0 + 39}" cy="{y0 + 7.5}" r="1.7" fill="#FFFFFF"/>')
    else:
        ajza.append(matn(x0 + w / 2, y0 + por / 2 + andaze * 0.36, barchasb, andaze, SIAH, 700, "middle"))
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">{"".join(ajza)}</g>'


def kontroler(x, y, s=1.0, rang=None, kam=None):
    w, h, dx, dy = 27, 45, 13, 9
    x0, y0, khat = -(w + dx) / 2, -(h + dy) / 2 + dy, "#474F5A"
    ajza = [f'<path d="M{x0 + 3} {y0 + h + 3} h{w} l{dx} {-dy} v3 l{-dx} {dy} h{-w} z" fill="#000000" opacity="0.2"/>',
            f'<path d="M{x0} {y0} l{dx} {-dy} h{w} l{-dx} {dy} z" fill="url(#g_krooh)" stroke="{khat}" stroke-width="1.5" stroke-linejoin="round"/>',
            f'<path d="M{x0 + w} {y0} l{dx} {-dy} v{h} l{-dx} {dy} z" fill="url(#g_kbaghal)" stroke="{khat}" stroke-width="1.5" stroke-linejoin="round"/>',
            f'<path d="M{x0} {y0} h{w} v{h} h{-w} z" fill="url(#g_kjolo)" stroke="{khat}" stroke-width="1.5" stroke-linejoin="round"/>']
    for i in range(2):
        ajza.append(f'<rect x="{x0 + 4}" y="{y0 + 5 + i * 8}" width="{w - 8}" height="5" fill="#FFFFFF" stroke="{khat}" stroke-width="1"/>')
    ajza.append(f'<circle cx="{x0 + w - 6.5}" cy="{y0 + 25}" r="2.3" fill="#3E8E41"/>')
    ajza.append("".join(f'<path d="M{x0 + 5} {y0 + 32 + i * 3.8} h{w - 10}" stroke="{khat}" stroke-width="1.1"/>' for i in range(3)))
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">{"".join(ajza)}</g>'


def doshman(x, y, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            f'<path d="M0 -27 C-10 -27 -14 -19 -14 -10 C-14 -5 -12 -2 -10 1 C-20 4 -25 11 -26 23 H26 C25 11 20 4 10 1 C12 -2 14 -5 14 -10 C14 -19 10 -27 0 -27 Z" fill="#3B3F46" stroke="#1F2227" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<path d="M0 -20 C-7 -20 -9 -14 -9 -9 C-9 -3 -5 1 0 1 C5 1 9 -3 9 -9 C9 -14 7 -20 0 -20 Z" fill="#0F1114"/>'
            f'<path d="M-6 -10 L-1.6 -8 M6 -10 L1.6 -8" stroke="#E0524B" stroke-width="2.4" stroke-linecap="round"/>'
            f'<path d="M-15 8 H15 L17 24 H-17 Z" fill="#D5D9DF" stroke="#1F2227" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="16" r="3" fill="{GHERMEZ}"/></g>')


def ghofl(x, y, s=1.0, rang=SABZ, baz=False):
    halghe = ("M-7 -3 V-9 A7 7 0 0 1 6.4 -11.6" if baz else "M-7 -3 V-9 A7 7 0 0 1 7 -9 V-3")
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            f'<path d="{halghe}" fill="none" stroke="#FFFFFF" stroke-width="6.4" stroke-linecap="round"/><rect x="-11" y="-4" width="22" height="17" rx="2.6" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="3.4"/>'
            f'<path d="{halghe}" fill="none" stroke="{rang}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<rect x="-11" y="-4" width="22" height="17" rx="2.6" fill="{rang}"/>'
            f'<circle cx="0" cy="3" r="2.5" fill="#FFFFFF"/><rect x="-1.2" y="3.4" width="2.4" height="5" rx="1" fill="#FFFFFF"/></g>')


def kelid(x, y, s=1.0, rang=KAHROBA):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><circle cx="-8" cy="0" r="6.4" fill="none" stroke="{rang}" stroke-width="3.4"/>'
            f'<path d="M-1.4 0 H14 M8 0 V6 M13 0 V5" stroke="{rang}" stroke-width="3.4" fill="none" stroke-linecap="round"/></g>')


def separ(x, y, s=1.0, rang=SABZ, neshan="tik"):
    dakhel = (f'<path d="M-8 1 L-2 7 L9 -6" stroke="{rang}" stroke-width="4.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              if neshan == "tik" else
              f'<path d="M-7 -7 L7 7 M7 -7 L-7 7" stroke="{rang}" stroke-width="4.2" fill="none" stroke-linecap="round"/>')
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><path d="M0 -22 L18 -15 V0 C18 12 9 19 0 23 C-9 19 -18 12 -18 0 V-15 Z" '
            f'fill="#FFFFFF" stroke="{rang}" stroke-width="3.4" stroke-linejoin="round"/>{dakhel}</g>')


def zarbdar(x, y, r=9, rang=GHERMEZ, zekhamat=4.0):
    return (f'<g stroke-linecap="round"><path d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}" stroke="#FFFFFF" stroke-width="{zekhamat + 3.4}"/>'
            f'<path d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}" stroke="{rang}" stroke-width="{zekhamat}"/></g>')


def azarakhsh(x, y, s=1.0, rang=GHERMEZ):
    d = "M3 -17 L-8 3 H-1 L-4 17 L9 -4 H1.6 Z"
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><path d="{d}" fill="{rang}" stroke="#FFFFFF" stroke-width="5" '
            f'stroke-linejoin="round" paint-order="stroke"/><path d="{d}" fill="{rang}"/></g>')


def sanad(x, y, s=1.0, rang=KAMRANG):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><path d="M-14 -19 H6 L14 -11 V19 H-14 Z" fill="#FFFFFF" stroke="{rang}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M6 -19 V-11 H14" fill="none" stroke="{rang}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M-8 -4 H8 M-8 3 H8 M-8 10 H3" stroke="{rang}" stroke-width="2" stroke-linecap="round"/></g>')


def zarrebin(x, y, s=1.0, rang=KAMRANG):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><circle cx="-3" cy="-3" r="11" fill="#FFFFFF" stroke="{rang}" stroke-width="3"/>'
            f'<path d="M5.4 5.4 L15 15" stroke="{rang}" stroke-width="5" stroke-linecap="round"/></g>')


def achar(x, y, s=1.0, rang=KAMRANG):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s}) rotate(45)"><path d="M-4 -4 V14 A4 4 0 0 0 4 14 V-4 A9 9 0 0 0 7 -17 V-10 L0 -7 L-7 -10 V-17 A9 9 0 0 0 -4 -4 Z" '
            f'fill="{rang}"/></g>')


def charkhdande(x, y, s=1.0, rang=KAMRANG):
    dande = []
    for i in range(8):
        dande.append(f'<rect x="-3.4" y="-17" width="6.8" height="8" rx="1" fill="{rang}" transform="rotate({i * 45})"/>')
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">{"".join(dande)}<circle r="12" fill="{rang}"/><circle r="5" fill="#FFFFFF"/></g>')


def hale(x1, y1, x2, y2, zekhamat=16, rang="#F2A65A", tireh=0.42):
    return khat_rast(x1, y1, x2, y2, rang, zekhamat, tireh=tireh)


def _goruh(x, y, s, dakhel):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">{dakhel}</g>'


def anbar(x, y, s=1.0, rang=KAMRANG, kam=KHAKI_KAM):
    return _goruh(x, y, s, f'<path d="M-15 -13 V13 C-15 20 15 20 15 13 V-13" fill="{kam}" stroke="{rang}" stroke-width="2.2"/>'
                  f'<ellipse cx="0" cy="-13" rx="15" ry="5.8" fill="{SEFID}" stroke="{rang}" stroke-width="2.2"/>'
                  f'<path d="M-15 -4 C-15 3 15 3 15 -4 M-15 5 C-15 12 15 12 15 5" fill="none" stroke="{rang}" stroke-width="2"/>')


def pakat(x, y, neveshte, rang, kam, baz=False, pahna=None, andaze=16):
    pahna = pahna or len(neveshte) * andaze * 0.52 + 42
    chap = x - pahna / 2
    return (jabe(chap, y - 14, pahna, 28, kam, KHATHA[rang], 3, 1.6) + ghofl(chap + 17, y + 1.5, 0.62, rang, baz)
            + matn(chap + 31, y + andaze * 0.36, neveshte, andaze, SIAH))


def tarashe(x, y, s=1.0, rang=KAMRANG):
    pa = "".join(f'M{q} -18 V-12 M{q} 12 V18 M-18 {q} H-12 M12 {q} H18 ' for q in (-6, 0, 6))
    return _goruh(x, y, s, f'<path d="{pa}" stroke="{rang}" stroke-width="2.4" stroke-linecap="round"/><rect x="-12" y="-12" width="24" height="24" rx="2" '
                  f'fill="{SEFID}" stroke="{rang}" stroke-width="2.6"/><rect x="-5" y="-5" width="10" height="10" fill="{rang}"/>')


def rah(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<path d="M-14 11 C-2 11 -4 -11 14 -11" stroke="{rang}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                  f'<path d="M-14 11 H4 C14 11 14 2 14 -11" stroke="{rang}" stroke-width="2.2" fill="none" stroke-dasharray="4 5" stroke-linecap="round"/>'
                  f'<circle cx="-14" cy="11" r="5" fill="{SEFID}" stroke="{rang}" stroke-width="2.6"/><circle cx="14" cy="-11" r="5" fill="{rang}"/>')


def takhte(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<rect x="-13" y="-15" width="26" height="33" rx="2" fill="{SEFID}" stroke="{rang}" stroke-width="2.6"/>'
                  f'<rect x="-6" y="-19" width="12" height="8" rx="1.6" fill="{rang}"/>'
                  f'<path d="M-7 -2 L-4 1 L1 -5 M-7 9 L-4 12 L1 6 M5 0 H8 M5 10 H8" stroke="{rang}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def cheshm(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<path d="M-19 0 Q0 -19 19 0 Q0 19 -19 0 Z" fill="{SEFID}" stroke="{rang}" stroke-width="2.6" stroke-linejoin="round"/>'
                  f'<circle r="6.4" fill="{rang}"/><circle cx="2" cy="-2" r="2" fill="{SEFID}"/>')


def balon(x, y, s=1.0, rang=KAMRANG, kam=KHAKI_KAM):
    return _goruh(x, y, s, f'<path d="M-4 -17 V-5 L-14 12 Q-16 18 -9 18 H9 Q16 18 14 12 L4 -5 V-17" fill="{SEFID}" stroke="{rang}" stroke-width="2.6" stroke-linejoin="round"/>'
                  f'<path d="M-9.5 6 H9.5 L13 13 Q14 16.4 9 16.4 H-9 Q-14 16.4 -13 13 Z" fill="{rang}" opacity="0.5"/>'
                  f'<path d="M-7 -17 H7" stroke="{rang}" stroke-width="3" stroke-linecap="round"/>')


def parcham(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<path d="M-10 18 V-17" stroke="{rang}" stroke-width="3" stroke-linecap="round"/><path d="M-9 -16 H14 L8 -8 L14 0 H-9 Z" fill="{rang}"/>')


def ghif(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<path d="M-16 -14 H16 L5 2 V16 L-5 11 V2 Z" fill="{SEFID}" stroke="{rang}" stroke-width="2.6" stroke-linejoin="round"/>'
                  f'<path d="M-10 -8 H10" stroke="{rang}" stroke-width="2.4" stroke-linecap="round"/>')


def hadaf(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<circle r="13" fill="{SEFID}" stroke="{rang}" stroke-width="2.6"/><circle r="5" fill="{rang}"/>'
                  f'<path d="M0 -18 V-9 M0 9 V18 M-18 0 H-9 M9 0 H18" stroke="{rang}" stroke-width="2.6" stroke-linecap="round"/>')


def tarazoo(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, "".join(f'<rect x="{-14 + i * 10}" y="{12 - h}" width="8" height="{h}" fill="{rang}" opacity="{o}"/>' for i, (h, o) in enumerate(((8, 0.55), (14, 0.8), (20, 1))))
                  + f'<path d="M-17 -13 H18" stroke="{rang}" stroke-width="2.4" stroke-dasharray="4 4" stroke-linecap="round"/>')


def hers(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<path d="M-15 0 H-4 M-4 0 C2 0 2 -12 8 -12 M-4 0 C2 0 2 12 8 12 H15" stroke="{rang}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
                  f'<path d="M3 -17 L14 -7 M14 -17 L3 -7" stroke="{SEFID}" stroke-width="6" stroke-linecap="round"/><path d="M4 -17 L13 -7 M13 -17 L4 -7" stroke="{GHERMEZ}" stroke-width="3" stroke-linecap="round"/>')


def gerdesh(x, y, s=1.0, rang=KAMRANG, ba_kelid=True):
    d = "M-15 -4 A15.5 15.5 0 0 1 11 -11 M15 4 A15.5 15.5 0 0 1 -11 11"
    return _goruh(x, y, s, f'<path d="{d}" stroke="{rang}" stroke-width="{2.8 if ba_kelid else 3.6}" fill="none" stroke-linecap="round"/>'
                  f'<path d="M14.4 -18.5 L14.6 -7.6 L4.6 -10.6 Z M-14.4 18.5 L-14.6 7.6 L-4.6 10.6 Z" fill="{rang}"/>') + (kelid(x + 0.6 * s, y - 1.5 * s, 0.62 * s, rang) if ba_kelid else "")


def taghvim(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<rect x="-16" y="-13" width="32" height="30" rx="2" fill="{SEFID}" stroke="{rang}" stroke-width="2.4"/><path d="M-16 -13 H16 V-4 H-16 Z" fill="{rang}"/>'
                  f'<path d="M-8 -17 V-9 M8 -17 V-9 M-7 6 L-2 11 L7 2" stroke="{rang}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def shabake_kuchak(x, y, s=1.0, rang=KAMRANG):
    return _goruh(x, y, s, f'<path d="M-14 9 L10 -11 M-14 9 L15 11 M10 -11 L15 11" stroke="{rang}" stroke-width="2.4"/>'
                  + "".join(f'<circle cx="{u}" cy="{v}" r="5.6" fill="{SEFID}" stroke="{rang}" stroke-width="2.6"/>' for u, v in ((-14, 9), (10, -11), (15, 11))))


def zakhire(nam, W, H, ajza, png=True, panelha=None):
    os.makedirs(POOSHE, exist_ok=True)
    for harf, (x, y, w, h) in {"": (0, 0, W, H), **(panelha or {})}.items():
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}">' + nokha()
               + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FFFFFF"/>' + "\n".join(ajza) + "</svg>")
        paye = os.path.join(POOSHE, nam + ("_" + harf if harf else ""))
        with open(paye + ".svg", "w", encoding="utf8") as f:
            f.write(svg)
        subprocess.run(["rsvg-convert", "-f", "pdf1.5", "-o", paye + ".pdf", paye + ".svg"], check=True)
        if png and not harf:
            subprocess.run(["rsvg-convert", "-w", str(W * 2), "-o", paye + ".png", paye + ".svg"], check=True)
        if harf:
            os.remove(paye + ".svg")
