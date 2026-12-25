from __future__ import annotations

import argparse
import asyncio
import json
import os
import secrets
import ssl
import subprocess
import sys
import tempfile
import time

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
NATAYEJ = os.path.join(RISHE, "natayej")

HIBRID = "X25519MLKEM768"
KLASIK = "X25519"
SHENASE_HIBRID = 0x11EC
MOHLAT_DAST = 0.45
MOHLAT_KAVOSH = 1.5
HAMZAMAN = 24
TEKRAR = 6
MIZBAN = "127.0.0.1"
KHATAHA = (OSError, ssl.SSLError, asyncio.TimeoutError, asyncio.IncompleteReadError, InvalidTag, EOFError)


def govahi(pooshe):
    kelid, gov = os.path.join(pooshe, "kelid.pem"), os.path.join(pooshe, "govahi.pem")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes",
                    "-keyout", kelid, "-out", gov, "-days", "30", "-subj", "/CN=drsynth",
                    "-addext", "subjectAltName=DNS:drsynth"], check=True, capture_output=True)
    return kelid, gov


class Zamineha:
    def __init__(self, kelid, gov):
        self.server, self.moshtari = {}, {}
        for goruhha in (HIBRID, KLASIK, HIBRID + ":" + KLASIK):
            c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            c.minimum_version = ssl.TLSVersion.TLSv1_3
            c.load_cert_chain(gov, kelid)
            c.set_groups(goruhha)
            c.num_tickets = 0
            self.server[goruhha] = c
            c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            c.minimum_version = ssl.TLSVersion.TLSv1_3
            c.load_verify_locations(gov)
            c.set_groups(goruhha)
            self.moshtari[goruhha] = c


def goruhhaye_salam(sabt):
    b = sabt[5:]
    if len(b) < 38 or b[0] != 1:
        return set()
    j = 38
    j += 1 + b[j]
    j += 2 + int.from_bytes(b[j:j + 2], "big")
    j += 1 + b[j]
    payan = j + 2 + int.from_bytes(b[j:j + 2], "big")
    j += 2
    goruhha = set()
    while j + 4 <= payan:
        noe, tul = int.from_bytes(b[j:j + 2], "big"), int.from_bytes(b[j + 2:j + 4], "big")
        if noe == 10:
            fehrest = b[j + 6:j + 4 + tul]
            goruhha = {int.from_bytes(fehrest[q:q + 2], "big") for q in range(0, len(fehrest), 2)}
        j += 4 + tul
    return goruhha


async def bekhan_ghab(r):
    tul = int.from_bytes(await r.readexactly(4), "big")
    return await r.readexactly(tul)


def ghab(dade):
    return len(dade).to_bytes(4, "big") + dade


class Rele:
    def __init__(self, amar, tls):
        self.amar, self.tls = amar, tls
        self.maghsad = None
        self.kharab = self.koshte = self.dastdad = False
        self.baz = set()

    async def shoroo(self):
        self.server = await asyncio.start_server(self._kar, MIZBAN, 0)
        self.dargah = self.server.sockets[0].getsockname()[1]

    def ba_rooydad(self):
        return self.kharab or self.koshte or self.dastdad

    def ghat(self):
        for w in list(self.baz):
            w.transport.abort()
        self.baz.clear()

    async def _pomp(self, r, w):
        try:
            while True:
                dade = await r.read(65536)
                if not dade:
                    break
                w.write(dade)
                await w.drain()
        except KHATAHA:
            pass
        finally:
            w.transport.abort()

    async def _bebal(self, r):
        try:
            while await r.read(65536):
                pass
        except KHATAHA:
            pass

    async def _kar(self, r, w):
        self.baz.add(w)
        try:
            if self.kharab:
                return
            if self.koshte:
                await self._bebal(r)
                return
            avval = b""
            if self.tls:
                sar = await r.readexactly(5)
                avval = sar + await r.readexactly(int.from_bytes(sar[3:5], "big"))
                hibrid = SHENASE_HIBRID in goruhhaye_salam(avval)
                self.amar["salam_hibrid" if hibrid else "salam_klasik"].add(len(avval))
                if hibrid and self.dastdad:
                    self.amar["dastdad_gerefte"] += 1
                    await self._bebal(r)
                    return
            r2, w2 = await asyncio.open_connection(MIZBAN, self.maghsad)
            self.baz.add(w2)
            w2.write(avval)
            await asyncio.gather(self._pomp(r, w2), self._pomp(r2, w))
            self.baz.discard(w2)
        except KHATAHA:
            pass
        finally:
            self.baz.discard(w)
            w.transport.abort()


