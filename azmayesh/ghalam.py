from __future__ import annotations

import math
import os
import re
import subprocess

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
POOSHE = os.path.join(RISHE, "nemudarha")

FONT = "'Liberation Sans', Arial, 'DejaVu Sans', sans-serif"
RIAZI = "'Liberation Serif', 'Times New Roman', 'DejaVu Serif', serif"

SIAH = "#1A202C"
KAMRANG = "#4A5568"
KHAT = "#A0AEC0"
KHAT_KAM = "#CBD5E0"
SEFID = "#FFFFFF"
ABR = "#F7FAFC"
KHAKI, KHAKI_KAM = "#64748B", "#E9EEF4"
SABZ, SABZ_KAM, SABZ_MIAN = "#1F7A4D", "#E9F8EF", "#9BD8B4"
GHERMEZ, GHERMEZ_KAM = "#C1272D", "#FDEEEE"
ABI, ABI_KAM, ABI_MIAN = "#1F5FAE", "#EAF2FC", "#A9C8EE"
BANAFSH, BANAFSH_KAM = "#6540B5", "#F3EEFC"
NARENJI, NARENJI_KAM = "#D9661A", "#FEF1E6"
KAHROBA, KAHROBA_KAM = "#A86A0F", "#FFF8E3"
FIROZE, FIROZE_KAM = "#0F766E", "#E6F6F4"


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


def matn(x, y, neveshte, andaze=19, rang=SIAH, vazn=400, lenger="start", charkhesh=None, kaj=False):
    charkh = f' transform="rotate({charkhesh} {x} {y})"' if charkhesh else ""
    sabk = ' font-style="italic"' if kaj else ""
    dakhel = tikkeha(neveshte, andaze) if ("$" in neveshte or "**" in neveshte) else gozar(neveshte)
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{andaze}" font-weight="{vazn}" fill="{rang}" '
            f'text-anchor="{lenger}" xml:space="preserve"{charkh}{sabk}>{dakhel}</text>')


def satrha(x, y, fehrest, andaze=19, rang=SIAH, gam=None, lenger="start", vazn=400):
    gam = gam or andaze * 1.32
    return "\n".join(matn(x, y + i * gam, s, andaze, rang, vazn, lenger) for i, s in enumerate(fehrest))


def jabe(x, y, w, h, por=SEFID, khat=KHAT, gerd=12, zekhamat=1.8, khatchin=None, tireh=1.0):
    dash = f' stroke-dasharray="{khatchin}"' if khatchin else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{gerd}" fill="{por}" stroke="{khat}" '
            f'stroke-width="{zekhamat}"{dash} opacity="{tireh}"/>')


def sarband(x, y, w, h, onvan, rang, kam, andaze=21, boland=40, zirnevis=None, andaze_zir=17):
    ajza = [jabe(x, y, w, h, kam, rang, 12, 2),
            f'<path d="M{x} {y + 12} Q{x} {y} {x + 12} {y} H{x + w - 12} Q{x + w} {y} {x + w} {y + 12} V{y + boland} H{x} Z" fill="{rang}"/>',
            matn(x + 15, y + boland * 0.5 + andaze * 0.36, onvan, andaze, SEFID, 700)]
    if zirnevis:
        ajza.append(matn(x + w - 15, y + boland * 0.5 + andaze_zir * 0.36, zirnevis, andaze_zir, SEFID, 400, "end"))
    return "\n".join(ajza)


def panel(x, y, harf, onvan, andaze=22, rang=SIAH):
    return (f'<rect x="{x}" y="{y - 21}" width="28" height="28" rx="6" fill="{rang}"/>'
            + matn(x + 14, y, harf, 19, SEFID, 700, "middle") + matn(x + 38, y, onvan, andaze, rang, 700))


def khat_rast(x1, y1, x2, y2, rang=KAMRANG, zekhamat=2.4, khatchin=None, nok=None, nok2=None, tireh=1.0, sar="round"):
    dash = f' stroke-dasharray="{khatchin}"' if khatchin else ""
    m = f' marker-end="url(#{nok})"' if nok else ""
    m2 = f' marker-start="url(#{nok2})"' if nok2 else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" fill="none" stroke="{rang}" stroke-width="{zekhamat}" '
            f'stroke-linecap="{sar}"{dash}{m}{m2} opacity="{tireh}"/>')


