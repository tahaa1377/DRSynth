from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)

NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]
PAYEHA = ("OPP", "LINK", "PIN", "GREEDY")


def kar(topoloji, bazr, ba_bordar):
    from drsynth.madel import barresi_ghiud
    from drsynth.payeha import PAYEHA as TABEHA, istaa
    from drsynth.rastiazma import Rastiazma
    from drsynth.shabake import nemune_zoo
    from drsynth.tarkibi import RastiazmaTarkibi

    shoroo = time.time()
    nemune = nemune_zoo(topoloji, bazr=bazr)
    tarkibi = RastiazmaTarkibi(nemune)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "hash": os.environ.get("PYTHONHASHSEED"),
               "joft_taahod": sum(1 for f in nemune.hassasha for t in nemune.T if t >= f.mohlat),
               "joft_kol": len(nemune.jaryanha) * len(nemune.T)}
    for nam in PAYEHA:
        momayez = tarkibi.momayezi(TABEHA[nam](nemune))
        khoruji[nam] = [len(momayez["r1"]), len(momayez["r2"])]
    siasat = istaa(nemune)
    b = tarkibi.momayezi(siasat)
    rastiazma = Rastiazma(nemune)
    a = rastiazma.momayezi_sari(siasat)
    sabt = {"r1": len(b["r1"]), "r2": len(b["r2"]),
            "r2_hassas": sum(1 for (sh, t) in b["r2"] if nemune.jaryanha[sh].hassas),
            "khata_ghid": len(barresi_ghiud(nemune, siasat)),
            "momayez_r1": len(a["r1"]), "momayez_r2": len(a["r2"]),
            "tavafogh": set(a["r1"]) == set(b["r1"]) and set(a["r2"]) == set(b["r2"])}
    if ba_bordar:
        bordar = {"istaa": 0, "aghabneshini": 0, "jaygozini": 0, "tozi_kelid": 0}
        for (sh, t) in b["r1"]:
            dastebandi = rastiazma.dastebandi(siasat, sh, t)
            for k in bordar:
                bordar[k] += int(dastebandi[k])
        sabt["bordar"] = bordar
    khoruji["STATIC"] = sabt
    khoruji["zaman_divar"] = round(time.time() - shoroo, 2)
    return khoruji


def ejra_dar_process(topoloji, bazr, h, ba_bordar):
    mohit = dict(os.environ, PYTHONHASHSEED=str(h))
    dastoor = [sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr)] + (["--bordar"] if ba_bordar else [])
    khorooji = subprocess.run(dastoor, env=mohit, capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def khandan(nam):
    return [json.loads(l) for l in open(os.path.join(NATAYEJ, nam))]


def hash_baraye_garr():
    entekhab = {}
    for r in khandan("hash_garr.jsonl"):
        if r["baraber_ba_zakhire"]:
            entekhab[r["bazr"]] = min(entekhab.get(r["bazr"], r["hash"]), r["hash"])
    return entekhab


def hash_baraye_garr_asli():
    asli = {r["bazr"]: r for r in khandan("asli.jsonl") if r["topoloji"] == "Garr201201"}
    monaseb = defaultdict(set)
    for r in khandan("payeh_istaa_hash.jsonl"):
        s = asli[r["bazr"]]
        if all(r[n] == [s[n]["r1"], s[n]["r2"]] for n in PAYEHA):
            monaseb[int(r["hash"])].add(r["bazr"])
    return min(h for h, bazrha in monaseb.items() if bazrha == {1, 2, 3})


def ejra(karha, nam_file, kargar):
    with ThreadPoolExecutor(max_workers=kargar) as ex, open(os.path.join(NATAYEJ, nam_file), "w") as khoruji:
        for r in ex.map(lambda k: ejra_dar_process(*k), karha):
            khoruji.write(json.dumps(r) + "\n")
            khoruji.flush()
            s = r["STATIC"]
            print(r["topoloji"], r["bazr"], "hash", r["hash"], "STATIC r1", s["r1"], "r2", s["r2"],
                  "agree" if s["tavafogh"] else "DISAGREE", "time", r["zaman_divar"], flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("azmayesh", nargs="?", choices=["asli", "gostarde", "hash"])
    p.add_argument("--kar", nargs=2)
    p.add_argument("--bordar", action="store_true")
    p.add_argument("--kargar", type=int, default=2)
    a = p.parse_args()
    if a.kar:
        print(json.dumps(kar(a.kar[0], int(a.kar[1]), a.bordar)))
        return
    if a.azmayesh == "asli":
        h_garr = hash_baraye_garr_asli()
        print("hash seed for Garr201201:", h_garr, flush=True)
        karha = [(t, b, h_garr if t == "Garr201201" else 0, True) for t in TOPOLOJIHA for b in (1, 2, 3)]
        ejra(karha, "payeh_istaa.jsonl", a.kargar)
    elif a.azmayesh == "gostarde":
        hash_garr = hash_baraye_garr()
        karha = [(t, b, hash_garr[b] if t == "Garr201201" else 0, False) for t in TOPOLOJIHA for b in range(1, 11)]
        ejra(karha, "payeh_istaa_gostarde.jsonl", a.kargar)
    elif a.azmayesh == "hash":
        karha = [("Garr201201", b, h, False) for b in (1, 2, 3) for h in range(13)]
        ejra(karha, "payeh_istaa_hash.jsonl", a.kargar)
    else:
        p.error("choose asli, gostarde or hash")


if __name__ == "__main__":
    main()
