import os
import random
import sys

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from drsynth.halghe import ejraye_halghe
from drsynth.madel import Siasat, barresi_ghiud, dar_bikhatar, dar_khasmane, marja_takhalofat
from drsynth.manashenasi import Manashenasi, SenarioSabet, SiasatSabet
from drsynth.payeha import PAYEHA, ejraye_surdar, ejraye_yekparche, fehrest_khasmane
from drsynth.rastiazma import Rastiazma, barresi_kamel
from drsynth.shabake import sakht_nemune


def nemune_kuchak(bazr: int, n: int = 7):
    tasadofi = random.Random(bazr)
    while True:
        G = nx.cycle_graph(n)
        for _ in range(tasadofi.randint(1, 3)):
            a, b = tasadofi.sample(range(n), 2)
            G.add_edge(a, b)
        if nx.edge_connectivity(G) >= 2:
            break
    return sakht_nemune(G, f"kuchak{bazr}", bazr=bazr, tedad_jaryan=5, nesbat_hassas=0.4, marahel=3,
                        mohlatha=(1, 2, 3), nesbat_darmaraz_peyvand=0.2, nesbat_darmaraz_kontrol=0.15,
                        nesbat_shekanande=0.2, nesbat_shekanande_kontrol=0.1, nesbat_ghadimi=0.0,
                        nesbat_dirras=0.0, tedad_masir=3, hadd_masir=2, zarib_budje=1.0)


def siasat_tasadofi(nemune, tasadofi):
    T = nemune.T
    artegha = {}
    for d in nemune.dastgahha:
        t0 = tasadofi.randint(1, len(T))
        artegha[d] = [t >= t0 for t in T]
    sanjagh = {}
    for x in nemune.kanalhaye_sanjaghpazir:
        a, b = nemune.doo_sar(x)
        t0 = tasadofi.randint(0, len(T))
        sanjagh[x] = [t >= t0 and artegha[a][t] and artegha[b][t] for t in T]
    nasb = {}
    for f in nemune.jaryanha:
        for i in range(len(f.masirha)):
            nasb[(f.shenase, i)] = [tasadofi.random() < 0.6 if f.hassas else True for _ in T]
    taahod = {f.shenase: [bool(f.hassas and t >= f.mohlat) for t in T] for f in nemune.jaryanha}
    return Siasat(artegha, sanjagh, nasb, taahod, "tasadofi")


def test_manashenasi_ba_marja():
    for bazr in range(1, 16):
        nemune = nemune_kuchak(bazr)
        tasadofi = random.Random(bazr)
        senarioha = list(fehrest_khasmane(nemune))
        tasadofi.shuffle(senarioha)
        for _ in range(3):
            siasat = siasat_tasadofi(nemune, tasadofi)
            for senario in senarioha[:150]:
                for t in nemune.T:
                    mana = Manashenasi(nemune, SiasatSabet(siasat, t), SenarioSabet(senario))
                    r1, r2 = marja_takhalofat(nemune, siasat, t, senario)
                    for f in nemune.jaryanha:
                        if dar_khasmane(nemune, senario) and f.hassas:
                            assert (mana.r1_naghz(f) is True) == (f.shenase in r1)
                        if dar_bikhatar(nemune, senario):
                            assert (mana.r2_naghz(f) is True) == (f.shenase in r2)


def test_rastiazma_ba_shomaresh():
    for bazr in range(1, 16):
        nemune = nemune_kuchak(bazr)
        tasadofi = random.Random(100 + bazr)
        senarioha = list(fehrest_khasmane(nemune))
        siasatha = [siasat_tasadofi(nemune, tasadofi) for _ in range(2)] + [tabe(nemune) for tabe in PAYEHA.values()]
        rastiazma = Rastiazma(nemune)
        for siasat in siasatha:
            a = rastiazma.momayezi(siasat)
            b = barresi_kamel(nemune, siasat, senarioha)
            c = rastiazma.momayezi_sari(siasat)
            assert set(a["r1"]) == b["r1"] == set(c["r1"]), (bazr, siasat.nam)
            assert set(a["r2"]) == b["r2"] == set(c["r2"]), (bazr, siasat.nam)


def shomaresh_halghe():
    amar = {}
    for bazr in range(1, 21):
        nemune = nemune_kuchak(bazr)
        senarioha = list(fehrest_khasmane(nemune))
        yekparche = ejraye_yekparche(nemune, mohlat=300)
        surdar = ejraye_surdar(nemune, mohlat=300)
        assert yekparche["vaziat"] == surdar["vaziat"], bazr
        for haras, rastigar in ((True, "tarkibi"), (False, "tarkibi"), (True, "smt"), (False, "smt")):
            natije = ejraye_halghe(nemune, mohlat_zamani=120, haras=haras, ba_tashkhis=False, rastigar=rastigar)
            assert natije.vaziat == yekparche["vaziat"], (bazr, haras, rastigar, natije.vaziat, yekparche["vaziat"])
            if natije.vaziat == "verified":
                assert not barresi_ghiud(nemune, natije.siasat)
                b = barresi_kamel(nemune, natije.siasat, senarioha)
                assert not b["r1"] and not b["r2"], bazr
            amar[natije.vaziat] = amar.get(natije.vaziat, 0) + 1
    return amar


def test_halghe_dorost_va_kamel():
    amar = shomaresh_halghe()
    assert sum(amar.values()) == 80


if __name__ == "__main__":
    import time
    shoroo = time.time()
    test_manashenasi_ba_marja()
    print("manashenasi ok", round(time.time() - shoroo, 1))
    shoroo = time.time()
    test_rastiazma_ba_shomaresh()
    print("rastiazma ok", round(time.time() - shoroo, 1))
    shoroo = time.time()
    print("halghe ok", shomaresh_halghe(), round(time.time() - shoroo, 1))