class Kanal:
    def __init__(self, shabake, x):
        self.sh, self.x = shabake, x
        m = shabake.m
        self.kontrol = x >= m
        if self.kontrol:
            s = x - m
            self.do_sar = (s, shabake.dade["kontroler_svich"][s])
        else:
            self.do_sar = tuple(shabake.dade["peyvandha"][x])
        self.tls = self.kontrol or shabake.dade["tozi_kelid"][x] == "MAHALLI"
        self.rele = Rele(shabake.amar, self.tls)
        self.bala = False
        self.asl = [None, None]
        self.nevisande = [None, None]
        self.karha = []
        self.server = None

    async def amade(self, artegha, sanjagh):
        await self.rele.shoroo()
        await self.taghir(artegha, sanjagh)

    async def taghir(self, artegha, sanjagh):
        self.jadid = (artegha[self.do_sar[0]], artegha[self.do_sar[1]])
        self.sanjagh = sanjagh
        if self.server is not None:
            self.server.close()
        zamine = None
        if self.tls:
            goruhha = HIBRID if sanjagh else (HIBRID + ":" + KLASIK if self.jadid[1] else KLASIK)
            zamine = self.sh.zamineha.server[goruhha]
        self.server = await asyncio.start_server(self._paziresh, MIZBAN, 0, ssl=zamine,
                                                 ssl_handshake_timeout=5 if zamine else None)
        self.dargah = self.server.sockets[0].getsockname()[1]
        self.rele.maghsad = self.dargah

    async def _paziresh(self, r, w):
        try:
            if self.tls:
                nakhost = await r.readexactly(1)
                w.write(nakhost)
                await w.drain()
                if nakhost == b"\x02":
                    return
                self.asl[1] = w.get_extra_info("ssl_object").group()
            else:
                salam = AESGCM(self.sh.kelidha[(self.do_sar[1], self.x)][0]).decrypt(*self._joda(await bekhan_ghab(r)), None)
                w.write(ghab(self._ramz(1, salam)))
                await w.drain()
            self.nevisande[1] = w
            self.karha.append(asyncio.current_task())
            if not self.kontrol:
                await self._goosh(r, 1)
            else:
                await r.read(1)
        except (*KHATAHA, KeyError):
            pass
        finally:
            w.transport.abort()

    @staticmethod
    def _joda(dade):
        return dade[:12], dade[12:]

    def _ramz(self, taraf, dade):
        nans = secrets.token_bytes(12)
        return nans + AESGCM(self.sh.kelidha[(self.do_sar[taraf], self.x)][0]).encrypt(nans, dade, None)

    def ersal(self, taraf, dade):
        w = self.nevisande[taraf]
        if not self.bala or w is None or w.is_closing():
            return False
        w.write(ghab(dade if self.tls else self._ramz(taraf, dade)))
        return True

    async def _goosh(self, r, taraf):
        try:
            while True:
                dade = await bekhan_ghab(r)
                if not self.tls:
                    dade = AESGCM(self.sh.kelidha[(self.do_sar[taraf], self.x)][0]).decrypt(*self._joda(dade), None)
                self.sh.daryaft(self, taraf, json.loads(dade))
        except (*KHATAHA, KeyError):
            pass

    async def _goosh_kontrol(self, r):
        try:
            while True:
                bast = json.loads(await bekhan_ghab(r))
                self.sh.kelid_resid(self.do_sar[0], bast["l"], bytes.fromhex(bast["k"]), self.asl[0])
        except KHATAHA:
            pass

    def ghat(self):
        self.bala = False
        self.asl = [None, None]
        for w in self.nevisande:
            if w is not None:
                w.transport.abort()
        self.nevisande = [None, None]
        self.rele.ghat()

    async def _talash(self, goruhha):
        w = None
        try:
            async with asyncio.timeout(MOHLAT_DAST):
                r, w = await asyncio.open_connection(MIZBAN, self.rele.dargah, ssl=self.sh.zamineha.moshtari[goruhha],
                                                     server_hostname="drsynth")
                w.write(b"\x01")
                await w.drain()
                await r.readexactly(1)
        except KHATAHA:
            if w is not None:
                w.transport.abort()
            return False
        self.asl[0] = w.get_extra_info("ssl_object").group()
        self.nevisande[0] = w
        self.bala = True
        self.karha.append(asyncio.create_task(self._goosh_kontrol(r) if self.kontrol else self._goosh(r, 0)))
        return True

    async def barpa(self):
        self.ghat()
        async with self.sh.dar:
            if not self.tls:
                for _ in range(TEKRAR):
                    if await self._barpa_kontroleri() or self.rele.ba_rooydad():
                        return
                    self.sh.amar["tekrar"] += 1
                    self.ghat()
                return
            if self.jadid[0]:
                talashha = [HIBRID] if self.sanjagh else [HIBRID + ":" + KLASIK, KLASIK]
            else:
                talashha = [KLASIK]
            for goruhha in talashha:
                for _ in range(TEKRAR):
                    if await self._talash(goruhha):
                        return
                    if self.rele.ba_rooydad():
                        break
                    self.sh.amar["tekrar"] += 1
                    self.ghat()

    async def _barpa_kontroleri(self):
        a, b = self.do_sar
        for s in (a, b):
            self.sh.kelidha.pop((s, self.x), None)
        kanalha = [self.sh.kanalha[self.sh.m + s] for s in (a, b)]
        if not all(k.bala for k in kanalha):
            return True
        kelid = secrets.token_bytes(32)
        bast = json.dumps({"l": self.x, "k": kelid.hex()}).encode()
        w = None
        try:
            async with asyncio.timeout(MOHLAT_DAST):
                resid = [self.sh.montazer(s, self.x) for s in (a, b)]
                for k in kanalha:
                    if not k.ersal(1, bast):
                        return False
                await asyncio.gather(*resid)
                r, w = await asyncio.open_connection(MIZBAN, self.rele.dargah)
                salam = secrets.token_bytes(16)
                w.write(ghab(self._ramz(0, salam)))
                await w.drain()
                javab = AESGCM(kelid).decrypt(*self._joda(await bekhan_ghab(r)), None)
        except (*KHATAHA, KeyError):
            if w is not None:
                w.transport.abort()
            return False
        if javab != salam:
            return False
        self.asl = [self.sh.kelidha[(a, self.x)][1], self.sh.kelidha[(b, self.x)][1]]
        self.nevisande[0] = w
        self.bala = True
        self.karha.append(asyncio.create_task(self._goosh(r, 0)))
        return True

    async def azmoon_manfi(self):
        try:
            async with asyncio.timeout(2.0):
                r, w = await asyncio.open_connection(MIZBAN, self.dargah, ssl=self.sh.zamineha.moshtari[KLASIK],
                                                     server_hostname="drsynth")
                w.write(b"\x02")
                await w.drain()
                await r.readexactly(1)
        except KHATAHA:
            return "rad"
        w.transport.abort()
        return "ghabul"

    async def payan(self):
        self.ghat()
        for s in (self.server, self.rele.server):
            s.close()
        for k in self.karha:
            k.cancel()


