import itertools
import os
import random
import sys

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from drsynth.madel import KONTROLER, MAHALLI, Jaryan, Nemune, Senario, Siasat
from drsynth.sahih import SazandeSahih
from drsynth.tarkibi import RastiazmaTarkibi


class Shabake:
    def __init__(self, n, kontroler, peyvandha, halat, darmaraz, shekanande):
        self.n = n
        self.kontroler = kontroler
        self.peyvandha = peyvandha
        self.halat = halat
        self.m = len(peyvandha)
        self.darmaraz = frozenset(darmaraz)
        self.shekanande = frozenset(shekanande)

    def kanal_kontrol(self, s):
        return self.m + s

    def sarha(self, x):
        if x < self.m:
            return self.peyvandha[x]
        s = x - self.m
        return (s, self.kontroler[s])

    def dast_tak(self, x):
        return x >= self.m or self.halat[x] == "loc"

    def kanalha(self):
        return list(range(self.m + self.n))

    def vabaste(self, masir):
        v = set()
        for l in masir:
            v.add(l)
            if self.halat[l] == "ctrl":
                a, b = self.peyvandha[l]
                v |= {self.kanal_kontrol(a), self.kanal_kontrol(b)}
        return v


def tavana(sh, u, x):
    a, b = sh.sarha(x)
    return a in u and b in u


def bala(sh, z, x, F, H, Z):
    return x not in Z and x not in F and not (x in z and x in H)


def amn(sh, u, x, H):
    return tavana(sh, u, x) and x not in H


def zende_peyvand(sh, z, l, F, H, Z):
    if sh.halat[l] == "loc":
        return bala(sh, z, l, F, H, Z)
    a, b = sh.peyvandha[l]
    return (l not in F and l not in Z and bala(sh, z, sh.kanal_kontrol(a), F, H, Z)
            and bala(sh, z, sh.kanal_kontrol(b), F, H, Z))


def mahfuz_peyvand(sh, u, l, H):
    if sh.halat[l] == "loc":
        return amn(sh, u, l, H)
    a, b = sh.peyvandha[l]
    return amn(sh, u, sh.kanal_kontrol(a), H) and amn(sh, u, sh.kanal_kontrol(b), H)


def entekhab(sh, z, nasbha, F, H, Z):
    for p in nasbha:
        if all(zende_peyvand(sh, z, l, F, H, Z) for l in p):
            return p
    return None


def senariohaye_khasmane(sh, k):
    darmaraz = sorted(sh.darmaraz)
    budjei = sorted(x for x in sh.shekanande if x not in sh.darmaraz)
    gozineha = []
    for x in darmaraz:
        g = [(), ("Z",)]
        if sh.dast_tak(x):
            g += [("H",), ("Z", "H")]
        gozineha.append(g)
    ajza = [("F", l) for l in range(sh.m)] + [("H", x) for x in budjei]
    hazineha = []
    for r in range(k + 1):
        hazineha.extend(itertools.combinations(ajza, r))
    for tarkib in itertools.product(*gozineha):
        Z = frozenset(x for x, g in zip(darmaraz, tarkib) if "Z" in g)
        H0 = frozenset(x for x, g in zip(darmaraz, tarkib) if "H" in g)
        for c in hazineha:
            F = frozenset(e for t, e in c if t == "F")
            H = H0 | frozenset(e for t, e in c if t == "H")
            yield F, H, Z


def senariohaye_bikhatar(sh, k):
    ajza = [("F", l) for l in range(sh.m)] + [("H", x) for x in sorted(sh.shekanande)]
    for r in range(k + 1):
        for c in itertools.combinations(ajza, r):
            yield (frozenset(e for t, e in c if t == "F"), frozenset(e for t, e in c if t == "H"), frozenset())


