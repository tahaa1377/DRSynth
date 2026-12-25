import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from drsynth.madel import barresi_ghiud
from drsynth.radeha import RADEHA, dar_rade, ejraye_rade
from drsynth.rastiazma import Rastiazma
from drsynth.shabake import nemune_vaghei, nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi


@pytest.mark.parametrize("topoloji,bazr", [("Abilene", 1), ("Bics", 2)])
@pytest.mark.parametrize("rade", RADEHA)
def test_rade_ba_do_motor(topoloji, bazr, rade):
    nemune = nemune_zoo(topoloji, bazr=bazr)
    aval, dovom = ejraye_rade(nemune, rade), ejraye_rade(nemune, rade, motor="sahih")
    assert aval["vaziat"] == dovom["vaziat"] in ("verified", "infeasible")
    for natije in (aval, dovom):
        if natije["siasat"] is not None:
            assert dar_rade(nemune, natije["siasat"], rade)
            assert not barresi_ghiud(nemune, natije["siasat"])
            for rastiazma in (RastiazmaTarkibi(nemune).momayezi, Rastiazma(nemune).momayezi_sari):
                momayez = rastiazma(natije["siasat"])
                assert not momayez["r1"] and not momayez["r2"]


def test_bedune_sanjagh_shodani_nist():
    assert ejraye_rade(nemune_zoo("Abilene", bazr=1), "tartib")["vaziat"] == "infeasible"


def test_bishine_az_lazem_bishtar_nist():
    nemune = nemune_zoo("Abilene", bazr=2)
    lazem = sum(t >= f.mohlat for f in nemune.hassasha for t in nemune.T)
    shomar = {}
    for rade in RADEHA:
        siasat = ejraye_rade(nemune, rade, halat="tarmim")["siasat"]
        shomar[rade] = 0 if siasat is None else sum(siasat.taahod[f.shenase][t] for f in nemune.hassasha for t in nemune.T)
    assert shomar["tartib"] <= shomar["peyvand"] <= lazem and shomar["darvaze"] <= lazem


def test_rade_tashkhis_midahad():
    nemune = nemune_vaghei("Abilene", bazr=1, nesbat_ghadimi=0.117)
    siasat = ejraye_rade(nemune, "darvaze")["siasat"]
    assert dar_rade(nemune, siasat, "darvaze") and not dar_rade(nemune, siasat, "tartib")
