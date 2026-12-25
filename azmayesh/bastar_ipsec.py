from __future__ import annotations

import argparse
import asyncio
import json
import os
import resource
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
STRONGSWAN = os.environ.get("STRONGSWAN", "/opt/strongswan")
VICI = os.environ.get("VICI", "/opt/strongswan/vici")
sys.path.insert(0, INJA)
sys.path.insert(0, VICI)

import vici
from shabihsaz import HIBRID, KLASIK, NATAYEJ, TEKRAR, Kanal, Shabake, Zamineha, ejra, govahi

PID = "/tmp/ss-pid"
TARKIB = "aes256gcm16-prfsha384-x25519-ke1_mlkem768"
SADE = "aes256gcm16-prfsha384-x25519"
DARGAH = 7000
MIYANI = 43
TANZIM = """charon {{
  load_modular = no
  load = random nonce openssl ml sha3 kdf pem pkcs1 pubkey kernel-libipsec kernel-netlink socket-default vici
  threads = 16
  retransmit_timeout = 0.3
  retransmit_tries = 2
  retransmit_base = 1.4
  half_open_timeout = 5
  cookie_threshold = 0
  block_threshold = 0
  init_limit_half_open = 0
  filelog {{
    log {{
      path = {pooshe}/log
      default = 0
    }}
  }}
  plugins {{
    vici {{
      socket = unix://{pooshe}/vici
    }}
  }}
}}
"""


def farman(*c, check=True):
    return subprocess.run(c, check=check, capture_output=True, text=True)


def neshani(paye, l, taraf):
    q = 2 * l + taraf
    return f"10.{paye}.{q // 250}.{q % 250 + 1}"


def dar_faza(nam, kar):
    asl, hadaf = os.open("/proc/self/ns/net", os.O_RDONLY), os.open(f"/var/run/netns/{nam}", os.O_RDONLY)
    os.setns(hadaf, os.CLONE_NEWNET)
    try:
        return kar()
    finally:
        os.setns(asl, os.CLONE_NEWNET)
        os.close(asl)
        os.close(hadaf)


def suket(nesh, dargah):
    k = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    k.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20)
    k.bind((nesh, dargah))
    k.setblocking(False)
    return k


