from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)
sys.path.insert(0, RISHE)

from payeh_istaa import TOPOLOJIHA

NATAYEJ = os.path.join(RISHE, "natayej")
KHORUJI = os.path.join(NATAYEJ, "gozar.jsonl")
TEKRAR = 3


def sanjesh(jadid, gozar, siasat, tasadofi):
    from drsynth.gozar import (BARDASHT, SANJAGH, TARTIBHAYE_GOZAR, RastiazmaGozar, jaryanhaye_jadid, pinhaye_gam, sanjagh_gam,
                               sanjagh_nakhost, taahod_mande, tartib_ghalat_gozar, vaziat_gam, vaziat_gozar)
    from drsynth.panjere import pinhaye_bohrani
    from drsynth.rastiazma import Rastiazma
    from drsynth.tarkibi import RastiazmaTarkibi

    tarkibi, bohrani, nakhost = RastiazmaTarkibi(jadid), set(pinhaye_bohrani(jadid)), sanjagh_nakhost(siasat)
    taahod, taze = taahod_mande(gozar, siasat), jaryanhaye_jadid(jadid, siasat)
    afzoode, bardashte = nakhost - gozar.sanjagh, gozar.sanjagh - nakhost
    ghadimi = {f.shenase: f for f in gozar.jaryanha}

    def bad(f, vaziat, vizhegi):
        return (tarkibi.shahed_r1 if vizhegi == "R1" else tarkibi.shahed_r2)(vaziat, f, 0) is not None

    mesalha = RastiazmaGozar(jadid, gozar).peyda(siasat, daste=10 ** 6)
    smt = set()
    for gam in (SANJAGH, BARDASHT):
        for pin in pinhaye_gam(jadid, gozar, siasat, gam):
            jaryanha, vaziat = vaziat_gam(jadid, gozar, siasat, gam, pin)
            rastiazma = Rastiazma(replace(jadid, jaryanha=list(jaryanha)))
            for v in ("R1", "R2"):
                smt |= {(gam, pin, v, sh) for m in rastiazma.porsesh(vaziat, 0, v, daste=10 ** 6) for sh in m.jaryanha
                        if (v, sh) in gozar.salem}
    assert smt == {(m.gam, m.pin, m.vizhegi, m.jaryan) for m in mesalha}
    r = {"afzoode": len(afzoode), "afzoode_bohrani": len(afzoode & bohrani), "bardashte": len(bardashte),
         "bardashte_bohrani": len(bardashte & bohrani),
         "masir": sum(f.masirha != ghadimi[f.shenase].masirha for f in taze if f.hassas),
         "naamn": len({(m.gam, m.pin) for m in mesalha}), "naamn_r1": sum(m.vizhegi == "R1" for m in mesalha),
         "naamn_r2": sum(m.vizhegi == "R2" for m in mesalha), "taahod": len(gozar.taahod), "mande": len(taahod)}
    for nam, vizhegi in TARTIBHAYE_GOZAR.items():
        jaryanha, vaziat = tartib_ghalat_gozar(jadid, gozar, siasat, nam)
        r[nam] = sum((vizhegi, f.shenase) in gozar.salem and bad(f, vaziat, vizhegi) for f in jaryanha)
    vaziatha = naghz = 0
    for _ in range(TEKRAR):
        sanjagh = set(gozar.sanjagh)
        gamha = [(SANJAGH, x) for x in tasadofi.sample(sorted(afzoode - bohrani), len(afzoode - bohrani))]
        gamha += [(SANJAGH, x) for x in sorted(afzoode & bohrani)] + [("masir", None)]
        gamha += [(BARDASHT, x) for x in sorted(bardashte & bohrani)]
        gamha += [(BARDASHT, x) for x in tasadofi.sample(sorted(bardashte - bohrani), len(bardashte - bohrani))]
        jaryanha = gozar.jaryanha
        for noe, x in gamha:
            if noe == "masir":
                jaryanha = taze
            elif noe == SANJAGH:
                sanjagh.add(x)
            else:
                sanjagh.discard(x)
            vaziat = vaziat_gozar(jadid, jaryanha, sanjagh, taahod)
            vaziatha += 1
            naghz += any((v, f.shenase) in gozar.salem and bad(f, vaziat, v) for f in jaryanha for v in ("R1", "R2"))
    r["miani"], r["miani_bad"] = vaziatha, naghz
    baste = {"pin": 0, "masir": 0, "payan": 0}
    pas_az_pin = vaziat_gozar(jadid, gozar.jaryanha, sanjagh_gam(jadid, gozar, siasat, SANJAGH, None), taahod)
    pas_az_masir = vaziat_gozar(jadid, taze, gozar.sanjagh | nakhost, taahod)
    for f in taze:
        if f.shenase in taahod and ("R1", f.shenase) not in gozar.salem:
            if not bad(ghadimi[f.shenase], pas_az_pin, "R1"):
                baste["pin"] += 1
            else:
                baste["payan" if bad(f, pas_az_masir, "R1") else "masir"] += 1
    r["baste"] = baste
    return r


