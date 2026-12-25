from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)
sys.path.insert(0, RISHE)

from payeh_istaa import TOPOLOJIHA, hash_baraye_garr, hash_baraye_garr_asli

NATAYEJ = os.path.join(RISHE, "natayej")
ZAKHIREHA = ("OPP", "LINK", "PIN", "GREEDY", "STATIC")
JADIDHA = ("DEPEND", "GATE")


def kar(topoloji, bazr, ba_bordar):
    from drsynth.madel import barresi_ghiud
    from drsynth.payeha import PAYEHA, PAYEHA_EZAFE
    from drsynth.rastiazma import Rastiazma
    from drsynth.shabake import nemune_zoo
    from drsynth.tarkibi import RastiazmaTarkibi

    shoroo = time.time()
    nemune = nemune_zoo(topoloji, bazr=bazr)
    tarkibi = RastiazmaTarkibi(nemune)
    rastiazma = Rastiazma(nemune)
    lazem = {(f.shenase, t) for f in nemune.hassasha for t in nemune.T if t >= f.mohlat}
    khoruji = {"topoloji": topoloji, "bazr": bazr, "hash": os.environ.get("PYTHONHASHSEED"),
               "joft_lazem": len(lazem), "joft_kol": len(nemune.jaryanha) * len(nemune.T)}
    tabeha = {**PAYEHA, **PAYEHA_EZAFE}
    for nam in ZAKHIREHA:
        momayez = tarkibi.momayezi(tabeha[nam](nemune))
        khoruji[nam] = [len(momayez["r1"]), len(momayez["r2"])]
    for nam in JADIDHA:
        siasat = tabeha[nam](nemune)
        b = tarkibi.momayezi(siasat)
        a = rastiazma.momayezi_sari(siasat)
        mote_ahed = {(f.shenase, t) for f in nemune.hassasha for t in nemune.T if siasat.taahod[f.shenase][t]}
        khataha = barresi_ghiud(nemune, siasat)
        sabt = {"r1": len(b["r1"]), "r2": len(b["r2"]), "motaahed": len(mote_ahed),
                "dir": len(lazem - mote_ahed), "zood": len(mote_ahed - lazem),
                "khata_mohlat": sum(1 for x in khataha if x.startswith("mohlat")),
                "khata_digar": sum(1 for x in khataha if not x.startswith("mohlat")),
                "momayez_r1": len(a["r1"]), "momayez_r2": len(a["r2"]),
                "tavafogh": set(a["r1"]) == set(b["r1"]) and set(a["r2"]) == set(b["r2"])}
        if ba_bordar:
            bordar = {"istaa": 0, "aghabneshini": 0, "jaygozini": 0, "tozi_kelid": 0}
            for (sh, t) in b["r1"]:
                dastebandi = rastiazma.dastebandi(siasat, sh, t)
                for k in bordar:
                    bordar[k] += int(dastebandi[k])
            sabt["bordar"] = bordar
        khoruji[nam] = sabt
    khoruji["zaman_divar"] = round(time.time() - shoroo, 2)
    return khoruji


def ejra_dar_process(topoloji, bazr, h, ba_bordar):
    mohit = dict(os.environ, PYTHONHASHSEED=str(h))
    dastoor = [sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr)] + (["--bordar"] if ba_bordar else [])
    khorooji = subprocess.run(dastoor, env=mohit, capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def ejra(karha, nam_file, kargar):
    with ThreadPoolExecutor(max_workers=kargar) as ex, open(os.path.join(NATAYEJ, nam_file), "w") as khoruji:
        for r in ex.map(lambda k: ejra_dar_process(*k), karha):
            khoruji.write(json.dumps(r) + "\n")
            khoruji.flush()
            print(r["topoloji"], r["bazr"], *(f"{n} r1 {r[n]['r1']} r2 {r[n]['r2']} late {r[n]['dir']}" for n in JADIDHA),
                  "agree" if all(r[n]["tavafogh"] for n in JADIDHA) else "DISAGREE", r["zaman_divar"], flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("azmayesh", nargs="?", choices=["asli", "gostarde"])
    p.add_argument("--kar", nargs=2)
    p.add_argument("--bordar", action="store_true")
    p.add_argument("--kargar", type=int, default=2)
    a = p.parse_args()
    if a.kar:
        print(json.dumps(kar(a.kar[0], int(a.kar[1]), a.bordar)))
        return
    if a.azmayesh == "asli":
        h_garr = hash_baraye_garr_asli()
        karha = [(t, b, h_garr if t == "Garr201201" else 0, True) for t in TOPOLOJIHA for b in (1, 2, 3)]
        ejra(karha, "payeh_moshabeh.jsonl", a.kargar)
    elif a.azmayesh == "gostarde":
        hash_garr = hash_baraye_garr()
        karha = [(t, b, hash_garr[b] if t == "Garr201201" else 0, False) for t in TOPOLOJIHA for b in range(1, 11)]
        ejra(karha, "payeh_moshabeh_gostarde.jsonl", a.kargar)
    else:
        p.error("choose asli or gostarde")


if __name__ == "__main__":
    main()
