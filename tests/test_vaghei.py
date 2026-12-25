import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from drsynth.shabake import MASIR_VAGHEI, VAGHEI, bargozari_zoo, kilometr, nemune_vaghei, nemune_zoo

TOPOLOJIHA = sorted(f[:-5] for f in os.listdir(MASIR_VAGHEI) if f.endswith(".json"))


def test_fasele():
    assert abs(kilometr((-73.9857, 40.7484), (-118.2437, 34.0522)) - 3940) < 15
    assert kilometr((10.0, 50.0), (10.0, 50.0)) == 0
    assert abs(kilometr((0.0, 0.0), (0.0, 1.0)) - 111.2) < 0.1


@pytest.mark.parametrize("topoloji", TOPOLOJIHA)
def test_dade_ba_topoloji_mikhanad(topoloji):
    G, _, barchasb = bargozari_zoo(topoloji)
    gereh = json.load(open(os.path.join(MASIR_VAGHEI, topoloji + ".json"), encoding="utf8"))["gereh"]
    assert [g["nam"] for g in gereh] == [barchasb[i] or "" for i in range(G.number_of_nodes())]
    assert all(-180 <= g["lon"] <= 180 and -90 <= g["lat"] <= 90 for g in gereh)
    assert all(abs(g["lon"]) + abs(g["lat"]) > 1e-6 for g in gereh)


@pytest.mark.parametrize("topoloji", TOPOLOJIHA[:6])
def test_vijegiha(topoloji):
    nemune = nemune_vaghei(topoloji, bazr=3)
    gereh = json.load(open(os.path.join(MASIR_VAGHEI, topoloji + ".json"), encoding="utf8"))["gereh"]
    m = nemune.tedad_peyvand
    for l, (a, b) in enumerate(nemune.peyvandha):
        dur = kilometr((gereh[a]["lon"], gereh[a]["lat"]), (gereh[b]["lon"], gereh[b]["lat"])) > VAGHEI["marz_fasele"]
        assert (l in nemune.darmaraz) == dur
    assert len(nemune.ghadimi) == round(VAGHEI["nesbat_ghadimi"] * nemune.tedad_svich)
    assert all(x >= m or nemune.tozi_kelid[x] == "MAHALLI" for x in nemune.shekanande)
    assert nemune_vaghei(topoloji, bazr=3).darmaraz == nemune.darmaraz


def test_pishfarz_taghir_nakarde():
    asli = nemune_zoo("Abilene", bazr=1)
    assert len(asli.darmaraz) == round(0.3 * 14) + round(0.3 * 11)
