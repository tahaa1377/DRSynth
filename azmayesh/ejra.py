from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import os
import random
import sys
import time
import traceback

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, os.path.join(RISHE, "tests"))

from drsynth.halghe import ejraye_halghe
from drsynth.madel import KONTROLER, Siasat, barresi_ghiud
from drsynth.payeha import PAYEHA, ejraye_surdar, ejraye_yekparche, fehrest_khasmane, shomaresh_khasmane
from drsynth.rastiazma import Rastiazma, barresi_kamel
from drsynth.sazande import jofthaye_mahfuz, mortabet
from drsynth.shabake import bazsazi_tahdid, nemune_masnooi, nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi

NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]
BAZRHA = [1, 2, 3]
MOHLAT = 600
TOPOLOJIHA_HAZF = ["AttMpls", "Geant2012", "Surfnet", "Dfn", "Colt", "Deltacom"]
TOPOLOJIHA_BUDJE = ["AttMpls", "Geant2012", "Surfnet", "Dfn"]
HASSASIATHA = {
    "darmaraz": (0.0, 0.15, 0.3, 0.45, 0.6),
    "kelid": (0.0, 0.15, 0.3, 0.45, 0.6),
    "shekanande": (0.0, 0.075, 0.15, 0.225, 0.3),
}


def amar_siasat(nemune, siasat):
    T = nemune.T
    har_marhale = [sum(1 for d in nemune.dastgahha if siasat.artegha[d][t] and (t == 0 or not siasat.artegha[d][t - 1]))
                   for t in T]
    sanjagh_payan = sum(1 for x, radif in siasat.sanjagh.items() if radif[-1])
    sanjagh_kol = sum(sum(radif) for radif in siasat.sanjagh.values())
    nasbha = [len(siasat.nasb_shode(f, t)) for f in nemune.hassasha for t in T if siasat.taahod[f.shenase][t]]
    return {"artegha_har_marhale": har_marhale, "sanjagh_payan": sanjagh_payan, "sanjagh_kol": sanjagh_kol,
            "miangin_nasb": (sum(nasbha) / len(nasbha)) if nasbha else 0.0,
            "joft_mahfuz": jofthaye_mahfuz(nemune, siasat)}


def amar_nemune(nemune):
    m = nemune.tedad_peyvand
    kontroleri = [l for l in range(m) if nemune.tozi_kelid[l] == KONTROLER]
    bein = sum(1 for l in kontroleri
               if nemune.kontroler_svich[nemune.peyvandha[l][0]] != nemune.kontroler_svich[nemune.peyvandha[l][1]])
    return {"N": nemune.tedad_svich, "L": m, "C": nemune.tedad_kontroler,
            "jaryan": len(nemune.jaryanha), "hassas": len(nemune.hassasha), "darmaraz": len(nemune.darmaraz),
            "darmaraz_peyvand": sum(1 for x in nemune.darmaraz if x < m),
            "shekanande": len(nemune.shekanande), "ghadimi": len(nemune.ghadimi),
            "peyvand_kontroler": len(kontroleri), "peyvand_bein": bein,
            "mokhtasat_kamel": len(nemune.etelaat.get("mokhtasat", {})) >= nemune.tedad_svich,
            "marahel": nemune.marahel, "budje": nemune.budje[1], "masirha": sum(len(f.masirha) for f in nemune.jaryanha),
            "tul_masir": round(sum(len(p) for f in nemune.jaryanha for p in f.masirha)
                               / max(1, sum(len(f.masirha) for f in nemune.jaryanha)), 2),
            "log10_senario": round(math.log10(max(1, shomaresh_khasmane(nemune))), 2)}


