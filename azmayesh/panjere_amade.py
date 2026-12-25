from __future__ import annotations

import argparse
import dataclasses
import json
import os
import random
import sys

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, INJA)

from drsynth.halghe import ejraye_halghe
from drsynth.madel import barresi_ghiud, dar_khasmane
from drsynth.panjere import RastiazmaPanjere, TARTIBHA, dastgahhaye_jadid, pinhaye_bohrani, pinhaye_jadid, tartib_ghalat
from drsynth.shabake import nemune_zoo
from drsynth.tarkibi import RastiazmaTarkibi
from payeh_istaa import TOPOLOJIHA
from shabihsaz_amade import avalin_shodani, hamle_kanooni, senario_be_dict, siasat_be_dict


def vaziat(nemune, u, z, y, c):
    from drsynth.madel import Siasat
    return Siasat({d: [d in u] for d in nemune.dastgahha}, {x: [x in z] for x in nemune.kanalhaye_sanjaghpazir},
                  {(f.shenase, i): [i in y[f.shenase]] for f in nemune.jaryanha for i in range(len(f.masirha))},
                  {f.shenase: [f.shenase in c] for f in nemune.jaryanha})


def hamle(nemune, siasat, rastiazma, tasadofi):
    motaahed = [f for f in nemune.hassasha if siasat.taahod[f.shenase][0]]
    if not motaahed:
        return None
    f = tasadofi.choice(motaahed)
    s = hamle_kanooni(nemune, siasat, rastiazma, f, 0, tasadofi.choice(siasat.nasb_shode(f, 0)))
    assert dar_khasmane(nemune, s)
    return {"jaryan": f.shenase, "senario": senario_be_dict(s)}


def kar(topoloji):
    bazr = avalin_shodani(topoloji)
    nemune = nemune_zoo(topoloji, bazr=bazr)
    rastiazma = RastiazmaTarkibi(nemune)
    tasadofi = random.Random(f"{topoloji}-{bazr}-panjere")
    siasat = ejraye_halghe(nemune, panjere=True).siasat
    assert not barresi_ghiud(nemune, siasat) and not RastiazmaPanjere(nemune).peyda(siasat)
    bohrani = set(pinhaye_bohrani(nemune))
    y = {f.shenase: siasat.nasb_shode(f, 0) for f in nemune.jaryanha}
    u = {d for d in nemune.dastgahha if siasat.artegha[d][0]}
    z = {x for x in siasat.sanjagh if siasat.sanjagh[x][0]}
    panjereha, ghalat = [], []
    for t in nemune.T[1:]:
        c = {f.shenase for f in nemune.hassasha if siasat.taahod[f.shenase][t - 1]}
        gam = [["u", d] for d in dastgahhaye_jadid(siasat, t)]
        tasadofi.shuffle(gam)
        pinha = pinhaye_jadid(siasat, t)
        biazar = [["z", x] for x in pinha if x not in bohrani]
        tasadofi.shuffle(biazar)
        gam += biazar + [["z", x] for x in pinha if x in bohrani]
        avaz = [["y", f.shenase, siasat.nasb_shode(f, t)] for f in nemune.hassasha if siasat.nasb_shode(f, t) != y[f.shenase]]
        tasadofi.shuffle(avaz)
        gamha = []
        for g in gam + avaz:
            if g[0] == "y":
                y[g[1]] = g[2]
            else:
                (u if g[0] == "u" else z).add(g[1])
            gamha.append({"gam": g, "motaahed": sorted(c), "hamle": hamle(nemune, vaziat(nemune, u, z, y, c), rastiazma, tasadofi)})
        panjereha.append({"t": t, "gamha": gamha})
        for nam in TARTIBHA:
            miani = tartib_ghalat(nemune, siasat, t, nam)
            for f in nemune.hassasha:
                s = rastiazma.shahed_r1(miani, f, 0)
                if s is not None:
                    ghalat.append({"tartib": nam, "t": t, "jaryan": f.shenase, "senario": senario_be_dict(s),
                                   "barname": siasat_be_dict(dataclasses.replace(nemune, marahel=0), miani)})
    return {"topoloji": topoloji, "bazr": bazr, "tedad_svich": nemune.tedad_svich, "tedad_kontroler": nemune.tedad_kontroler,
            "peyvandha": nemune.peyvandha, "tozi_kelid": nemune.tozi_kelid, "kontroler_svich": nemune.kontroler_svich,
            "darmaraz": sorted(nemune.darmaraz), "shekanande": sorted(nemune.shekanande), "marahel": nemune.marahel,
            "jaryanha": [{"shenase": f.shenase, "hassas": f.hassas, "mohlat": f.mohlat, "masirha": f.masirha,
                          "masirha_gereh": f.masirha_gereh} for f in nemune.jaryanha],
            "barname": siasat_be_dict(nemune, siasat), "panjereha": panjereha, "ghalat": ghalat}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--topoloji", nargs="*", default=TOPOLOJIHA)
    p.add_argument("--pooshe", default=os.path.join(RISHE, "natayej", "panjere_vorudi"))
    a = p.parse_args()
    if os.environ.get("PYTHONHASHSEED") != "2":
        raise SystemExit("run with PYTHONHASHSEED=2")
    os.makedirs(a.pooshe, exist_ok=True)
    for topoloji in a.topoloji:
        dade = kar(topoloji)
        with open(os.path.join(a.pooshe, topoloji + ".json"), "w") as f:
            json.dump(dade, f)
        gamha = [g for w in dade["panjereha"] for g in w["gamha"]]
        print(topoloji, dade["bazr"], "operations", len(gamha), "attacks", sum(g["hamle"] is not None for g in gamha),
              "wrong orders", len(dade["ghalat"]), flush=True)


if __name__ == "__main__":
    main()