class Shabake:
    def __init__(self, dade, zamineha, amar):
        self.dade, self.zamineha, self.amar = dade, zamineha, amar
        self.m = len(dade["peyvandha"])
        self.n = dade["tedad_svich"]
        self.darmaraz = set(dade["darmaraz"])
        self.kelidha, self.entezar = {}, {}
        self.dar = asyncio.Semaphore(HAMZAMAN)
        self.jaryanha = {f["shenase"]: f for f in dade["jaryanha"]}

    def kanal(self, x):
        return Kanal(self, x)

    async def barpa(self, barname, t):
        self.t = t
        self.nasb = {f: [i for i in range(len(j["masirha"])) if barname["nasb"][f"{f},{i}"][t]]
                     for f, j in self.jaryanha.items()}
        artegha = {int(d): (v is not None and v <= t) for d, v in barname["artegha"].items()}
        sanjagh = {int(x): (v is not None and v <= t) for x, v in barname["sanjagh"].items()}
        self.kanalha = {x: self.kanal(x) for x in range(self.m + self.n)}
        await asyncio.gather(*(k.amade(artegha, sanjagh.get(x, False)) for x, k in self.kanalha.items()))
        await self.bazsazi(set(self.kanalha))

    async def bazsazi(self, kanalha):
        kontrolha = {x for x in kanalha if x >= self.m}
        peyvandha = {x for x in kanalha if x < self.m}
        svichha = {x - self.m for x in kontrolha}
        for l, (a, b) in enumerate(self.dade["peyvandha"]):
            if self.dade["tozi_kelid"][l] != "MAHALLI" and (a in svichha or b in svichha):
                peyvandha.add(l)
        await asyncio.gather(*(self.kanalha[x].barpa() for x in sorted(kontrolha)))
        await asyncio.gather(*(self.kanalha[l].barpa() for l in sorted(peyvandha)))

    async def senario(self, s):
        rooydad = {}
        for nam in ("kharab", "dastdad", "koshte"):
            for x in s[nam]:
                rooydad.setdefault(x, set()).add(nam)
        for x, namha in rooydad.items():
            for nam in namha:
                setattr(self.kanalha[x].rele, nam, True)
        await self.bazsazi(set(rooydad))
        return set(rooydad)

    async def bazgasht(self, kanalha):
        for x in kanalha:
            rele = self.kanalha[x].rele
            rele.kharab = rele.koshte = rele.dastdad = False
        await self.bazsazi(kanalha)

    def montazer(self, s, l):
        ayande = asyncio.get_running_loop().create_future()
        self.entezar[(s, l)] = ayande
        return ayande

    def kelid_resid(self, s, l, kelid, asl):
        self.kelidha[(s, l)] = (kelid, asl)
        ayande = self.entezar.pop((s, l), None)
        if ayande is not None and not ayande.done():
            ayande.set_result(None)

    def _pish(self, bast, l, svich):
        kanal = self.kanalha[l]
        taraf = 0 if kanal.do_sar[0] == svich else 1
        if bast["n"] == "d":
            bast["r"].append(kanal.asl[taraf])
        if kanal.ersal(taraf, json.dumps(bast).encode()):
            self.dar_rah += 1

    def daryaft(self, kanal, taraf, bast):
        f = self.jaryanha[bast["f"]]
        gereh, masir = f["masirha_gereh"][bast["i"]], f["masirha"][bast["i"]]
        if bast["n"] == "a":
            bast["h"] -= 1
            if bast["h"] == 0:
                self.zende.add((bast["f"], bast["i"]))
            else:
                self._pish(bast, masir[bast["h"] - 1], gereh[bast["h"]])
        else:
            if bast["n"] == "d":
                bast["r"].append(kanal.asl[taraf])
            bast["h"] += 1
            if bast["h"] < len(masir):
                self._pish(bast, masir[bast["h"]], gereh[bast["h"]])
            elif bast["n"] == "k":
                bast["n"] = "a"
                self._pish(bast, masir[-1], gereh[-1])
            else:
                self.resid[bast["f"]] = (bast["i"], bast["r"])
        self.dar_rah -= 1
        if self.dar_rah == 0:
            self.aram.set()

    async def _montazer_aramesh(self):
        if self.dar_rah == 0:
            return
        try:
            await asyncio.wait_for(self.aram.wait(), MOHLAT_KAVOSH)
        except asyncio.TimeoutError:
            self.amar["bi_aramesh"] += 1

    async def arzyabi(self):
        self.zende, self.resid = set(), {}
        self.dar_rah, self.aram = 0, asyncio.Event()
        for f, nasb in self.nasb.items():
            for i in nasb:
                self._pish({"n": "k", "f": f, "i": i, "h": 0}, self.jaryanha[f]["masirha"][i][0], self.jaryanha[f]["masirha_gereh"][i][0])
        await self._montazer_aramesh()
        self.dar_rah, self.aram = 0, asyncio.Event()
        for f, nasb in self.nasb.items():
            entekhab = next((i for i in nasb if (f, i) in self.zende), None)
            if entekhab is not None:
                self._pish({"n": "d", "f": f, "i": entekhab, "h": 0, "r": []}, self.jaryanha[f]["masirha"][entekhab][0],
                           self.jaryanha[f]["masirha_gereh"][entekhab][0])
        await self._montazer_aramesh()
        khoruji = []
        for f in sorted(self.jaryanha):
            if f not in self.resid:
                khoruji.append(-1)
            else:
                i, radd = self.resid[f]
                khoruji.append(2 * i + int(all(g == HIBRID for g in radd)))
        return khoruji

    async def payan(self):
        await asyncio.gather(*(k.payan() for k in self.kanalha.values()))