def momayezi_dogane(nemune, siasat):
    shoroo = time.time()
    a = Rastiazma(nemune).momayezi_sari(siasat)
    zaman_a = time.time() - shoroo
    shoroo = time.time()
    b = RastiazmaTarkibi(nemune).momayezi(siasat)
    zaman_b = time.time() - shoroo
    amar = {"momayez_r1": len(a["r1"]), "momayez_r2": len(a["r2"]),
            "tarkibi_r1": len(b["r1"]), "tarkibi_r2": len(b["r2"]),
            "tavafogh": set(a["r1"]) == set(b["r1"]) and set(a["r2"]) == set(b["r2"]),
            "zaman_momayez_smt": round(zaman_a, 3), "zaman_momayez_tarkibi": round(zaman_b, 3)}
    return a, amar


def taahod_avval(nemune, siasat):
    khoruji = []
    for f in nemune.hassasha:
        avval = next((t for t in nemune.T if siasat.taahod[f.shenase][t]), None)
        khoruji.append([f.mohlat, avval])
    return khoruji


def hefazat_zemni(nemune, siasat):
    T = nemune.T
    hame = Siasat(siasat.artegha, siasat.sanjagh, siasat.nasb,
                  {f.shenase: [f.hassas] * len(T) for f in nemune.jaryanha}, "zemni")
    rastiazma = RastiazmaTarkibi(nemune)
    khoruji = []
    for f in nemune.hassasha:
        avval = len(T)
        for t in reversed(T):
            if rastiazma.shahed_r1(hame, f, t) is not None:
                break
            avval = t
        khoruji.append([f.mohlat, avval])
    return khoruji


def sabt_halghe(nemune, **tanzim):
    tanzim.setdefault("rastigar", "tarkibi")
    natije = ejraye_halghe(nemune, mohlat_zamani=tanzim.pop("mohlat_zamani", MOHLAT), **tanzim)
    sabt = {"vaziat": natije.vaziat, "tekrar": natije.tekrar, "senario": natije.tedad_senario,
            "zaman_kol": round(natije.zaman_kol, 3), "zaman_sakht": round(natije.zaman_sakht, 3),
            "zaman_rasti": round(natije.zaman_rasti, 3), "zaman_ramz": round(natije.zaman_ramz, 3),
            "zaman_tashkhis": round(natije.zaman_tashkhis, 3), "ghid": natije.tedad_ghid,
            "tarikhche": natije.tarikhche,
            "hasteh": [list(map(str, k)) for k in natije.hasteh] if natije.hasteh else None}
    if natije.siasat is not None:
        sabt["siasat"] = amar_siasat(nemune, natije.siasat)
        sabt["khata_ghid"] = len(barresi_ghiud(nemune, natije.siasat))
        _, amar = momayezi_dogane(nemune, natije.siasat)
        sabt.update(amar)
    return sabt, natije


def kar_asli(topoloji, bazr):
    nemune = nemune_zoo(topoloji, bazr=bazr)
    khoruji = {"topoloji": topoloji, "bazr": bazr, **amar_nemune(nemune)}
    sabt, _ = sabt_halghe(nemune)
    khoruji["drsynth"] = sabt
    khoruji["joft_taahod"] = sum(1 for f in nemune.hassasha for t in nemune.T if t >= f.mohlat)
    khoruji["joft_kol"] = len(nemune.jaryanha) * len(nemune.T)
    if sabt["vaziat"] == "infeasible":
        tarmim, natije = sabt_halghe(nemune, halat="tarmim", ba_tashkhis=False)
        khoruji["tarmim"] = {k: tarmim.get(k) for k in ("vaziat", "zaman_kol", "tekrar", "senario",
                                                        "momayez_r1", "momayez_r2", "tarkibi_r1", "tarkibi_r2")}
        if natije.siasat is not None:
            khoruji["tarmim"]["joft"] = jofthaye_mahfuz(nemune, natije.siasat)
            khoruji["tarmim"]["taahod"] = taahod_avval(nemune, natije.siasat)
            khoruji["tarmim"]["khata_ghid"] = sum(1 for kh in barresi_ghiud(nemune, natije.siasat)
                                                  if not kh.startswith("mohlat"))
    rastiazma = Rastiazma(nemune)
    for nam, tabe in PAYEHA.items():
        shoroo = time.time()
        siasat = tabe(nemune)
        momayez, amar = momayezi_dogane(nemune, siasat)
        bordar = {"istaa": 0, "aghabneshini": 0, "jaygozini": 0, "tozi_kelid": 0}
        for (sh, t) in momayez["r1"]:
            dastebandi = rastiazma.dastebandi(siasat, sh, t)
            for k in bordar:
                bordar[k] += int(dastebandi[k])
        khoruji[nam] = {"r1": len(momayez["r1"]), "r2": len(momayez["r2"]), "bordar": bordar,
                        "r2_hassas": sum(1 for (sh, t) in momayez["r2"] if nemune.jaryanha[sh].hassas),
                        "khata_ghid": len(barresi_ghiud(nemune, siasat)), "zaman": round(time.time() - shoroo, 2),
                        **amar}
    return khoruji


