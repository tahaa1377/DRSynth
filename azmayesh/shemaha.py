from __future__ import annotations

import json
import os
import sys

from ghalam_majalle import (ABI, ABI_KAM, ABI_KHAT, ABR, BANAFSH_KAM, BANAFSH_KHAT, FIROZE_KAM, FIROZE_KHAT, GHERMEZ,
                            GHERMEZ_KAM, GHERMEZ_KHAT, KAHROBA, KAHROBA_KAM, KAHROBA_KHAT, KAMRANG, KHAKI, KHAKI_KAM, KHAT,
                            KHAT_KAM, NARENJI, NARENJI_KAM, NARENJI_KHAT, RISHE, SABZ, SABZ_KAM, SABZ_KHAT, SEFID, SIAH,
                            achar, anbar, azarakhsh, balon, charkhdande, cheshm, dayere, doshman, gerdesh, ghif, ghofl,
                            hadaf, hale, hers, jabe, kelid, khane, khat_chin, khat_rast, kontroler, masir, matn, mile, neshane, pakat,
                            parcham, rah, sanad, satrha, separ, shabake_kuchak, shomare, svich, taghsim, taghvim, takhte,
                            tarashe, tarazoo, zakhire, zarbdar, zarf, zarrebin, zir_onvan)

SABZ_POR = "#8DBF80"


def khandan(nam):
    return json.load(open(os.path.join(RISHE, "natayej", nam + ".json")))


def vasat(p, q, u=0.5):
    return p[0] * (1 - u) + q[0] * u, p[1] * (1 - u) + q[1] * u


def shekl_nama():
    W, H = 1000, 446
    a = [zarf(60, 5, 200, 78, por=BANAFSH_KAM, khat=BANAFSH_KHAT), zarf(5, 122, 310, 226)]
    S, A, B, D, L = (45, 262), (100, 176), (220, 176), (275, 262), (160, 306)
    for p, x in ((S, 82), (A, 130), (B, 190), (D, 238)):
        a.append(khat_chin(x, 84, p[0], p[1] - 16, GHERMEZ, 2.6, 8, 6) if p is B else khat_rast(x, 84, p[0], p[1] - 16, SABZ, 2.6))
    a.append(kontroler(106, 45, 1.12) + matn(138, 51, "Controller", 18, SIAH, 700))
    for p, q in ((S, A), (A, B), (B, D)):
        a.append(khat_rast(*p, *q, SABZ, 4.4))
    for p, q in ((S, L), (L, D)):
        a.append(khat_rast(*p, *q, GHERMEZ, 3.8, "9 7"))
    a += [svich(*p, "jadid", 0.96) for p in (S, A, B, D)] + [svich(*L, "ghadimi", 0.96)]
    m1, m2 = vasat(S, A), vasat(A, B)
    a.append(zarbdar(*m1, 7) + neshane(m1[0] + 33, m1[1] + 12, "V1"))
    a.append(azarakhsh(*m2, 1.0) + neshane(m2[0], m2[1] + 32, "V2"))
    a.append(neshane(197.4, 102.6, "V3"))
    a.append(doshman(281, 322, 0.86))
    y = 372
    a.append(khat_rast(10, y - 6, 42, y - 6, SABZ, 4.4) + matn(50, y, "hybrid keys", 16.5))
    a.append(khat_chin(172, y - 6, 201, y - 6, GHERMEZ, 3.8) + matn(210, y, "classical keys", 16.5))
    a.append(svich(26, y + 22, "jadid", 0.62) + matn(50, y + 28, "upgraded", 16.5))
    a.append(svich(186, y + 22, "ghadimi", 0.62) + matn(210, y + 28, "legacy", 16.5))
    a.append(zir_onvan(160, 438, "a", "The risk"))

    a.append(jabe(388, 5, 224, 70, ABI_KAM, ABI_KHAT, 10, 1.6, saye=True) + charkhdande(415, 40, 1.05))
    a.append(matn(512, 35, "Synthesizer", 18.5, SIAH, 700, "middle") + matn(512, 59, "plans all phases", 17, SIAH, 400, "middle"))
    a.append(jabe(388, 236, 224, 70, GHERMEZ_KAM, GHERMEZ_KHAT, 10, 1.6, saye=True) + zarrebin(416, 271, 1.05))
    a.append(matn(512, 266, "Verifier", 18.5, SIAH, 700, "middle") + matn(512, 290, "canonical attack", 17, SIAH, 400, "middle"))
    a.append(masir("M613 40 H640 V271 H616", nok="n_siah") + masir("M387 271 H360 V40 H384", nok="n_siah"))
    a.append(matn(654, 156, "plan", 17, SIAH, 400, "middle", 90) + matn(346, 156, "counterexample", 17, SIAH, 400, "middle", -90))
    a.append(jabe(388, 100, 224, 112, SEFID, KHAKI, 4, 1.5, "6 5"))
    a.append(matn(500, 134, "$10^{53}$ possible scenarios", 17.5, SIAH, 700, "middle") + matn(500, 162, "reduced to at most", 17, SIAH, 400, "middle")
             + matn(500, 190, "95 that matter", 18.5, SIAH, 700, "middle"))
    a.append(masir("M441 307 V340", nok="n_siah") + masir("M559 307 V340", nok="n_siah"))
    a.append(jabe(388, 343, 106, 58, SABZ_KAM, SABZ_KHAT, 10, 1.6, saye=True) + satrha(441, 367, ["Verified", "plan"], 17, SIAH, 22, "middle"))
    a.append(jabe(506, 343, 106, 58, KAHROBA_KAM, KAHROBA_KHAT, 10, 1.6, saye=True) + satrha(559, 367, ["Conflict", "and repair"], 17, SIAH, 22, "middle"))
    a.append(zir_onvan(500, 438, "b", "The innovation"))

    x0, pw = 838, 146
    a.append(matn(838, 20, "Flows declared protected but exposed, %", 15.5, SIAH, 700, "middle"))
    a.append(jabe(x0, 35, pw + 6, 156, SEFID, KHAT_KAM, 0, 1.2))
    for v in (0, 50, 100):
        a.append(khat_rast(x0 + pw * v / 100, 35, x0 + pw * v / 100, 191, "#DADADA", 1.1, sar="butt") + matn(x0 + pw * v / 100, 210, str(v), 15, SIAH, 400, "middle"))
    for i, (nam, v, por) in enumerate((("Opportunistic", 96.9, "h_gh"), ("Dependency order", 90.8, "h_gh"), ("Upgraded paths only", 82.4, "h_gh"),
                                       ("Pinned links only", 50.5, "h_nar"), ("DRSynth", 0.0, SABZ_POR))):
        yy = 43 + i * 29.5
        a.append(matn(x0 - 8, yy + 16.5, nam, 16, SIAH, 700 if nam == "DRSynth" else 400, "end"))
        if v:
            a.append(mile(x0, yy, pw * v / 100, 22, por))
            a.append(matn(x0 + 7, yy + 16.5, f"{v:.1f}", 15.5, SIAH, 700, "start", hale_sefid=4))
        else:
            a.append(khat_rast(x0, yy, x0, yy + 22, SABZ, 4, sar="butt") + matn(x0 + 9, yy + 16.5, "0.0", 15.5, SIAH, 700))
    x0, vahed = 782, 1.3
    a.append(matn(838, 245, "What 160 instances receive", 16.5, SIAH, 700, "middle"))
    for yy, namha, ghetat in ((259, ["Seven", "strategies"], ((105, SABZ_POR), (17, "h_gh"), (38, "h_kh"))), (307, ["DRSynth"], ((122, SABZ_POR), (38, "h_kah")))):
        a.append(satrha(x0 - 8, yy + (13 if len(namha) > 1 else 23), namha, 16, SIAH, 18, "end", 700 if namha[0] == "DRSynth" else 400))
        xx = x0
        for n, por in ghetat:
            a.append(mile(xx, yy, n * vahed, 34, por) + matn(xx + n * vahed / 2, yy + 22.5, str(n), 16 if n > 20 else 14.5, SIAH, 700, "middle", hale_sefid=0 if por == SABZ_POR else 2.6))
            xx += n * vahed
    for xx, yy, por, nam in ((692, 372, SABZ_POR, "correct plan"), (838, 372, "h_gh", "missed"), (692, 400, "h_kh", "no proof"), (838, 400, "h_kah", "proved infeasible")):
        a.append(mile(xx, yy - 13, 18, 15, por) + matn(xx + 25, yy, nam, 16.5))
    a.append(zir_onvan(838, 438, "c", "The gain"))
    zakhire("shekl_nama", W, H, a, panelha={"a": (0, 0, 325, H), "b": (325, 0, 345, H), "c": (670, 0, 330, H)})


