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
MODELHA = {"pishfarz": "panjere.jsonl", "vaghei": "panjere_vaghei.jsonl"}
TARTIB_TASADOFI = 20


def gamha(nemune, siasat, t, tasadofi, ba_masir):
    from drsynth.panjere import dastgahhaye_jadid, pinhaye_bohrani, pinhaye_jadid

    bohrani = set(pinhaye_bohrani(nemune))
    dast, pinha = dastgahhaye_jadid(siasat, t), pinhaye_jadid(siasat, t)
    gam = [("u", d) for d in dast]
    tasadofi.shuffle(gam)
    for x in pinha:
        if x in bohrani and not ba_masir:
            continue
        jay = max([gam.index(("u", d)) + 1 for d in nemune.doo_sar(x) if ("u", d) in gam] or [0])
        gam.insert(tasadofi.randint(jay, len(gam)), ("z", x))
    if not ba_masir:
        return gam + [("z", x) for x in pinha if x in bohrani]
    for f in nemune.hassasha:
        if siasat.taahod[f.shenase][t - 1] and siasat.nasb_shode(f, t) != siasat.nasb_shode(f, t - 1):
            gam.insert(tasadofi.randint(0, len(gam)), ("y", f.shenase))
    return gam


def vaziathaye_miani(nemune, siasat, tarkibi, tasadofi, tekrar=3):
    from drsynth.panjere import vaziat_miani

    vaziat = naghz = 0
    for t in nemune.T[1:]:
        for _ in range(tekrar):
            u = {d for d in nemune.dastgahha if siasat.artegha[d][t - 1]}
            z = {x for x in siasat.sanjagh if siasat.sanjagh[x][t - 1]}
            for noe, e in gamha(nemune, siasat, t, tasadofi, False):
                (u if noe == "u" else z).add(e)
                miani = vaziat_miani(nemune, siasat, t - 1, t - 1, u.__contains__, z.__contains__)
                vaziat += 1
                naghz += any(tarkibi.shahed_r1(miani, f, 0) is not None or tarkibi.shahed_r2(miani, f, 0) is not None
                             for f in nemune.jaryanha)
    return vaziat, naghz


def tartibhaye_tasadofi(nemune, siasat, tarkibi, tasadofi):
    from drsynth.panjere import vaziat_miani

    jaryanha = {f.shenase: f for f in nemune.jaryanha}
    kol = bad = panjere_bad = 0
    for t in nemune.T[1:]:
        dar_in = 0
        for _ in range(TARTIB_TASADOFI):
            u = {d for d in nemune.dastgahha if siasat.artegha[d][t - 1]}
            z = {x for x in siasat.sanjagh if siasat.sanjagh[x][t - 1]}
            avaz, afsha = [], False
            for noe, e in gamha(nemune, siasat, t, tasadofi, True):
                if noe == "y":
                    avaz.append(jaryanha[e])
                else:
                    (u if noe == "u" else z).add(e)
                if avaz:
                    miani = vaziat_miani(nemune, siasat, t, t - 1, u.__contains__, z.__contains__)
                    if any(tarkibi.shahed_r1(miani, f, 0) is not None for f in avaz):
                        afsha = True
                        break
            kol += 1
            dar_in += afsha
        bad += dar_in
        panjere_bad += dar_in > 0
    return {"tartib": kol, "afsha": bad, "panjere": panjere_bad}