def kar_surdar_zoo(topoloji, bazr):
    nemune = nemune_zoo(topoloji, bazr=bazr)
    surdar = ejraye_surdar(nemune, mohlat=MOHLAT)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "N": nemune.tedad_svich,
               "surdar": {"vaziat": surdar["vaziat"], "zaman": round(surdar["zaman"], 3),
                          "zaman_ramz": round(surdar["zaman_ramz"], 3)}}
    if surdar["siasat"] is not None:
        _, amar = momayezi_dogane(nemune, surdar["siasat"])
        khoruji["surdar"].update(amar)
        khoruji["surdar"]["khata_ghid"] = len(barresi_ghiud(nemune, surdar["siasat"]))
    return khoruji


def kar_hallalha(topoloji, bazr, noe):
    nemune = nemune_zoo(topoloji, bazr=bazr) if noe == "zoo" else nemune_masnooi(topoloji, bazr=bazr)
    khoruji = {"topoloji": nemune.nam, "bazr": bazr, **amar_nemune(nemune)}
    sabt, _ = sabt_halghe(nemune, ba_tashkhis=False)
    khoruji["drsynth"] = {k: sabt[k] for k in ("vaziat", "zaman_kol", "tekrar", "senario")}
    surdar = ejraye_surdar(nemune, mohlat=MOHLAT)
    khoruji["surdar"] = {"vaziat": surdar["vaziat"], "zaman": round(surdar["zaman"], 3),
                         "zaman_ramz": round(surdar["zaman_ramz"], 3)}
    yekparche = ejraye_yekparche(nemune, mohlat=MOHLAT)
    khoruji["yekparche"] = {"vaziat": yekparche["vaziat"], "zaman": round(yekparche["zaman"], 2),
                            "senarioha": yekparche["senarioha"]}
    return khoruji


def kar_meghyas(n, bazr, taghirat):
    taghirat = dict(taghirat)
    noe = taghirat.pop("noe", "ba")
    tanzim = {k: taghirat.pop(k) for k in ("rastigar",) if k in taghirat}
    nemune = nemune_masnooi(n, bazr=bazr, noe=noe, **taghirat)
    taghirat["noe"] = noe
    taghirat.update(tanzim)
    khoruji = {"n": n, "bazr": bazr, "taghirat": taghirat, **amar_nemune(nemune)}
    sabt, _ = sabt_halghe(nemune, ba_tashkhis=False, **tanzim)
    khoruji["drsynth"] = {k: sabt.get(k) for k in ("vaziat", "zaman_kol", "zaman_sakht", "zaman_rasti", "zaman_ramz",
                                                   "tekrar", "senario", "ghid", "khata_ghid", "momayez_r1",
                                                   "momayez_r2", "tarkibi_r1", "tarkibi_r2")}
    return khoruji


