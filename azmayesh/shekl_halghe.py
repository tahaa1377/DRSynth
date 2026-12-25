from __future__ import annotations

import os
import sys

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, INJA)

from drsynth.madel import ADI, MAHALLI, marja_natije_jaryan
from drsynth.sazande import Sazande
from drsynth.shabake import nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi
from ghalam import (ABI, ABR, BANAFSH, GHERMEZ, KAHROBA, KAMRANG, KHAKI, KHAKI_KAM, KHAT, KHAT_KAM, NARENJI, SABZ, SABZ_KAM,
                    SABZ_MIAN, SEFID, SIAH, azarakhsh, dayere, ghofl, hale, jabe, khat_rast, masir, matn, panel, zakhire,
                    zarbdar)

KOOTAH = {"Seattle": "SEA", "Sunnyvale": "SNV", "Los Angeles": "LAX", "Denver": "DEN", "Kansas City": "KCY", "Houston": "HOU",
          "Indianapolis": "IND", "Atlanta": "ATL", "Washington DC": "WDC", "Chicago": "CHI", "New York": "NYC"}
JABEJA = {"Chicago": (-2, -3), "Indianapolis": (2, 3), "Sunnyvale": (0, -3.5), "Los Angeles": (0, 3.5)}


def ejra():
    nemune = nemune_zoo("Abilene", bazr=1)
    sazande, rastiazma = Sazande(nemune), RastiazmaTarkibi(nemune)
    sazande.afzudan_senario(ADI)
    dide, dorha = {ADI}, []
    while True:
        vaziat, siasat = sazande.hal(600)
        assert vaziat == "sat"
        mesalha = rastiazma.peyda(siasat)
        dorha.append((siasat, mesalha))
        if not mesalha:
            return nemune, dorha
        for m in mesalha:
            if m.senario not in dide:
                dide.add(m.senario)
                sazande.afzudan_senario(m.senario)


def naghshe(a, x0, y0, nemune, siasat, t, senario=None, f=None, pahna=226, boland=150):
    mokhtasat = nemune.etelaat["mokhtasat"]
    xs, ys = [p[0] for p in mokhtasat.values()], [p[1] for p in mokhtasat.values()]

    def ja(v):
        x, y = mokhtasat[v]
        dx, dy = JABEJA.get(nemune.etelaat["barchasb"][v], (0, 0))
        return (x0 + (x - min(xs)) / (max(xs) - min(xs)) * pahna + dx, y0 + (y - min(ys)) / (max(ys) - min(ys)) * boland + dy)

    for l, (u, v) in enumerate(nemune.peyvandha):
        if l in nemune.darmaraz:
            a.append(hale(*ja(u), *ja(v), 13))
    for l, (u, v) in enumerate(nemune.peyvandha):
        sanjagh = nemune.tozi_kelid[l] == MAHALLI and siasat.sanjagh[l][t]
        a.append(khat_rast(*ja(u), *ja(v), SABZ if sanjagh else KHAT, 4.6 if sanjagh else 2.4, None if nemune.tozi_kelid[l] == MAHALLI else "7 5"))
    if f is not None:
        resid, i, mahfuz = marja_natije_jaryan(nemune, siasat, f, t, senario)
        if resid:
            gereh = f.masirha_gereh[i]
            for u, v in zip(gereh, gereh[1:]):
                a.append(khat_rast(*ja(u), *ja(v), ABI if mahfuz else GHERMEZ, 4.6, None if mahfuz else "8 6"))
    for v in mokhtasat:
        x, y = ja(v)
        por, khat = (KHAKI_KAM, KHAKI) if v in nemune.ghadimi else ((SABZ_KAM, SABZ) if siasat.artegha[v][t] else (SEFID, KHAT))
        a.append(dayere(x, y, 9, por, khat, 2.6))
        if f is not None and v in (f.mabda, f.maghsad):
            a.append(dayere(x, y, 14, "none", SIAH, 2))
    if senario is not None:
        for l in senario.kharab | senario.koshte | senario.dastdad:
            u, v = nemune.peyvandha[l]
            (x1, y1), (x2, y2) = ja(u), ja(v)
            xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
            if l in senario.kharab:
                a.append(azarakhsh(xm, ym, 0.95, KAHROBA))
            else:
                a.append(zarbdar(xm, ym, 7, GHERMEZ if l in senario.koshte else NARENJI, 4))
    return ja


