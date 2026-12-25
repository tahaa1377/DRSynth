import os
import random
import sys
from itertools import combinations

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

from drsynth.halghe import ejraye_halghe
from drsynth.madel import MAHALLI, Jaryan, Nemune, barresi_ghiud, dar_bikhatar, dar_khasmane, marja_takhalofat
from drsynth.payeha import PAYEHA, fehrest_khasmane
from drsynth.rastiazma import Rastiazma, barresi_kamel
from drsynth.tarkibi import RastiazmaTarkibi
from test_etebar import nemune_kuchak, siasat_tasadofi


def shomaresh_tarkibi_ba_shomaresh():
    kol = 0
    for k in (0, 1, 2):
        for bazr in range(1, 31):
            nemune = nemune_kuchak(bazr)
            nemune.k = k
            senarioha = list(fehrest_khasmane(nemune))
            tasadofi = random.Random(1000 * k + bazr)
            siasatha = [siasat_tasadofi(nemune, tasadofi) for _ in range(4)]
            siasatha += [tabe(nemune) for tabe in PAYEHA.values()]
            for kamine in (True, False):
                rastiazma = RastiazmaTarkibi(nemune, kamine=kamine)
                for siasat in siasatha:
                    a = rastiazma.momayezi(siasat)
                    b = barresi_kamel(nemune, siasat, senarioha)
                    assert set(a["r1"]) == b["r1"], (k, bazr, siasat.nam)
                    assert set(a["r2"]) == b["r2"], (k, bazr, siasat.nam)
                    for (shenase, t), senario in a["r1"].items():
                        assert dar_khasmane(nemune, senario)
                        assert shenase in marja_takhalofat(nemune, siasat, t, senario)[0]
                    for (shenase, t), senario in a["r2"].items():
                        assert dar_bikhatar(nemune, senario)
                        assert shenase in marja_takhalofat(nemune, siasat, t, senario)[1]
                    kol += 1
    return kol


def shomaresh_tarkibi_ba_rastiazma():
    kol = 0
    for k in (1, 2):
        for bazr in range(1, 11):
            nemune = nemune_kuchak(bazr)
            nemune.k = k
            tasadofi = random.Random(7000 * k + bazr)
            smt = Rastiazma(nemune)
            tarkibi = RastiazmaTarkibi(nemune)
            for siasat in [siasat_tasadofi(nemune, tasadofi) for _ in range(2)] + [tabe(nemune) for tabe in PAYEHA.values()]:
                a = smt.momayezi_sari(siasat)
                b = tarkibi.momayezi(siasat)
                assert set(a["r1"]) == set(b["r1"]), (k, bazr, siasat.nam)
                assert set(a["r2"]) == set(b["r2"]), (k, bazr, siasat.nam)
                kol += 1
    return kol


def nemune_pooshesh(tedad_ras, yalha, saghf, k):
    peyvandha, jaryanha, avalie = [], [], set()
    shomare = tedad_ras

    def peyvand(a, b):
        peyvandha.append((a, b))
        return len(peyvandha) - 1

    for shenase, (v, w) in enumerate(yalha):
        mabda, maghsad = shomare, shomare + 1
        shomare += 2
        avalie |= {mabda, maghsad}
        masirha, gerehha = [], []
        for _ in range(k):
            miani = shomare
            shomare += 1
            avalie.add(miani)
            masirha.append((peyvand(mabda, miani), peyvand(miani, maghsad)))
            gerehha.append((mabda, miani, maghsad))
        for ras in (v, w):
            masirha.append((peyvand(mabda, ras), peyvand(ras, maghsad)))
            gerehha.append((mabda, ras, maghsad))
        jaryanha.append(Jaryan(shenase, mabda, maghsad, True, 1, tuple(masirha), tuple(gerehha)))
    tedad_svich = shomare
    return Nemune(nam=f"pooshesh{tedad_ras}", tedad_svich=tedad_svich, tedad_kontroler=1, peyvandha=peyvandha,
                  tozi_kelid=[MAHALLI] * len(peyvandha), kontroler_svich=[tedad_svich] * tedad_svich,
                  darmaraz=frozenset(), shekanande=frozenset(), ghadimi=frozenset(), zoodtarin={},
                  artegha_avalie=frozenset(avalie | {tedad_svich}), jaryanha=jaryanha, marahel=2,
                  budje=[0, saghf, tedad_ras], k=k, hadd_masir=k + 2)


def kamtarin_pooshesh(tedad_ras, yalha):
    for andaze in range(tedad_ras + 1):
        for entekhab in combinations(range(tedad_ras), andaze):
            majmooe = set(entekhab)
            if all(v in majmooe or w in majmooe for v, w in yalha):
                return andaze
    return tedad_ras


def shomaresh_kahesh_pooshesh_rasi():
    kol = 0
    for bazr in range(1, 13):
        tasadofi = random.Random(bazr)
        tedad_ras = tasadofi.randint(3, 6)
        hame = list(combinations(range(tedad_ras), 2))
        yalha = tasadofi.sample(hame, tasadofi.randint(2, min(7, len(hame))))
        kamtarin = kamtarin_pooshesh(tedad_ras, yalha)
        for k in (0, 1, 2):
            for saghf in (kamtarin - 1, kamtarin):
                if saghf < 0:
                    continue
                nemune = nemune_pooshesh(tedad_ras, yalha, saghf, k)
                natije = ejraye_halghe(nemune, mohlat_zamani=120, ba_tashkhis=False, rastigar="tarkibi")
                entezar = "verified" if saghf >= kamtarin else "infeasible"
                assert natije.vaziat == entezar, (bazr, k, saghf, natije.vaziat)
                if natije.vaziat == "verified":
                    assert not barresi_ghiud(nemune, natije.siasat)
                    momayez = Rastiazma(nemune).momayezi_sari(natije.siasat)
                    assert not momayez["r1"] and not momayez["r2"]
                    ertegha = [v for v in range(tedad_ras) if natije.siasat.artegha[v][1]]
                    assert all(v in ertegha or w in ertegha for v, w in yalha)
                kol += 1
    return kol


def test_tarkibi_ba_shomaresh():
    assert shomaresh_tarkibi_ba_shomaresh() > 0


def test_tarkibi_ba_rastiazma():
    assert shomaresh_tarkibi_ba_rastiazma() > 0


def test_kahesh_pooshesh_rasi():
    assert shomaresh_kahesh_pooshesh_rasi() > 0


if __name__ == "__main__":
    import time
    shoroo = time.time()
    print("tarkibi ba shomaresh", shomaresh_tarkibi_ba_shomaresh(), round(time.time() - shoroo, 1))
    shoroo = time.time()
    print("tarkibi ba rastiazma", shomaresh_tarkibi_ba_rastiazma(), round(time.time() - shoroo, 1))
    shoroo = time.time()
    print("kahesh pooshesh rasi", shomaresh_kahesh_pooshesh_rasi(), round(time.time() - shoroo, 1))