def kar(topoloji, bazr):
    from drsynth import ejraye_halghe, nemune_zoo
    from drsynth.edame import TAGHIRHA, nemune_edame, taghir_tasadofi
    from drsynth.gozar import RastiazmaGozar, sakht_gozar
    from drsynth.panjere import RastiazmaPanjere
    from drsynth.sahih import ejraye_halghe_sahih
    from tashkhis_gostarde import momayezi

    nemune = nemune_zoo(topoloji, bazr=bazr)
    natije = ejraye_halghe(nemune, ba_tashkhis=False, panjere=True)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "vaziat": natije.vaziat, "taghirha": {}}
    if natije.siasat is None:
        return khoruji
    siasat, t0 = natije.siasat, 2 + bazr % 3
    khoruji["t0"] = t0
    for noe in TAGHIRHA:
        taghir = taghir_tasadofi(nemune, siasat, t0, noe, random.Random(f"{topoloji}-{bazr}-{noe}"))
        if taghir is None:
            khoruji["taghirha"][noe] = None
            continue
        jadid = nemune_edame(nemune, siasat, t0, **taghir)
        gozar = sakht_gozar(nemune, siasat, t0, jadid, taghir.get("peyvand"))
        r = {"shekaste_r1": len(gozar.taahod) - sum(v == "R1" for v, _ in gozar.salem),
             "shekaste_r2": len(gozar.jaryanha) - sum(v == "R2" for v, _ in gozar.salem)}
        for nam, g in (("sade", None), ("gozar", gozar)):
            n = ejraye_halghe(jadid, ba_tashkhis=False, panjere=True, gozar=g)
            q = {"halat": "emkan", "vaziat": n.vaziat, "tekrar": n.tekrar, "zaman": round(n.zaman_kol, 3)}
            if g is not None:
                d = ejraye_halghe_sahih(jadid, panjere=True, gozar=g)
                q.update(sahih=d["vaziat"], tekrar_gozar=n.tekrar_gozar, mesal=len(n.gozarha), zaman_gozar=round(n.zaman_gozar, 5))
            if n.siasat is None:
                n = ejraye_halghe(jadid, halat="tarmim", ba_tashkhis=False, panjere=True, gozar=g)
                q["tarmim"] = {"vaziat": n.vaziat, "zaman": round(n.zaman_kol, 3), "tekrar_gozar": n.tekrar_gozar, "mesal": len(n.gozarha)}
                if n.siasat is not None:
                    lazem = [(f, t) for f in jadid.hassasha for t in jadid.T if t >= f.mohlat]
                    q["tarmim"].update(lazem=len(lazem), rahi=sum(not n.siasat.taahod[f.shenase][t] for f, t in lazem),
                                       pas=sum(not n.siasat.taahod[f.shenase][0] for f in jadid.hassasha if f.mohlat == 0))
                q["halat"] = "tarmim"
            if n.siasat is not None:
                m = momayezi(jadid, n.siasat, q["halat"] == "tarmim")
                q["momayez_bad"] = sum(m.values()) + len(RastiazmaPanjere(jadid).peyda(n.siasat))
                q["amar"] = sanjesh(jadid, gozar, n.siasat, random.Random(f"{topoloji}-{bazr}-{noe}-gozar"))
                if g is not None:
                    q["naamn"] = len(RastiazmaGozar(jadid, gozar).peyda(n.siasat))
            r[nam] = q
        khoruji["taghirha"][noe] = r
    return khoruji