def kar(model, topoloji, bazr):
    from drsynth import ejraye_halghe, nemune_zoo
    from drsynth.madel import barresi_ghiud
    from drsynth.panjere import (TARTIBHA, RastiazmaPanjere, dastgahhaye_jadid, ghate_khamooshi, pinhaye_bohrani,
                                 pinhaye_jadid, tartib_ghalat, vaziat_pin)
    from drsynth.payeha import PAYEHA, PAYEHA_EZAFE
    from drsynth.rastiazma import Rastiazma
    from drsynth.sahih import ejraye_halghe_sahih
    from drsynth.shabake import nemune_vaghei
    from drsynth.tarkibi import RastiazmaTarkibi
    from tashkhis_gostarde import momayezi

    shoroo = time.time()
    nemune = (nemune_zoo if model == "pishfarz" else nemune_vaghei)(topoloji, bazr=bazr)
    sade = ejraye_halghe(nemune, ba_tashkhis=False)
    natije = ejraye_halghe(nemune, ba_tashkhis=False, panjere=True)
    dovom = ejraye_halghe_sahih(nemune, panjere=True)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "model": model, "N": nemune.tedad_svich,
               "sade": {"vaziat": sade.vaziat, "tekrar": sade.tekrar, "zaman": round(sade.zaman_kol, 3)},
               "panjere": {"vaziat": natije.vaziat, "tekrar": natije.tekrar, "tekrar_panjere": natije.tekrar_panjere,
                           "mesal": len(natije.panjereha), "zaman": round(natije.zaman_kol, 3),
                           "zaman_rasti": round(natije.zaman_panjere, 4), "vaziat_barresi": natije.vaziat_panjere},
               "sahih": {"vaziat": dovom["vaziat"], "zaman": round(dovom["zaman"], 3)}}
    tarkibi, rastiazma, rasti_p = RastiazmaTarkibi(nemune), Rastiazma(nemune), RastiazmaPanjere(nemune)
    bohrani = set(pinhaye_bohrani(nemune))

    def naamn(siasat):
        return {(m.t, m.pin) for m in rasti_p.peyda(siasat)}

    if natije.siasat is not None:
        a = {"panjere": len(nemune.T) - 1}
        for nam, siasat in (("sade", sade.siasat), ("jadid", natije.siasat)):
            jofts = [(t, x) for t in nemune.T[1:] for x in pinhaye_jadid(siasat, t) if x in bohrani]
            bad = naamn(siasat)
            smt = {(t, x) for t, x in jofts if any(rastiazma.porsesh(vaziat_pin(nemune, siasat, t, x), 0, v)
                                                   for v in ("R1", "R2"))}
            assert smt == bad
            a[nam] = {"pin_bohrani": len(jofts), "panjere_bohrani": len({t for t, _ in jofts}),
                      "naamn": len(bad), "panjere_naamn": len({t for t, _ in bad})}
        siasat, tasadofi = natije.siasat, random.Random(f"{topoloji}-{bazr}")
        a["momayez"] = momayezi(nemune, siasat, False)
        a["miani"] = vaziathaye_miani(nemune, siasat, tarkibi, tasadofi)
        for nam in TARTIBHA:
            jam = [0, 0, 0]
            for t in nemune.T[1:]:
                ghalat = tartib_ghalat(nemune, siasat, t, nam)
                r1 = sum(tarkibi.shahed_r1(ghalat, f, 0) is not None for f in nemune.jaryanha)
                r2 = sum(tarkibi.shahed_r2(ghalat, f, 0) is not None for f in nemune.jaryanha)
                jam = [jam[0] + (r1 > 0), jam[1] + r1, jam[2] + r2]
            a[nam] = {"panjere": jam[0], "jaryan": jam[1], "r2": jam[2]}
        a["tasadofi"] = tartibhaye_tasadofi(nemune, siasat, tarkibi, tasadofi)
        kh = [0, 0, 0, 0, 0]
        for t in nemune.T[1:]:
            for d in dastgahhaye_jadid(siasat, t):
                if d >= nemune.tedad_svich:
                    continue
                g, n = ghate_khamooshi(nemune, siasat, t, d)
                obur = sum(d not in (f.mabda, f.maghsad) for f in nemune.jaryanha)
                kh = [kh[0] + 1, kh[1] + (g > 0), kh[2] + g, kh[3] + n, kh[4] + obur]
        a["khamooshi"] = {"svich": kh[0], "ba_ghat": kh[1], "ghat": kh[2], "nagozir": kh[3], "joft": kh[4]}
        khoruji["amar"] = a
    tabeha = {**PAYEHA, **PAYEHA_EZAFE}
    for nam in ("PIN", "GATE", "GREEDY"):
        siasat = tabeha[nam](nemune)
        m = tarkibi.momayezi(siasat)
        dorost = not m["r1"] and not m["r2"] and not barresi_ghiud(nemune, siasat)
        bad = naamn(siasat) if dorost else set()
        khoruji[nam] = {"dorost": dorost, "naamn": len(bad), "panjere_naamn": len({t for t, _ in bad})}
    khoruji["zaman_divar"] = round(time.time() - shoroo, 1)
    return khoruji