def _zir_panel(a, x, y, asar, defa, pw=318):
    a.append(jabe(x, y, pw, 60, GHERMEZ_KAM, GHERMEZ_KHAT, 4, 1.5) + anbar(x + 26, y + 30, 0.86) + satrha(x + 52, y + 25.5, asar, 17, SIAH, 22))
    a.append(jabe(x, y + 68, pw, 60, SABZ_KAM, SABZ_KHAT, 4, 1.5) + separ(x + 26, y + 98, 0.84) + satrha(x + 52, y + 93.5, defa, 17, SIAH, 22))


def shekl_tahdid():
    W, H = 1000, 442
    a = []
    x = 5
    a.append(zarf(x, 5, 318, 256))
    A, B = (x + 48, 220), (x + 270, 220)
    a.append(khat_chin(A[0] + 34, 219, B[0] - 34, 219, GHERMEZ, 4, 10, 7))
    for p in (A, B):
        a.append(khat_rast(p[0], 34, p[0], p[1] - 18, KHAT, 1.5, "5 5"))
    a.append(khat_rast(A[0], 62, x + 180, 62, SABZ, 2.4) + pakat(x + 112, 62, "hybrid", SABZ, SEFID, pahna=88))
    a.append(doshman(x + 231, 58, 0.92) + zarbdar(x + 182, 62, 8))
    a.append(khat_chin(A[0], 124, x + 96, 124, GHERMEZ, 2.4, 10, 7) + khat_rast(x + 222, 124, B[0], 124, GHERMEZ, 2.4, "10 7", "n_gh") + pakat(x + 159, 124, "classical", GHERMEZ, SEFID, True))
    a.append(khat_rast(x + 159, 139, x + 159, 158, SIAH, 1.8, None, "n_siah") + khane(x + 112, 161, 94, 28, ["recorded"], KHAKI_KAM, KHAKI, 16.5))
    a.append(svich(*A, "jadid", 1.0, "A") + svich(*B, "jadid", 1.0, "B"))
    _zir_panel(a, x, 272, ["The session uses classical keys", "and is stored for later."], ["Pin the channel. A disrupted", "handshake then fails closed."])
    a.append(zir_onvan(x + 159, 434, "a", "Fallback, vector V1"))
    x = 341
    a.append(zarf(x, 5, 318, 256))
    S, A, B, D, C = (x + 42, 136), (x + 98, 48), (x + 220, 48), (x + 276, 136), (x + 159, 206)
    a.append(hale(*S, *C, 17) + hale(*C, *D, 17) + hale(*A, *B, 17))
    for p, q in ((S, A), (A, B), (B, D)):
        a.append(khat_rast(*p, *q, SABZ, 4.4))
    for p, q in ((S, C), (C, D)):
        a.append(khat_rast(*p, *q, GHERMEZ, 3.8, "10 7"))
    a.append(ghofl(*vasat(S, A), 0.78) + ghofl(*vasat(B, D), 0.78) + azarakhsh(*vasat(A, B), 1.3))
    a.append(masir(f"M{S[0] + 30} {S[1] - 4} C{S[0] + 74} {S[1] - 10} {C[0] - 22} {S[1] + 4} {C[0] - 12} {C[1] - 24}", ABI, 2.8, None, "n_abi"))
    a.append(masir(f"M{C[0] + 12} {C[1] - 24} C{C[0] + 22} {S[1] + 4} {D[0] - 74} {D[1] - 10} {D[0] - 31} {D[1] - 4}", ABI, 2.8, None, "n_abi"))
    a.append(matn(x + 159, 112, "traffic moves", 17, SIAH, 400, "middle"))
    for p, nam in ((S, "S"), (A, "A"), (B, "B"), (D, "D")):
        a.append(svich(*p, "jadid", 0.98, nam))
    a.append(svich(*C, "ghadimi", 0.98, "C") + matn(C[0], C[1] + 42, "legacy switch", 16.5, SIAH, 400, "middle"))
    a.append(doshman(x + 280, 226, 0.92))
    _zir_panel(a, x, 272, ["One failure is enough. The new", "path runs on classical keys."], ["Install only backups that are", "protected in the same phase."])
    a.append(zir_onvan(x + 159, 434, "b", "Failover, vector V2"))
    x = 677
    a.append(zarf(x, 5, 318, 256))
    c, A, B = (x + 159, 56), (x + 48, 212), (x + 270, 212)
    pc, pa, qc, pb = (c[0] - 16, c[1] + 28), (A[0] + 8, A[1] - 18), (c[0] + 16, c[1] + 28), (B[0] - 8, B[1] - 18)
    a.append(hale(*qc, *pb, 17) + khat_rast(*pc, *pa, SABZ, 4) + khat_rast(*qc, *pb, GHERMEZ, 3.8, "10 7") + khat_rast(*A, *B, SABZ, 4.4))
    a.append(kontroler(*c, 1.12) + matn(c[0] - 32, 44, "Controller", 17, SIAH, 700, "end"))
    for (p, q), rang in (((pc, pa), SABZ), ((qc, pb), GHERMEZ), ((A, B), KAHROBA)):
        m = vasat(p, q, 0.46 if rang != KAHROBA else 0.5)
        a.append(dayere(*m, 14.5, SEFID, SIAH, 1.6) + kelid(m[0] - 1.4, m[1] - 1, 0.68))
    a.append(matn(x + 82, 116, "hybrid", 17, SIAH, 400, "end") + matn(x + 244, 116, "classical", 17))
    a.append(doshman(x + 282, 62, 0.92))
    a.append(svich(*A, "jadid", 1.0, "A") + svich(*B, "jadid", 1.0, "B"))
    _zir_panel(a, x, 272, ["The link itself looks protected,", "but its key was recorded."], ["Upgrade the controller first and", "pin both control channels."])
    a.append(zir_onvan(x + 159, 434, "c", "Key distribution, vector V3"))
    zakhire("shekl1_tahdid", W, H, a, panelha={"a": (0, 0, 332, H), "b": (332, 0, 336, H), "c": (668, 0, 332, H)})


