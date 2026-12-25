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

from payeh_istaa import TOPOLOJIHA

NATAYEJ = os.path.join(RISHE, "natayej")
KHORUJI = os.path.join(NATAYEJ, "andaze_majmooe.jsonl")
RAHBORDHA = ("OPP", "DEPEND", "STATIC", "LINK", "PIN", "GATE", "GREEDY", "DRSynth")


def majmooeha(nemune, siasat, rastiazma):
    m = nemune.tedad_peyvand
    for t in nemune.T:
        for f in nemune.jaryanha:
            nasbha = siasat.nasb_shode(f, t)
            motaahed = f.hassas and siasat.taahod[f.shenase][t]
            for jaygah, j in enumerate(nasbha):
                peyvand_j, kanal_j = rastiazma.vabaste(f.masirha[j])
                sanjaghha = [x for x in kanal_j if x in rastiazma.shekan_bikhatar and rastiazma._sanjagh(siasat, x, t)]
                yield "R2", len(peyvand_j), len(peyvand_j) + len(sanjaghha), len(peyvand_j) + sum(x >= m for x in sanjaghha)
                if not motaahed:
                    continue
                for i in nasbha[jaygah + 1:]:
                    peyvand_i, kanal_i = rastiazma.vabaste(f.masirha[i])
                    if any(x in nemune.darmaraz and x not in kanal_i for x in kanal_j):
                        continue
                    kharab = sum(l not in peyvand_i for l in peyvand_j)
                    dast = [x for x in kanal_j if x in rastiazma.shekan_budje and x not in kanal_i and rastiazma._sanjagh(siasat, x, t)]
                    yield "R1", len(peyvand_j), kharab + len(dast), kharab + sum(x >= m for x in dast)


def kar(topoloji, bazr):
    from drsynth import ejraye_halghe, nemune_zoo
    from drsynth.payeha import PAYEHA, PAYEHA_EZAFE
    from drsynth.tarkibi import RastiazmaTarkibi

    shoroo = time.time()
    nemune = nemune_zoo(topoloji, bazr=bazr)
    kamel, kam = RastiazmaTarkibi(nemune), RastiazmaTarkibi(nemune, kahesh=True)
    tabeha = {**PAYEHA, **PAYEHA_EZAFE}
    khoruji = {"topoloji": topoloji, "bazr": bazr, "landa": max(len(p) for f in nemune.jaryanha for p in f.masirha),
               "n": max(len(f.masirha) for f in nemune.jaryanha)}
    for nam in RAHBORDHA:
        siasat = ejraye_halghe(nemune, ba_tashkhis=False).siasat if nam == "DRSynth" else tabeha[nam](nemune)
        if siasat is None:
            continue
        radif = {"R1": [0, 0, 0, 0, 0], "R2": [0, 0, 0, 0, 0]}
        for noe, tul, kham, sade in majmooeha(nemune, siasat, kamel):
            assert sade <= 2 * tul + 1 and 2 * kham <= 5 * tul + 1
            r = radif[noe]
            r[0] += 1
            r[1] += sade
            r[2] = max(r[2], sade)
            r[3] = max(r[3], kham)
            r[4] = max(r[4], round(sade / (2 * tul + 1), 4))
        a, b = kamel.momayezi(siasat), kam.momayezi(siasat)
        radif["yeksan"] = set(a["r1"]) == set(b["r1"]) and set(a["r2"]) == set(b["r2"])
        radif["naghz"] = [len(a["r1"]), len(a["r2"])]
        khoruji[nam] = radif
    khoruji["zaman_divar"] = round(time.time() - shoroo, 1)
    return khoruji


def ejra_dar_process(topoloji, bazr):
    khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr)], env=dict(os.environ, PYTHONHASHSEED="0"),
                              capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def kholase():
    radifha = [json.loads(x) for x in open(KHORUJI, encoding="utf8")]
    jam = {"nemune": len(radifha), "landa": max(r["landa"] for r in radifha), "n": max(r["n"] for r in radifha)}
    kol = {"barname": 0, "majmooe": 0, "bozorg": 0, "bozorg_kham": 0, "nesbat": 0.0}
    for nam in RAHBORDHA:
        q = [r[nam] for r in radifha if nam in r]
        d = {"barname": len(q), "yeksan": sum(x["yeksan"] for x in q)}
        for noe in ("R1", "R2"):
            tedad = sum(x[noe][0] for x in q)
            d[noe] = {"tedad": tedad, "miangin": round(sum(x[noe][1] for x in q) / tedad, 2) if tedad else 0.0, "bozorg": max(x[noe][2] for x in q),
                      "kham": max(x[noe][3] for x in q), "nesbat": max(x[noe][4] for x in q)}
            kol["majmooe"] += tedad
            kol["bozorg"] = max(kol["bozorg"], d[noe]["bozorg"])
            kol["bozorg_kham"] = max(kol["bozorg_kham"], d[noe]["kham"])
            kol["nesbat"] = max(kol["nesbat"], d[noe]["nesbat"])
        kol["barname"] += len(q)
        jam[nam] = d
    jam["yeksan"] = all(jam[nam]["yeksan"] == jam[nam]["barname"] for nam in RAHBORDHA)
    jam["kol"] = kol
    json.dump(jam, open(os.path.join(NATAYEJ, "kholase_majmooe.json"), "w"), indent=1)
    khatha = [f"instances {jam['nemune']}, plans {kol['barname']}, kill sets {kol['majmooe']}, longest candidate path {jam['landa']} links, at most {jam['n']} candidate paths",
              f"largest kill set {kol['bozorg']} events, {kol['bozorg_kham']} with redundant events, largest share of the bound {kol['nesbat']:.3f}, same verdicts with and without redundant events {jam['yeksan']}"]
    for nam in RAHBORDHA:
        d = jam[nam]
        khatha.append(f"{nam}: plans {d['barname']}, " + ", ".join(f"{noe} sets {d[noe]['tedad']} mean {d[noe]['miangin']} largest {d[noe]['bozorg']} raw {d[noe]['kham']} share {d[noe]['nesbat']:.3f}" for noe in ("R1", "R2")))
    open(os.path.join(NATAYEJ, "kholase_majmooe.txt"), "w").write("\n".join(khatha) + "\n")
    print("\n".join(khatha))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--kar", nargs=2)
    p.add_argument("--kargar", type=int, default=2)
    p.add_argument("--kholase", action="store_true")
    a = p.parse_args()
    if a.kar:
        print(json.dumps(kar(a.kar[0], int(a.kar[1]))))
    elif a.kholase:
        kholase()
    else:
        kelidha = [(t, b) for t in TOPOLOJIHA for b in range(1, 11)]
        with ThreadPoolExecutor(a.kargar) as ex, open(KHORUJI, "w", encoding="utf8") as f:
            for r in ex.map(lambda k: ejra_dar_process(*k), kelidha):
                f.write(json.dumps(r) + "\n")
                f.flush()
                print(r["topoloji"], r["bazr"], r["zaman_divar"], flush=True)
        kholase()