def masir(d, rang=KAMRANG, zekhamat=2.4, khatchin=None, nok=None, por="none", tireh=1.0, nok2=None):
    dash = f' stroke-dasharray="{khatchin}"' if khatchin else ""
    m = f' marker-end="url(#{nok})"' if nok else ""
    m2 = f' marker-start="url(#{nok2})"' if nok2 else ""
    return (f'<path d="{d}" fill="{por}" stroke="{rang}" stroke-width="{zekhamat}" stroke-linecap="round" '
            f'stroke-linejoin="round"{dash}{m}{m2} opacity="{tireh}"/>')


def nokha():
    ajza = []
    for nam, rang in (("n_kam", KAMRANG), ("n_abi", ABI), ("n_gh", GHERMEZ), ("n_sb", SABZ), ("n_kah", KAHROBA),
                      ("n_ban", BANAFSH), ("n_nar", NARENJI), ("n_fir", FIROZE), ("n_siah", SIAH)):
        ajza.append(f'<marker id="{nam}" viewBox="0 0 10 10" refX="3" refY="5" markerWidth="4.6" markerHeight="4.6" '
                    f'orient="auto-start-reverse"><path d="M0 0.6L10 5L0 9.4z" fill="{rang}"/></marker>')
    return "<defs>" + "".join(ajza) + "</defs>"


def dayere(x, y, r, por=SEFID, khat=SIAH, zekhamat=2):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{por}" stroke="{khat}" stroke-width="{zekhamat}"/>'


def shomare(x, y, n, rang=SIAH, r=14, andaze=17):
    return dayere(x, y, r, rang, SEFID, 1.6) + matn(x, y + andaze * 0.36, str(n), andaze, SEFID, 700, "middle")


def svich(x, y, halat="jadid", s=1.0, barchasb=None, andaze=16):
    por, khat = {"jadid": (SABZ_KAM, SABZ), "ghadimi": (KHAKI_KAM, KHAKI), "kohne": (SEFID, KHAKI),
                 "khonsa": (SEFID, KAMRANG)}[halat]
    w, h = 40 * s, 27 * s
    f = 4.6 * s
    ajza = [f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{6 * s:.1f}" fill="{por}" stroke="{khat}" stroke-width="{2.1 * s:.2f}"/>']
    if barchasb is None:
        for sy, sm in ((-4.6 * s, 1), (4.6 * s, -1)):
            x1, x2 = x - 11 * s * sm, x + 11 * s * sm
            ajza.append(f'<path d="M{x1:.1f} {y + sy:.1f} H{x2:.1f} M{x2 - f * sm:.1f} {y + sy - f * 0.72:.1f} L{x2:.1f} {y + sy:.1f} L{x2 - f * sm:.1f} {y + sy + f * 0.72:.1f}" '
                        f'stroke="{khat}" stroke-width="{1.9 * s:.2f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        ajza.append(matn(x, y + andaze * 0.36, barchasb, andaze, khat, 700, "middle"))
    return "".join(ajza)


def kontroler(x, y, s=1.0, rang=BANAFSH, kam=BANAFSH_KAM):
    w, h = 46 * s, 15 * s
    ajza = []
    for i in range(3):
        yy = y - 24 * s + i * 16.5 * s
        ajza.append(f'<rect x="{x - w / 2:.1f}" y="{yy:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{3.4 * s:.1f}" fill="{kam}" stroke="{rang}" stroke-width="{2 * s:.2f}"/>')
        ajza.append(f'<circle cx="{x - w / 2 + 8 * s:.1f}" cy="{yy + h / 2:.1f}" r="{2.4 * s:.1f}" fill="{rang}"/>')
        ajza.append(f'<line x1="{x - 4 * s:.1f}" y1="{yy + h / 2:.1f}" x2="{x + w / 2 - 6 * s:.1f}" y2="{yy + h / 2:.1f}" stroke="{rang}" stroke-width="{1.8 * s:.2f}" stroke-linecap="round"/>')
    return "".join(ajza)


def doshman(x, y, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            f'<path d="M0 -25 C-15 -25 -19 -12 -19 -1 C-19 4 -25 9 -25 20 L25 20 C25 9 19 4 19 -1 C19 -12 15 -25 0 -25 Z" fill="#7F1D1D"/>'
            f'<path d="M0 -17 C-9 -17 -12 -9 -12 -2 C-12 7 -6 12 0 12 C6 12 12 7 12 -2 C12 -9 9 -17 0 -17 Z" fill="#FDE2E2"/>'
            f'<path d="M-9 -4 L-2 -1.4 M9 -4 L2 -1.4" stroke="#7F1D1D" stroke-width="2.6" stroke-linecap="round"/>'
            f'<circle cx="-5.2" cy="0.8" r="1.9" fill="#7F1D1D"/><circle cx="5.2" cy="0.8" r="1.9" fill="#7F1D1D"/>'
            f'<path d="M-4 7 Q0 4.6 4 7" stroke="#7F1D1D" stroke-width="1.9" fill="none" stroke-linecap="round"/></g>')


def ghofl(x, y, s=1.0, rang=SABZ, baz=False):
    halghe = ("M-7 -3 V-9 A7 7 0 0 1 6.4 -11.6" if baz else "M-7 -3 V-9 A7 7 0 0 1 7 -9 V-3")
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
            f'<path d="{halghe}" fill="none" stroke="{rang}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<rect x="-11" y="-4" width="22" height="17" rx="3.4" fill="{rang}"/>'
            f'<circle cx="0" cy="3" r="2.5" fill="#FFFFFF"/><rect x="-1.2" y="3.4" width="2.4" height="5" rx="1" fill="#FFFFFF"/></g>')


def kelid(x, y, s=1.0, rang=KAHROBA):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><circle cx="-8" cy="0" r="6.4" fill="none" stroke="{rang}" stroke-width="3.4"/>'
            f'<path d="M-1.4 0 H14 M8 0 V6 M13 0 V5" stroke="{rang}" stroke-width="3.4" fill="none" stroke-linecap="round"/></g>')