def gostaresh(sh, z, p, F, H, Z):
    vp = sh.vabaste(p)
    Ep = {x for x in vp if sh.dast_tak(x) and x in sh.darmaraz and x not in z}
    return F, frozenset((H - sh.darmaraz) | Ep), frozenset(sh.darmaraz - vp)


def kamtarin_barkhord(majmooeha):
    if not majmooeha:
        return 0
    if any(not s for s in majmooeha):
        return None
    ajza = sorted(set().union(*majmooeha))
    for r in range(len(ajza) + 1):
        for c in itertools.combinations(ajza, r):
            cs = set(c)
            if all(s & cs for s in majmooeha):
                return r
    return None


def bi_tekrari(sh, majmooe):
    return {(t, e) for t, e in majmooe if t == "F" or e >= sh.m}


def barresi_andaze(sh, q, majmooe, amar):
    kam = bi_tekrari(sh, majmooe)
    assert len(kam) <= 2 * len(q) + 1 and 2 * len(majmooe) <= 5 * len(q) + 1
    amar["majmooe"] += 1
    amar["majmooe_tekrari"] += len(kam) < len(majmooe)
    amar["majmooe_bishtar"] += len(majmooe) > 2 * len(q) + 1
    return kam


def mohasebe_bp_hp(sh, u, z, nasbha, j, k, amar):
    p = nasbha[j]
    vp = sh.vabaste(p)
    xp_p = [x for x in vp if sh.dast_tak(x)]
    tavana_p = all(tavana(sh, u, x) for x in xp_p)
    Ep = [x for x in xp_p if x in sh.darmaraz and x not in z]
    if not tavana_p or Ep:
        bp = 0
    elif any(x in sh.shekanande and x not in sh.darmaraz and x not in z for x in xp_p):
        bp = 1
    else:
        bp = None
    majmooeha, kamha = [], []
    for q in nasbha[:j]:
        vq = sh.vabaste(q)
        if any(x in sh.darmaraz for x in vq - vp):
            continue
        kill = {("F", l) for l in q if l not in p}
        kill |= {("H", x) for x in vq - vp if sh.dast_tak(x) and x in z and x in sh.shekanande}
        majmooeha.append(kill)
        kamha.append(barresi_andaze(sh, q, kill, amar))
    hp = kamtarin_barkhord(majmooeha)
    assert hp == kamtarin_barkhord(kamha)
    return bp, hp


def shabake_tasadofi(tasadofi):
    while True:
        n = tasadofi.randint(4, 6)
        G = nx.cycle_graph(n)
        for _ in range(tasadofi.randint(1, 4)):
            a, b = tasadofi.sample(range(n), 2)
            G.add_edge(a, b)
        if nx.edge_connectivity(G) >= 2:
            break
    peyvandha = sorted((min(a, b), max(a, b)) for a, b in G.edges())
    tedad_k = tasadofi.randint(1, 2)
    kontroler = [n + tasadofi.randrange(tedad_k) for _ in range(n)]
    halat = ["ctrl" if tasadofi.random() < 0.4 else "loc" for _ in peyvandha]
    m = len(peyvandha)
    kanalha = list(range(m + n))
    darmaraz = {x for x in kanalha if tasadofi.random() < 0.25}
    xp = [x for x in kanalha if x >= m or halat[x] == "loc"]
    shekanande = {x for x in xp if tasadofi.random() < 0.3}
    sh = Shabake(n, kontroler, peyvandha, halat, darmaraz, shekanande)
    shomare = {e: i for i, e in enumerate(peyvandha)}
    jaryanha = []
    for _ in range(3):
        a, b = tasadofi.sample(range(n), 2)
        masirha = sorted(nx.all_simple_paths(G, a, b), key=lambda p: (len(p), p))[:4]
        jaryanha.append([tuple(shomare[(min(x, y), max(x, y))] for x, y in zip(p, p[1:])) for p in masirha])
    return sh, jaryanha, tedad_k


