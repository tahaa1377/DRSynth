import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

from drsynth.edame import TAGHIRHA, edame_ghadim, nemune_edame, taghir_tasadofi
from drsynth.halghe import ejraye_halghe
from drsynth.madel import ADI, barresi_ghiud
from drsynth.panjere import pinhaye_bohrani
from drsynth.payeha import fehrest_khasmane
from drsynth.rastiazma import barresi_kamel
from drsynth.sahih import SazandeSahih, ejraye_halghe_sahih
from drsynth.sazande import Sazande
from drsynth.tarkibi import RastiazmaTarkibi
from test_panjere import nemuneha


def barnameha(tedad):
    for nemune in nemuneha(tedad):
        natije = ejraye_halghe(nemune, ba_tashkhis=False, panjere=True)
        if natije.siasat is not None:
            yield nemune, natije.siasat


def test_bedune_taghir():
    shomar = 0
    for nemune, siasat in barnameha(60):
        for t0 in nemune.T[1:-1]:
            jadid = nemune_edame(nemune, siasat, t0)
            ghadim = edame_ghadim(nemune, siasat, t0, jadid)
            m = RastiazmaTarkibi(jadid).momayezi(ghadim)
            assert not m["r1"] and not m["r2"] and not barresi_ghiud(jadid, ghadim)
            assert ejraye_halghe(jadid, ba_tashkhis=False, panjere=True).vaziat == "verified"
            shomar += 1
    assert shomar > 40


def barresi_edame(tedad=100):
    vaziatha = {"verified": 0, "infeasible": 0, "kamel": 0, "sanjagh": 0}
    for shomare, (nemune, siasat) in enumerate(barnameha(tedad)):
        tasadofi = random.Random(shomare)
        for noe in TAGHIRHA:
            taghir = taghir_tasadofi(nemune, siasat, 1, noe, tasadofi)
            if taghir is None:
                continue
            jadid = nemune_edame(nemune, siasat, 1, **taghir)
            natije = ejraye_halghe(jadid, ba_tashkhis=False, panjere=True)
            assert ejraye_halghe_sahih(jadid, panjere=True)["vaziat"] == natije.vaziat
            senarioha = list(fehrest_khasmane(jadid))
            if len(senarioha) <= 220:
                vaziatha["kamel"] += 1
                for kelas in (Sazande, SazandeSahih):
                    kamel = kelas(jadid)
                    kamel.afzudan_senario(ADI)
                    for s in senarioha:
                        if s != ADI:
                            kamel.afzudan_senario(s)
                        for x in pinhaye_bohrani(jadid):
                            kamel.afzudan_panjere(x, s)
                    assert (kamel.hal(60.0)[0] == "sat") == (natije.vaziat == "verified")
            vaziatha[natije.vaziat] += 1
            if natije.siasat is not None:
                m = barresi_kamel(jadid, natije.siasat, senarioha)
                assert not m["r1"] and not m["r2"] and not barresi_ghiud(jadid, natije.siasat)
                assert all(natije.siasat.sanjagh[x][0] for x in jadid.sanjagh_avalie)
                vaziatha["sanjagh"] += bool(jadid.sanjagh_avalie)
    return vaziatha


def test_edame_ba_formul_kamel():
    vaziatha = barresi_edame()
    assert vaziatha["verified"] > 60 and vaziatha["infeasible"] > 20 and vaziatha["sanjagh"] > 20