def main():
    nemune, dorha = ejra()
    barchasb = nemune.etelaat["barchasb"]
    W, H = 1000, 664
    a = []

    def mesal(dor, vizhegi, t, jaryan):
        return next(m for m in dorha[dor - 1][1] if m.vizhegi == vizhegi and m.t == t and jaryan in m.jaryanha)

    ghabha = [(1, "R1", 3, 9, "disrupted handshake,", "fallback, vector V1", GHERMEZ),
              (2, "R1", 4, 4, "fault and blackhole,", "failover, vector V2", GHERMEZ),
              (5, "R2", 4, 5, "one failed link", "disconnects a flow", KAHROBA)]
    for k, (dor, vizhegi, t, sh, s1, s2, rang) in enumerate(ghabha):
        x = 6 + k * 250
        a.append(jabe(x, 6, 238, 284, SEFID, KHAT_KAM, 12, 1.5))
        a.append(matn(x + 12, 32, f"Iteration {dor}", 19, SIAH, 700) + matn(x + 226, 32, f"phase {t}", 17, KAMRANG, 400, "end"))
        m = mesal(dor, vizhegi, t, sh)
        naghshe(a, x + 24, 58, nemune, dorha[dor - 1][0], t, m.senario, nemune.jaryanha[sh], 190, 148)
        a.append(matn(x + 12, 246, s1, 17.5, rang, 700) + matn(x + 12, 270, s2, 17.5, rang, 700))
    x = 756
    a.append(jabe(x, 6, 238, 284, "#F2FBF5", SABZ, 12, 2.2))
    a.append(matn(x + 12, 32, f"Iteration {len(dorha)}", 19, SABZ, 700) + matn(x + 226, 32, "phase 4", 17, KAMRANG, 400, "end"))
    siasat = dorha[-1][0]
    naghshe(a, x + 24, 58, nemune, siasat, 4, None, None, 190, 148)
    a.append(matn(x + 12, 246, "no violation left,", 17.5, SABZ, 700) + matn(x + 12, 270, "plan verified", 17.5, SABZ, 700))
    tedad = [len(m) for _, m in dorha]
    y0 = 330
    a.append(panel(8, y0, "a", "Upgrade schedule", 19, ABI))
    dastgahha = sorted(nemune.dastgahha, key=lambda d: (siasat.marhale_artegha(d) is None, siasat.marhale_artegha(d) or 0, d))
    gx, gy, cw, ch = 136, y0 + 42, 27, 20
    for t in nemune.T:
        a.append(matn(gx + t * cw + cw / 2 - 1, gy - 8, str(t), 16, KAMRANG, 400, "middle"))
    for i, d in enumerate(dastgahha):
        yy = gy + i * (ch + 1.4)
        nam = "controller" if d >= nemune.tedad_svich else barchasb[d]
        a.append(matn(gx - 8, yy + 15.5, nam, 16, SIAH, 400, "end"))
        for t in nemune.T:
            rang = SABZ if siasat.artegha[d][t] else ("#C9D2DD" if d in nemune.ghadimi else "#EAEFF5")
            a.append(f'<rect x="{gx + t * cw:.1f}" y="{yy:.1f}" width="{cw - 2.4}" height="{ch}" rx="4" fill="{rang}"/>')
    yl = gy + 12 * (ch + 1.4) + 20
    for xx, rang, nam in ((8, "#EAEFF5", "classical"), (106, SABZ, "upgraded"), (206, "#C9D2DD", "never upgraded")):
        a.append(f'<rect x="{xx}" y="{yl - 13}" width="15" height="15" rx="3.5" fill="{rang}"/>' + matn(xx + 21, yl, nam, 16, KAMRANG))
    x = 366
    a.append(panel(x, y0, "b", "Pins", 19, SABZ))
    pinha = [(px, next(t for t in nemune.T if siasat.sanjagh[px][t])) for px in nemune.kanalhaye_sanjaghpazir if any(siasat.sanjagh[px])]
    for i, (px, t) in enumerate(pinha):
        u, v = nemune.doo_sar(px)
        yy = y0 + 28 + i * 34
        a.append(ghofl(x + 12, yy + 6, 0.8) + matn(x + 32, yy + 12, f"{KOOTAH[barchasb[u]]} to {KOOTAH[barchasb[v]]}, phase {t}", 17))
    yb = y0 + 153
    a.append(panel(x, yb, "c", "Counterexamples", 19, GHERMEZ))
    for i, n in enumerate(tedad):
        h = 90 * n / max(tedad)
        xx = x + 14 + i * 32
        a.append(f'<rect x="{xx}" y="{yb + 127 - h:.1f}" width="24" height="{h:.1f}" rx="3" fill="{GHERMEZ}" opacity="0.85"/>')
        a.append(matn(xx + 12, yb + 121 - h, str(n), 16, GHERMEZ if n else SABZ, 700, "middle"))
        a.append(matn(xx + 12, yb + 147, str(i + 1), 16, KAMRANG, 400, "middle"))
    a.append(matn(x + 122, yb + 168, "iteration", 16, KAMRANG, 400, "middle"))
    x = 640
    a.append(panel(x, y0, "d", "Sensitive flows", 19, BANAFSH))
    gx = x + 142
    for t in nemune.T:
        a.append(matn(gx + t * cw + cw / 2 - 1, gy - 8, str(t), 16, KAMRANG, 400, "middle"))
    for i, f in enumerate(sorted(nemune.hassasha, key=lambda f: (f.mohlat, f.shenase))):
        yy = gy + i * (ch + 1.4)
        a.append(matn(gx - 8, yy + 15.5, f"{KOOTAH[barchasb[f.mabda]]} to {KOOTAH[barchasb[f.maghsad]]}", 16, SIAH, 400, "end"))
        for t in nemune.T:
            rang = BANAFSH if siasat.taahod[f.shenase][t] else "#EAEFF5"
            a.append(f'<rect x="{gx + t * cw:.1f}" y="{yy:.1f}" width="{cw - 2.4}" height="{ch}" rx="4" fill="{rang}"/>')
        xx = gx + f.mohlat * cw - 1.4
        a.append(khat_rast(xx, yy - 1, xx, yy + ch + 1, SIAH, 3, sar="butt"))
    yl2 = gy + 10 * (ch + 1.4) + 24
    a.append(f'<rect x="{x}" y="{yl2 - 13}" width="15" height="15" rx="3.5" fill="{BANAFSH}"/>' + matn(x + 21, yl2, "committed, verified in every phase", 16, KAMRANG))
    a.append(khat_rast(x + 7, yl2 + 11, x + 7, yl2 + 26, SIAH, 3, sar="butt") + matn(x + 21, yl2 + 24, "deadline", 16, KAMRANG))
    zakhire("shekl_halghe", W, H, a, panelha={"dorha": (0, 0, W, 308), "a": (0, 308, 358, 356), "b": (358, 308, 274, 153), "c": (358, 461, 274, 203), "d": (632, 308, 368, 356)})
    print("iterations", len(dorha), "counterexamples", tedad, "pins", len(pinha))


if __name__ == "__main__":
    main()
