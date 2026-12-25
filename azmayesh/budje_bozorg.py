from __future__ import annotations

import json
import os
import signal
import sys
import time

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)

from drsynth.halghe import ejraye_halghe
from drsynth.payeha import PAYEHA
from drsynth.shabake import nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi

NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]
BAZRHA = [1, 2, 3]
BUDJEHA = [1, 2, 4, 6, 8]
MOHLAT = 300


class MohlatTamam(Exception):
    pass


def _zang(*_):
    raise MohlatTamam()


def momayezi_ba_zaman(nemune, siasat, ravesh):
    rastiazma = RastiazmaTarkibi(nemune, ravesh=ravesh)
    signal.signal(signal.SIGALRM, _zang)
    signal.alarm(MOHLAT)
    shoroo = time.perf_counter()
    try:
        natije = rastiazma.momayezi(siasat)
    except MohlatTamam:
        return None, None
    finally:
        signal.alarm(0)
    return time.perf_counter() - shoroo, natije


def main():
    masir = os.path.join(NATAYEJ, "budje_bozorg.jsonl")
    with open(masir, "w") as khoruji:
        for topoloji in TOPOLOJIHA:
            for bazr in BAZRHA:
                nemune = nemune_zoo(topoloji, bazr=bazr)
                siasatha = {nam: tabe(nemune) for nam, tabe in PAYEHA.items()}
                natije = ejraye_halghe(nemune, ba_tashkhis=False)
                if natije.vaziat == "verified":
                    siasatha["DRSynth"] = natije.siasat
                n = max(len(f.masirha) for f in nemune.jaryanha)
                for k in BUDJEHA:
                    nemune.k = k
                    sabt = {"topoloji": topoloji, "bazr": bazr, "k": k, "n": n, "siasatha": {}}
                    for nam, siasat in siasatha.items():
                        z1, a = momayezi_ba_zaman(nemune, siasat, "derakht")
                        z2, b = momayezi_ba_zaman(nemune, siasat, "zirmajmooe")
                        yeksan = None
                        if a is not None and b is not None:
                            yeksan = set(a["r1"]) == set(b["r1"]) and set(a["r2"]) == set(b["r2"])
                        sabt["siasatha"][nam] = {
                            "derakht": None if z1 is None else round(z1, 4),
                            "zirmajmooe": None if z2 is None else round(z2, 4),
                            "yeksan": yeksan,
                            "r1": None if b is None else len(b["r1"]),
                            "r2": None if b is None else len(b["r2"]),
                        }
                    nemune.k = 1
                    khoruji.write(json.dumps(sabt) + "\n")
                    khoruji.flush()
                    print(topoloji, bazr, k, {nam: (v["derakht"], v["zirmajmooe"], v["yeksan"])
                                             for nam, v in sabt["siasatha"].items()}, flush=True)


if __name__ == "__main__":
    main()