def tarh_tasadofi(sh, tedad_k, tasadofi):
    dastgahha = list(range(sh.n + tedad_k))
    hadd = tasadofi.choice((0.6, 0.8, 1.0))
    u = {d for d in dastgahha if tasadofi.random() < hadd}
    tavanaha = [x for x in sh.kanalha() if sh.dast_tak(x) and tavana(sh, u, x)]
    z = {x for x in tavanaha if tasadofi.random() < 0.5}
    return u, z


def barresi_lem_va_natije(tekrar=400, bazr=1):
    tasadofi = random.Random(bazr)
    amar = {"tarh": 0, "naghz_r1": 0, "gostaresh": 0, "bp_hp": 0, "bp_hp_manfi": 0, "r2": 0, "r2_naghz": 0, "tarkibi": 0,
            "majmooe": 0, "majmooe_tekrari": 0, "majmooe_bishtar": 0}
    for _ in range(tekrar):
        sh, jaryanha, tedad_k = shabake_tasadofi(tasadofi)
        k = tasadofi.randint(0, 2)
        khasmane = list(senariohaye_khasmane(sh, k))
        bikhatar = list(senariohaye_bikhatar(sh, k))
        for _ in range(3):
            u, z = tarh_tasadofi(sh, tedad_k, tasadofi)
            for masirha in jaryanha:
                nasbha = [p for p in masirha if tasadofi.random() < 0.75] or [masirha[0]]
                amar["tarh"] += 1
                naghz_az = set()
                for F, H, Z in khasmane:
                    p = entekhab(sh, z, nasbha, F, H, Z)
                    if p is None or all(mahfuz_peyvand(sh, u, l, H) for l in p):
                        continue
                    naghz_az.add(p)
                    F2, H2, Z2 = gostaresh(sh, z, p, F, H, Z)
                    assert Z2 <= sh.darmaraz
                    assert H2 <= ((sh.darmaraz | sh.shekanande) & {x for x in sh.kanalha() if sh.dast_tak(x)})
                    assert len(F2) + len(H2 - sh.darmaraz) <= k
                    p2 = entekhab(sh, z, nasbha, F2, H2, Z2)
                    assert p2 == p and not all(mahfuz_peyvand(sh, u, l, H2) for l in p2)
                    amar["gostaresh"] += 1
                amar["naghz_r1"] += bool(naghz_az)
                for j, p in enumerate(nasbha):
                    bp, hp = mohasebe_bp_hp(sh, u, z, nasbha, j, k, amar)
                    pishbini = bp is not None and hp is not None and bp + hp <= k
                    assert pishbini == (p in naghz_az), (bp, hp, k)
                    amar["bp_hp"] += 1
                    amar["bp_hp_manfi"] += not pishbini
                naghz_r2 = any(entekhab(sh, z, nasbha, F, H, Z) is None for F, H, Z in bikhatar)
                majmooeha = [{("F", l) for l in q} | {("H", x) for x in sh.vabaste(q)
                                                       if sh.dast_tak(x) and x in z and x in sh.shekanande}
                             for q in nasbha]
                h = kamtarin_barkhord(majmooeha)
                assert naghz_r2 == (h is not None and h <= k)
                assert h == kamtarin_barkhord([barresi_andaze(sh, q, M, amar) for q, M in zip(nasbha, majmooeha)])
                amar["r2"] += 1
                amar["r2_naghz"] += naghz_r2
            amar["tarkibi"] += moghayese_tarkibi(sh, jaryanha, tedad_k, k, u, z, khasmane, bikhatar, tasadofi)
    return amar


