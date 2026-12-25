from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)
sys.path.insert(0, RISHE)

from payeh_istaa import TOPOLOJIHA, hash_baraye_garr

NATAYEJ = os.path.join(RISHE, "natayej")
KHORUJI = os.path.join(NATAYEJ, "tashkhis_gostarde.jsonl")


def momayezi(nemune, siasat, bedune_mohlat):
    from drsynth.madel import barresi_ghiud
    from drsynth.rastiazma import Rastiazma
    from drsynth.tarkibi import RastiazmaTarkibi

    a = RastiazmaTarkibi(nemune).momayezi(siasat)
    b = Rastiazma(nemune).momayezi_sari(siasat)
    khataha = [x for x in barresi_ghiud(nemune, siasat) if not (bedune_mohlat and x.startswith("mohlat"))]
    return {"r1": len(a["r1"]), "r2": len(a["r2"]), "momayez_r1": len(b["r1"]), "momayez_r2": len(b["r2"]), "khata_ghid": len(khataha)}


def kar(topoloji, bazr):
    from drsynth import ejraye_halghe, nemune_zoo

    shoroo = time.time()
    nemune = nemune_zoo(topoloji, bazr=bazr)
    natije = ejraye_halghe(nemune)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "vaziat": natije.vaziat, "tekrar": natije.tekrar, "senario": natije.tedad_senario,
               "zaman": round(natije.zaman_kol, 3)}
    if natije.vaziat == "verified":
        khoruji["momayez"] = momayezi(nemune, natije.siasat, False)
    if natije.vaziat == "infeasible":
        khoruji["hasteh"] = [list(map(str, x)) for x in natije.hasteh]
        khoruji["zaman_tashkhis"] = round(natije.zaman_tashkhis, 3)
        tarmim = ejraye_halghe(nemune, halat="tarmim", ba_tashkhis=False)
        lazem = {(f.shenase, t) for f in nemune.hassasha for t in nemune.T if t >= f.mohlat}
        khoruji["tarmim"] = {"vaziat": tarmim.vaziat, "zaman": round(tarmim.zaman_kol, 3), "joft_lazem": len(lazem)}
        if tarmim.siasat is not None:
            maful = {(f.shenase, t) for f in nemune.hassasha for t in nemune.T if tarmim.siasat.taahod[f.shenase][t]}
            jaryan = {sh for sh, _ in lazem - maful}
            khoruji["tarmim"].update(joft_raha=len(lazem - maful), takhir=sum(any(x == sh for x, _ in maful) for sh in jaryan),
                                     raha=sum(all(x != sh for x, _ in maful) for sh in jaryan),
                                     momayez=momayezi(nemune, tarmim.siasat, True))
    khoruji["zaman_divar"] = round(time.time() - shoroo, 2)
    return khoruji


def ejra_dar_process(topoloji, bazr, h):
    mohit = dict(os.environ, PYTHONHASHSEED=str(h))
    khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr)], env=mohit,
                              capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def kholase():
    zakhire = {(r["topoloji"], r["bazr"]): r["drsynth"]["vaziat"] for r in map(json.loads, open(os.path.join(NATAYEJ, "bazrha_gostarde.jsonl")))
               if r.get("model", "pishfarz") == "pishfarz"}
    r = [json.loads(x) for x in open(KHORUJI)]
    nashodani = [x for x in r if x["vaziat"] == "infeasible"]
    tarmim = [x for x in nashodani if x["tarmim"]["vaziat"] == "verified"]
    khat = [f"instances {len(r)}, verdicts {dict(Counter(x['vaziat'] for x in r))}, equal to the second engine {sum(x['vaziat'] == zakhire[(x['topoloji'], x['bazr'])] for x in r)}"]
    pak = sum(not any(x["momayez"].values()) for x in r if "momayez" in x)
    khat.append(f"returned plans without any violation {pak}")
    khat.append(f"infeasible with a core {sum(bool(x['hasteh']) for x in nashodani)}, with a verified repair {len(tarmim)}, repairs without any violation "
                f"{sum(not any(x['tarmim']['momayez'].values()) for x in tarmim)}")
    ba_budje = sum(any(y[0] == "budje" for y in x["hasteh"]) for x in nashodani)
    khat.append(f"cores with phase budgets {ba_budje}, cores without {len(nashodani) - ba_budje}")
    khat.append(f"relaxed pairs {sum(x['tarmim']['joft_raha'] for x in tarmim)} of {sum(x['tarmim']['joft_lazem'] for x in tarmim)}, "
                f"postponed flows {sum(x['tarmim']['takhir'] for x in tarmim)}, waived flows {sum(x['tarmim']['raha'] for x in tarmim)}")
    khat.append(f"mean time {sum(x['zaman'] for x in r) / len(r):.2f} s, longest {max(x['zaman'] for x in r):.2f} s")
    with open(os.path.join(NATAYEJ, "kholase_tashkhis.txt"), "w") as f:
        f.write("\n".join(khat) + "\n")
    print("\n".join(khat))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kar", nargs=2)
    p.add_argument("--kholase", action="store_true")
    p.add_argument("--kargar", type=int, default=2)
    a = p.parse_args()
    if a.kar:
        print(json.dumps(kar(a.kar[0], int(a.kar[1]))))
        return
    if not a.kholase:
        hash_garr = hash_baraye_garr()
        karha = [(t, b, hash_garr[b] if t == "Garr201201" else 0) for t in TOPOLOJIHA for b in range(1, 11)]
        with ThreadPoolExecutor(max_workers=a.kargar) as ex, open(KHORUJI, "w") as khoruji:
            for r in ex.map(lambda k: ejra_dar_process(*k), karha):
                khoruji.write(json.dumps(r) + "\n")
                khoruji.flush()
                print(r["topoloji"], r["bazr"], r["vaziat"], r.get("tarmim", {}).get("vaziat", ""), r["zaman_divar"], flush=True)
    kholase()


if __name__ == "__main__":
    main()