def separ(x, y, s=1.0, rang=SABZ, neshan="tik"):
    dakhel = ('<path d="M-8 1 L-2 7 L9 -6" stroke="#FFFFFF" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              if neshan == "tik" else
              '<path d="M-7 -7 L7 7 M7 -7 L-7 7" stroke="#FFFFFF" stroke-width="4" fill="none" stroke-linecap="round"/>')
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><path d="M0 -22 L18 -15 V0 C18 12 9 19 0 23 C-9 19 -18 12 -18 0 V-15 Z" '
            f'fill="{rang}"/>{dakhel}</g>')


def zarbdar(x, y, r=9, rang=GHERMEZ, zekhamat=4.4):
    return (f'<g stroke-linecap="round"><path d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}" stroke="#FFFFFF" stroke-width="{zekhamat + 4}"/>'
            f'<path d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}" stroke="{rang}" stroke-width="{zekhamat}"/></g>')


def azarakhsh(x, y, s=1.0, rang=GHERMEZ):
    d = "M3 -17 L-8 3 H-1 L-4 17 L9 -4 H1.6 Z"
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><path d="{d}" fill="{rang}" stroke="#FFFFFF" stroke-width="5" '
            f'stroke-linejoin="round" paint-order="stroke"/><path d="{d}" fill="{rang}"/></g>')


def sanad(x, y, s=1.0, rang=ABI):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><path d="M-14 -19 H6 L14 -11 V19 H-14 Z" fill="#FFFFFF" stroke="{rang}" stroke-width="2.6" stroke-linejoin="round"/>'
            f'<path d="M6 -19 V-11 H14" fill="none" stroke="{rang}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="M-8 -4 H8 M-8 3 H8 M-8 10 H3" stroke="{rang}" stroke-width="2.4" stroke-linecap="round"/></g>')


def zarrebin(x, y, s=1.0, rang=KAHROBA):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><circle cx="-3" cy="-3" r="11" fill="#FFFFFF" stroke="{rang}" stroke-width="3.6"/>'
            f'<path d="M5.4 5.4 L15 15" stroke="{rang}" stroke-width="5" stroke-linecap="round"/></g>')


def achar(x, y, s=1.0, rang=ABI):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s}) rotate(45)"><path d="M-4 -4 V14 A4 4 0 0 0 4 14 V-4 A9 9 0 0 0 7 -17 V-10 L0 -7 L-7 -10 V-17 A9 9 0 0 0 -4 -4 Z" '
            f'fill="{rang}"/></g>')


def charkhdande(x, y, s=1.0, rang=ABI):
    dande = []
    for i in range(8):
        a = i * math.pi / 4
        dande.append(f'<rect x="-3.4" y="-17" width="6.8" height="8" rx="1.6" fill="{rang}" transform="rotate({i * 45})"/>')
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">{"".join(dande)}<circle r="12" fill="{rang}"/><circle r="5" fill="#FFFFFF"/></g>')


def hale(x1, y1, x2, y2, zekhamat=17, rang=NARENJI, tireh=0.27):
    return khat_rast(x1, y1, x2, y2, rang, zekhamat, tireh=tireh)


