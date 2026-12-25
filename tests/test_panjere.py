import os
import random
import sys

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

from drsynth.halghe import ejraye_halghe
from drsynth.madel import ADI, dar_khasmane, marja_natije_jaryan
from drsynth.panjere import (RastiazmaPanjere, ba_khamooshi, barresi_kamel_vaziat, dastgahhaye_jadid,
                             pinhaye_bohrani, pinhaye_jadid, vaziat_miani, vaziat_pin)
from drsynth.payeha import fehrest_khasmane
from drsynth.sahih import SazandeSahih, ejraye_halghe_sahih
from drsynth.sazande import Sazande
from drsynth.shabake import sakht_nemune
from test_etebar import nemune_kuchak, siasat_tasadofi
from test_nazari import (entekhab, mahfuz_peyvand, senariohaye_bikhatar, senariohaye_khasmane, shabake_tasadofi,
                         tarh_tasadofi, tavana)


def nemune_se_masir(bazr, n=6):
    tasadofi = random.Random(7000 + bazr)
    while True:
        G = nx.cycle_graph(n)
        while G.number_of_edges() < n + 4:
            G.add_edge(*tasadofi.sample(range(n), 2))
        if nx.edge_connectivity(G) >= 2:
            break
    return sakht_nemune(G, f"se{bazr}", bazr=bazr, tedad_jaryan=5, nesbat_hassas=0.6, marahel=3, mohlatha=(1, 2),
                        nesbat_darmaraz_peyvand=0.1, nesbat_darmaraz_kontrol=0.15, nesbat_shekanande=0.2,
                        nesbat_shekanande_kontrol=0.35, nesbat_ghadimi=0.0, nesbat_dirras=0.0, tedad_masir=4,
                        hadd_masir=3, zarib_budje=1.0)


def nemuneha(tedad):
    return [nemune_kuchak(b) if b % 2 else nemune_se_masir(b) for b in range(1, tedad + 1)]


def naghz_r1(sh, u, z, nasbha, khasmane, khamoosh=frozenset()):
    zende = [p for p in nasbha if not any(set(sh.sarha(x)) & khamoosh for x in sh.vabaste(p))]
    for F, H, Z in khasmane:
        p = entekhab(sh, z, zende, F, H, Z)
        if p is not None and not all(mahfuz_peyvand(sh, u, l, H) for l in p):
            return True
    return False


def naghz_r2(sh, z, nasbha, bikhatar):
    return any(entekhab(sh, z, nasbha, F, H, Z) is None for F, H, Z in bikhatar)


def barresi_lem(tekrar=1500, bazr=5):
    tasadofi = random.Random(bazr)
    amar = {"artegha": 0, "khamooshi": 0, "pin": 0, "bohrani": 0, "bohrani_shekast": 0}
    for _ in range(tekrar):
        sh, jaryanha, tedad_k = shabake_tasadofi(tasadofi)
        k = tasadofi.randint(0, 2)
        khasmane, bikhatar = list(senariohaye_khasmane(sh, k)), list(senariohaye_bikhatar(sh, k))
        for _ in range(3):
            u, z = tarh_tasadofi(sh, tedad_k, tasadofi)
            baghi = sorted(set(range(sh.n + tedad_k)) - u)
            tavanaha = [x for x in sh.kanalha() if sh.dast_tak(x) and tavana(sh, u, x) and x not in z]
            for masirha in jaryanha:
                nasbha = [p for p in masirha if tasadofi.random() < 0.75] or [masirha[0]]
                a1, a2 = naghz_r1(sh, u, z, nasbha, khasmane), naghz_r2(sh, z, nasbha, bikhatar)
                if baghi and not a1:
                    assert not naghz_r1(sh, u | {tasadofi.choice(baghi)}, z, nasbha, khasmane)
                    amar["artegha"] += 1
                    khamoosh = frozenset(d for d in baghi if tasadofi.random() < 0.6)
                    if khamoosh:
                        assert not naghz_r1(sh, u, z, nasbha, khasmane, khamoosh)
                        amar["khamooshi"] += 1
                for x in tavanaha:
                    bohrani = x >= sh.m and x in sh.shekanande
                    b1 = not a1 and naghz_r1(sh, u, z | {x}, nasbha, khasmane)
                    b2 = not a2 and naghz_r2(sh, z | {x}, nasbha, bikhatar)
                    if bohrani:
                        amar["bohrani"] += 1
                        amar["bohrani_shekast"] += b1 or b2
                    else:
                        assert not b1 and not b2
                        amar["pin"] += 1
    return amar


def test_lem_marahel_biazar():
    amar = barresi_lem()
    assert amar["artegha"] > 500 and amar["khamooshi"] > 250 and amar["pin"] > 30000 and amar["bohrani_shekast"] > 0


def tartibhaye_panjere(nemune, siasat, t, tasadofi, tedad):
    bohrani = set(pinhaye_bohrani(nemune))
    dast = dastgahhaye_jadid(siasat, t)
    pinha = pinhaye_jadid(siasat, t)
    for _ in range(tedad):
        gam = [("u", d) for d in dast]
        tasadofi.shuffle(gam)
        for x in pinha:
            if x in bohrani:
                continue
            jay = max([gam.index(("u", d)) + 1 for d in nemune.doo_sar(x) if ("u", d) in gam] or [0])
            gam.insert(tasadofi.randint(jay, len(gam)), ("z", x))
        gam += [("z", x) for x in pinha if x in bohrani]
        shode_u = {d for d in nemune.dastgahha if siasat.artegha[d][t - 1]}
        shode_z = {x for x in siasat.sanjagh if siasat.sanjagh[x][t - 1]}
        for noe, e in gam:
            ghabl_u, ghabl_z = frozenset(shode_u), frozenset(shode_z)
            (shode_u if noe == "u" else shode_z).add(e)
            u, z = frozenset(shode_u), frozenset(shode_z)
            yield noe, e, vaziat_miani(nemune, siasat, t - 1, t - 1, u.__contains__, z.__contains__), \
                vaziat_miani(nemune, siasat, t - 1, t - 1, ghabl_u.__contains__, ghabl_z.__contains__)