def ejra_dar_process(topoloji, bazr):
    khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr)],
                              env=dict(os.environ, PYTHONHASHSEED="0"), capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def kholase():
    r = [json.loads(x) for x in open(KHORUJI, encoding="utf8")]
    v = [x for x in r if x["vaziat"] == "verified"]
    jam, khat, hame = {"nemune": len(v)}, [], []
    for noe in ("darmaraz", "shekanande", "ghadimi", "peyvand", "panjere", "hame"):
        q = [x["taghirha"][noe] for x in v if x["taghirha"][noe]] if noe != "hame" else hame
        if noe != "hame":
            hame.extend(q)
        d = {"mored": len(q), "shekaste_r1": sum(x["shekaste_r1"] > 0 for x in q), "shekaste_r1_jaryan": sum(x["shekaste_r1"] for x in q),
             "shekaste_r2": sum(x["shekaste_r2"] > 0 for x in q)}
        for nam in ("sade", "gozar"):
            a = [x[nam]["amar"] for x in q if "amar" in x[nam]]
            s = lambda k: sum(y[k] for y in a)
            p = lambda k: sum(y[k] > 0 for y in a)
            d[nam] = {"verified": sum(x[nam]["vaziat"] == "verified" for x in q), "barname": len(a),
                      "tarmim": sum(x[nam].get("tarmim", {}).get("vaziat") == "verified" for x in q),
                      "momayez_bad": sum(x[nam].get("momayez_bad", 0) > 0 for x in q),
                      "afzoode": s("afzoode"), "afzoode_bohrani": s("afzoode_bohrani"), "bardashte": s("bardashte"),
                      "bardashte_bohrani": s("bardashte_bohrani"),
                      "ba_bohrani": sum(y["afzoode_bohrani"] + y["bardashte_bohrani"] > 0 for y in a), "masir": s("masir"),
                      "naamn": p("naamn"), "naamn_vaziat": s("naamn"), "naamn_r1": s("naamn_r1"), "naamn_r2": s("naamn_r2"),
                      "bardasht_aval": p("bardasht_aval"), "bardasht_aval_jaryan": s("bardasht_aval"),
                      "masir_aval": p("masir_aval"), "masir_aval_jaryan": s("masir_aval"),
                      "miani": s("miani"), "miani_bad": s("miani_bad"), "zaman_bishine": max(x[nam]["zaman"] for x in q),
                      "baste": {k: sum(y["baste"][k] for y in a) for k in ("pin", "masir", "payan")}}
        g = [x["gozar"] for x in q]
        d["gozar"].update(yeksan_sahih=sum(x["vaziat"] == x["sahih"] for x in g), tekrar_gozar=sum(x["tekrar_gozar"] > 0 for x in g),
                          tekrar_gozar_tarmim=sum(x.get("tarmim", {}).get("tekrar_gozar", 0) > 0 for x in g),
                          naamn_akhar=sum(x.get("naamn", 0) > 0 for x in g), zaman_gozar=max(x["zaman_gozar"] for x in g),
                          taghir=sum(x["sade"]["vaziat"] != x["gozar"]["vaziat"] for x in q),
                          taghir_rahi=sum(x["sade"].get("tarmim", {}).get("rahi") != x["gozar"].get("tarmim", {}).get("rahi") for x in q))
        jam[noe] = d
        khat.append(noe + ": " + json.dumps(d))
    json.dump(jam, open(os.path.join(NATAYEJ, "kholase_gozar.json"), "w"), indent=1)
    open(os.path.join(NATAYEJ, "kholase_gozar.txt"), "w").write(f"instances {jam['nemune']}\n" + "\n".join(khat) + "\n")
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
        shoroo = time.time()
        kelidha = [(t, b) for t in TOPOLOJIHA for b in range(1, 11)]
        with ThreadPoolExecutor(a.kargar) as ex, open(KHORUJI, "w", encoding="utf8") as f:
            for r in ex.map(lambda k: ejra_dar_process(*k), kelidha):
                f.write(json.dumps(r) + "\n")
                f.flush()
        kholase()
        print("time", round(time.time() - shoroo))
