from __future__ import annotations

import argparse
import json
import os
import random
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
KHORUJI = os.path.join(NATAYEJ, "edame.jsonl")


def kar(topoloji, bazr):
    from drsynth import ejraye_halghe, nemune_zoo
    from drsynth.edame import TAGHIRHA, edame_ghadim, nemune_edame, taghir_tasadofi
    from drsynth.madel import barresi_ghiud
    from drsynth.panjere import RastiazmaPanjere
    from drsynth.sahih import ejraye_halghe_sahih
    from drsynth.tarkibi import RastiazmaTarkibi
    from tashkhis_gostarde import momayezi

    nemune = nemune_zoo(topoloji, bazr=bazr)
    natije = ejraye_halghe(nemune, ba_tashkhis=False, panjere=True)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "vaziat": natije.vaziat, "taghirha": {}}
    if natije.siasat is None:
        return khoruji
    siasat, t0 = natije.siasat, 2 + bazr % 3
    khoruji["t0"] = t0
    khoruji["sanjagh"] = sum(radif[t0] for radif in siasat.sanjagh.values())
    khoruji["motaahed"] = sum(siasat.taahod[f.shenase][t0] for f in nemune.hassasha)
    for noe in TAGHIRHA:
        taghir = taghir_tasadofi(nemune, siasat, t0, noe, random.Random(f"{topoloji}-{bazr}-{noe}"))
        if taghir is None:
            khoruji["taghirha"][noe] = None
            continue
        jadid = nemune_edame(nemune, siasat, t0, **taghir)
        ghadim = edame_ghadim(nemune, siasat, t0, jadid)
        m = RastiazmaTarkibi(jadid).momayezi(ghadim)
        fori = {sh for sh, t in m["r1"] if t == 0}
        r = {"ghadim_r1": len(m["r1"]), "ghadim_r2": len(m["r2"]), "ghadim_ghid": len(barresi_ghiud(jadid, ghadim)),
             "fori_r1": len(fori), "fori_r2": len({sh for sh, t in m["r2"] if t == 0}), "fazha": jadid.marahel}
        n = ejraye_halghe(jadid, ba_tashkhis=False, panjere=True)
        d = ejraye_halghe_sahih(jadid, panjere=True)
        r.update(vaziat=n.vaziat, tekrar=n.tekrar, zaman=round(n.zaman_kol, 3), sahih=d["vaziat"], zaman_sahih=round(d["zaman"], 3))
        if n.siasat is not None:
            r["momayez"] = momayezi(jadid, n.siasat, False)
            r["panjere_naamn"] = len(RastiazmaPanjere(jadid).peyda(n.siasat))
        else:
            a = ejraye_halghe(jadid, panjere=True)
            r["hasteh"] = [list(map(str, x)) for x in a.hasteh] if a.hasteh else None
            r["zaman_hasteh"] = round(a.zaman_kol, 3)
            t = ejraye_halghe(jadid, halat="tarmim", ba_tashkhis=False, panjere=True)
            r["tarmim"] = {"vaziat": t.vaziat, "zaman": round(t.zaman_kol, 3)}
            if t.siasat is not None:
                lazem = [(f, q) for f in jadid.hassasha for q in jadid.T if q >= f.mohlat]
                rahi = [(f, q) for f, q in lazem if not t.siasat.taahod[f.shenase][q]]
                r["tarmim"].update(lazem=len(lazem), rahi=len(rahi), jaryan=len({f.shenase for f, _ in rahi}),
                                   pas=len({f.shenase for f, _ in rahi if f.mohlat == 0}),
                                   momayez=momayezi(jadid, t.siasat, True), panjere_naamn=len(RastiazmaPanjere(jadid).peyda(t.siasat)))
        khoruji["taghirha"][noe] = r
    return khoruji


def ejra_dar_process(topoloji, bazr):
    khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr)],
                              env=dict(os.environ, PYTHONHASHSEED="0"), capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def kholase():
    r = [json.loads(x) for x in open(KHORUJI, encoding="utf8")]
    v = [x for x in r if x["vaziat"] == "verified"]
    jam, khat = {"nemune": len(v), "sanjagh": sum(x["sanjagh"] for x in v), "motaahed": sum(x["motaahed"] for x in v)}, []
    hame = []
    for noe in ("darmaraz", "shekanande", "ghadimi", "peyvand", "panjere", "hame"):
        q = [x["taghirha"][noe] for x in v if x["taghirha"][noe]] if noe != "hame" else hame
        if noe != "hame":
            hame.extend(q)
        ok, na = [x for x in q if x["vaziat"] == "verified"], [x for x in q if x["vaziat"] != "verified"]
        tar = [x["tarmim"] for x in na if x["tarmim"]["vaziat"] == "verified"]
        zamanha = sorted(x["zaman"] for x in q)
        d = {"mored": len(q), "ghadim_salem": sum(not x["ghadim_r1"] and not x["ghadim_r2"] and not x["ghadim_ghid"] for x in q),
             "ghadim_r1": sum(x["ghadim_r1"] > 0 for x in q), "ghadim_r2": sum(x["ghadim_r2"] > 0 for x in q),
             "fori": sum(x["fori_r1"] > 0 for x in q), "fori_jaryan": sum(x["fori_r1"] for x in q),
             "verified": len(ok), "infeasible": len(na), "yeksan_sahih": sum(x["vaziat"] == x["sahih"] for x in q),
             "momayez_bad": sum(any(x["momayez"].values()) or x["panjere_naamn"] > 0 for x in ok),
             "zaman_miangin": sum(zamanha) / len(zamanha), "zaman_miane": zamanha[len(zamanha) // 2], "zaman_bishine": zamanha[-1],
             "tekrar_bishine": max(x["tekrar"] for x in q),
             "hasteh": sum(bool(x["hasteh"]) for x in na), "tarmim": len(tar),
             "tarmim_bad": sum(any(x["momayez"].values()) or x["panjere_naamn"] > 0 for x in tar),
             "tarmim_rahi": sum(x["rahi"] for x in tar), "tarmim_lazem": sum(x["lazem"] for x in tar),
             "tarmim_jaryan": sum(x["jaryan"] for x in tar), "tarmim_pas": sum(x["pas"] for x in tar),
             "tarmim_zaman_bishine": max([x["tarmim"]["zaman"] for x in na], default=0.0)}
        jam[noe] = d
        khat.append(noe + ": " + json.dumps(d))
    json.dump(jam, open(os.path.join(NATAYEJ, "kholase_edame.json"), "w"), indent=1)
    open(os.path.join(NATAYEJ, "kholase_edame.txt"), "w").write(
        f"instances {jam['nemune']}, pins in place {jam['sanjagh']}, committed flows {jam['motaahed']}\n" + "\n".join(khat) + "\n")
    print("\n".join(khat))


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
        kholase()
