from __future__ import annotations

import argparse
import json
import os
import sys
import time

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, os.path.join(RISHE, "tests"))

from drsynth.madel import barresi_ghiud
from drsynth.payeha import fehrest_khasmane
from drsynth.rastiazma import barresi_kamel
from drsynth.sahih import SazandeSahih, ejraye_halghe_sahih
from drsynth.shabake import nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi

NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]


def montasher(nam_file):
    khoruji = {}
    for line in open(os.path.join(NATAYEJ, nam_file)):
        r = json.loads(line)
        vaziat = r["drsynth"]
        khoruji[(r.get("topoloji"), r["bazr"])] = vaziat["vaziat"] if isinstance(vaziat, dict) else vaziat
    return khoruji


def asli():
    ghabli = montasher("asli.jsonl")
    with open(os.path.join(NATAYEJ, "sahih_asli.jsonl"), "w") as khoruji:
        for bazr in (1, 2, 3):
            for topoloji in TOPOLOJIHA:
                nemune = nemune_zoo(topoloji, bazr=bazr)
                shoroo = time.time()
                natije = ejraye_halghe_sahih(nemune, mohlat_zamani=600)
                sabt = {"topoloji": topoloji, "bazr": bazr, "vaziat": natije["vaziat"],
                        "vaziat_z3": ghabli[(topoloji, bazr)], "tekrar": natije["tekrar"],
                        "senario": natije["senario"], "zaman": round(time.time() - shoroo, 3)}
                if natije["vaziat"] == "verified":
                    momayez = RastiazmaTarkibi(nemune).momayezi(natije["siasat"])
                    sabt["momayez_r1"] = len(momayez["r1"])
                    sabt["momayez_r2"] = len(momayez["r2"])
                    sabt["khata_ghid"] = len(barresi_ghiud(nemune, natije["siasat"]))
                khoruji.write(json.dumps(sabt) + "\n")
                khoruji.flush()
                print(topoloji, bazr, sabt["vaziat"], sabt["vaziat_z3"], sabt["zaman"], flush=True)


def etebar():
    from test_etebar import nemune_kuchak
    ghabli = {b: v for (_, b), v in montasher("etebar.jsonl").items()}
    with open(os.path.join(NATAYEJ, "sahih_etebar.jsonl"), "w") as khoruji:
        for bazr in range(1, 51):
            nemune = nemune_kuchak(bazr)
            senarioha = list(fehrest_khasmane(nemune))
            sarih = SazandeSahih(nemune, haras=False, anbashte=False, gozinesh=False)
            for senario in senarioha:
                sarih.afzudan_senario(senario)
            vaziat_sarih, siasat_sarih = sarih.hal(600)
            vaziat_sarih = {"sat": "verified", "unsat": "infeasible"}.get(vaziat_sarih, vaziat_sarih)
            dorost = True
            if vaziat_sarih == "verified":
                b = barresi_kamel(nemune, siasat_sarih, senarioha)
                dorost &= not b["r1"] and not b["r2"] and not barresi_ghiud(nemune, siasat_sarih)
            natije = ejraye_halghe_sahih(nemune)
            if natije["vaziat"] == "verified":
                b = barresi_kamel(nemune, natije["siasat"], senarioha)
                dorost &= not b["r1"] and not b["r2"] and not barresi_ghiud(nemune, natije["siasat"])
            sabt = {"bazr": bazr, "senarioha": len(senarioha), "vaziat_sarih": vaziat_sarih,
                    "vaziat_halghe": natije["vaziat"], "vaziat_z3": ghabli[bazr], "barresi_kamel": dorost}
            khoruji.write(json.dumps(sabt) + "\n")
            khoruji.flush()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("azmayesh", choices=["asli", "etebar"])
    a = p.parse_args()
    asli() if a.azmayesh == "asli" else etebar()


if __name__ == "__main__":
    main()