def shekl_samane():
    W, H = 1000, 560
    a = []
    for y, neveshte in ((40, ["Planning"]), (176, ["Control", "plane"]), (306, ["Data", "plane"])):
        a.append(satrha(48, y, neveshte, 19, SIAH, 24, "middle", 700))
    a.append(taghsim(6, 690, 92) + taghsim(6, 690, 252))
    a.append(jabe(180, 6, 420, 66, ABI_KAM, ABI_KHAT, 14, 1.6, saye=True) + sanad(212, 39, 1.12))
    a.append(matn(404, 34, "DRSynth, before the migration", 18.5, SIAH, 700, "middle") + matn(404, 58, "computes and verifies the plan of all phases", 16.5, SIAH, 400, "middle"))
    a.append(zarf(150, 126, 480, 104, por=BANAFSH_KAM, khat=BANAFSH_KHAT))
    a.append(khat_rast(390, 73, 390, 122, nok="n_siah") + matn(402, 113, "upgrades, pins, paths", 16.5))
    a.append(zarf(100, 296, 584, 258))
    c1, c2 = (250, 180), (530, 180)
    G = {"S": (150, 430), "1": (216, 344), "2": (366, 344), "3": (456, 420), "4": (262, 512), "5": (446, 512), "6": (566, 344), "D": (634, 430)}
    rangha = {"h": (SABZ, None, 2.6), "k": (GHERMEZ, "9 7", 2.8)}
    kontrol = [("S", c1, "h"), ("1", c1, "h"), ("2", c1, "h"), ("4", c1, "k"), ("3", c2, "h"), ("5", c2, "h"), ("6", c2, "h"), ("D", c2, "h")]
    a.append(hale(c1[0], c1[1] + 34, G["4"][0], G["4"][1] - 14, 13))
    for nam, c, noe in kontrol:
        rang, dash, z = rangha[noe]
        a.append(khat_rast(c[0], c[1] + 34, G[nam][0], G[nam][1] - 14, rang, z, dash))
    a.append(khat_rast(c1[0] + 28, c1[1], c2[0] - 28, c2[1], SABZ, 2.6) + matn(390, 170, "east-west channel", 16.5, SIAH, 400, "middle"))
    a.append(kontroler(*c1, 1.25) + kontroler(*c2, 1.25))
    peyvand = [("S", "1", "l", 1, 1), ("1", "2", "l", 0, 1), ("2", "3", "c", 0, 0), ("2", "6", "l", 1, 0), ("6", "D", "l", 0, 1),
               ("3", "D", "l", 0, 0), ("S", "4", "x", 1, 0), ("4", "5", "x", 0, 0), ("5", "D", "c", 0, 0), ("3", "5", "l", 0, 0)]
    for p, q, noe, darmaraz, sanjagh in peyvand:
        if darmaraz:
            a.append(hale(*G[p], *G[q], 17))
    for p, q, noe, darmaraz, sanjagh in peyvand:
        a.append(khat_rast(*G[p], *G[q], GHERMEZ if noe == "x" else SABZ, 5 if sanjagh else 3.4, "9 7" if noe == "x" else None))
    for p, q in (("S", "1"), ("1", "2"), ("6", "D")):
        a.append(ghofl(*vasat(G[p], G[q]), 0.8))
    for p, q in (("2", "3"), ("5", "D")):
        kel = vasat(G[p], G[q])
        a.append(dayere(*kel, 13, SEFID, SIAH, 1.5) + kelid(kel[0] - 1.2, kel[1] - 1, 0.6))
    s1, s2, s3, s6, sd = G["1"], G["2"], G["3"], G["6"], G["D"]
    a.append(khat_rast(s1[0] + 34, s1[1] - 26, s2[0] - 34, s2[1] - 26, ABI, 2.8, None, "n_abi") + khat_rast(s2[0] + 34, s2[1] - 26, s6[0] - 34, s6[1] - 26, ABI, 2.8, None, "n_abi"))
    a.append(khat_rast(s2[0] - 6, s2[1] + 24, s3[0] - 40, s3[1] - 2, ABI, 2.8, "7 5", "n_abi") + khat_rast(s3[0] + 38, s3[1] - 15, sd[0] - 44, sd[1] - 19, ABI, 2.8, "7 5", "n_abi"))
    for nam, p in G.items():
        a.append(svich(*p, "ghadimi" if nam == "4" else "jadid", 0.98, nam if nam in "SD" else None))
    m1, m2 = vasat(G["S"], G["1"]), vasat(G["S"], G["4"])
    a.append(masir(f"M46 464 C46 400 90 376 {m1[0] - 9} {m1[1] - 3}", KAMRANG, 2, "2.516 5.032") + khat_chin(72, 500, m2[0] - 12, m2[1] + 3, KAMRANG, 2, 2.5, 5))
    a.append(doshman(48, 496, 1.02))
    a.append(azarakhsh(*vasat(s2, s6), 1.05))
    x = 708
    a.append(jabe(x, 6, 287, 548, SEFID, SIAH, 0, 1.4))
    a.append(matn(x + 14, 35, "Channels and traffic", 17.5, SIAH, 700))
    y = 64
    for noe, neveshte in (("p", "hybrid and pinned"), ("h", "hybrid, fallback open"), ("k", "classical"), ("e", "exposed to the adversary"),
                          ("c", "keyed by the controller"), ("f", "flow, preferred path"), ("b", "flow after failover")):
        x1, x2, yy = x + 14, x + 58, y - 6
        if noe == "p":
            a.append(khat_rast(x1, yy, x2, yy, SABZ, 5) + ghofl(x + 36, yy - 1, 0.6))
        elif noe == "h":
            a.append(khat_rast(x1, yy, x2, yy, SABZ, 3.2))
        elif noe == "k":
            a.append(khat_chin(x1, yy, x2, yy, GHERMEZ, 3.6))
        elif noe == "e":
            a.append(hale(x1 + 6, yy, x2 - 6, yy, 15))
        elif noe == "c":
            a.append(khat_rast(x1, yy, x2, yy, SABZ, 3.4) + dayere(x + 36, yy, 10, SEFID, SIAH, 1.4) + kelid(x + 35.2, yy - 0.6, 0.46))
        else:
            a.append(khat_rast(x1, yy, x2, yy, ABI, 2.8, "7 5" if noe == "b" else None, "n_abi"))
        a.append(matn(x + 70, y, neveshte, 16.5))
        y += 28
    y += 13
    a.append(matn(x + 14, y, "Devices", 17.5, SIAH, 700))
    y += 28
    a.append(svich(x + 36, y - 6, "jadid", 0.72) + matn(x + 70, y, "upgraded switch", 16.5))
    y += 29
    a.append(svich(x + 36, y - 6, "ghadimi", 0.72) + matn(x + 70, y, "legacy switch", 16.5))
    y += 41
    a.append(doshman(x + 27, y - 4.5, 0.56) + matn(x + 50, y, "Adversary, at no cost", 17.5, SIAH, 700))
    y += 28
    for neveshte in ("records every channel", "blackholes exposed channels", "disrupts exposed handshakes"):
        a.append(dayere(x + 46, y - 5.5, 2.6, SIAH, SIAH, 1) + matn(x + 56, y, neveshte, 16.5))
        y += 24
    y += 17
    a.append(azarakhsh(x + 27, y - 6, 0.8) + matn(x + 50, y, "Up to $k$ benign faults", 17.5, SIAH, 700))
    y += 28
    for neveshte in ("a data link fails", "a fragile handshake fails"):
        a.append(dayere(x + 46, y - 5.5, 2.6, SIAH, SIAH, 1) + matn(x + 56, y, neveshte, 16.5))
        y += 24
    zakhire("shekl_samane", W, H, a)


