from __future__ import annotations

import json
import os
import subprocess
import sys

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, INJA)

NATAYEJ = os.path.join(RISHE, "natayej")
BAZRHA = range(1, 11)
HASHHA = range(10)
PAYEHA = ("OPP", "LINK", "PIN", "GREEDY")


def kholase(r):
    return {"vaziat": r["drsynth"]["vaziat"], "joft_taahod": r["joft_taahod"],
            **{nam: [r[nam]["r1"], r[nam]["r2"]] for nam in PAYEHA}}


def kargar():
    import ejra_gostarde
    for bazr in BAZRHA:
        print(json.dumps({"bazr": bazr, **kholase(ejra_gostarde.kar(("Garr201201", bazr, "pishfarz")))}), flush=True)


def main():
    zakhire = {}
    for khat in open(os.path.join(NATAYEJ, "bazrha_gostarde.jsonl")):
        r = json.loads(khat)
        if r["topoloji"] == "Garr201201" and r.get("model", "pishfarz") == "pishfarz":
            zakhire[r["bazr"]] = kholase(r)
    with open(os.path.join(NATAYEJ, "hash_garr.jsonl"), "w") as khoruji:
        for h in HASHHA:
            mohit = dict(os.environ, PYTHONHASHSEED=str(h))
            khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kargar"], env=mohit,
                                      capture_output=True, text=True, check=True).stdout
            for khat in khorooji.splitlines():
                s = json.loads(khat)
                s = {"hash": h, **s, "baraber_ba_zakhire": all(s[k] == v for k, v in zakhire[s["bazr"]].items())}
                khoruji.write(json.dumps(s) + "\n")
                print(h, s["bazr"], s["vaziat"], "OPP", s["OPP"][0], "LINK", s["LINK"][0],
                      "same as stored" if s["baraber_ba_zakhire"] else "differs", flush=True)


if __name__ == "__main__":
    if "--kargar" in sys.argv:
        kargar()
    else:
        main()
