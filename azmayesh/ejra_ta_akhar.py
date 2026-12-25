from __future__ import annotations

import dataclasses
import json
import os
import sys
import time

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)

from drsynth.madel import barresi_ghiud
from drsynth.sahih import ejraye_halghe_sahih
from drsynth.shabake import nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi

NATAYEJ = os.path.join(RISHE, "natayej")


def nashodaniha():
    for khat in open(os.path.join(NATAYEJ, "asli.jsonl")):
        if not khat.strip():
            continue
        r = json.loads(khat)
        if r["drsynth"]["vaziat"] == "infeasible":
            yield r["topoloji"], r["bazr"]


def ta_akhar(nemune):
    akhar = nemune.marahel
    jaryanha = [dataclasses.replace(f, mohlat=akhar) if f.hassas else f for f in nemune.jaryanha]
    return dataclasses.replace(nemune, jaryanha=jaryanha)


def main():
    with open(os.path.join(NATAYEJ, "ta_akhar.jsonl"), "w") as khoruji:
        for topoloji, bazr in nashodaniha():
            nemune = ta_akhar(nemune_zoo(topoloji, bazr=bazr))
            shoroo = time.time()
            natije = ejraye_halghe_sahih(nemune, mohlat_zamani=600)
            sabt = {"topoloji": topoloji, "bazr": bazr, "vaziat": natije["vaziat"], "tekrar": natije["tekrar"],
                    "senario": natije["senario"], "zaman": round(time.time() - shoroo, 3)}
            if natije["vaziat"] == "verified":
                momayez = RastiazmaTarkibi(nemune).momayezi(natije["siasat"])
                sabt["momayez_r1"] = len(momayez["r1"])
                sabt["momayez_r2"] = len(momayez["r2"])
                sabt["khata_ghid"] = len(barresi_ghiud(nemune, natije["siasat"]))
            khoruji.write(json.dumps(sabt) + "\n")
            khoruji.flush()
            print(topoloji, bazr, sabt["vaziat"], sabt["zaman"], flush=True)


if __name__ == "__main__":
    main()