def _shabake_hamle(a, x, zarbdarha):
    a.append(zarf(x, 5, 318, 236))
    s, d = (x + 38, 118), (x + 280, 118)
    b1, b2, m, p1, p2 = (x + 98, 38), (x + 220, 38), (x + 159, 118), (x + 98, 192), (x + 220, 192)
    for u, v in ((s, b1), (b1, b2), (s, p1)):
        a.append(hale(*u, *v, 17))
    for u, v in ((s, b1), (b1, b2), (b2, d), (s, m), (m, d), (p1, p2), (p2, d)):
        a.append(khat_rast(*u, *v, SABZ, 4.2))
    a.append(khat_rast(*s, *p1, GHERMEZ, 3.8, "10 7"))
    a.append(masir(f"M{s[0] - 4} {s[1] + 24} L{p1[0] - 22} {p1[1] + 14} Q{p1[0] - 14} {p1[1] + 23} {p1[0]} {p1[1] + 23} H{p2[0] + 4} Q{p2[0] + 18} {p2[1] + 23} {p2[0] + 28} {p2[1] + 11} L{d[0] + 2} {d[1] + 26}",
                   ABI, 2.8, None, "n_abi"))
    miane = {"b1": vasat(s, b1), "b2": vasat(b1, b2)}
    for z in zarbdarha:
        a.append(zarbdar(*miane[z], 8.5))
    a.append(azarakhsh(*vasat(s, m), 1.15))
    for g in (b1, b2, m, p1, p2):
        a.append(svich(*g, "jadid", 0.76))
    a.append(svich(*s, "jadid", 0.98, "s") + svich(*d, "jadid", 0.98, "d"))
    a.append(shomare(b2[0] + 44, b2[1] + 18, 1, 11, 14.5) + shomare(m[0] + 44, m[1], 2, 11, 14.5) + shomare(x + 159, p1[1], 3, 11, 14.5))
    a.append(matn(x + 159, p1[1] - 24, "target path $p$", 17, SIAH, 700, "middle"))


