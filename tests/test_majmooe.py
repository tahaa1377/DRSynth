import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from drsynth.tarkibi import barkhord


def masir_tasadofi(tasadofi, gerehha, tul):
    miani = tasadofi.sample(gerehha, tul - 1)
    return [0] + miani + [1]


def majmooe(masir, peyvandha, noe, sanjagh, joz_peyvand=(), joz_kanal=()):
    ajza = set()
    for l, (a, b) in zip(peyvandha, zip(masir, masir[1:])):
        if l not in joz_peyvand:
            ajza.add(("F", l))
            if noe[l] == "loc" and ("L", l) in sanjagh:
                ajza.add(("HL", l))
        if noe[l] == "ctrl":
            ajza |= {("HC", s) for s in (a, b) if ("C", s) in sanjagh and s not in joz_kanal}
    return ajza


def bi_tekrari(m):
    return {x for x in m if x[0] != "HL"}


def barresi_tasadofi(tekrar=20000, bazr=11):
    tasadofi = random.Random(bazr)
    amar = {"majmooe": 0, "bishtar": 0, "jostejoo": 0}
    for _ in range(tekrar):
        landa = tasadofi.randint(1, 8)
        gerehha = list(range(2, 2 + landa + tasadofi.randint(0, 3)))
        masirha = [masir_tasadofi(tasadofi, gerehha, tasadofi.randint(1, landa)) for _ in range(tasadofi.randint(2, 5))]
        shomare, noe = {}, {}
        yalha = []
        for m in masirha:
            yal = []
            for a, b in zip(m, m[1:]):
                e = shomare.setdefault((min(a, b), max(a, b)), len(shomare))
                noe.setdefault(e, "ctrl" if tasadofi.random() < 0.5 else "loc")
                yal.append(e)
            yalha.append(yal)
        hame = [("L", e) for e in noe if noe[e] == "loc"] + [("C", s) for s in [0, 1] + gerehha]
        sanjagh = {x for x in hame if tasadofi.random() < 0.8}
        p, yal_p = masirha[-1], yalha[-1]
        kanal_p = {s for l, (a, b) in zip(yal_p, zip(p, p[1:])) if noe[l] == "ctrl" for s in (a, b)}
        for joz_l, joz_k, davtalab in ((set(yal_p), kanal_p, range(len(masirha) - 1)), (set(), set(), range(len(masirha)))):
            kham = [majmooe(masirha[i], yalha[i], noe, sanjagh, joz_l, joz_k) for i in davtalab]
            kam = [bi_tekrari(m) for m in kham]
            for i, a, b in zip(davtalab, kham, kam):
                tul = len(yalha[i])
                assert len(b) <= 2 * tul + 1 and 2 * len(a) <= 5 * tul + 1
                assert bool(a) == bool(b)
                amar["majmooe"] += 1
                amar["bishtar"] += len(a) > 2 * tul + 1
            if all(kham):
                for k in range(4):
                    x, y = barkhord([frozenset(m) for m in kham], k), barkhord([frozenset(m) for m in kam], k)
                    assert (x is None) == (y is None)
                    amar["jostejoo"] += 1
    return amar


def bishine_kham(tul):
    masir = list(range(tul + 1))
    behtarin = 0
    for halat in range(2 ** tul):
        noe = {l: "ctrl" if halat >> l & 1 else "loc" for l in range(tul)}
        sanjagh = {("L", l) for l in range(tul)} | {("C", s) for s in masir}
        m = majmooe(masir, list(range(tul)), noe, sanjagh)
        assert len(bi_tekrari(m)) <= 2 * tul + 1
        behtarin = max(behtarin, len(m))
    return behtarin


def bishine_sade(tul):
    masir = list(range(tul + 1))
    return len(bi_tekrari(majmooe(masir, list(range(tul)), {l: "ctrl" for l in range(tul)}, {("C", s) for s in masir})))


def test_karan():
    amar = barresi_tasadofi(tekrar=3000)
    assert amar["bishtar"] > 0


def test_teng():
    for tul in range(1, 11):
        assert bishine_sade(tul) == 2 * tul + 1
        assert bishine_kham(tul) == (5 * tul + 1) // 2


if __name__ == "__main__":
    print(barresi_tasadofi())
    print({tul: (bishine_sade(tul), bishine_kham(tul)) for tul in range(1, 11)})
