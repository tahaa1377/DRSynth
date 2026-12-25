from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import os
import sys
import time
import traceback

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)

from drsynth.madel import KONTROLER, barresi_ghiud
from drsynth.payeha import PAYEHA, shomaresh_khasmane
from drsynth.sahih import ejraye_halghe_sahih
from drsynth.shabake import nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi

NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]
MODELHA = {
    "pishfarz": {},
    "darmaraz_tasadofi": {"model_darmaraz": "tasadofi"},
    "jaryan_daraje": {"model_jaryan": "daraje"},
    "ghadimi_khoshe": {"model_ghadimi": "khoshe"},
    "hame": {"model_darmaraz": "tasadofi", "model_jaryan": "daraje", "model_ghadimi": "khoshe"},
}
MOHLAT = 600


def amar_nemune(nemune):
    m = nemune.tedad_peyvand
    kontroleri = [l for l in range(m) if nemune.tozi_kelid[l] == KONTROLER]
    return {"N": nemune.tedad_svich, "L": m, "C": nemune.tedad_kontroler, "darmaraz": len(nemune.darmaraz),
            "darmaraz_peyvand": sum(1 for x in nemune.darmaraz if x < m), "shekanande": len(nemune.shekanande),
            "ghadimi": len(nemune.ghadimi), "peyvand_kontroler": len(kontroleri),
            "log10_senario": round(math.log10(max(1, shomaresh_khasmane(nemune))), 2)}


def kar(vorudi):
    topoloji, bazr, model = vorudi
    shoroo = time.time()
    try:
        nemune = nemune_zoo(topoloji, bazr=bazr, **MODELHA[model])
        khoruji = {"topoloji": topoloji, "bazr": bazr, "model": model, **amar_nemune(nemune)}
        khoruji["joft_taahod"] = sum(1 for f in nemune.hassasha for t in nemune.T if t >= f.mohlat)
        khoruji["joft_kol"] = len(nemune.jaryanha) * len(nemune.T)
        natije = ejraye_halghe_sahih(nemune, mohlat_zamani=MOHLAT)
        sabt = {k: natije[k] for k in ("vaziat", "tekrar", "senario")}
        sabt["zaman"] = round(natije["zaman"], 3)
        if natije["vaziat"] == "verified":
            momayez = RastiazmaTarkibi(nemune).momayezi(natije["siasat"])
            sabt["momayez_r1"] = len(momayez["r1"])
            sabt["momayez_r2"] = len(momayez["r2"])
            sabt["khata_ghid"] = len(barresi_ghiud(nemune, natije["siasat"]))
        khoruji["drsynth"] = sabt
        for nam, tabe in PAYEHA.items():
            siasat = tabe(nemune)
            momayez = RastiazmaTarkibi(nemune).momayezi(siasat)
            khoruji[nam] = {"r1": len(momayez["r1"]), "r2": len(momayez["r2"]),
                            "r2_hassas": sum(1 for (sh, t) in momayez["r2"] if nemune.jaryanha[sh].hassas),
                            "khata_ghid": len(barresi_ghiud(nemune, siasat))}
        khoruji["zaman_divar"] = round(time.time() - shoroo, 2)
        return khoruji
    except Exception:
        return {"topoloji": topoloji, "bazr": bazr, "model": model, "khata": traceback.format_exc()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("azmayesh", choices=["bazrha", "modelha"])
    p.add_argument("--kargar", type=int, default=2)
    a = p.parse_args()
    if a.azmayesh == "bazrha":
        karha = [(t, b, "pishfarz") for b in range(1, 11) for t in TOPOLOJIHA]
        nam_file = "bazrha_gostarde.jsonl"
    else:
        karha = [(t, b, m) for m in ("darmaraz_tasadofi", "jaryan_daraje", "ghadimi_khoshe", "hame")
                 for b in range(1, 6) for t in TOPOLOJIHA]
        nam_file = "modelha.jsonl"
    masir = os.path.join(NATAYEJ, nam_file)
    dide = set()
    if os.path.exists(masir):
        for line in open(masir):
            r = json.loads(line)
            if "khata" not in r:
                dide.add((r["topoloji"], r["bazr"], r["model"]))
    karha = [k for k in karha if k not in dide]
    with mp.Pool(a.kargar, maxtasksperchild=1) as hoze, open(masir, "a") as khoruji:
        for natije in hoze.imap_unordered(kar, karha):
            khoruji.write(json.dumps(natije) + "\n")
            khoruji.flush()
            print(natije.get("topoloji"), natije.get("bazr"), natije.get("model"),
                  natije.get("drsynth", {}).get("vaziat"), natije.get("zaman_divar"), "khata" in natije, flush=True)


if __name__ == "__main__":
    main()