def be_nemune(sh, jaryanha, tedad_k, k, hassasha):
    tozi = [MAHALLI if h == "loc" else KONTROLER for h in sh.halat]
    jj = []
    for i, masirha in enumerate(jaryanha):
        jj.append(Jaryan(i, 0, 0, i in hassasha, 0 if i in hassasha else None, tuple(masirha), tuple(masirha)))
    return Nemune(nam="nazari", tedad_svich=sh.n, tedad_kontroler=tedad_k, peyvandha=list(sh.peyvandha),
                  tozi_kelid=tozi, kontroler_svich=list(sh.kontroler), darmaraz=sh.darmaraz,
                  shekanande=sh.shekanande, ghadimi=frozenset(), zoodtarin={}, artegha_avalie=frozenset(),
                  jaryanha=jj, marahel=0, budje=[0], k=k, hadd_masir=4, takmil_lazem=False)


def moghayese_tarkibi(sh, jaryanha, tedad_k, k, u, z, khasmane, bikhatar, tasadofi):
    hassasha = {0, 1}
    nemune = be_nemune(sh, jaryanha, tedad_k, k, hassasha)
    nasb = {}
    nasb_jaryan = []
    for i, masirha in enumerate(jaryanha):
        entekhabi = [j for j in range(len(masirha)) if i not in hassasha or tasadofi.random() < 0.75] or [0]
        nasb_jaryan.append([masirha[j] for j in entekhabi])
        for j in range(len(masirha)):
            nasb[(i, j)] = [j in entekhabi]
    siasat = Siasat(artegha={d: [d in u] for d in range(sh.n + tedad_k)},
                    sanjagh={x: [x in z] for x in sh.kanalha() if sh.dast_tak(x)},
                    nasb=nasb, taahod={i: [i in hassasha] for i in range(len(jaryanha))}, nam="nazari")
    natije = RastiazmaTarkibi(nemune).momayezi(siasat)
    r1, r2 = set(), set()
    for i, nasbha in enumerate(nasb_jaryan):
        if i in hassasha and any(
                (p := entekhab(sh, z, nasbha, F, H, Z)) is not None and not all(mahfuz_peyvand(sh, u, l, H) for l in p)
                for F, H, Z in khasmane):
            r1.add((i, 0))
        if any(entekhab(sh, z, nasbha, F, H, Z) is None for F, H, Z in bikhatar):
            r2.add((i, 0))
    assert set(natije["r1"]) == r1 and set(natije["r2"]) == r2
    natije = RastiazmaTarkibi(nemune, kahesh=True).momayezi(siasat)
    assert set(natije["r1"]) == r1 and set(natije["r2"]) == r2
    return 1


def shabake_barkhord(majmooeha, tedad_onsor):
    peyvandha = []
    s, d = 0, 1
    shomare = 2
    onsor = {}
    for e in range(tedad_onsor):
        onsor[e] = (shomare, shomare + 1)
        peyvandha.append((shomare, shomare + 1))
        shomare += 2
    masirha = []
    for S in majmooeha:
        gerehha = [s]
        for e in sorted(S):
            c = shomare
            shomare += 1
            gerehha += [c, onsor[e][0], onsor[e][1]]
        c = shomare
        shomare += 1
        gerehha += [c, d]
        masirha.append(gerehha)
    return shomare, onsor, masirha


def barkhord_brute(majmooeha, tedad_onsor, h):
    for r in range(h + 1):
        for c in itertools.combinations(range(tedad_onsor), r):
            if all(set(c) & set(S) for S in majmooeha):
                return True
    return False