class Mohit:
    def __init__(self, dade):
        self.dade = dade
        self.nam = "d" + "".join(c for c in dade["topoloji"].lower() if c.isalnum())[:6]
        self.kar, self.rele = f"/tmp/drsynth-ipsec-{self.nam}", self.nam + "-rele"
        self.mahalli = [l for l, h in enumerate(dade["tozi_kelid"]) if h == "MAHALLI"]
        self.sarha = {l: tuple(dade["peyvandha"][l]) for l in self.mahalli}
        self.svichha = sorted({s for sarha in self.sarha.values() for s in sarha})
        self.ejraii = ThreadPoolExecutor(48)
        self.dade_suket, self.rele_suket, self.farayand = {}, {}, []

    def barpa(self):
        self.payan()
        os.makedirs(PID, exist_ok=True)
        farman("ip", "netns", "add", self.rele)
        dakhel = lambda n, *c: farman("ip", "netns", "exec", n, "ip", *c)
        dakhel(self.rele, "link", "set", "lo", "up")
        for s in self.svichha:
            nam, pooshe = f"{self.nam}-{s}", f"{self.kar}/{s}"
            os.makedirs(pooshe + "/pid")
            farman("ip", "netns", "add", nam)
            farman("ip", "link", "add", f"{self.nam}v{s}", "type", "veth", "peer", "name", f"{self.nam}r{s}")
            farman("ip", "link", "set", f"{self.nam}v{s}", "netns", nam)
            farman("ip", "link", "set", f"{self.nam}r{s}", "netns", self.rele)
            for n, d, j in ((nam, f"{self.nam}v{s}", 1), (self.rele, f"{self.nam}r{s}", 2)):
                dakhel(n, "addr", "add", f"10.50.{s}.{j}/30", "dev", d)
                dakhel(n, "link", "set", d, "up")
            dakhel(nam, "link", "set", "lo", "up")
            dakhel(nam, "route", "add", "default", "via", f"10.50.{s}.2")
        for l, sarha in self.sarha.items():
            for taraf, s in enumerate(sarha):
                dakhel(self.rele, "addr", "add", neshani(60, l, taraf) + "/32", "dev", "lo")
                dakhel(f"{self.nam}-{s}", "addr", "add", neshani(70, l, taraf) + "/32", "dev", "lo")
        for s in self.svichha:
            pooshe = f"{self.kar}/{s}"
            with open(pooshe + "/strongswan.conf", "w") as f:
                f.write(TANZIM.format(pooshe=pooshe))
            dastoor = (f"mount --bind {pooshe}/pid {PID} && exec env STRONGSWAN_CONF={pooshe}/strongswan.conf "
                       f"{STRONGSWAN}/libexec/ipsec/charon")
            self.farayand.append(subprocess.Popen(["ip", "netns", "exec", f"{self.nam}-{s}", "sh", "-c", dastoor],
                                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        for s in self.svichha:
            self.jalase(s)[1].close()
        for l, sarha in self.sarha.items():
            for taraf, s in enumerate(sarha):
                self.dade_suket[(l, taraf)] = dar_faza(f"{self.nam}-{s}", lambda: suket(neshani(70, l, taraf), DARGAH))
                for dargah in (500, 4500):
                    self.rele_suket[(l, taraf, dargah)] = dar_faza(self.rele, lambda: suket(neshani(60, l, taraf), dargah))
        for l, (a, b) in self.sarha.items():
            for s, taraf in ((a, 0), (b, 1)):
                self.dastoor(s, "load_shared", {"type": "IKE", "data": f"ramz-{l}", "owners": [f"l{l}-0", f"l{l}-1"],
                                                "id": f"l{l}"})

    def jalase(self, s):
        for _ in range(400):
            try:
                c = socket.socket(socket.AF_UNIX)
                c.connect(f"{self.kar}/{s}/vici")
                return vici.Session(c), c
            except OSError:
                c.close()
                time.sleep(0.02)
        raise RuntimeError(f"charon {s}")

    def dastoor(self, s, nam, vorudi):
        jalase, c = self.jalase(s)
        try:
            natije = getattr(jalase, nam)(vorudi)
            return list(natije) if hasattr(natije, "__next__") else natije
        finally:
            c.close()

    def payan(self):
        for p in self.farayand:
            p.send_signal(signal.SIGKILL)
            p.wait()
        self.farayand = []
        for k in list(self.dade_suket.values()) + list(self.rele_suket.values()):
            k.close()
        self.dade_suket, self.rele_suket = {}, {}
        for n in farman("ip", "netns", "list").stdout.split("\n"):
            if n.startswith(self.nam + "-"):
                farman("ip", "netns", "del", n.split()[0], check=False)
        shutil.rmtree(self.kar, ignore_errors=True)


class ReleIpsec:
    def __init__(self, mohit, amar, l):
        self.mohit, self.amar, self.l = mohit, amar, l
        self.kharab = self.koshte = self.dastdad = False
        self.server = None

    def ba_rooydad(self):
        return self.kharab or self.koshte or self.dastdad

    def shoroo(self, halghe):
        for taraf in (0, 1):
            for dargah in (500, 4500):
                k = self.mohit.rele_suket[(self.l, taraf, dargah)]
                halghe.add_reader(k, self._resid, k, taraf, dargah)

    def _resid(self, k, taraf, dargah):
        while True:
            try:
                b, _ = k.recvfrom(65535)
            except BlockingIOError:
                return
            ike = b if dargah == 500 else (b[4:] if b[:4] == b"\0\0\0\0" else None)
            noe = ike[18] if ike is not None and len(ike) >= 28 else None
            if noe is not None:
                self.amar["ike"][noe] = self.amar["ike"].get(noe, 0) + 1
                if noe == MIYANI:
                    self.amar["miyani_andaze"].add(len(b))
            elif len(b) > 1:
                self.amar["esp"] += 1
            if self.kharab or self.koshte:
                continue
            if self.dastdad and noe == MIYANI:
                self.amar["miyani_gerefte"] += 1
                continue
            svich = self.mohit.sarha[self.l][1 - taraf]
            try:
                self.mohit.rele_suket[(self.l, 1 - taraf, dargah)].sendto(b, (f"10.50.{svich}.1", dargah))
            except OSError:
                self.amar["ersal_nashod"] += 1

    def payan(self, halghe):
        for taraf in (0, 1):
            for dargah in (500, 4500):
                halghe.remove_reader(self.mohit.rele_suket[(self.l, taraf, dargah)])


class KanalIpsec(Kanal):
    def __init__(self, shabake, x):
        super().__init__(shabake, x)
        self.mohit = shabake.mohit
        self.rele = ReleIpsec(self.mohit, shabake.amar, x)
        self.halghe = asyncio.get_running_loop()

    async def _farman(self, taraf, nam, vorudi):
        return await self.halghe.run_in_executor(self.mohit.ejraii, self.mohit.dastoor, self.do_sar[taraf], nam, vorudi)

    def _ettesal(self, taraf, pishnahad):
        l, digar = self.x, 1 - taraf
        return {"version": "2", "mobike": "no", "encap": "yes", "unique": "never", "keyingtries": "1", "rekey_time": "0",
                "local_addrs": [f"10.50.{self.do_sar[taraf]}.1"], "remote_addrs": [neshani(60, l, taraf)],
                "proposals": pishnahad, "local": {"auth": "psk", "id": f"l{l}-{taraf}"},
                "remote": {"auth": "psk", "id": f"l{l}-{digar}"},
                "children": {"d": {"mode": "tunnel", "esp_proposals": ["aes256gcm16-noesn"], "rekey_time": "0",
                                   "local_ts": [neshani(70, l, taraf) + "/32"], "remote_ts": [neshani(70, l, digar) + "/32"]}}}

    async def amade(self, artegha, sanjagh):
        self.rele.shoroo(self.halghe)
        for taraf in (0, 1):
            self.halghe.add_reader(self.mohit.dade_suket[(self.x, taraf)], self._dade, taraf)
        await self.taghir(artegha, sanjagh)

    async def taghir(self, artegha, sanjagh):
        self.jadid = (artegha[self.do_sar[0]], artegha[self.do_sar[1]])
        self.sanjagh = sanjagh
        l = self.x
        shoroo = [TARKIB] if sanjagh else ([TARKIB, SADE] if self.jadid[0] else [SADE])
        pasokh = [TARKIB] if sanjagh else ([TARKIB, SADE] if self.jadid[1] else [SADE])
        await asyncio.gather(self._farman(0, "load_conn", {f"h{l}": self._ettesal(0, shoroo)}),
                             self._farman(0, "load_conn", {f"k{l}": self._ettesal(0, [SADE])}),
                             self._farman(1, "load_conn", {f"p{l}": self._ettesal(1, pasokh)}))

    def ghat(self):
        self.bala = False
        self.asl = [None, None]

    async def _paksazi(self):
        async def pak(taraf, nam):
            try:
                await self._farman(taraf, "terminate", {"ike": nam, "force": "yes", "timeout": "0"})
            except vici.exception.CommandException:
                pass
        await asyncio.gather(pak(0, f"h{self.x}"), pak(0, f"k{self.x}"), pak(1, f"p{self.x}"))

    async def _shoroo(self, nam):
        try:
            await self._farman(0, "initiate", {"ike": nam, "child": "d", "timeout": "4000"})
            return True
        except vici.exception.CommandException:
            return False

    async def _goruh(self, taraf, nam):
        for _ in range(20):
            for sabt in await self._farman(taraf, "list_sas", {"ike": nam}):
                for q in sabt.values():
                    if q["state"] == b"ESTABLISHED" and any(c["state"] == b"INSTALLED" for c in q["child-sas"].values()):
                        return HIBRID if q.get("ake1") == b"ML_KEM_768" else KLASIK
            await asyncio.sleep(0.02)
        return None

    async def barpa(self):
        self.ghat()
        async with self.sh.dar:
            await self._paksazi()
            for nam in ([f"h{self.x}"] if self.sanjagh or not self.jadid[0] else [f"h{self.x}", f"k{self.x}"]):
                for _ in range(TEKRAR):
                    if await self._shoroo(nam):
                        goruhha = await asyncio.gather(self._goruh(0, nam), self._goruh(1, f"p{self.x}"))
                        if None not in goruhha:
                            self.asl, self.bala = list(goruhha), True
                            return
                    if self.rele.ba_rooydad():
                        break
                    self.sh.amar["tekrar"] += 1
                    await self._paksazi()

    def ersal(self, taraf, dade):
        if not self.bala:
            return False
        try:
            self.mohit.dade_suket[(self.x, taraf)].sendto(dade, (neshani(70, self.x, 1 - taraf), DARGAH))
        except OSError:
            return False
        return True

    def _dade(self, taraf):
        k = self.mohit.dade_suket[(self.x, taraf)]
        while True:
            try:
                dade, _ = k.recvfrom(65535)
            except BlockingIOError:
                return
            if self.bala:
                self.sh.daryaft(self, taraf, json.loads(dade))

    async def azmoon_manfi(self):
        nam = f"m{self.x}"
        await self._farman(0, "load_conn", {nam: self._ettesal(0, [SADE])})
        ghabul = await self._shoroo(nam)
        try:
            await self._farman(0, "terminate", {"ike": nam, "timeout": "1000"})
        except vici.exception.CommandException:
            pass
        await self._farman(0, "unload_conn", {"name": nam})
        return "ghabul" if ghabul else "rad"

    async def payan(self):
        self.ghat()
        self.rele.payan(self.halghe)
        for taraf in (0, 1):
            self.halghe.remove_reader(self.mohit.dade_suket[(self.x, taraf)])
        await self._paksazi()


def sazande(mohit):
    class ShabakeIpsec(Shabake):
        def __init__(self, dade, zamineha, amar):
            super().__init__(dade, zamineha, amar)
            self.mohit = mohit
            for kelid, meghdar in (("ike", {}), ("miyani_andaze", set()), ("miyani_gerefte", 0), ("esp", 0), ("ersal_nashod", 0)):
                amar.setdefault(kelid, meghdar)

        def kanal(self, x):
            return KanalIpsec(self, x) if x < self.m and self.dade["tozi_kelid"][x] == "MAHALLI" else Kanal(self, x)

    return ShabakeIpsec


def noskhe():
    return farman(f"{STRONGSWAN}/libexec/ipsec/charon", "--version").stdout.strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("topoloji", nargs="+")
    p.add_argument("--vorudi", default=os.path.join(NATAYEJ, "shabihsaz_vorudi"))
    p.add_argument("--khoruji", default=os.path.join(NATAYEJ, "bastar_ipsec"))
    p.add_argument("--saghf", type=int, default=0)
    a = p.parse_args()
    saghf = resource.getrlimit(resource.RLIMIT_NOFILE)[1]
    resource.setrlimit(resource.RLIMIT_NOFILE, (saghf, saghf))
    os.makedirs(a.khoruji, exist_ok=True)
    with tempfile.TemporaryDirectory() as pooshe:
        zamineha = Zamineha(*govahi(pooshe))
        for topoloji in a.topoloji:
            dade = json.load(open(os.path.join(a.vorudi, topoloji + ".json")))
            mohit = Mohit(dade)
            shoroo = time.time()
            try:
                mohit.barpa()
                with open(os.path.join(a.khoruji, topoloji + ".jsonl"), "w") as parvande:
                    tedad = asyncio.run(ejra(dade, zamineha, a.saghf, parvande, sazande(mohit)))
                    parvande.write(json.dumps({"noe": "noskhe", "strongswan": noskhe(), "charon": len(mohit.svichha),
                                               "mahalli": len(mohit.mahalli)}) + "\n")
            finally:
                mohit.payan()
            print(topoloji, "runs", tedad, "time", round(time.time() - shoroo, 1), flush=True)


if __name__ == "__main__":
    main()