async def ejra(dade, zamineha, saghf, parvande, sakht=Shabake):
    amar = {"salam_hibrid": set(), "salam_klasik": set(), "dastdad_gerefte": 0, "bi_aramesh": 0, "tekrar": 0}
    goroohha = {}
    for shomare, e in enumerate(dade["ejraha"]):
        goroohha.setdefault((e["rahbord"], e["t"]), []).append((shomare, e))
    tamam = 0
    for (rahbord, t), ejraha in sorted(goroohha.items()):
        shabake = sakht(dade, zamineha, amar)
        shoroo = time.perf_counter()
        await shabake.barpa(dade["barnameha"][rahbord], t)
        goruh = [k.asl[0] for k in shabake.kanalha.values() if k.tls and k.bala]
        sabt = {"noe": "barpa", "rahbord": rahbord, "t": t, "bala": sum(k.bala for k in shabake.kanalha.values()),
                "kanal": len(shabake.kanalha), "hibrid": sum(g == HIBRID for g in goruh), "tls": len(goruh),
                "zaman": round(time.perf_counter() - shoroo, 3)}
        if rahbord == "DRSynth":
            javabha = {True: [], False: []}
            for k in shabake.kanalha.values():
                if k.tls and all(k.jadid):
                    javabha[k.sanjagh].append(await k.azmoon_manfi())
            sabt["sanjagh_rad"] = [javabha[True].count("rad"), len(javabha[True])]
            sabt["azad_ghabul"] = [javabha[False].count("ghabul"), len(javabha[False])]
        parvande.write(json.dumps(sabt) + "\n")
        for shomare, e in ejraha:
            kanalha = await shabake.senario(e["senario"])
            natije = await shabake.arzyabi()
            parvande.write(json.dumps({"noe": "ejra", "shomare": shomare, "natije": natije}) + "\n")
            await shabake.bazgasht(kanalha)
            tamam += 1
            if saghf and tamam >= saghf:
                break
        parvande.flush()
        await shabake.payan()
        if saghf and tamam >= saghf:
            break
    parvande.write(json.dumps({"noe": "amar", **{k: sorted(v) if isinstance(v, set) else v for k, v in amar.items()},
                               "openssl": ssl.OPENSSL_VERSION, "python": sys.version.split()[0]}) + "\n")
    return tamam


def main():
    p = argparse.ArgumentParser()
    p.add_argument("topoloji", nargs="+")
    p.add_argument("--vorudi", default=os.path.join(NATAYEJ, "shabihsaz_vorudi"))
    p.add_argument("--khoruji", default=os.path.join(NATAYEJ, "shabihsaz"))
    p.add_argument("--saghf", type=int, default=0)
    a = p.parse_args()
    os.makedirs(a.khoruji, exist_ok=True)
    with tempfile.TemporaryDirectory() as pooshe:
        zamineha = Zamineha(*govahi(pooshe))
        for topoloji in a.topoloji:
            dade = json.load(open(os.path.join(a.vorudi, topoloji + ".json")))
            shoroo = time.time()
            with open(os.path.join(a.khoruji, topoloji + ".jsonl"), "w") as parvande:
                tedad = asyncio.run(ejra(dade, zamineha, a.saghf, parvande))
            print(topoloji, "runs", tedad, "time", round(time.time() - shoroo, 1), flush=True)


if __name__ == "__main__":
    main()
