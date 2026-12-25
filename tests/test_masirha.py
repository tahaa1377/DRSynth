import os
import random
import sys
from itertools import combinations

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

from drsynth.madel import dar_bikhatar, dar_khasmane, marja_takhalofat
from drsynth.payeha import PAYEHA, fehrest_khasmane
from drsynth.rastiazma import barresi_kamel
from drsynth.tarkibi import RastiazmaTarkibi, barkhord, barkhord_zirmajmooe
from test_etebar import nemune_kuchak, siasat_tasadofi


def kamtarin_brute(majmooeha):
    onsorha = sorted(set().union(*majmooeha)) if majmooeha else []
    for andaze in range(len(onsorha) + 1):
        for entekhab in combinations(onsorha, andaze):
            if all(set(entekhab) & s for s in majmooeha):
                return andaze
    return None


def barresi_barkhord_tasadofi(tekrar=3000, bazr=9):
    tasadofi = random.Random(bazr)
    kol = 0
    for _ in range(tekrar):
        tedad = tasadofi.randint(1, 7)
        jahan = list(range(tasadofi.randint(1, 12)))
        majmooeha = [set(tasadofi.sample(jahan, tasadofi.randint(1, min(4, len(jahan))))) for _ in range(tedad)]
        kamtarin = kamtarin_brute(majmooeha)
        for budje in range(0, 9):
            a = barkhord_zirmajmooe(majmooeha, budje)
            b = barkhord(majmooeha, budje)
            mojud = kamtarin is not None and kamtarin <= budje
            assert (a is not None) == mojud, (majmooeha, budje)
            assert (b is not None) == mojud, (majmooeha, budje)
            if a is not None:
                assert len(a) == kamtarin and all(set(a) & s for s in majmooeha)
            kol += 1
    return kol


def barresi_zirmajmooe_ba_shomaresh():
    kol = 0
    for k in (0, 1, 2):
        for bazr in range(1, 31):
            nemune = nemune_kuchak(bazr)
            nemune.k = k
            senarioha = list(fehrest_khasmane(nemune))
            tasadofi = random.Random(1000 * k + bazr)
            siasatha = [siasat_tasadofi(nemune, tasadofi) for _ in range(4)]
            siasatha += [tabe(nemune) for tabe in PAYEHA.values()]
            rastiazma = RastiazmaTarkibi(nemune, ravesh="zirmajmooe")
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


def barresi_derakht_va_zirmajmooe():
    kol = 0
    for k in range(3, 9):
        for bazr in range(1, 21):
            nemune = nemune_kuchak(bazr)
            nemune.k = k
            tasadofi = random.Random(5000 * k + bazr)
            siasatha = [siasat_tasadofi(nemune, tasadofi) for _ in range(3)]
            siasatha += [tabe(nemune) for tabe in PAYEHA.values()]
            derakht = RastiazmaTarkibi(nemune)
            zirmajmooe = RastiazmaTarkibi(nemune, ravesh="zirmajmooe")
            for siasat in siasatha:
                a = derakht.momayezi(siasat)
                b = zirmajmooe.momayezi(siasat)
                assert set(a["r1"]) == set(b["r1"]), (k, bazr, siasat.nam)
                assert set(a["r2"]) == set(b["r2"]), (k, bazr, siasat.nam)
                for (shenase, t), senario in b["r1"].items():
                    assert dar_khasmane(nemune, senario)
                    assert shenase in marja_takhalofat(nemune, siasat, t, senario)[0]
                for (shenase, t), senario in b["r2"].items():
                    assert dar_bikhatar(nemune, senario)
                    assert shenase in marja_takhalofat(nemune, siasat, t, senario)[1]
                kol += 1
    return kol


def test_barkhord_tasadofi():
    assert barresi_barkhord_tasadofi() > 0


def test_zirmajmooe_ba_shomaresh():
    assert barresi_zirmajmooe_ba_shomaresh() > 0


def test_derakht_va_zirmajmooe():
    assert barresi_derakht_va_zirmajmooe() > 0


if __name__ == "__main__":
    print("random set systems and budgets:", barresi_barkhord_tasadofi())
    print("plans against exhaustive enumeration:", barresi_zirmajmooe_ba_shomaresh())
    print("plans against the search tree for k = 3 to 8:", barresi_derakht_va_zirmajmooe())
