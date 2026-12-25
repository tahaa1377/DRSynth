from __future__ import annotations

import json
import os
import sys

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)

from drsynth.sazande import mortabet
from drsynth.shabake import nemune_masnooi, nemune_zoo

NATAYEJ = os.path.join(RISHE, "natayej")
BAZRHA = [1, 2, 3]
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]


def tanzimha_meghyas():
    karha = [(n, b, {}) for n in (25, 50, 100, 200, 400, 800, 1600) for b in BAZRHA]
    karha += [(100, b, {"tedad_jaryan": tj}) for tj in (20, 80, 160) for b in BAZRHA]
    karha += [(100, b, {"marahel": m, "mohlatha": (m - 3, m - 2, m - 1)}) for m in (4, 8, 10) for b in BAZRHA]
    karha += [(100, b, {"tedad_masir": tm}) for tm in (2, 6, 8) for b in BAZRHA]
    return karha


def amar(nemune):
    dastgah, kanal = mortabet(nemune)
    return {"dastgah": len(nemune.dastgahha), "hasteh": len(dastgah), "kanal_hasteh": len(kanal),
            "jaryan": len(nemune.jaryanha), "hassas": len(nemune.hassasha)}


def main():
    with open(os.path.join(NATAYEJ, "hasteh_faal.jsonl"), "w") as khoruji:
        for n, bazr, taghirat in tanzimha_meghyas():
            sabt = {"azmayesh": "meghyas", "n": n, "bazr": bazr, "taghirat": taghirat,
                    **amar(nemune_masnooi(n, bazr=bazr, noe="ba", **taghirat))}
            khoruji.write(json.dumps(sabt) + "\n")
            print(n, bazr, taghirat, sabt["hasteh"], "of", sabt["dastgah"], flush=True)
        for topoloji in TOPOLOJIHA:
            for bazr in BAZRHA:
                sabt = {"azmayesh": "asli", "topoloji": topoloji, "bazr": bazr, **amar(nemune_zoo(topoloji, bazr=bazr))}
                khoruji.write(json.dumps(sabt) + "\n")
                print(topoloji, bazr, sabt["hasteh"], "of", sabt["dastgah"], flush=True)


if __name__ == "__main__":
    main()
