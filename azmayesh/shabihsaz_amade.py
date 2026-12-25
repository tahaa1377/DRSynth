from __future__ import annotations

import argparse
import json
import os
import random
import sys

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, INJA)

from drsynth.halghe import ejraye_halghe
from drsynth.madel import Senario, barresi_ghiud, dar_bikhatar, dar_khasmane
from drsynth.payeha import PAYEHA, PAYEHA_EZAFE
from drsynth.shabake import nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi
from payeh_istaa import TOPOLOJIHA

NATAYEJ = os.path.join(RISHE, "natayej")
RAHBORDHA = ("OPP", "STATIC", "DEPEND", "LINK", "PIN")
TEDAD_BIKHATAR = 10


def avalin_shodani(topoloji):
    for line in open(os.path.join(NATAYEJ, "asli.jsonl")):
        r = json.loads(line)
        if r["topoloji"] == topoloji and r["drsynth"]["vaziat"] == "verified":
            return r["bazr"]
    raise RuntimeError(topoloji)


def senario_be_dict(s: Senario):
    return {"kharab": sorted(s.kharab), "dastdad": sorted(s.dastdad), "koshte": sorted(s.koshte)}


def hamle_kanooni(nemune, siasat, rastiazma, f, t, i):
    peyvand_i, kanal_i = rastiazma.vabaste(f.masirha[i])
    sanjaghdar = {x for x in nemune.kanalhaye_sanjaghpazir if siasat.sanjagh[x][t]}
    koshte = frozenset(x for x in nemune.darmaraz if x not in kanal_i)
    dastdad = set(x for x in kanal_i if x in rastiazma.shekan_azad and x not in sanjaghdar)
    kharab = set()
    if nemune.k >= 1:
        budjei = sorted(x for x in kanal_i if x in rastiazma.shekan_budje and x not in sanjaghdar)
        zende = None
        for j in siasat.nasb_shode(f, t):
            if j == i:
                break
            peyvand_j, kanal_j = rastiazma.vabaste(f.masirha[j])
            if not (kanal_j - kanal_i) & nemune.darmaraz:
                zende = sorted(peyvand_j - peyvand_i)
                break
        if zende:
            kharab.add(zende[0])
        elif budjei and not dastdad:
            dastdad.add(budjei[0])
    return Senario(frozenset(kharab), frozenset(dastdad), koshte).ghanooni()


def ejrahaye_barname(nemune, siasat, rastiazma, rahbord, tasadofi):
    ejraha = []
    if rahbord == "DRSynth":
        for f in nemune.hassasha:
            for t in nemune.T:
                if siasat.taahod[f.shenase][t]:
                    for i in siasat.nasb_shode(f, t):
                        s = hamle_kanooni(nemune, siasat, rastiazma, f, t, i)
                        assert dar_khasmane(nemune, s)
                        ejraha.append({"noe": "hamle", "t": t, "jaryan": f.shenase, "senario": senario_be_dict(s)})
        khataha = [Senario(kharab=frozenset({l})) for l in range(nemune.tedad_peyvand)]
        khataha += [Senario(dastdad=frozenset({x})) for x in sorted(nemune.shekanande & nemune.damane_dastdad)]
        for t in nemune.T:
            ejraha.append({"noe": "adi", "t": t, "jaryan": None, "senario": senario_be_dict(Senario())})
            for s in tasadofi.sample(khataha, min(TEDAD_BIKHATAR, len(khataha))):
                assert dar_bikhatar(nemune, s)
                ejraha.append({"noe": "bikhatar", "t": t, "jaryan": None, "senario": senario_be_dict(s)})
        return ejraha
    momayez = rastiazma.momayezi(siasat)
    for (sh, t), s in sorted(momayez["r1"].items()):
        ejraha.append({"noe": "hamle", "t": t, "jaryan": sh, "senario": senario_be_dict(s)})
    if rahbord == "PIN":
        for (sh, t), s in sorted(momayez["r2"].items()):
            ejraha.append({"noe": "bikhatar", "t": t, "jaryan": sh, "senario": senario_be_dict(s)})
    return ejraha


def siasat_be_dict(nemune, siasat):
    return {"artegha": {str(d): siasat.marhale_artegha(d) for d in nemune.dastgahha},
            "sanjagh": {str(x): next((t for t in nemune.T if siasat.sanjagh[x][t]), None)
                        for x in nemune.kanalhaye_sanjaghpazir},
            "nasb": {f"{f.shenase},{i}": [int(v) for v in siasat.nasb[(f.shenase, i)]]
                     for f in nemune.jaryanha for i in range(len(f.masirha))},
            "taahod": {str(f.shenase): [int(v) for v in siasat.taahod[f.shenase]] for f in nemune.jaryanha}}


def kar(topoloji):
    bazr = avalin_shodani(topoloji)
    nemune = nemune_zoo(topoloji, bazr=bazr)
    rastiazma = RastiazmaTarkibi(nemune)
    tasadofi = random.Random(f"{topoloji}-{bazr}-shabihsaz")
    natije = ejraye_halghe(nemune)
    assert natije.vaziat == "verified" and not barresi_ghiud(nemune, natije.siasat)
    barnameha, ejraha = {}, []
    tabeha = {**PAYEHA, **PAYEHA_EZAFE}
    for rahbord in RAHBORDHA + ("DRSynth",):
        siasat = natije.siasat if rahbord == "DRSynth" else tabeha[rahbord](nemune)
        barnameha[rahbord] = siasat_be_dict(nemune, siasat)
        for e in ejrahaye_barname(nemune, siasat, rastiazma, rahbord, tasadofi):
            ejraha.append({"rahbord": rahbord, **e})
    return {"topoloji": topoloji, "bazr": bazr, "tedad_svich": nemune.tedad_svich, "tedad_kontroler": nemune.tedad_kontroler,
            "peyvandha": nemune.peyvandha, "tozi_kelid": nemune.tozi_kelid, "kontroler_svich": nemune.kontroler_svich,
            "darmaraz": sorted(nemune.darmaraz), "shekanande": sorted(nemune.shekanande), "marahel": nemune.marahel,
            "jaryanha": [{"shenase": f.shenase, "hassas": f.hassas, "mohlat": f.mohlat, "masirha": f.masirha,
                          "masirha_gereh": f.masirha_gereh} for f in nemune.jaryanha],
            "barnameha": barnameha, "ejraha": ejraha}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--topoloji", nargs="*", default=TOPOLOJIHA)
    p.add_argument("--pooshe", default=os.path.join(RISHE, "natayej", "shabihsaz_vorudi"))
    a = p.parse_args()
    if os.environ.get("PYTHONHASHSEED") != "2":
        raise SystemExit("run with PYTHONHASHSEED=2")
    os.makedirs(a.pooshe, exist_ok=True)
    for topoloji in a.topoloji:
        dade = kar(topoloji)
        with open(os.path.join(a.pooshe, topoloji + ".json"), "w") as parvande:
            json.dump(dade, parvande)
        shomar = {}
        for e in dade["ejraha"]:
            kelid = (e["rahbord"], e["noe"])
            shomar[kelid] = shomar.get(kelid, 0) + 1
        print(topoloji, dade["bazr"], len(dade["ejraha"]), {f"{a}-{b}": v for (a, b), v in shomar.items()}, flush=True)


if __name__ == "__main__":
    main()