def barresi_kahesh_barkhord(tekrar=300, bazr=2):
    tasadofi = random.Random(bazr)
    amar = {"r2": 0, "r1": 0}
    for _ in range(tekrar):
        tedad_onsor = tasadofi.randint(1, 5)
        n_maj = tasadofi.randint(1, 4)
        majmooeha = [set(tasadofi.sample(range(tedad_onsor), tasadofi.randint(1, tedad_onsor))) for _ in range(n_maj)]
        h = tasadofi.randint(0, tedad_onsor)
        for ba_r1 in (False, True):
            n, onsor, masir_gereh = shabake_barkhord(majmooeha, tedad_onsor)
            yalha = []
            for p in masir_gereh:
                for a, b in zip(p, p[1:]):
                    yalha.append((min(a, b), max(a, b)))
            if ba_r1:
                g = n
                n += 1
                masir_gereh = masir_gereh + [[0, g, 1]]
                yalha += [(0, g), (1, g)]
            peyvandha = sorted(set(yalha))
            shomare = {e: i for i, e in enumerate(peyvandha)}
            masirha = [tuple(shomare[(min(a, b), max(a, b))] for a, b in zip(p, p[1:])) for p in masir_gereh]
            sh = Shabake(n, [n] * n, peyvandha, ["loc"] * len(peyvandha), set(), set())
            u = set(range(n + 1)) - {n - 1} if ba_r1 else set()
            z = set()
            entezar = barkhord_brute(majmooeha, tedad_onsor, h)
            if ba_r1:
                naghz = False
                for r in range(h + 1):
                    for F in itertools.combinations(range(len(peyvandha)), r):
                        p = entekhab(sh, z, masirha, set(F), set(), set())
                        if p is not None and not all(mahfuz_peyvand(sh, u, l, set()) for l in p):
                            naghz = True
                            break
                    if naghz:
                        break
                assert naghz == entezar
                naghz_r2 = any(entekhab(sh, z, masirha, set(F), set(), set()) is None
                               for r in range(h + 1) for F in itertools.combinations(range(len(peyvandha)), r))
                assert (naghz or naghz_r2) == entezar
                amar["r1"] += 1
            else:
                naghz = any(entekhab(sh, z, masirha, set(F), set(), set()) is None
                            for r in range(h + 1) for F in itertools.combinations(range(len(peyvandha)), r))
                assert naghz == entezar
                amar["r2"] += 1
    return amar


def nemune_poosheshi(tedad_ras, yalha, kappa, k):
    peyvandha, jaryanha = [], []
    shomare = tedad_ras
    avalie = set()

    def peyvand(a, b):
        peyvandha.append((a, b))
        return len(peyvandha) - 1

    for shenase, (v, w) in enumerate(yalha):
        s, d = shomare, shomare + 1
        shomare += 2
        avalie |= {s, d}
        masirha, gerehha = [], []
        for _ in range(k):
            r = shomare
            shomare += 1
            avalie.add(r)
            masirha.append((peyvand(s, r), peyvand(r, d)))
            gerehha.append((s, r, d))
        for x in (v, w):
            masirha.append((peyvand(s, x), peyvand(x, d)))
            gerehha.append((s, x, d))
        jaryanha.append(Jaryan(shenase, s, d, True, 1, tuple(masirha), tuple(gerehha)))
    n = shomare
    return Nemune(nam="pooshesh", tedad_svich=n, tedad_kontroler=1, peyvandha=peyvandha,
                  tozi_kelid=[MAHALLI] * len(peyvandha), kontroler_svich=[n] * n, darmaraz=frozenset(),
                  shekanande=frozenset(), ghadimi=frozenset(), zoodtarin={}, artegha_avalie=frozenset(avalie | {n}),
                  jaryanha=jaryanha, marahel=2, budje=[0, kappa, tedad_ras], k=k, hadd_masir=k + 2)


def hame_senariohaye_kharabi(nemune):
    for r in range(nemune.k + 1):
        for F in itertools.combinations(range(nemune.tedad_peyvand), r):
            yield Senario(kharab=frozenset(F))


def hal_sarih(nemune, senarioha):
    s = SazandeSahih(nemune, haras=False, anbashte=False, gozinesh=False)
    for sen in senarioha:
        s.afzudan_senario(sen)
    vaziat, _ = s.hal(600)
    return vaziat


