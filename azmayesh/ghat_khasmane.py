from __future__ import annotations

import argparse
import json
import math
import os
import random
import statistics
import sys
import time

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)

from drsynth.madel import MAHALLI, Senario, barresi_ghiud, dar_khasmane, marja_natije_jaryan
from drsynth.payeha import PAYEHA, fehrest_khasmane, shomaresh_khasmane
from drsynth.sahih import ejraye_halghe_sahih
from drsynth.shabake import nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi, barkhord

NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]
BAZRHA = [1, 2, 3]
SAGHF_SHOMARESH = 20000


def vabastegi(nemune, masir):
    kanalha = set(masir)
    for l in masir:
        if nemune.tozi_kelid[l] != MAHALLI:
            a, b = nemune.peyvandha[l]
            kanalha.add(nemune.kanal_kontrol(a))
            kanalha.add(nemune.kanal_kontrol(b))
    return kanalha


def sanjagh_dar(siasat, x, t):
    radif = siasat.sanjagh.get(x)
    return bool(radif[t]) if radif is not None else False


def senario_ghat(nemune, siasat, f, t):
    koshte = set()
    majmooeha = []
    for i in siasat.nasb_shode(f, t):
        masir = f.masirha[i]
        kanalha = vabastegi(nemune, masir)
        rayegan = sorted(x for x in kanalha if x in nemune.darmaraz)
        if rayegan:
            koshte.add(rayegan[0])
            continue
        namzad = {("F", l) for l in masir}
        namzad |= {("H", x) for x in kanalha
                   if x in nemune.shekanande and x in nemune.damane_dastdad and sanjagh_dar(siasat, x, t)}
        majmooeha.append(namzad)
    entekhab = barkhord(majmooeha, nemune.k)
    if entekhab is None:
        return None
    return Senario(frozenset(e for noe, e in entekhab if noe == "F"),
                   frozenset(e for noe, e in entekhab if noe == "H"), frozenset(koshte))


def jofthaye_motahed(nemune, siasat):
    return [(f, t) for f in nemune.hassasha for t in nemune.T if siasat.taahod[f.shenase][t]]


def shomar_ghat(nemune, siasat):
    ghat = 0
    joftha = jofthaye_motahed(nemune, siasat)
    for f, t in joftha:
        senario = senario_ghat(nemune, siasat, f, t)
        if senario is None:
            continue
        if not dar_khasmane(nemune, senario):
            raise RuntimeError(f"senario namojaz {nemune.nam} f{f.shenase}@{t}")
        resid, _, _ = marja_natije_jaryan(nemune, siasat, f, t, senario)
        if resid:
            raise RuntimeError(f"senario ghat nemikonad {nemune.nam} f{f.shenase}@{t}")
        ghat += 1
    return ghat, len(joftha)


def shomar_ghat_kamel(nemune, siasat):
    joftha = jofthaye_motahed(nemune, siasat)
    ghat = set()
    for senario in fehrest_khasmane(nemune):
        if not dar_khasmane(nemune, senario):
            continue
        for f, t in joftha:
            if (f.shenase, t) in ghat:
                continue
            resid, _, _ = marja_natije_jaryan(nemune, siasat, f, t, senario)
            if not resid:
                ghat.add((f.shenase, t))
    return len(ghat)


def kar(topoloji, bazr):
    nemune = nemune_zoo(topoloji, bazr=bazr)
    khoruji = {"topoloji": topoloji, "bazr": bazr}
    sahih = ejraye_halghe_sahih(nemune, mohlat_zamani=600.0)
    khoruji["vaziat"] = sahih["vaziat"]
    siasatha = {}
    if sahih["vaziat"] == "verified":
        siasat = sahih["siasat"]
        if barresi_ghiud(nemune, siasat):
            raise RuntimeError(f"ghiud {topoloji} {bazr}")
        if RastiazmaTarkibi(nemune).peyda(siasat):
            raise RuntimeError(f"naghz {topoloji} {bazr}")
        siasatha["DRSynth"] = siasat
    for nam, tabe in PAYEHA.items():
        siasatha[nam] = tabe(nemune)
    kamel = math.log10(max(1, shomaresh_khasmane(nemune))) <= math.log10(SAGHF_SHOMARESH)
    for nam, siasat in siasatha.items():
        ghat, kol = shomar_ghat(nemune, siasat)
        khoruji[nam] = {"ghat": ghat, "kol": kol, "khata_ghid": len(barresi_ghiud(nemune, siasat))}
        if kamel:
            khoruji[nam]["ghat_kamel"] = shomar_ghat_kamel(nemune, siasat)
    return khoruji