def safhe(x, y, w, d, kaji=0.55, por=ABR, khat=KHAT_KAM, boland=0.0):
    dx = d * kaji
    ajza = []
    if boland:
        ajza.append(f'<path d="M{x} {y} L{x + w} {y} L{x + w} {y + boland} L{x} {y + boland} Z" fill="{khat}" opacity="0.55"/>')
        ajza.append(f'<path d="M{x + w} {y} L{x + w + dx} {y - d} L{x + w + dx} {y - d + boland} L{x + w} {y + boland} Z" fill="{khat}" opacity="0.8"/>')
    ajza.append(f'<path d="M{x} {y} L{x + w} {y} L{x + w + dx} {y - d} L{x + dx} {y - d} Z" fill="{por}" stroke="{khat}" stroke-width="1.8" stroke-linejoin="round"/>')
    return "".join(ajza)


def rooye_safhe(x, y, d, kaji=0.55):
    def noghte(u, v):
        return x + u + v * d * kaji, y - v * d
    return noghte


def _goruh(x, y, s, dakhel):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">{dakhel}</g>'


def anbar(x, y, s=1.0, rang=GHERMEZ, kam=GHERMEZ_KAM):
    return _goruh(x, y, s, f'<path d="M-15 -13 V13 C-15 20 15 20 15 13 V-13" fill="{kam}" stroke="{rang}" stroke-width="2.8"/>'
                  f'<ellipse cx="0" cy="-13" rx="15" ry="5.8" fill="{SEFID}" stroke="{rang}" stroke-width="2.8"/>'
                  f'<path d="M-15 -4 C-15 3 15 3 15 -4 M-15 5 C-15 12 15 12 15 5" fill="none" stroke="{rang}" stroke-width="2.3"/>')


def pakat(x, y, neveshte, rang, kam, baz=False, pahna=None, andaze=16):
    pahna = pahna or len(neveshte) * andaze * 0.56 + 42
    chap = x - pahna / 2
    return (jabe(chap, y - 15, pahna, 30, kam, rang, 9, 2.2) + ghofl(chap + 17, y + 1.5, 0.66, rang, baz)
            + matn(chap + 31, y + andaze * 0.36, neveshte, andaze, rang, 700))


def tarashe(x, y, s=1.0, rang=FIROZE):
    pa = "".join(f'M{q} -18 V-12 M{q} 12 V18 M-18 {q} H-12 M12 {q} H18 ' for q in (-6, 0, 6))
    return _goruh(x, y, s, f'<path d="{pa}" stroke="{rang}" stroke-width="2.6" stroke-linecap="round"/><rect x="-12" y="-12" width="24" height="24" rx="4" '
                  f'fill="{SEFID}" stroke="{rang}" stroke-width="3"/><rect x="-5" y="-5" width="10" height="10" rx="2" fill="{rang}"/>')


def rah(x, y, s=1.0, rang=BANAFSH):
    return _goruh(x, y, s, f'<path d="M-14 11 C-2 11 -4 -11 14 -11" stroke="{rang}" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
                  f'<path d="M-14 11 H4 C14 11 14 2 14 -11" stroke="{rang}" stroke-width="2.6" fill="none" stroke-dasharray="4 5" stroke-linecap="round"/>'
                  f'<circle cx="-14" cy="11" r="5" fill="{SEFID}" stroke="{rang}" stroke-width="3"/><circle cx="14" cy="-11" r="5" fill="{rang}"/>')


