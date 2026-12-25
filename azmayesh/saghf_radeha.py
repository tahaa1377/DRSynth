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

from payeh_istaa import TOPOLOJIHA, hash_baraye_garr

NATAYEJ = os.path.join(RISHE, "natayej")
KHORUJI = os.path.join(NATAYEJ, "saghf_radeha.jsonl")


def kar(topoloji, bazr, shodani, mohlat):
    from drsynth import nemune_zoo
    from drsynth.radeha import RADEHA, dar_rade, ejraye_rade
    from tashkhis_gostarde import momayezi

    nemune = nemune_zoo(topoloji, bazr=bazr)
    lazem = sum(1 for f in nemune.hassasha for t in nemune.T if t >= f.mohlat)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "shodani": shodani, "joft_lazem": lazem}
    for rade in RADEHA:
        sabt = {}
        if shodani:
            for motor in ("fd", "sahih"):
                r = ejraye_rade(nemune, rade, motor=motor, mohlat=mohlat)
                sabt[motor] = {k: r[k] for k in ("vaziat", "tekrar", "senario", "zaman")}
                if r["siasat"] is not None:
                    sabt[motor].update(momayez=momayezi(nemune, r["siasat"], False), dar_rade=dar_rade(nemune, r["siasat"], rade))
        r = ejraye_rade(nemune, rade, halat="tarmim", mohlat=mohlat)
        sabt["bishine"] = {k: r[k] for k in ("vaziat", "tekrar", "senario", "zaman")}
        if r["siasat"] is not None:
            sabt["bishine"].update(joft=sum(r["siasat"].taahod[f.shenase][t] for f in nemune.hassasha for t in nemune.T),
                                   momayez=momayezi(nemune, r["siasat"], True), dar_rade=dar_rade(nemune, r["siasat"], rade))
        khoruji[rade] = sabt
    return khoruji


def ejra_dar_process(topoloji, bazr, h, shodani, mohlat):
    mohit = dict(os.environ, PYTHONHASHSEED=str(h))
    shoroo = time.time()
    khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr), str(int(shodani)), str(mohlat)],
                              env=mohit, capture_output=True, text=True, check=True).stdout
    r = json.loads(khorooji.strip().splitlines()[-1])
    r["zaman_divar"] = round(time.time() - shoroo, 1)
    return r


def kholase():
    from collections import Counter
    from drsynth.radeha import RADEHA

    r = [json.loads(x) for x in open(KHORUJI)]
    zakhire = {(x["topoloji"], x["bazr"]): x for x in map(json.loads, open(os.path.join(NATAYEJ, "tashkhis_gostarde.jsonl")))}
    lazem = sum(x["joft_lazem"] for x in r)
    drsynth = lazem - sum(zakhire[(x["topoloji"], x["bazr"])]["tarmim"]["joft_raha"] for x in r if "tarmim" in zakhire[(x["topoloji"], x["bazr"])])
    khat = [f"instances {len(r)}, feasible {sum(x['shodani'] for x in r)}, required pairs {lazem}, kept by DRSynth {drsynth}"]
    natije = {"lazem": lazem, "DRSynth": {"motabar": sum(x["shodani"] for x in r), "joft": drsynth}}
    for rade in RADEHA:
        a = Counter(x[rade]["fd"]["vaziat"] for x in r if x["shodani"])
        b = Counter(x[rade]["sahih"]["vaziat"] for x in r if x["shodani"])
        yeksan = sum(x[rade]["fd"]["vaziat"] == x[rade]["sahih"]["vaziat"] for x in r if x["shodani"])
        c = Counter(x[rade]["bishine"]["vaziat"] for x in r)
        joft = sum(x[rade]["bishine"].get("joft", 0) for x in r)
        sazgar = sum((x[rade]["bishine"].get("joft") == x["joft_lazem"]) == (x[rade]["fd"]["vaziat"] == "verified") for x in r if x["shodani"])
        pak = all(not any(y["momayez"].values()) and y["dar_rade"] for x in r for y in x[rade].values() if "momayez" in y)
        khat.append(f"{rade}: finite-domain engine {dict(a)}, integer program {dict(b)}, equal {yeksan}, best plan {dict(c)}, kept pairs {joft} "
                    f"({100 * joft / lazem:.1f} %), consistent {sazgar}, all plans pass {pak}, longest {max(x[rade]['bishine']['zaman'] for x in r):.1f} s")
        natije[rade] = {"motabar": a["verified"], "joft": joft}
    with open(os.path.join(NATAYEJ, "kholase_radeha.txt"), "w") as f:
        f.write("\n".join(khat) + "\n")
    with open(os.path.join(NATAYEJ, "kholase_radeha.json"), "w") as f:
        json.dump(natije, f, indent=1)
    print("\n".join(khat))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kar", nargs=4)
    p.add_argument("--kholase", action="store_true")
    p.add_argument("--kargar", type=int, default=2)
    p.add_argument("--mohlat", type=float, default=600.0)
    p.add_argument("--topoloji", nargs="+", default=TOPOLOJIHA)
    a = p.parse_args()
    if a.kar:
        print(json.dumps(kar(a.kar[0], int(a.kar[1]), bool(int(a.kar[2])), float(a.kar[3]))))
        return
    if not a.kholase:
        hash_garr = hash_baraye_garr()
        shodani = {(x["topoloji"], x["bazr"]): x["vaziat"] == "verified" for x in map(json.loads, open(os.path.join(NATAYEJ, "tashkhis_gostarde.jsonl")))}
        karha = [(t, b, hash_garr[b] if t == "Garr201201" else 0, shodani[(t, b)], a.mohlat) for t in a.topoloji for b in range(1, 11)]
        with ThreadPoolExecutor(max_workers=a.kargar) as ex, open(KHORUJI, "w") as khoruji:
            for r in ex.map(lambda k: ejra_dar_process(*k), karha):
                khoruji.write(json.dumps(r) + "\n")
                khoruji.flush()
                print(r["topoloji"], r["bazr"], r["shodani"], *(f"{k} {r[k]['bishine'].get('joft')}/{r['joft_lazem']}" for k in ("tartib", "peyvand", "hame", "darvaze")),
                      r["zaman_divar"], flush=True)
    kholase()


if __name__ == "__main__":
    main()