def shekl_hamle():
    W, H = 1000, 384
    a = []
    for x, z, neveshte in ((5, ("b2",), ["Free events may be scattered", "over the exposed channels."]),
                           (341, ("b1", "b2"), ["Every exposed channel outside $p$ is", "blackholed. Handshakes on $p$ fail."])):
        _shabake_hamle(a, x, z)
        a.append(satrha(x + 159, 264, neveshte, 17, SIAH, 22, "middle"))
        for i, (tasvir, nam) in enumerate(((zarbdar(x + 18, 312, 6.5), "blackhole, free"), (khat_rast(x + 164, 312, x + 194, 312, GHERMEZ, 3.6, "9 7"), "fallback, free"),
                                           (azarakhsh(x + 18, 336, 0.72), "one fault"), (hale(x + 170, 336, x + 188, 336, 14), "exposed"))):
            a.append(tasvir + matn(x + (36, 204)[i % 2], 317 + 24 * (i // 2), nam, 16.5))
    x = 677
    a.append(jabe(x, 5, 318, 70, NARENJI_KAM, NARENJI_KHAT, 8, 1.6))
    a.append(jabe(x, 84, 318, 109, ABI_KAM, ABI_KHAT, 8, 1.6))
    for y, n, s1, s2, hazine in ((4, 1, "crosses an exposed", "channel outside $p$", "0"), (83, 2, "has none, so one event", "of its kill set is needed", "1")):
        a.append(shomare(x + 24, y + 26, n, 12, 15.5) + matn(x + 46, y + 31, s1, 17) + matn(x + 46, y + 54, s2, 17))
        a.append(khat_rast(x + 256, y + 10, x + 256, y + 62, KHAT, 1.2) + matn(x + 287, y + 34, hazine, 23, SIAH, 700, "middle") + matn(x + 287, y + 54, "cost", 16, SIAH, 400, "middle"))
    for i, nam in enumerate(("link s-m", "link m-d")):
        a.append(khane(x + 46 + i * 112, 154, 102, 28, [nam], SEFID, ABI_KHAT, 16.5))
    a.append(jabe(x, 202, 318, 143, GHERMEZ_KAM, GHERMEZ_KHAT, 8, 1.6))
    a.append(hadaf(x + 34, 241, 1.1) + matn(x + 180, 226, "an attack exists exactly if", 17, SIAH, 400, "middle"))
    a.append(matn(x + 180, 260, "$b_p + h_p ≤ k$", 27, SIAH, 700, "middle") + khat_rast(x + 16, 281, x + 302, 281, GHERMEZ_KHAT, 1.2))
    a.append(matn(x + 22, 303, "$b_p$  faults that unprotect $p$", 16.5) + matn(x + 22, 327, "$h_p$  faults that hit all kill sets", 16.5))
    for x, harf, onvan in ((164, "a", "Some violating attack"), (500, "b", "The canonical attack"), (836, "c", "What remains to search")):
        a.append(zir_onvan(x, 374, harf, onvan))
    zakhire("shekl2_hamle", W, H, a, panelha={"a": (0, 0, 332, H), "b": (332, 0, 336, H), "c": (668, 0, 332, H)})


def _karashi(a, x, y, w, onvan, khat, tasvir):
    a.append(jabe(x, y, w, 55, SEFID, khat, 3, 1.5) + tasvir(x + 22, y + 27.5, 0.78) + satrha(x + 45, y + 23, onvan, 16, SIAH, 20))


def shekl_memari():
    W, H = 1000, 590
    bala, payin = 52, 571
    a = [zarf(5, 5, 208, 580, "Inputs")]
    vorudi = [("Network", ["topology, controllers,", "key modes, legacy"], FIROZE_KAM, FIROZE_KHAT, shabake_kuchak),
              ("Limits", ["phases, budgets,", "firmware dates"], ABI_KAM, ABI_KHAT, taghvim),
              ("Flows", ["candidate paths,", "deadlines"], BANAFSH_KAM, BANAFSH_KHAT, rah),
              ("Threats", ["exposed and fragile", "channels, faults $k$"], GHERMEZ_KAM, GHERMEZ_KHAT, lambda x, y, s: doshman(x, y + 1, 0.8))]
    for i, (onvan, neveshte, kam, khat, tasvir) in enumerate(vorudi):
        y = bala + i * 133.5
        a.append(jabe(18, y, 182, 118.5, kam, khat, 8, 1.5, saye=True) + tasvir(48, y + 32, 0.95) + matn(80, y + 38, onvan, 18, SIAH, 700))
        a.append(satrha(109, y + 76, neveshte, 16.5, SIAH, 23, "middle"))
    a.append(khat_rast(214, 295, 244, 295, zekhamat=2.6, nok="n_siah"))
    a.append(zarf(248, 5, 496, 580, "Counterexample-guided loop", ABR, KHAKI))
    y1, y2, y3, y4 = bala, 208, 328, 491
    a.append(jabe(302, y1, 388, 136, ABI_KAM, ABI_KHAT, 12, 1.6, saye=True))
    a.append(matn(318, y1 + 26, "Synthesis step", 18.5, SIAH, 700) + matn(676, y1 + 26, "finite-domain solver", 16.5, SIAH, 400, "end", kaj=True))
    a.append(matn(496, y1 + 54, "plan $\u03c0$ for all phases and all pooled scenarios", 16.5, SIAH, 400, "middle"))
    for i, (onvan, tasvir) in enumerate(((["filter", "scenarios"], ghif), (["sum", "budgets"], tarazoo), (["prune", "early"], hers))):
        _karashi(a, (314, 448, 566)[i], y1 + 70, (126, 110, 112)[i], onvan, ABI_KHAT, tasvir)
    a.append(jabe(302, y2, 388, 86, BANAFSH_KAM, BANAFSH_KHAT, 12, 1.6, "7 5"))
    a.append(anbar(336, y2 + 43, 1.3, KAMRANG, SEFID) + matn(372, y2 + 27, "Scenario pool $\u03a3\u2032$", 18, SIAH, 700))
    a.append(satrha(372, y2 + 50, ["one attack on one path prunes", "bad plans in every phase"], 16.5, SIAH, 21))
    a.append(jabe(302, y3, 388, 136, GHERMEZ_KAM, GHERMEZ, 12, 2.6, saye=True))
    a.append(matn(318, y3 + 27, "Combinatorial verifier", 18.5, SIAH, 700) + matn(676, y3 + 31, "no solver call", 16.5, SIAH, 400, "end", kaj=True))
    a.append(matn(496, y3 + 56, "R1 and R2 for every flow, path and phase", 16.5, SIAH, 400, "middle"))
    for i, (onvan, tasvir) in enumerate(((["canonical", "attack"], hadaf), (["kill", "sets"], lambda x, y, s: azarakhsh(x, y, 0.95, KAMRANG)), (["hitting", "set"], zarrebin))):
        _karashi(a, (314, 448, 566)[i], y3 + 70, (126, 110, 112)[i], onvan, GHERMEZ_KHAT, tasvir)
    a.append(khane(552, y3 - 17, 126, 26, ["key innovation"], KAHROBA_KAM, KAHROBA_KHAT, 15.5, 700))
    m1, m2, m3 = y1 + 68, y2 + 43, y3 + 68
    a.append(masir(f"M691 {m1} H718 V{m3} H694", zekhamat=2.6, nok="n_siah") + masir(f"M301 {m3} H274 V{m1} H298", zekhamat=2.6, nok="n_siah"))
    a.append(dayere(718, m2, 16, SEFID, SIAH, 1.6) + matn(718, m2 + 7, "$\u03c0$", 21, SIAH, 700, "middle") + dayere(274, m2, 16, SEFID, SIAH, 1.6) + matn(274, m2 + 7, "$\u03c3$", 21, SIAH, 700, "middle"))
    a.append(khat_rast(381, y3 + 137, 381, y4 - 4, nok="n_siah"))
    a.append(jabe(259, y4, 244, 80, KHAKI_KAM, KHAKI, 8, 1.5) + separ(281, y4 + 21, 0.62, KAMRANG) + matn(303, y4 + 26, "Audit of every plan", 16.5, SIAH, 700))
    a.append(jabe(510, y4, 224, 80, SEFID, KHAKI, 8, 1.5, "6 5") + tarazoo(532, y4 + 21, 0.66) + matn(554, y4 + 26, "Checks in Section 9", 16.5, SIAH, 700))
    for xx, pw, nam in ((266, 92, "SMT verifier"), (364, 132, "constraint checker"), (517, 108, "second engine"), (631, 96, "enumeration")):
        a.append(khane(xx, y4 + 42, pw, 29, [nam], SEFID, KHAKI, 14.2))
    a.append(zarf(780, 5, 215, 580, "Outputs"))
    y1, y2, y3 = bala, 311, 461
    a.append(jabe(792, y1, 191, 238, SABZ_KAM, SABZ_KHAT, 8, 1.6, saye=True) + matn(887, y1 + 25, "Verified plan", 18, SIAH, 700, "middle"))
    barname = [("ctrl", 1, 2), ("s4", 1, 2), ("s9", 2, 3), ("s2", 2, 9), ("s7", 3, 4), ("s11", 4, 9)]
    for t in range(7):
        a.append(matn(845 + t * 19, y1 + 47, str(t), 14.5, SIAH, 400, "middle"))
    for i, (nam, jadid, sanjagh) in enumerate(barname):
        yy = y1 + 54 + i * 21
        a.append(matn(828, yy + 15.5, nam, 15, SIAH, 400, "end"))
        for t in range(7):
            a.append(mile(835.5 + t * 19, yy, 19, 21, "#4E9A51" if t >= sanjagh else ("#B9DDB0" if t >= jadid else "#F0F1F3"), "#7B8490"))
    for xx, yy, por, nam in ((804, y1 + 190, "#F0F1F3", "classical"), (900, y1 + 190, "#B9DDB0", "hybrid"), (804, y1 + 212, "#4E9A51", "hybrid and pinned")):
        a.append(mile(xx, yy, 14, 13, por, "#7B8490") + matn(xx + 21, yy + 12, nam, 15.5))
    a.append(jabe(792, y2, 191, 121, KAHROBA_KAM, KAHROBA_KHAT, 8, 1.6, saye=True) + matn(887, y2 + 25, "Explained conflict", 18, SIAH, 700, "middle"))
    for xx, yy, pw, nam in ((802, 39, 93, "deadline f7"), (902, 39, 71, "budget 1"), (802, 78, 71, "budget 2"), (880, 78, 93, "availability")):
        a.append(khane(xx, y2 + yy, pw, 31, [nam], SEFID, KAHROBA_KHAT, 15))
    a.append(khat_rast(887, y2 + 122, 887, y3 - 4, nok="n_siah"))
    a.append(jabe(792, y3, 191, 110, ABI_KAM, ABI_KHAT, 8, 1.6, saye=True) + achar(815, y3 + 26, 0.9) + matn(899, y3 + 31, "Verified repair", 18, SIAH, 700, "middle"))
    a.append(satrha(887, y3 + 63, ["relaxes the fewest", "required commitments"], 16.5, SIAH, 23, "middle"))
    for yy in (y1 + 119, y2 + 60):
        a.append(khat_rast(745, yy, 788, yy, zekhamat=2.6, nok="n_siah"))
    zakhire("shekl3_memari", W, H, a)


def _marhale(a, x, y, w, h, n, onvan, por, khat):
    a.append(jabe(x, y, w, h, por, khat, 10, 1.6, saye=True))
    pahna = len(onvan.replace("$", "").replace("_", "")) * 18 * 0.545
    x0 = x + w / 2 - pahna / 2 - 6
    a.append(shomare(x0, y + 25, n, 12.5, 15.5) + matn(x0 + 21, y + 31, onvan, 18, SIAH, 700))


def shekl_rastiazma():
    W, H = 1000, 498
    a = [jabe(5, 5, 180, 172, ABI_KAM, ABI_KHAT, 10, 1.6, saye=True) + sanad(42, 35, 0.86) + matn(106, 41, "Input", 18, SIAH, 700, "middle")]
    a.append(satrha(95, 88, ["plan $\u03c0$, phase $t$,", "committed flow $f$,", "installed path $p$"], 17, SIAH, 27, "middle"))
    a.append(khat_rast(188, 91, 212, 91, nok="n_siah"))
    _marhale(a, 216, 5, 372, 172, 1, "Unprotection cost of $p$", NARENJI_KAM, NARENJI_KHAT)
    for i, (hazine, sharh) in enumerate((("0", "not capable or open exposed channel"), ("1", "only an open fragile channel"), ("\u221e", "all channels pinned or robust"))):
        yy = 56 + i * 38.5
        a.append(khane(228, yy, 34, 32, [hazine], SEFID, NARENJI_KHAT, 16.5, 700) + khane(262, yy, 314, 32, [sharh], SEFID, NARENJI_KHAT, 16.5))
    a.append(khat_rast(591, 91, 615, 91, nok="n_siah"))
    _marhale(a, 619, 5, 376, 172, 2, "Every path $q$ preferred to $p$", BANAFSH_KAM, BANAFSH_KHAT)
    for i, (nam, sharh) in enumerate((("free", "exposed channel outside $p$"), ("kill set", "budgeted events that stop $q$"), ("blocked", "nothing stops $q$, skip $p$"))):
        yy = 56 + i * 38.5
        a.append(khane(631, yy, 82, 32, [nam], SEFID, BANAFSH_KHAT, 16.5, 700) + khane(713, yy, 270, 32, [sharh], SEFID, BANAFSH_KHAT, 16.5))
    a.append(khat_rast(807, 180, 807, 212, nok="n_siah"))
    _marhale(a, 424, 216, 571, 275, 3, "Hitting set with budget $k − b_p$", ABI_KAM, ABI_KHAT)
    a.append(jabe(436, 268, 268, 211, SEFID, ABI_KHAT, 3, 1.4) + jabe(715, 268, 268, 211, SEFID, ABI_KHAT, 3, 1.4))
    a.append(matn(570, 293, "Search tree, few faults", 17, SIAH, 700, "middle") + matn(849, 293, "Subsets, few paths", 17, SIAH, 700, "middle"))
    r, l1 = (570, 320), [(496, 371), (570, 371), (644, 371)]
    for p in l1:
        a.append(khat_rast(*r, *p, KHAKI, 1.8))
    for p, bachcheha in ((l1[0], (472, 520)), (l1[1], (548, 592)), (l1[2], (620, 668))):
        for bx in bachcheha:
            khoob = p is l1[1] and bx == 548
            a.append(khat_rast(*p, bx, 420, SABZ if khoob else KHAKI, 3.6 if khoob else 1.8) + dayere(bx, 420, 9, SABZ_POR if khoob else SEFID, SIAH, 1.5))
    a.append(khat_rast(*r, *l1[1], SABZ, 3.6) + dayere(*r, 10, ABI_KAM, SIAH, 1.5))
    for p in l1:
        a.append(dayere(*p, 9.5, SABZ_POR if p is l1[1] else SEFID, SIAH, 1.5))
    a.append(matn(570, 464, "$(2\u03bb+1)^k$ leaves", 19, SIAH, 400, "middle"))
    khaneha = {"\u2205": (849, 320), "1": (777, 370), "2": (849, 370), "3": (921, 370), "12": (777, 420), "13": (849, 420), "23": (921, 420)}
    for u, v in (("\u2205", "1"), ("\u2205", "2"), ("\u2205", "3"), ("1", "12"), ("1", "13"), ("2", "12"), ("2", "23"), ("3", "13"), ("3", "23")):
        khoob = (u, v) in (("\u2205", "2"), ("2", "23"))
        a.append(khat_rast(*khaneha[u], *khaneha[v], SABZ if khoob else KHAKI, 3.6 if khoob else 1.6))
    for nam, (xx, yy) in khaneha.items():
        a.append(khane(xx - 21, yy - 13, 42, 26, [nam], SABZ_POR if nam in ("\u2205", "2", "23") else SEFID, SIAH, 16, 400, 3, zekhamat=1.4))
    a.append(matn(849, 464, "$2^n$ subsets", 19, SIAH, 400, "middle"))
    a.append(khat_rast(421, 353, 398, 353, nok="n_siah"))
    _marhale(a, 216, 216, 178, 275, 4, "Witness", GHERMEZ_KAM, GHERMEZ_KHAT)
    a.append(satrha(305, 284, ["chosen faults,", "a small cover of", "free paths and,", "if needed, one", "failed handshake"], 17, SIAH, 25, "middle"))
    a.append(khane(228, 413, 154, 64, ["small scenario $\u03c3$", "for the loop"], SEFID, GHERMEZ_KHAT, 16.5, 400, gam=23))
    a.append(khat_rast(213, 353, 189, 353, nok="n_siah"))
    a.append(jabe(5, 216, 180, 275, SABZ_KAM, SABZ_KHAT, 10, 1.6, saye=True) + separ(40, 243, 0.74) + matn(105, 248, "Replay", 18, SIAH, 700, "middle"))
    a.append(satrha(95, 289, ["every witness is", "replayed on the", "reference semantics", "before it is used"], 17, SIAH, 25, "middle"))
    a.append(khane(16, 389, 158, 88, ["no witness for any", "path, phase, flow", "means valid plan"], SEFID, SABZ_KHAT, 15.6, 700, gam=23))
    zakhire("shekl_rastiazma", W, H, a)


def _riz(a, x, y, hal):
    G = [(x + 27, y + 28), (x + 58, y), (x + 107, y), (x + 138, y + 28), (x + 82.5, y + 54)]
    for u, v in ((0, 1), (1, 2), (2, 3), (0, 4), (4, 3), (1, 4)):
        kam = min(hal[u], hal[v])
        a.append(khat_rast(*G[u], *G[v], SABZ if kam >= 1 else GHERMEZ, 4.4 if kam == 2 else 2.8, None if kam else "6 5"))
    a += [svich(*g, "jadid" if h else "ghadimi", 0.58) for g, h in zip(G, hal)]


def shekl_estegrar():
    W, H = 1000, 480
    a = [zarf(5, 5, 392, 213, "The operator provides")]
    vorudi = [("Inventory", ["devices, firmware,", "key modes"], tarashe), ("Exposure", ["channels leaving", "controlled sites"], cheshm),
              ("Pilot", ["handshakes that", "fail or fall back"], balon), ("Flows", ["sensitive traffic", "and deadlines"], parcham)]
    for i, (onvan, neveshte, tasvir) in enumerate(vorudi):
        x, y = 17 + (i % 2) * 187, 50 + (i // 2) * 82
        a.append(jabe(x, y, 181, 74, SEFID, KHAKI, 4, 1.5) + tasvir(x + 25, y + 37.5, 0.86) + matn(x + 50, y + 21.5, onvan, 16.5, SIAH, 700) + satrha(x + 50, y + 43, neveshte, 15, SIAH, 19))
    a.append(khat_rast(398, 111, 426, 111, zekhamat=2.6, nok="n_siah"))
    a.append(zarf(430, 5, 565, 213, "DRSynth plans every phase in seconds", ABI_KAM, ABI_KHAT))
    for i, (hal, onvan, zir) in enumerate((([0, 0, 0, 0, 0], "phase 0", "classical"), ([2, 2, 1, 1, 0], "phase 3", "core pinned"), ([2, 2, 2, 2, 1], "phase 6", "flows committed"))):
        x = 443 + i * 187
        a.append(jabe(x, 50, 165, 132, SEFID, ABI_KHAT, 4, 1.4))
        _riz(a, x, 67.5, hal)
        a.append(matn(x + 82.5, 152.5, onvan, 16, SIAH, 700, "middle") + matn(x + 82.5, 171, zir, 16, SIAH, 400, "middle"))
        if i:
            a.append(khat_rast(x - 21, 111, x - 2, 111, nok="n_siah"))
    a.append(zarrebin(494, 198.5, 0.62) + matn(514, 204.5, "Or it explains the conflict and returns a verified repair.", 16.5))
    a.append(khat_rast(712, 219, 712, 258, zekhamat=2.6, nok="n_siah") + khat_rast(96, 261, 96, 223, nok="n_siah", khatchin="6 5"))
    a.append(gerdesh(124, 240, 0.6, ba_kelid=False) + matn(144, 246, "plan again if inventory, topology or threats change", 16.5))
    a.append(zarf(5, 262, 990, 213, "Every maintenance window follows five steps"))
    gamha = [("Upgrade", ["hybrid TLS and IKEv2,", "agent deletes keys when", "the last session is lost"], FIROZE_KAM, FIROZE_KHAT, tarashe),
             ("Rekey", ["fresh hybrid exchange,", "control channels first,", "old session closed last"], NARENJI_KAM, NARENJI_KHAT, gerdesh),
             ("Pin", ["hybrid groups only,", "fragile control", "channels last"], ABI_KAM, ABI_KHAT, lambda x, y, s: ghofl(x, y + 3, 1.2 * s, KAMRANG)),
             ("Install paths", ["failover groups with", "end-to-end liveness,", "one update per flow"], BANAFSH_KAM, BANAFSH_KHAT, rah),
             ("Audit and commit", ["check groups, test pins,", "then declare the", "flows protected"], SABZ_KAM, SABZ_KHAT, takhte)]
    for i, (onvan, neveshte, kam, khat, tasvir) in enumerate(gamha):
        x = 104 + i * 198
        if i:
            a.append(khat_rast(x - 164, 340, x - 36, 340, nok="n_siah"))
        a.append(f'<circle cx="{x + 3}" cy="343.5" r="32" fill="#000000" opacity="0.16"/>' + dayere(x, 340, 32, kam, khat, 1.8) + tasvir(x - 2.5, 342, 0.9))
        a.append(shomare(x + 26.5, 316.5, i + 1, 12, 15) + matn(x, 396, onvan, 17.5, SIAH, 700, "middle") + satrha(x, 418.5, neveshte, 16, SIAH, 21, "middle"))
    zakhire("shekl16_estegrar", W, H, a)


NOAVARI = [
    ("Protocol defenses", [
        ("Bhargavan et al. 2016", "20000020"),
        ("Gupta and Rana 2026, key combiners", "20000020"),
        ("Sheffer and Reddy 2026", "10000000")]),
    ("Migration planning", [
        ("Hasan et al. 2024", "00101000"),
        ("Loebenberger et al. 2024", "00001010"),
        ("Alam 2026", "10101100"),
        ("Malikova et al. 2026", "00012010"),
        ("Shaw 2026", "00001010")]),
    ("Assessment of a given state", [
        ("Fall 2026", "10100010"),
        ("Ajith et al. 2026", "10000020"),
        ("Kundu et al. 2026", "00000020")]),
    ("Verification and synthesis", [
        ("Abhashkumar et al., Steffen et al. 2020", "00020020"),
        ("Schneider et al. 2021, Li et al. 2023", "00001220"),
        ("Bringhenti and Valenza 2022", "00001120"),
        ("Lin and Su 2021", "00000020")]),
]


def _alamat(x, y, c, r=8.5):
    if c == "2":
        return dayere(x, y, r, SIAH, SIAH, 1.6)
    if c == "1":
        return dayere(x, y, r, SEFID, SIAH, 1.6) + f'<path d="M{x} {y - r} A{r} {r} 0 0 0 {x} {y + r} Z" fill="{SIAH}"/>'
    return dayere(x, y, r, SEFID, "#9A9A9A", 1.3)


def shekl_noavari():
    W = 1000
    sotunha = [("V1", "fallback"), ("V2", "failover"), ("V3", "key path"), ("Benign", "faults"), ("Chooses", "all phases"),
               ("Safe", "transitions"), ("Formal", "guarantee"), ("Explains", "conflicts")]
    lab = [340, 413, 485, 564, 640, 730, 821, 909, 995]
    makan = [(p + q) / 2 for p, q in zip(lab, lab[1:])]
    gam, y0 = 27, 88
    pain = y0 + sum(len(g[1]) * gam + 27 for g in NOAVARI)
    a = []
    for x1, x2, onvan, kam, khat, zamine in ((342, 560, "Downgrade vectors", GHERMEZ_KAM, GHERMEZ_KHAT, "#FDF4F3"),
                                             (568, 995, "Properties of the method", ABI_KAM, ABI_KHAT, "#F3F7FD")):
        a.append(jabe(x1, 5, x2 - x1, pain + 39 - 5, zamine, zamine, 12, 1))
        a.append(jabe(x1, 5, x2 - x1, 30, kam, khat, 10, 1.4) + matn((x1 + x2) / 2, 26, onvan, 17, SIAH, 700, "middle"))
    for xx, (s1, s2) in zip(makan, sotunha):
        a.append(matn(xx, 56, s1, 16.5, SIAH, 700, "middle") + matn(xx, 75, s2, 15.8, SIAH, 400, "middle"))
    y = y0
    for goruh, karha in NOAVARI:
        a.append(matn(5, y + 19, goruh, 16.5, SIAH, 700))
        y += 27
        for nam, kod in karha:
            a.append(khat_rast(makan[0], y + gam / 2, makan[-1], y + gam / 2, "#C9CED6", 1.2, sar="butt"))
            a.append(matn(20, y + 18.6, nam, 16) + "".join(_alamat(xx, y + gam / 2, c) for xx, c in zip(makan, kod)))
            y += gam
    assert pain == y
    a.append(jabe(5, y + 3, 990, 33, SABZ_KAM, SABZ_KHAT, 10, 1.6) + matn(20, y + 25.5, "DRSynth, this paper", 17.5, SIAH, 700))
    a.append(khat_rast(makan[0], y + 19.5, makan[-1], y + 19.5, SABZ_KHAT, 1.4, sar="butt") + "".join(_alamat(xx, y + 19.5, "2", 9.5) for xx in makan))
    y += 60
    a.append(_alamat(16, y, "2") + matn(32, y + 6, "covered within the scope of the work", 16.5) + _alamat(380, y, "1") + matn(396, y + 6, "covered in part or informally", 16.5) + _alamat(680, y, "0") + matn(696, y + 6, "not covered", 16.5))
    zakhire("shekl_noavari", W, int(y + 16), a)


def _khordeh(a, x, y, hal, jaryan, hamle=False):
    S, A, B, D = (x + 22, y + 46), (x + 79, y + 12), (x + 79, y + 80), (x + 136, y + 46)
    for p, q in (((S, A), (A, D)) if jaryan == "A" else ((S, B), (B, D))):
        a.append(khat_rast(*p, *q, "#8FB4E3", 20, tireh=0.6))
    a.append(khat_rast(*S, *A, SABZ, 4.2) + khat_rast(*A, *D, SABZ, 4.2))
    for i, (p, q) in enumerate(((S, B), (B, D))):
        if hal == 0 or (hamle and i == 0):
            a.append(khat_rast(*p, *q, GHERMEZ, 3.4, "7 5"))
        else:
            a.append(khat_rast(*p, *q, SABZ, 4.2 if hal == 2 else 2.2))
    a += [svich(*p, "jadid", 0.6) for p in (S, A, D)] + [svich(*B, "jadid" if hal else "ghadimi", 0.6)]
    for p, q in ((S, A), (A, D)) + (((S, B), (B, D)) if hal == 2 else ()):
        a.append(ghofl(*vasat(p, q), 0.56))
    if hamle:
        a.append(zarbdar(*vasat(S, B), 6, GHERMEZ, 3.4))


def shekl_panjere():
    d = khandan("kholase_panjere")["pishfarz"]
    W, H = 1000, 508
    a = []
    gamha = [("Stable state", ["verified for", "phase $t$ \u2212 1"], 0, "A", None, KHAKI_KAM, KHAKI), ("Upgrade, rekey", ["protection can", "only grow"], 1, "A", tarashe, FIROZE_KAM, FIROZE_KHAT),
             ("Pin", ["fragile control", "channels last"], 2, "A", lambda x, y, s: ghofl(x, y + 2, 1.15 * s, KAMRANG), ABI_KAM, ABI_KHAT), ("Install paths", ["one atomic", "update per flow"], 2, "B", rah, BANAFSH_KAM, BANAFSH_KHAT),
             ("Audit, commit", ["verified for", "phase $t$"], 2, "B", takhte, SABZ_KAM, SABZ_KHAT)]
    for i, (onvan, zir, hal, jaryan, tasvir, kam, khat) in enumerate(gamha):
        x = 5 + i * 204
        a.append(jabe(x, 5, 174, 192, SEFID, khat, 10, 1.6, saye=True))
        a.append(f'<path d="M{x} 37 V15 Q{x} 5 {x + 10} 5 H{x + 164} Q{x + 174} 5 {x + 174} 15 V37 Z" fill="{kam}" stroke="{khat}" stroke-width="1.6"/>')
        a.append((tasvir(x + 19, 21, 0.62) if tasvir else "") + matn(x + (100 if tasvir else 87), 27, onvan, 16.5, SIAH, 700, "middle"))
        _khordeh(a, x + 8, 48, hal, jaryan)
        a.append(satrha(x + 105, 164, zir, 16, SIAH, 19.5, "middle") + (zarrebin(x + 27, 168, 0.8, NARENJI) if i == 2 else separ(x + 26, 168, 0.66)))
        if i < 4:
            a.append(khat_rast(x + 178, 97, x + 200, 97, nok="n_siah"))
    a.append(khat_rast(262, 219, 288, 219, "#8FB4E3", 15, tireh=0.6) + matn(306, 225, "path of a committed flow", 16.5) + zarrebin(536, 218, 0.66, NARENJI) + matn(558, 225, "the only states that need a check", 16.5))
    a.append(zir_onvan(500, 257, "a", "The safe order leaves no gap"))
    for x, hal, hamle, onvan, zir in ((5, 1, True, "Paths before pins", ["a disrupted handshake", "falls back"]), (282, 0, False, "Paths before upgrades", ["the new path still has", "classical keys"])):
        a.append(jabe(x, 277, 262, 191, SEFID, GHERMEZ_KHAT, 10, 1.6, saye=True))
        a.append(f'<path d="M{x} 309 V287 Q{x} 277 {x + 10} 277 H{x + 252} Q{x + 262} 277 {x + 262} 287 V309 Z" fill="{GHERMEZ_KAM}" stroke="{GHERMEZ_KHAT}" stroke-width="1.6"/>')
        a.append(matn(x + 131, 299, onvan, 16.5, SIAH, 700, "middle"))
        _khordeh(a, x + 10, 320, hal, "B", hamle)
        a.append(doshman(x + 214, 353, 0.86) + matn(x + 214, 396, "exposed", 16.5, SIAH, 400, "middle") + satrha(x + 131, 435, zir, 16, SIAH, 19.5, "middle"))
    a.append(zir_onvan(274, 498, "b", "A wrong order opens a gap"))
    mizan = [("Paths before upgrades", d["masir_ghabl_artegha"]["panjere"], "h_gh"), ("Paths before pins", d["masir_ghabl_pin"]["panjere"], "h_gh"),
             ("Safe order, no check", d["sade"]["panjere_naamn"], "h_nar"), ("DRSynth", d["jadid"]["panjere_naamn"], SABZ_POR)]
    x0, pw = 742, 252
    a.append(jabe(x0, 277, pw, 150, SEFID, KHAT_KAM, 0, 1.2))
    for v in (0, 50, 100, 150):
        xx = x0 + pw * v / 165
        a.append(khat_rast(xx, 277, xx, 427, "#DADADA", 1.1, sar="butt") + matn(xx, 445, str(v), 15, SIAH, 400, "middle"))
    for i, (nam, n, por) in enumerate(mizan):
        y, manam = 284 + i * 36, nam == "DRSynth"
        a.append(matn(x0 - 8, y + 19.5, nam, 16, SIAH, 700 if manam else 400, "end"))
        a.append(mile(x0, y, pw * n / 165, 27, por) if n else khat_rast(x0, y, x0, y + 27, SABZ, 4, sar="butt"))
        a.append(matn(x0 + pw * n / 165 + 8, y + 19.5, str(n), 16.5, SIAH, 700, hale_sefid=4))
    a.append(matn(x0 + pw / 2, 468, f"unsafe windows out of {d['panjere']}", 16, SIAH, 400, "middle"))
    a.append(zir_onvan(782, 498, "c", "Unsafe windows"))
    zakhire("shekl_panjere", W, H, a, panelha={"a": (0, 0, W, 268), "b": (0, 268, 553, 240), "c": (553, 268, 447, 240)})


def shekl_shabihsaz():
    W, H = 1000, 416
    a = []
    a.append(zarf(5, 5, 334, 368))
    c, A, B = (172, 58), (54, 296), (290, 296)
    r1, r2, r3 = (102, 178), (242, 178), (172, 296)
    pc, qc = (c[0] - 14, c[1] + 30), (c[0] + 14, c[1] + 30)
    a.append(khat_rast(*pc, *r1, SABZ, 3.8) + khat_rast(*r1, A[0] + 6, A[1] - 18, SABZ, 3.8))
    a.append(khat_rast(*qc, *r2, GHERMEZ, 3.6, "9 7") + khat_rast(*r2, B[0] - 6, B[1] - 18, GHERMEZ, 3.6, "9 7"))
    a.append(khat_rast(*A, *B, "#D49A3A", 4.4) + kontroler(*c, 1.2) + matn(c[0] - 34, 40, "Controller", 17, SIAH, 700, "end"))
    for xx, yy in (r1, r2, r3):
        a.append(khane(xx - 31, yy - 16, 62, 32, ["relay"], NARENJI_KAM, NARENJI_KHAT, 16.5))
    a.append(svich(*A, "jadid", 1.0, "A") + svich(*B, "jadid", 1.0, "B") + doshman(303, 182, 0.88))
    a.append(satrha(114, 104, ["X25519", "MLKEM768"], 15.5, SIAH, 19, "end") + satrha(224, 104, ["X25519", "after disruption"], 15.5, SIAH, 19))
    a.append(matn(172, 336, "AES-GCM with the delivered key", 16, SIAH, 400, "middle") + matn(172, 358.5, "real handshakes, adversary at every relay", 16, SIAH, 400, "middle", kaj=True))
    a.append(zir_onvan(172, 406, "a", "One link of the testbeds"))
    for y, onvan, neveshte, kam, khat in ((5, "Emulator", ["TLS 1.3 on every channel with its own handshake,", "AES-GCM on the controller-keyed links,", "all 16 topologies with up to 162 switches"], FIROZE_KAM, FIROZE_KHAT),
                                          (131, "Open vSwitch", ["OpenFlow and database sessions over TLS 1.3,", "fast-failover groups and wide-area delays,", "7 topologies with up to 42 switches"], BANAFSH_KAM, BANAFSH_KHAT),
                                          (257, "strongSwan", ["IKEv2 with X25519 and ML-KEM-768,", "flows in ESP tunnels with AES-GCM,", "the same 7 topologies"], ABI_KAM, ABI_KHAT)):
        a.append(jabe(361, y, 634, 116, kam, khat, 10, 1.6, saye=True) + svich(407, y + 58, "khonsa", 1.0) + matn(449, y + 64.5, onvan, 18.5, SIAH, 700))
        a.append(khat_rast(585, y + 16, 585, y + 100, khat, 1.4, sar="butt") + satrha(604, y + 36, neveshte, 17, SIAH, 27))
    a.append(zir_onvan(678, 406, "b", "Three testbeds"))
    zakhire("shekl_shabihsaz", W, H, a, panelha={"a": (0, 0, 350, H), "b": (350, 0, 650, H)})


SHEKLHA = {n[6:]: f for n, f in list(globals().items()) if n.startswith("shekl_") and callable(f)}


if __name__ == "__main__":
    for nam in (sys.argv[1:] or list(SHEKLHA)):
        SHEKLHA[nam]()
