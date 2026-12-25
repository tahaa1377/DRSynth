from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)
sys.path.insert(0, RISHE)

from ghat_khasmane import BAZRHA, TOPOLOJIHA, jofthaye_motahed, sanjagh_dar, vabastegi

NATAYEJ = os.path.join(RISHE, "natayej")
KHORUJI = os.path.join(NATAYEJ, "talash_ghat.jsonl")
NAMHA = ("DRSynth", "DRSynth-MILP", "OPP", "DEPEND", "STATIC", "LINK", "PIN", "GATE", "GREEDY")
NASHODANI = 99


def neghabha(nemune, siasat, f, t):
    rayegan, budjei = set(), set()
    nasb = siasat.nasb_shode(f, t)
    vabaste = [vabastegi(nemune, f.masirha[i]) for i in nasb]
    for x in set().union(*vabaste):
        neghab = sum(1 << j for j, v in enumerate(vabaste) if x in v)
        if x in nemune.darmaraz:
            rayegan.add(neghab)
        if nemune.peyvand_ast(x):
            budjei.add(neghab)
        if x in nemune.shekanande and x not in nemune.darmaraz and sanjagh_dar(siasat, x, t):
            budjei.add(neghab)
    return len(nasb), rayegan, budjei


def kamtarin(nemune, siasat, f, t, k):
    tedad, rayegan, budjei = neghabha(nemune, siasat, f, t)
    kamel = (1 << tedad) - 1
    laye = {0}
    for _ in range(k):
        laye |= {S | M for S in laye for M in budjei}
    shomar = 0
    while kamel not in laye:
        jadid = laye | {S | M for S in laye for M in rayegan}
        if jadid == laye:
            return NASHODANI
        laye = jadid
        shomar += 1
    return shomar


def kamtarin_kamel(nemune, siasat, f, t, k):
    from drsynth.madel import MAHALLI, Senario, dar_khasmane, marja_natije_jaryan

    kanalha = set().union(*[vabastegi(nemune, f.masirha[i]) for i in siasat.nasb_shode(f, t)])
    darmaraz = sorted(x for x in kanalha if x in nemune.darmaraz)
    khataha = [("F", x) for x in kanalha if nemune.peyvand_ast(x)]
    khataha += [("H", x) for x in kanalha if x in nemune.shekanande and x in nemune.damane_dastdad and x not in nemune.darmaraz]
    for shomar in range(len(darmaraz) + 1):
        for koshte in combinations(darmaraz, shomar):
            for q in range(k + 1):
                for khata in combinations(khataha, q):
                    s = Senario(frozenset(x for n, x in khata if n == "F"), frozenset(x for n, x in khata if n == "H"), frozenset(koshte))
                    assert dar_khasmane(nemune, s)
                    if not marja_natije_jaryan(nemune, siasat, f, t, s)[0]:
                        return shomar
    return NASHODANI


def siasatha(nemune):
    from drsynth import ejraye_halghe
    from drsynth.payeha import PAYEHA, PAYEHA_EZAFE
    from drsynth.sahih import ejraye_halghe_sahih

    natije = ejraye_halghe(nemune, ba_tashkhis=False).siasat
    if natije is None:
        return {}
    tabeha = {**PAYEHA, **PAYEHA_EZAFE}
    return {"DRSynth": natije, "DRSynth-MILP": ejraye_halghe_sahih(nemune)["siasat"], **{nam: tabeha[nam](nemune) for nam in NAMHA[2:]}}


def kar(topoloji, bazr):
    from drsynth.shabake import nemune_zoo

    nemune = nemune_zoo(topoloji, bazr=bazr)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "barname": {}}
    for nam, siasat in siasatha(nemune).items():
        r = {"nasb": {}, "0": {}, "1": {}}
        for f, t in jofthaye_motahed(nemune, siasat):
            for k in (0, 1):
                c = str(kamtarin(nemune, siasat, f, t, k))
                r[str(k)][c] = r[str(k)].get(c, 0) + 1
            n = str(len(siasat.nasb_shode(f, t)))
            r["nasb"][n] = r["nasb"].get(n, 0) + 1
        khoruji["barname"][nam] = r
    return khoruji


def ejra_dar_process(topoloji, bazr):
    khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr)],
                              env=dict(os.environ, PYTHONHASHSEED="0"), capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def etebar():
    sys.path.insert(0, os.path.join(RISHE, "tests"))
    from test_etebar import nemune_kuchak, siasat_tasadofi

    tasadofi, kol, hamkhan = random.Random(11), 0, 0
    for bazr in range(1, 41):
        nemune = nemune_kuchak(bazr)
        for siasat in list(siasatha(nemune).values()) + [siasat_tasadofi(nemune, tasadofi) for _ in range(4)]:
            for f, t in jofthaye_motahed(nemune, siasat):
                for k in (0, 1):
                    kol += 1
                    hamkhan += kamtarin(nemune, siasat, f, t, k) == kamtarin_kamel(nemune, siasat, f, t, k)
    matn = f"etebar joft {kol} hamkhan {hamkhan}\n"
    open(os.path.join(NATAYEJ, "talash_etebar.txt"), "w").write(matn)
    print(matn)


def kholase():
    r = [x for x in map(json.loads, open(KHORUJI, encoding="utf8")) if x["barname"]]
    khat, jam = [], {}
    for onvan, q in (("asli", [x for x in r if x["bazr"] in BAZRHA]), ("gostarde", r)):
        jam[onvan] = {"nemune": len(q)}
        khat.append(f"{onvan}: instances {len(q)}")
        for nam in NAMHA:
            d = {}
            for k in ("0", "1", "nasb"):
                shomar = {}
                for x in q:
                    for c, n in x["barname"][nam][k].items():
                        shomar[int(c)] = shomar.get(int(c), 0) + n
                kol = sum(shomar.values())
                d[k] = {"kol": kol, "shomar": {str(c): shomar[c] for c in sorted(shomar)},
                        "ta": {str(c): round(100 * sum(n for y, n in shomar.items() if y <= c) / kol, 1) for c in (0, 1, 2, 3)}}
            jam[onvan][nam] = d
            khat.append(f"  {nam}: " + " | ".join(f"{k} {d[k]['ta']} {d[k]['shomar']}" for k in ("0", "1", "nasb")))
    json.dump(jam, open(os.path.join(NATAYEJ, "kholase_talash.json"), "w"), indent=1)
    open(os.path.join(NATAYEJ, "kholase_talash.txt"), "w").write("\n".join(khat) + "\n")
    print("\n".join(khat))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--kar", nargs=2)
    p.add_argument("--kargar", type=int, default=1)
    p.add_argument("--kholase", action="store_true")
    p.add_argument("--etebar", action="store_true")
    a = p.parse_args()
    if a.kar:
        print(json.dumps(kar(a.kar[0], int(a.kar[1]))))
    elif a.kholase:
        kholase()
    elif a.etebar:
        etebar()
    else:
        shoroo = time.time()
        with ThreadPoolExecutor(a.kargar) as ex, open(KHORUJI, "w", encoding="utf8") as f:
            for r in ex.map(lambda k: ejra_dar_process(*k), [(t, b) for t in TOPOLOJIHA for b in range(1, 11)]):
                f.write(json.dumps(r) + "\n")
                f.flush()
        kholase()
        print("time", round(time.time() - shoroo))