def kholase(sabtha):
    khat = []
    mojaz = [r for r in sabtha if r["vaziat"] == "verified"]
    khat.append(f"nemune {len(sabtha)} mojaz {len(mojaz)}")
    for nam in ["DRSynth"] + list(PAYEHA):
        ghat = sum(r[nam]["ghat"] for r in mojaz)
        kol = sum(r[nam]["kol"] for r in mojaz)
        khata = sum(r[nam]["khata_ghid"] for r in mojaz)
        khat.append(f"{nam} ghat {ghat} az {kol} = {100.0 * ghat / max(1, kol):.1f} darsad, khata_ghid {khata}")
    barresi = [(r, nam) for r in sabtha for nam in ["DRSynth"] + list(PAYEHA) if nam in r and "ghat_kamel" in r[nam]]
    hamkhan = sum(1 for r, nam in barresi if r[nam]["ghat_kamel"] == r[nam]["ghat"])
    khat.append(f"barresi kamel {hamkhan} az {len(barresi)} hamkhan")
    asli = [json.loads(line) for line in open(os.path.join(NATAYEJ, "asli.jsonl"))]
    masir = [r["masirha"] / r["jaryan"] for r in asli]
    tul = [r["tul_masir"] for r in asli]
    khat.append(f"masir_har_jaryan miangin {statistics.mean(masir):.2f} kamine {min(masir):.2f} bishine {max(masir):.2f}")
    khat.append(f"tul_masir miangin {statistics.mean(tul):.2f} kamine {min(tul):.2f} bishine {max(tul):.2f}")
    narasa = [r for r in asli if r["drsynth"]["vaziat"] == "infeasible"]
    tarmim = sum(1 for r in narasa if (r.get("tarmim") or {}).get("vaziat") == "verified")
    khat.append(f"narasa {len(narasa)} tarmim_mojaz {tarmim}")
    for nam in PAYEHA:
        khat.append(f"{nam} khata_ghid asli {sum(r[nam]['khata_ghid'] for r in asli)}")
    return "\n".join(khat) + "\n"


def etebar():
    sys.path.insert(0, os.path.join(RISHE, "tests"))
    from test_etebar import nemune_kuchak, siasat_tasadofi
    tasadofi = random.Random(7)
    hamkhan = kol = jofthaye_ghat = 0
    for bazr in range(1, 51):
        nemune = nemune_kuchak(bazr)
        siasatha = [tabe(nemune) for tabe in PAYEHA.values()]
        natije = ejraye_halghe_sahih(nemune)
        if natije["vaziat"] == "verified":
            siasatha.append(natije["siasat"])
        siasatha += [siasat_tasadofi(nemune, tasadofi) for _ in range(5)]
        for siasat in siasatha:
            ghat, _ = shomar_ghat(nemune, siasat)
            kol += 1
            jofthaye_ghat += ghat
            hamkhan += int(ghat == shomar_ghat_kamel(nemune, siasat))
    matn = f"etebar nemune 50 siasat {kol} hamkhan {hamkhan} joft_ghat {jofthaye_ghat}\n"
    open(os.path.join(NATAYEJ, "ghat_etebar.txt"), "w").write(matn)
    print(matn)


def asli_ejra():
    parser = argparse.ArgumentParser()
    parser.add_argument("--khoruji", default=os.path.join(NATAYEJ, "ghat_khasmane.jsonl"))
    parser.add_argument("--etebar", action="store_true")
    vorudiha = parser.parse_args()
    if vorudiha.etebar:
        etebar()
        return
    sabtha = []
    shoroo = time.time()
    with open(vorudiha.khoruji, "w") as parvande:
        for topoloji in TOPOLOJIHA:
            for bazr in BAZRHA:
                r = kar(topoloji, bazr)
                sabtha.append(r)
                parvande.write(json.dumps(r) + "\n")
                parvande.flush()
                print(json.dumps({"topoloji": topoloji, "bazr": bazr, "vaziat": r["vaziat"],
                                  "zaman": round(time.time() - shoroo, 1)}), flush=True)
    matn = kholase(sabtha)
    open(os.path.join(NATAYEJ, "kholase_ghat.txt"), "w").write(matn)
    print(matn)


if __name__ == "__main__":
    asli_ejra()