def barresi_kahesh_pooshesh(tekrar=60, bazr=3):
    tasadofi = random.Random(bazr)
    amar = {"sat": 0, "unsat": 0}
    for _ in range(tekrar):
        tedad_ras = tasadofi.randint(2, 5)
        hame = list(itertools.combinations(range(tedad_ras), 2))
        yalha = tasadofi.sample(hame, tasadofi.randint(1, min(5, len(hame))))
        kamtarin = next(r for r in range(tedad_ras + 1)
                        if any(all(v in c or w in c for v, w in yalha)
                               for c in itertools.combinations(range(tedad_ras), r)))
        for k in (0, 1, 2):
            for kappa in sorted({max(0, kamtarin - 1), kamtarin}):
                nemune = nemune_poosheshi(tedad_ras, yalha, kappa, k)
                vaziat = hal_sarih(nemune, list(hame_senariohaye_kharabi(nemune)))
                assert vaziat == ("sat" if kappa >= kamtarin else "unsat"), (tedad_ras, yalha, k, kappa, vaziat)
                amar[vaziat] += 1
    return amar


def nemune_barkhord_r2(majmooeha, tedad_onsor, h):
    n, onsor, masir_gereh = shabake_barkhord(majmooeha, tedad_onsor)
    yalha = sorted({(min(a, b), max(a, b)) for p in masir_gereh for a, b in zip(p, p[1:])})
    shomare = {e: i for i, e in enumerate(yalha)}
    masirha = tuple(tuple(shomare[(min(a, b), max(a, b))] for a, b in zip(p, p[1:])) for p in masir_gereh)
    return Nemune(nam="barkhord", tedad_svich=n, tedad_kontroler=1, peyvandha=yalha,
                  tozi_kelid=[MAHALLI] * len(yalha), kontroler_svich=[n] * n, darmaraz=frozenset(),
                  shekanande=frozenset(), ghadimi=frozenset(range(n + 1)), zoodtarin={}, artegha_avalie=frozenset(),
                  jaryanha=[Jaryan(0, 0, 1, False, None, masirha, tuple(map(tuple, masir_gereh)))],
                  marahel=0, budje=[0], k=h, hadd_masir=len(masirha))


def barresi_conp(tekrar=80, bazr=4):
    tasadofi = random.Random(bazr)
    amar = {"sat": 0, "unsat": 0}
    for _ in range(tekrar):
        tedad_onsor = tasadofi.randint(1, 4)
        majmooeha = [set(tasadofi.sample(range(tedad_onsor), tasadofi.randint(1, tedad_onsor)))
                     for _ in range(tasadofi.randint(1, 3))]
        h = tasadofi.randint(0, min(3, tedad_onsor))
        nemune = nemune_barkhord_r2(majmooeha, tedad_onsor, h)
        vaziat = hal_sarih(nemune, list(hame_senariohaye_kharabi(nemune)))
        assert vaziat == ("unsat" if barkhord_brute(majmooeha, tedad_onsor, h) else "sat")
        amar[vaziat] += 1
    return amar


def test_lem_va_natije():
    amar = barresi_lem_va_natije(tekrar=60)
    assert amar["naghz_r1"] > 0 and amar["gostaresh"] > 0


def test_kahesh_barkhord():
    assert sum(barresi_kahesh_barkhord(tekrar=60).values()) > 0


def test_kahesh_pooshesh():
    amar = barresi_kahesh_pooshesh(tekrar=10)
    assert amar["sat"] > 0 and amar["unsat"] > 0


def test_conp():
    amar = barresi_conp(tekrar=20)
    assert amar["sat"] > 0 and amar["unsat"] > 0


if __name__ == "__main__":
    import time
    for nam, tabe in (("lem va natije", barresi_lem_va_natije), ("kahesh barkhord", barresi_kahesh_barkhord),
                      ("kahesh pooshesh", barresi_kahesh_pooshesh), ("conp", barresi_conp)):
        shoroo = time.time()
        print(nam, tabe(), round(time.time() - shoroo, 1), flush=True)