def takhte(x, y, s=1.0, rang=SABZ):
    return _goruh(x, y, s, f'<rect x="-13" y="-15" width="26" height="33" rx="4" fill="{SEFID}" stroke="{rang}" stroke-width="3"/>'
                  f'<rect x="-6" y="-19" width="12" height="8" rx="2.4" fill="{rang}"/>'
                  f'<path d="M-7 -2 L-4 1 L1 -5 M-7 9 L-4 12 L1 6 M5 0 H8 M5 10 H8" stroke="{rang}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def cheshm(x, y, s=1.0, rang=NARENJI):
    return _goruh(x, y, s, f'<path d="M-19 0 Q0 -19 19 0 Q0 19 -19 0 Z" fill="{SEFID}" stroke="{rang}" stroke-width="3" stroke-linejoin="round"/>'
                  f'<circle r="6.4" fill="{rang}"/><circle cx="2" cy="-2" r="2" fill="{SEFID}"/>')


def balon(x, y, s=1.0, rang=BANAFSH, kam=BANAFSH_KAM):
    return _goruh(x, y, s, f'<path d="M-4 -17 V-5 L-14 12 Q-16 18 -9 18 H9 Q16 18 14 12 L4 -5 V-17" fill="{SEFID}" stroke="{rang}" stroke-width="3" stroke-linejoin="round"/>'
                  f'<path d="M-9.5 6 H9.5 L13 13 Q14 16.4 9 16.4 H-9 Q-14 16.4 -13 13 Z" fill="{rang}" opacity="0.55"/>'
                  f'<path d="M-7 -17 H7" stroke="{rang}" stroke-width="3.4" stroke-linecap="round"/>')


def parcham(x, y, s=1.0, rang=GHERMEZ):
    return _goruh(x, y, s, f'<path d="M-10 18 V-17" stroke="{rang}" stroke-width="3.4" stroke-linecap="round"/><path d="M-9 -16 H14 L8 -8 L14 0 H-9 Z" fill="{rang}"/>')


def ghif(x, y, s=1.0, rang=ABI):
    return _goruh(x, y, s, f'<path d="M-16 -14 H16 L5 2 V16 L-5 11 V2 Z" fill="{SEFID}" stroke="{rang}" stroke-width="3" stroke-linejoin="round"/>'
                  f'<path d="M-10 -8 H10" stroke="{rang}" stroke-width="2.6" stroke-linecap="round"/>')


def hadaf(x, y, s=1.0, rang=GHERMEZ):
    return _goruh(x, y, s, f'<circle r="13" fill="{SEFID}" stroke="{rang}" stroke-width="3"/><circle r="5.4" fill="{rang}"/>'
                  f'<path d="M0 -18 V-9 M0 9 V18 M-18 0 H-9 M9 0 H18" stroke="{rang}" stroke-width="3" stroke-linecap="round"/>')


def tarazoo(x, y, s=1.0, rang=ABI):
    return _goruh(x, y, s, "".join(f'<rect x="{-14 + i * 10}" y="{12 - h}" width="8" height="{h}" rx="2" fill="{rang}" opacity="{o}"/>' for i, (h, o) in enumerate(((10, 0.55), (17, 0.8), (24, 1))))
                  + f'<path d="M-17 -13 H18" stroke="{rang}" stroke-width="2.8" stroke-dasharray="4 4" stroke-linecap="round"/>')


def hers(x, y, s=1.0, rang=ABI):
    return _goruh(x, y, s, f'<path d="M-15 0 H-4 M-4 0 C2 0 2 -12 8 -12 H15 M-4 0 C2 0 2 12 8 12 H15" stroke="{rang}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                  f'<path d="M3 -17 L14 -7 M14 -17 L3 -7" stroke="{SEFID}" stroke-width="6" stroke-linecap="round"/><path d="M4 -17 L13 -7 M13 -17 L4 -7" stroke="{rang}" stroke-width="3" stroke-linecap="round"/>')


def gerdesh(x, y, s=1.0, rang=NARENJI):
    d = "M-15 -4 A15.5 15.5 0 0 1 11 -11 M15 4 A15.5 15.5 0 0 1 -11 11"
    return _goruh(x, y, s, f'<path d="{d}" stroke="{rang}" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
                  f'<path d="M14.4 -18.5 L14.6 -7.6 L4.6 -10.6 Z M-14.4 18.5 L-14.6 7.6 L-4.6 10.6 Z" fill="{rang}"/>') + kelid(x + 0.6 * s, y - 1.5 * s, 0.62 * s, rang)


def neshan(x, y, r, rang, kam, tasvir):
    return dayere(x, y, r, kam, rang, 2.4) + tasvir


def rizshabake(x, y, hal, s=1.0):
    k = rooye_safhe(x, y, 62 * s, 0.5)
    G = [k(16 * s, 0.28), k(46 * s, 0.8), k(102 * s, 0.84), k(134 * s, 0.34), k(76 * s, 0.2)]
    ajza = [safhe(x, y, 146 * s, 62 * s, 0.5, "#F1F6FB", KHAT_KAM, 6 * s)]
    for u, v in ((0, 1), (1, 2), (2, 3), (0, 4), (4, 3), (1, 4)):
        kam = min(hal[u], hal[v])
        ajza.append(khat_rast(*G[u], *G[v], SABZ if kam >= 1 else GHERMEZ, 4.2 * s if kam == 2 else 3 * s, None if kam else "6 5"))
    ajza += [svich(*g, "jadid" if h else "ghadimi", 0.62 * s) for g, h in zip(G, hal)]
    return "".join(ajza)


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