def barresi_ghazie(tedad=200, tekrar=3):
    amar = {"panjere": 0, "vaziat": 0, "bohrani": 0, "naamn": 0, "khamooshi": 0}
    for shomare, nemune in enumerate(nemuneha(tedad)):
        natije = ejraye_halghe(nemune, ba_tashkhis=False)
        if natije.siasat is None:
            continue
        siasat, tasadofi = natije.siasat, random.Random(shomare)
        senarioha = list(fehrest_khasmane(nemune))
        khasmane = [s for s in senarioha if dar_khasmane(nemune, s)]
        peyda = {(m.t, m.pin) for m in RastiazmaPanjere(nemune).peyda(siasat, daste=10 ** 6)}
        bohrani = set(pinhaye_bohrani(nemune))
        for t in nemune.T[1:]:
            amar["panjere"] += 1
            for noe, e, v, ghabl in tartibhaye_panjere(nemune, siasat, t, tasadofi, tekrar):
                bad = barresi_kamel_vaziat(nemune, v, senarioha)
                amar["vaziat"] += 1
                if noe == "z" and e in bohrani:
                    assert bool(bad) == ((t, e) in peyda)
                    amar["bohrani"] += 1
                    amar["naamn"] += bool(bad)
                    continue
                assert not bad
                if noe == "u":
                    for s in khasmane:
                        for f in nemune.hassasha:
                            if ghabl.taahod[f.shenase][0]:
                                resid, _, mahfuz = marja_natije_jaryan(nemune, ghabl, f, 0, ba_khamooshi(nemune, s, [e]))
                                assert mahfuz or not resid
                    amar["khamooshi"] += 1
    return amar


def test_ghazie_panjere():
    amar = barresi_ghazie()
    assert amar["panjere"] >= 100 and amar["vaziat"] > 2000 and amar["bohrani"] > 100 and amar["naamn"] > 0
    assert amar["khamooshi"] > 500


def barresi_shomaresh(tedad=60):
    peyda_shode = barresi = 0
    for shomare, nemune in enumerate(nemuneha(tedad)):
        tasadofi = random.Random(300 + shomare)
        senarioha = list(fehrest_khasmane(nemune))
        siasatha = [siasat_tasadofi(nemune, tasadofi) for _ in range(6)]
        natije = ejraye_halghe(nemune, ba_tashkhis=False)
        siasatha += [natije.siasat] if natije.siasat else []
        bohrani = set(pinhaye_bohrani(nemune))
        for siasat in siasatha:
            a = {(m.t, m.pin, m.vizhegi, m.jaryan) for m in RastiazmaPanjere(nemune).peyda(siasat, daste=10 ** 6)}
            b = {(t, x, v, f) for t in nemune.T[1:] for x in pinhaye_jadid(siasat, t) if x in bohrani
                 for v, f in barresi_kamel_vaziat(nemune, vaziat_pin(nemune, siasat, t, x), senarioha)}
            assert a == b
            barresi += 1
            peyda_shode += len(a)
    return {"barname": barresi, "naghz": peyda_shode}


def test_rastiazma_panjere_ba_shomaresh():
    amar = barresi_shomaresh()
    assert amar["barname"] > 390 and amar["naghz"] > 300


def barresi_halghe(tedad=120):
    vaziatha = {"verified": 0, "infeasible": 0, "kamel": 0}
    for nemune in nemuneha(tedad):
        senarioha = list(fehrest_khasmane(nemune))
        sade = ejraye_halghe(nemune, ba_tashkhis=False)
        natije = ejraye_halghe(nemune, ba_tashkhis=False, panjere=True)
        dovom = ejraye_halghe_sahih(nemune, panjere=True)
        assert dovom["vaziat"] == natije.vaziat
        if len(senarioha) <= 220:
            vaziatha["kamel"] += 1
            for kelas in (Sazande, SazandeSahih):
                kamel = kelas(nemune)
                kamel.afzudan_senario(ADI)
                for s in senarioha:
                    if s != ADI:
                        kamel.afzudan_senario(s)
                    for x in pinhaye_bohrani(nemune):
                        kamel.afzudan_panjere(x, s)
                assert (kamel.hal(60.0)[0] == "sat") == (natije.vaziat == "verified")
        vaziatha[natije.vaziat] += 1
        for siasat in (natije.siasat, dovom.get("siasat")):
            if siasat is None:
                continue
            for t in nemune.T[1:]:
                for x in pinhaye_jadid(siasat, t):
                    if x in pinhaye_bohrani(nemune):
                        assert not barresi_kamel_vaziat(nemune, vaziat_pin(nemune, siasat, t, x), senarioha)
        if natije.vaziat == "verified":
            assert sade.vaziat == "verified"
    return vaziatha


def test_halghe_panjere_ba_formul_kamel():
    vaziatha = barresi_halghe()
    assert vaziatha["verified"] > 40 and vaziatha["infeasible"] > 20