def ejra_dar_process(model, topoloji, bazr):
    khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kar", model, topoloji, str(bazr)],
                              env=dict(os.environ, PYTHONHASHSEED="0"), capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def kholase():
    khat, jam = [], {}
    for model, nam_file in MODELHA.items():
        masir = os.path.join(NATAYEJ, nam_file)
        if not os.path.exists(masir):
            continue
        r = [json.loads(x) for x in open(masir, encoding="utf8")]
        v = [x for x in r if x["panjere"]["vaziat"] == "verified"]
        s = lambda *k: sum(_dar(x["amar"], k) for x in v)
        d = {"nemune": len(r), "shodani": len(v), "yeksan_sade": sum(x["panjere"]["vaziat"] == x["sade"]["vaziat"] for x in r),
             "yeksan_sahih": sum(x["panjere"]["vaziat"] == x["sahih"]["vaziat"] for x in r),
             "panjere": s("panjere"), "taghir": sum(x["panjere"]["mesal"] > 0 for x in v),
             "tekrar_ezafe": max(x["panjere"]["tekrar_panjere"] for x in v),
             "zaman_miangin": sum(x["panjere"]["zaman"] for x in r) / len(r), "zaman_bishine": max(x["panjere"]["zaman"] for x in r),
             "zaman_sade": sum(x["sade"]["zaman"] for x in r) / len(r),
             "zaman_rasti_bishine": max(x["panjere"]["zaman_rasti"] for x in r),
             "momayez_bad": sum(any(x["amar"]["momayez"].values()) for x in v),
             "miani": sum(x["amar"]["miani"][0] for x in v), "miani_bad": sum(x["amar"]["miani"][1] for x in v)}
        for q in ("sade", "jadid"):
            d[q] = {k: s(q, k) for k in ("pin_bohrani", "panjere_bohrani", "naamn", "panjere_naamn")}
        for q in ("masir_ghabl_pin", "masir_ghabl_artegha"):
            d[q] = {k: s(q, k) for k in ("panjere", "jaryan", "r2")}
            d[q]["nemune"] = sum(x["amar"][q]["panjere"] > 0 for x in v)
        d["tasadofi"] = {k: s("tasadofi", k) for k in ("tartib", "afsha", "panjere")}
        d["tasadofi"]["nemune"] = sum(x["amar"]["tasadofi"]["panjere"] > 0 for x in v)
        d["khamooshi"] = {k: s("khamooshi", k) for k in ("svich", "ba_ghat", "ghat", "nagozir", "joft")}
        for q in ("PIN", "GATE", "GREEDY"):
            d[q] = {"dorost": sum(x[q]["dorost"] for x in r), "ba_naamn": sum(x[q]["naamn"] > 0 for x in r),
                    "panjere_naamn": sum(x[q]["panjere_naamn"] for x in r)}
        jam[model] = d
        khat.append(model + ": " + json.dumps(d))
    json.dump(jam, open(os.path.join(NATAYEJ, "kholase_panjere.json"), "w"), indent=1)
    open(os.path.join(NATAYEJ, "kholase_panjere.txt"), "w").write("\n".join(khat) + "\n")
    print("\n".join(khat))


def _dar(x, kelidha):
    for k in kelidha:
        x = x[k]
    return x


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--kar", nargs=3)
    p.add_argument("--model", choices=list(MODELHA), default="pishfarz")
    p.add_argument("--kargar", type=int, default=2)
    p.add_argument("--kholase", action="store_true")
    a = p.parse_args()
    if a.kar:
        print(json.dumps(kar(a.kar[0], a.kar[1], int(a.kar[2]))))
    elif a.kholase:
        kholase()
    else:
        kelidha = [(a.model, t, b) for t in TOPOLOJIHA for b in range(1, 11)]
        with ThreadPoolExecutor(a.kargar) as ex, open(os.path.join(NATAYEJ, MODELHA[a.model]), "w", encoding="utf8") as f:
            for r in ex.map(lambda k: ejra_dar_process(*k), kelidha):
                f.write(json.dumps(r) + "\n")
                f.flush()
        kholase()
