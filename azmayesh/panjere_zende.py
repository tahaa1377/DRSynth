from __future__ import annotations

import argparse
import asyncio
import json
import os
import ssl
import sys
import tempfile
import time

INJA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, INJA)

from shabihsaz import NATAYEJ, Shabake, Zamineha, govahi


async def gam_zadan(shabake, artegha, g):
    if g[0] == "y":
        shabake.nasb[g[1]] = g[2]
        return
    if g[0] == "u":
        artegha[g[1]] = True
        kanalha = {x for x, k in shabake.kanalha.items() if g[1] in k.do_sar}
        for x in kanalha:
            if shabake.kanalha[x].tls:
                await shabake.kanalha[x].taghir(artegha, shabake.kanalha[x].sanjagh)
    else:
        kanalha = {g[1]}
        await shabake.kanalha[g[1]].taghir(artegha, True)
    await shabake.bazsazi(kanalha)


async def ba_hamle(shabake, senario):
    kanalha = await shabake.senario(senario)
    natije = await shabake.arzyabi()
    await shabake.bazgasht(kanalha)
    return natije


async def ejra(dade, zamineha, sakht, parvande, saghf):
    amar = {"salam_hibrid": set(), "salam_klasik": set(), "dastdad_gerefte": 0, "bi_aramesh": 0, "tekrar": 0}

    def sabt(**r):
        parvande.write(json.dumps(r) + "\n")

    shabake = sakht(dade, zamineha, amar)
    await shabake.barpa(dade["barname"], 0)
    artegha = {int(d): v is not None and v <= 0 for d, v in dade["barname"]["artegha"].items()}
    tamam = 0
    for w in dade["panjereha"]:
        for shomare, g in enumerate(w["gamha"]):
            if saghf and tamam >= saghf:
                break
            shoroo = time.perf_counter()
            await gam_zadan(shabake, artegha, g["gam"])
            zaman = round(time.perf_counter() - shoroo, 4)
            adi = await shabake.arzyabi()
            hamle = await ba_hamle(shabake, g["hamle"]["senario"]) if g["hamle"] else None
            sabt(noe="gam", t=w["t"], shomare=shomare, zaman=zaman, adi=adi, hamle=hamle)
            tamam += 1
        parvande.flush()
    await shabake.payan()
    for shomare, g in enumerate(dade["ghalat"]):
        if saghf and shomare >= saghf:
            break
        shabake = sakht(dade, zamineha, amar)
        await shabake.barpa(g["barname"], 0)
        sabt(noe="ghalat", shomare=shomare, hamle=await ba_hamle(shabake, g["senario"]))
        await shabake.payan()
        parvande.flush()
    sabt(noe="amar", openssl=ssl.OPENSSL_VERSION, python=sys.version.split()[0],
         **{k: sorted(v) if isinstance(v, set) else v for k, v in amar.items()})
    return tamam


def main():
    p = argparse.ArgumentParser()
    p.add_argument("topoloji", nargs="+")
    p.add_argument("--bastar", choices=["shabihsaz", "ipsec"], default="shabihsaz")
    p.add_argument("--vorudi", default=os.path.join(NATAYEJ, "panjere_vorudi"))
    p.add_argument("--khoruji")
    p.add_argument("--saghf", type=int, default=0)
    a = p.parse_args()
    khoruji = a.khoruji or os.path.join(NATAYEJ, "panjere_" + a.bastar)
    os.makedirs(khoruji, exist_ok=True)
    with tempfile.TemporaryDirectory() as pooshe:
        zamineha = Zamineha(*govahi(pooshe))
        for topoloji in a.topoloji:
            dade = json.load(open(os.path.join(a.vorudi, topoloji + ".json")))
            shoroo, mohit, sakht = time.time(), None, Shabake
            if a.bastar == "ipsec":
                from bastar_ipsec import Mohit, sazande
                mohit = Mohit(dade)
                mohit.barpa()
                sakht = sazande(mohit)
            try:
                with open(os.path.join(khoruji, topoloji + ".jsonl"), "w") as parvande:
                    tedad = asyncio.run(ejra(dade, zamineha, sakht, parvande, a.saghf))
            finally:
                if mohit:
                    mohit.payan()
            print(topoloji, "operations", tedad, "time", round(time.time() - shoroo, 1), flush=True)


if __name__ == "__main__":
    main()