def kar_meghyas_surdar(n, bazr, taghirat):
    taghirat = dict(taghirat)
    noe = taghirat.pop("noe", "ba")
    nemune = nemune_masnooi(n, bazr=bazr, noe=noe, **taghirat)
    taghirat["noe"] = noe
    surdar = ejraye_surdar(nemune, mohlat=MOHLAT)
    khoruji = {"n": n, "bazr": bazr, "taghirat": taghirat, "N": nemune.tedad_svich,
               "surdar": {"vaziat": surdar["vaziat"], "zaman": round(surdar["zaman"], 3),
                          "zaman_ramz": round(surdar["zaman_ramz"], 3)}}
    if surdar["siasat"] is not None:
        _, amar = momayezi_dogane(nemune, surdar["siasat"])
        khoruji["surdar"].update(amar)
    return khoruji


def kar_motenaseb_dogane(n, bazr, ravesh):
    nemune = nemune_masnooi(n, bazr=bazr, noe="ba", tedad_jaryan=2 * n // 5)
    dastgah, kanal = mortabet(nemune)
    khoruji = {"n": n, "bazr": bazr, "ravesh": ravesh, **amar_nemune(nemune), "dastgah": len(nemune.dastgahha),
               "hasteh": len(dastgah), "kanal_hasteh": len(kanal)}
    if ravesh == "drsynth":
        sabt, _ = sabt_halghe(nemune, ba_tashkhis=False)
        khoruji.update({k: sabt.get(k) for k in ("vaziat", "zaman_kol", "zaman_sakht", "zaman_rasti", "zaman_ramz", "tekrar",
                                                 "senario", "khata_ghid", "momayez_r1", "momayez_r2", "tarkibi_r1", "tarkibi_r2")})
        return khoruji
    surdar = ejraye_surdar(nemune, mohlat=MOHLAT)
    khoruji.update(vaziat=surdar["vaziat"], zaman_kol=round(surdar["zaman"], 3), zaman_ramz=round(surdar["zaman_ramz"], 3))
    if surdar["siasat"] is not None:
        _, amar = momayezi_dogane(nemune, surdar["siasat"])
        khoruji.update(amar, khata_ghid=len(barresi_ghiud(nemune, surdar["siasat"])))
    return khoruji


HAZFHA = {
    "kamel": {},
    "bedune_tamim": {"tamim": False},
    "daste_3": {"daste": 3},
    "bedune_haras": {"haras": False},
    "bedune_anbashte": {"anbashte": False},
    "motor_smt": {"motor": "smt"},
    "rastigar_smt": {"rastigar": "smt"},
    "bedune_gozinesh": {"gozinesh": False},
    "shahed_bishine": {"kamine": False},
    "rastigar_smt_bedune_tamim": {"rastigar": "smt", "tamim": False},
}


def kar_hazf(topoloji, bazr, gune):
    nemune = nemune_zoo(topoloji, bazr=bazr)
    sabt, _ = sabt_halghe(nemune, ba_tashkhis=False, **HAZFHA[gune])
    return {"topoloji": topoloji, "bazr": bazr, "gune": gune, "N": nemune.tedad_svich,
            **{k: sabt[k] for k in ("vaziat", "zaman_kol", "zaman_sakht", "zaman_rasti", "zaman_ramz", "tekrar",
                                    "senario")}}


def kar_behine(topoloji, bazr):
    nemune = nemune_zoo(topoloji, bazr=bazr)
    a, natije_a = sabt_halghe(nemune, ba_tashkhis=False)
    khoruji = {"topoloji": topoloji, "bazr": bazr, "N": nemune.tedad_svich,
               "joft_mohlat": sum(1 for f in nemune.hassasha for t in nemune.T if t >= f.mohlat),
               "joft_saghf": len(nemune.hassasha) * len(nemune.T)}
    khoruji["emkan"] = {k: a.get(k) for k in ("vaziat", "zaman_kol", "tekrar")}
    khoruji["emkan"]["joft"] = a["siasat"]["joft_mahfuz"] if "siasat" in a else None
    if a["vaziat"] == "verified":
        zemni = hefazat_zemni(nemune, natije_a.siasat)
        khoruji["emkan"]["zemni"] = zemni
        khoruji["emkan"]["joft_zemni"] = sum(len(nemune.T) - avval for _, avval in zemni)
        b, natije_b = sabt_halghe(nemune, halat="behine", ba_tashkhis=False)
        khoruji["behine"] = {k: b.get(k) for k in ("vaziat", "zaman_kol", "zaman_sakht", "zaman_rasti", "zaman_ramz",
                                                   "tekrar", "senario", "khata_ghid", "momayez_r1", "momayez_r2",
                                                   "tarkibi_r1", "tarkibi_r2")}
        khoruji["behine"]["joft"] = b["siasat"]["joft_mahfuz"] if "siasat" in b else None
        if natije_b.siasat is not None:
            khoruji["behine"]["taahod"] = taahod_avval(nemune, natije_b.siasat)
    return khoruji


def kar_budje(topoloji, bazr, zarib):
    nemune = nemune_zoo(topoloji, bazr=bazr, zarib_budje=zarib)
    nemune.takmil_lazem = False
    sabt, _ = sabt_halghe(nemune, ba_tashkhis=True)
    anva = {}
    for k in sabt["hasteh"] or []:
        anva[k[0]] = anva.get(k[0], 0) + 1
    rastiazma = RastiazmaTarkibi(nemune)
    payeha = {}
    for nam in ("PIN", "GREEDY"):
        siasat = PAYEHA[nam](nemune)
        momayez = rastiazma.momayezi(siasat)
        payeha[nam] = {"r1": len(momayez["r1"]), "r2": len(momayez["r2"]),
                       "khata_ghid": len(barresi_ghiud(nemune, siasat))}
    return {"topoloji": topoloji, "bazr": bazr, "zarib": zarib, "budje": nemune.budje[1], "N": nemune.tedad_svich,
            "vaziat": sabt["vaziat"], "zaman_kol": sabt["zaman_kol"], "zaman_tashkhis": sabt["zaman_tashkhis"],
            "anva_hasteh": anva, "hasteh": sabt["hasteh"], "payeha": payeha}


def kar_hassasiat(topoloji, bazr, gune, zarib):
    if gune == "darmaraz":
        nemune = nemune_zoo(topoloji, bazr=bazr, nesbat_darmaraz_peyvand=zarib, nesbat_darmaraz_kontrol=zarib)
    else:
        nemune = bazsazi_tahdid(nemune_zoo(topoloji, bazr=bazr), gune, zarib)
    sabt, _ = sabt_halghe(nemune, ba_tashkhis=True)
    anva = {}
    for k in sabt["hasteh"] or []:
        anva[k[0]] = anva.get(k[0], 0) + 1
    tarkibi = RastiazmaTarkibi(nemune)
    rastiazma = Rastiazma(nemune)
    payeha = {}
    for nam, tabe in PAYEHA.items():
        siasat = tabe(nemune)
        momayez = tarkibi.momayezi(siasat)
        bordar = {"istaa": 0, "aghabneshini": 0, "jaygozini": 0, "tozi_kelid": 0}
        if nam in ("OPP", "LINK"):
            for (sh, t) in momayez["r1"]:
                dastebandi = rastiazma.dastebandi(siasat, sh, t)
                for k in bordar:
                    bordar[k] += int(dastebandi[k])
        payeha[nam] = {"r1": len(momayez["r1"]), "r2": len(momayez["r2"]), "bordar": bordar}
    return {"topoloji": topoloji, "bazr": bazr, "gune": gune, "zarib": zarib, **amar_nemune(nemune),
            "joft_taahod": sum(1 for f in nemune.hassasha for t in nemune.T if t >= f.mohlat),
            "joft_kol": len(nemune.jaryanha) * len(nemune.T),
            "drsynth": {k: sabt.get(k) for k in ("vaziat", "zaman_kol", "zaman_sakht", "zaman_rasti", "zaman_ramz",
                                                 "zaman_tashkhis", "tekrar", "senario", "tarkibi_r1", "tarkibi_r2")},
            "anva_hasteh": anva, "payeha": payeha}


def kar_etebar(bazr):
    from test_etebar import nemune_kuchak, siasat_tasadofi
    nemune = nemune_kuchak(bazr)
    senarioha = list(fehrest_khasmane(nemune))
    tasadofi = random.Random(bazr)
    rastiazma = Rastiazma(nemune)
    tarkibi = RastiazmaTarkibi(nemune)
    movafegh, movafegh_tarkibi, kol = 0, 0, 0
    for siasat in [siasat_tasadofi(nemune, tasadofi) for _ in range(3)] + [tabe(nemune) for tabe in PAYEHA.values()]:
        a = rastiazma.momayezi_sari(siasat)
        b = barresi_kamel(nemune, siasat, senarioha)
        c = tarkibi.momayezi(siasat)
        kol += 1
        movafegh += int(set(a["r1"]) == b["r1"] and set(a["r2"]) == b["r2"])
        movafegh_tarkibi += int(set(c["r1"]) == b["r1"] and set(c["r2"]) == b["r2"])
    natije = ejraye_halghe(nemune, mohlat_zamani=120, ba_tashkhis=False, rastigar="tarkibi")
    natije_smt = ejraye_halghe(nemune, mohlat_zamani=120, ba_tashkhis=False, rastigar="smt")
    yekparche = ejraye_yekparche(nemune, mohlat=300)
    surdar = ejraye_surdar(nemune, mohlat=300)
    tamiz = None
    if natije.vaziat == "verified":
        bb = barresi_kamel(nemune, natije.siasat, senarioha)
        tamiz = not bb["r1"] and not bb["r2"] and not barresi_ghiud(nemune, natije.siasat)
    tamiz_smt = None
    if natije_smt.vaziat == "verified":
        bb = barresi_kamel(nemune, natije_smt.siasat, senarioha)
        tamiz_smt = not bb["r1"] and not bb["r2"] and not barresi_ghiud(nemune, natije_smt.siasat)
    return {"bazr": bazr, "senarioha": len(senarioha), "movafegh": movafegh, "movafegh_tarkibi": movafegh_tarkibi,
            "kol": kol, "drsynth": natije.vaziat, "drsynth_smt": natije_smt.vaziat, "yekparche": yekparche["vaziat"],
            "surdar": surdar["vaziat"], "tamiz": tamiz, "tamiz_smt": tamiz_smt}


def sakht_karha(azmayesh):
    if azmayesh == "asli":
        return [(kar_asli, (t, b)) for t in TOPOLOJIHA for b in BAZRHA]
    if azmayesh == "surdar_zoo":
        return [(kar_surdar_zoo, (t, b)) for t in TOPOLOJIHA for b in BAZRHA]
    if azmayesh == "hallalha":
        zoo = ["Abilene", "Garr201201", "AttMpls", "Bics", "Geant2012"]
        return [(kar_hallalha, (t, 1, "zoo")) for t in zoo] + [(kar_hallalha, (n, 1, "masnooi")) for n in (10, 15, 20, 30)]
    if azmayesh == "meghyas":
        karha = [(kar_meghyas, (n, b, {})) for n in (25, 50, 100, 200, 400, 800, 1600) for b in BAZRHA]
        karha += [(kar_meghyas, (100, b, {"tedad_jaryan": tj})) for tj in (20, 80, 160) for b in BAZRHA]
        karha += [(kar_meghyas, (100, b, {"marahel": m, "mohlatha": (m - 3, m - 2, m - 1)}))
                  for m in (4, 8, 10) for b in BAZRHA]
        karha += [(kar_meghyas, (100, b, {"tedad_masir": tm})) for tm in (2, 6, 8) for b in BAZRHA]
        return karha
    if azmayesh == "meghyas_motenaseb":
        return [(kar_meghyas, (n, b, {"tedad_jaryan": 2 * n // 5})) for n in (1600, 800, 400, 200) for b in BAZRHA]
    if azmayesh == "motenaseb_dogane":
        return [(kar_motenaseb_dogane, (n, b, r)) for n in (200, 400, 800, 1600) for b in BAZRHA
                for r in ("drsynth", "surdar") if r == "drsynth" or n <= 800]
    if azmayesh == "khata_k":
        return [(kar_meghyas, (n, b, {"noe": "ba4", "k": kk, "hadd_masir": 4, "rastigar": r}))
                for n in (50, 100) for b in BAZRHA for kk in (0, 1, 2, 3) for r in ("tarkibi", "smt")]
    if azmayesh == "meghyas_surdar":
        return [(kar_meghyas_surdar, args) for _, args in sakht_karha("meghyas")]
    if azmayesh == "hazf":
        return [(kar_hazf, (t, b, g)) for t in TOPOLOJIHA for b in BAZRHA for g in HAZFHA]
    if azmayesh == "behine":
        return [(kar_behine, (t, b)) for t in TOPOLOJIHA for b in BAZRHA]
    if azmayesh == "budje":
        return [(kar_budje, (t, b, z)) for t in TOPOLOJIHA_BUDJE for b in BAZRHA for z in (0.4, 0.6, 0.8, 1.0, 1.25)]
    if azmayesh == "hassasiat":
        return [(kar_hassasiat, (t, b, g, z)) for t in TOPOLOJIHA_HAZF for b in BAZRHA
                for g, meghdarha in HASSASIATHA.items() for z in meghdarha]
    if azmayesh == "etebar":
        return [(kar_etebar, (b,)) for b in range(1, 51)]
    raise ValueError(azmayesh)


def _kargar(vorudi):
    tabe, args = vorudi
    shoroo = time.time()
    try:
        natije = tabe(*args)
    except Exception as e:
        natije = {"khata": repr(e), "radgiri": traceback.format_exc()}
    natije["kelid"] = json.dumps(args, sort_keys=True)
    natije["zaman_divar"] = round(time.time() - shoroo, 2)
    return natije


if __name__ == "__main__":
    tajzie = argparse.ArgumentParser()
    tajzie.add_argument("azmayesh")
    tajzie.add_argument("--kargar", type=int, default=2)
    tajzie.add_argument("--edame", action="store_true")
    vorudiha = tajzie.parse_args()
    os.makedirs(NATAYEJ, exist_ok=True)
    karha = sakht_karha(vorudiha.azmayesh)
    masir = os.path.join(NATAYEJ, vorudiha.azmayesh + ".jsonl")
    if vorudiha.edame and os.path.exists(masir):
        anjamshode = set()
        for khat in open(masir):
            n = json.loads(khat)
            if n.get("khata") is None:
                anjamshode.add(n.get("kelid"))
        karha = [(tabe, args) for tabe, args in karha if json.dumps(args, sort_keys=True) not in anjamshode]
        print(json.dumps({"baghimande": len(karha)}), flush=True)
    elif os.path.exists(masir):
        os.remove(masir)
    with mp.Pool(vorudiha.kargar, maxtasksperchild=1) as estakhr, open(masir, "a") as parvande:
        for natije in estakhr.imap_unordered(_kargar, karha):
            parvande.write(json.dumps(natije) + "\n")
            parvande.flush()
            print(json.dumps({k: natije.get(k) for k in ("topoloji", "bazr", "n", "gune", "zarib", "zaman_divar", "khata")}),
                  flush=True)
