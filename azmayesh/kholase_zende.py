from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)
sys.path.insert(0, RISHE)

from drsynth.madel import ADI, Senario, Siasat, marja_natije_jaryan
from kholase_shabihsaz import NATAYEJ, TOPOLOJIHA, nemune_az


def senario(d):
    return Senario(*(frozenset(d[k]) for k in ("kharab", "dastdad", "koshte")))


def vaziat(nemune, u, z, y, c):
    return Siasat({d: [d in u] for d in range(nemune.tedad_svich + nemune.tedad_kontroler)},
                  {x: [x in z] for x in nemune.kanalhaye_sanjaghpazir},
                  {(f.shenase, i): [i in y[f.shenase]] for f in nemune.jaryanha for i in range(len(f.masirha))},
                  {f.shenase: [f.shenase in c] for f in nemune.jaryanha})


def sanjesh(nemune, siasat, s, natije, shomar, nam):
    afsha = ghat = 0
    afsha_shode = set()
    for f, kod in zip(nemune.jaryanha, natije):
        resid, i, mahfuz = marja_natije_jaryan(nemune, siasat, f, 0, s)
        shomar["natije"] += 1
        shomar["hamkhan"] += int((2 * i + int(mahfuz) if resid else -1) == kod)
        if siasat.taahod[f.shenase][0] and kod >= 0 and kod % 2 == 0:
            afsha += 1
            afsha_shode.add(f.shenase)
        ghat += kod == -1
    shomar[nam + "_afsha"] += afsha
    shomar[nam + "_ghat"] += ghat
    shomar[nam] += 1
    return afsha_shode


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--vorudi", default=os.path.join(NATAYEJ, "panjere_vorudi"))
    p.add_argument("--natije", default=os.path.join(NATAYEJ, "panjere_shabihsaz"))
    p.add_argument("--khoruji", default=os.path.join(NATAYEJ, "kholase_zende_shabihsaz"))
    a = p.parse_args()
    khat, kol, zamanha, noskhe = [], Counter(), [], set()
    for topoloji in TOPOLOJIHA:
        masir = os.path.join(a.natije, topoloji + ".jsonl")
        if not os.path.exists(masir):
            continue
        dade = json.load(open(os.path.join(a.vorudi, topoloji + ".json")))
        nemune, shomar = nemune_az(dade), Counter()
        radifha = [json.loads(x) for x in open(masir)]
        gamha = {(r["t"], r["shomare"]): r for r in radifha if r["noe"] == "gam"}
        u = {int(d) for d, v in dade["barname"]["artegha"].items() if v == 0}
        z = {int(x) for x, v in dade["barname"]["sanjagh"].items() if v == 0}
        y = {f.shenase: [i for i in range(len(f.masirha)) if dade["barname"]["nasb"][f"{f.shenase},{i}"][0]] for f in nemune.jaryanha}
        for w in dade["panjereha"]:
            shomar["panjere"] += 1
            for shomare, g in enumerate(w["gamha"]):
                noe, e = g["gam"][0], g["gam"][1]
                if noe == "y":
                    y[e] = g["gam"][2]
                else:
                    (u if noe == "u" else z).add(e)
                r = gamha.get((w["t"], shomare))
                if r is None:
                    continue
                siasat = vaziat(nemune, u, z, y, set(g["motaahed"]))
                shomar["gam"] += 1
                shomar["gam_" + noe] += 1
                sanjesh(nemune, siasat, ADI, r["adi"], shomar, "adi")
                if g["hamle"]:
                    sanjesh(nemune, siasat, senario(g["hamle"]["senario"]), r["hamle"], shomar, "hamle")
                if noe != "y":
                    zamanha.append(r["zaman"])
        for r in radifha:
            if r["noe"] == "ghalat":
                g = dade["ghalat"][r["shomare"]]
                b = g["barname"]
                siasat = vaziat(nemune, {int(d) for d, v in b["artegha"].items() if v == 0}, {int(x) for x, v in b["sanjagh"].items() if v == 0},
                                {f.shenase: [i for i in range(len(f.masirha)) if b["nasb"][f"{f.shenase},{i}"][0]] for f in nemune.jaryanha},
                                {int(f) for f, v in b["taahod"].items() if v[0]})
                afsha = sanjesh(nemune, siasat, senario(g["senario"]), r["hamle"], shomar, "ghalat")
                shomar["ghalat_movafagh"] += g["jaryan"] in afsha
            if r["noe"] == "amar":
                noskhe.add((r["openssl"], r["python"]))
                for k in ("tekrar", "bi_aramesh", "miyani_gerefte", "esp"):
                    shomar[k] += r.get(k, 0)
        khat.append(f"{topoloji} seed {dade['bazr']}: " + ", ".join(f"{k} {v}" for k, v in sorted(shomar.items())))
        kol.update(shomar)
        kol["shabake"] += 1
    zamanha.sort()
    khat.append("all: " + ", ".join(f"{k} {v}" for k, v in sorted(kol.items())))
    khat.append(f"time per upgrade or pin in seconds: median {zamanha[len(zamanha) // 2]:.3f}, longest {zamanha[-1]:.3f}")
    khat.append(f"versions: {sorted(noskhe)}")
    open(a.khoruji + ".txt", "w").write("\n".join(khat) + "\n")
    json.dump({**kol, "zaman_miane": zamanha[len(zamanha) // 2], "zaman_bishine": zamanha[-1]}, open(a.khoruji + ".json", "w"), indent=1)
    print("\n".join(khat))


if __name__ == "__main__":
    main()
