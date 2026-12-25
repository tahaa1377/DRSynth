from __future__ import annotations

import argparse
import asyncio
import codecs
import fcntl
import json
import os
import shutil
import signal
import ssl
import struct
import subprocess
import sys
import tempfile
import time

import shabihsaz
from shabihsaz import HIBRID, KHATAHA, KLASIK, MIZBAN, NATAYEJ, Kanal, Rele, Shabake, Zamineha, bekhan_ghab, govahi

INJA = os.path.dirname(os.path.abspath(__file__))
OSSL = os.environ.get("OSSL35", "/opt/ossl35")
TARH = "/usr/share/openvswitch/vswitch.ovsschema"
TUNSETIFF, TUNSETCARRIER = 0x400454CA, 0x400454E2
SERVIS, MIZBAN_OF, AVAL_PAYESH = 900, 901, 1000
DADE, KAVOSH, BARGASHT = 0, 1000, 2000
NESHAN = b"DRSY"
HAMAN_DAR = 0xFFFFFFF8
TEKRAR_KAVOSH = 60
MOHLAT_AVAL, MOHLAT_AKHAR = 0.8, 2.0
TEKRAR_GHAVAED, MOHLAT_GHAVAED = 8, 6.0
HAME = 0xFFFFFFFF


def ejrakon(*farman, mohit=None):
    subprocess.run(farman, check=True, env=mohit, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def tap(nam):
    fd = os.open("/dev/net/tun", os.O_RDWR | os.O_NONBLOCK)
    fcntl.ioctl(fd, TUNSETIFF, struct.pack("16sH", nam.encode(), 0x0002 | 0x1000))
    return fd


def ghab_ip(f, noe, barchasb, shomare, vlan=None):
    bar = NESHAN + struct.pack("!BHHI", noe, f, barchasb, shomare)
    udp = struct.pack("!HHHH", 40000, 20000 + f, 8 + len(bar), 0)
    sar = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(udp) + len(bar), 0, 0, 64, 17, 0, b"\x0a\x00\x00\x01", b"\x0a\x00\x00\x02")
    jam = sum(struct.unpack("!10H", sar))
    jam = (jam & 0xFFFF) + (jam >> 16)
    sar = sar[:10] + struct.pack("!H", ~(jam + (jam >> 16)) & 0xFFFF) + sar[12:]
    tag = b"" if vlan is None else struct.pack("!HH", 0x8100, vlan)
    return (b"\x02\x00\x00\x00\x00\x02\x02\x00\x00\x00\x00\x01" + tag + b"\x08\x00" + sar + udp + bar).ljust(60, b"\0")


def baz_ghab(dade):
    j = 18 if dade[12:14] == b"\x81\x00" else 14
    bar = dade[j + 28:j + 41]
    if len(bar) < 13 or bar[:4] != NESHAN:
        return None
    return struct.unpack("!BHHI", bar[4:13])


def por(b):
    return b + bytes(-len(b) % 8)


def oxm(meydan, meghdar):
    return struct.pack("!HBB", 0x8000, meydan << 1, len(meghdar)) + meghdar


def payam_of(noe, badane=b"", xid=0):
    return struct.pack("!BBHI", 4, noe, 8 + len(badane), xid) + badane


def khoruj(dar):
    return struct.pack("!HHIH6x", 0, 16, dar, 0xFFFF)


def neshandan_vlan(v):
    return struct.pack("!HH", 25, 16) + oxm(6, struct.pack("!H", 0x1000 | v)) + b"\0\0\0\0\0\0"


HAZF_VLAN = struct.pack("!HH4x", 18, 8)
AFZOODAN_VLAN = struct.pack("!HHH2x", 17, 8, 0x8100)


def ghaede(tatbigh, amalha, farman=0, jadval=0):
    oxmha = b"".join(tatbigh)
    tat = por(struct.pack("!HH", 1, 4 + len(oxmha)) + oxmha)
    dastoor = b"" if farman == 3 else struct.pack("!HH4x", 4, 8 + len(amalha)) + amalha
    return payam_of(14, struct.pack("!QQBBHHHIIIH2x", 0, 0, jadval, farman, 0, 0, 100, HAME, HAME, HAME, 0) + tat + dastoor)


def goruh_of(shenase, satlha, farman=0):
    badane = b"".join(struct.pack("!HHII4x", 16 + len(a), 0, dar, HAME) + a for dar, a in satlha)
    return payam_of(15, struct.pack("!HBxI", farman, 3, shenase) + badane)


class Jsonrpc:
    def __init__(self, r, w, ettela=None):
        self.r, self.w, self.ettela = r, w, ettela
        self.shomare, self.montazer = 0, {}
        self.kar = asyncio.create_task(self._bekhan())

    async def _bekhan(self):
        ramz, baz, matn = codecs.getincrementaldecoder("utf8")(), json.JSONDecoder(), ""
        try:
            while dade := await self.r.read(65536):
                matn = (matn + ramz.decode(dade)).lstrip()
                while matn:
                    try:
                        payam, payan = baz.raw_decode(matn)
                    except ValueError:
                        break
                    matn = matn[payan:].lstrip()
                    self._payam(payam)
        except KHATAHA:
            pass
        finally:
            for ayande in self.montazer.values():
                if not ayande.done():
                    ayande.set_exception(ConnectionResetError())
            self.montazer.clear()

    def _payam(self, payam):
        if payam.get("method") == "echo":
            self.w.write(json.dumps({"id": payam["id"], "result": payam["params"], "error": None}).encode())
        elif payam.get("method") == "update":
            self.ettela(payam["params"][1])
        elif payam.get("id") in self.montazer:
            ayande = self.montazer.pop(payam["id"])
            if not ayande.done():
                ayande.set_result(payam)

    async def darkhast(self, ravesh, *params):
        if self.kar.done():
            raise ConnectionResetError
        self.shomare += 1
        ayande = self.montazer[self.shomare] = asyncio.get_running_loop().create_future()
        self.w.write(json.dumps({"method": ravesh, "params": list(params), "id": self.shomare}).encode())
        payam = await ayande
        if payam.get("error"):
            raise RuntimeError(payam["error"])
        return payam["result"]


class Svich:
    def __init__(self, rishe, s, ghaleb, shim, dargahha):
        self.s, self.pooshe, self.dargahha = s, os.path.join(rishe, f"s{s}"), dargahha
        os.makedirs(self.pooshe)
        shutil.copy(ghaleb, os.path.join(self.pooshe, "conf.db"))
        self.goruhha = os.path.join(self.pooshe, "goruhha")
        self.siasat(KLASIK)
        self.sock = os.path.join(self.pooshe, "db.sock")
        self.fazaye_nam = f"drs{os.getpid()}x{s}"
        self.mohit = dict(os.environ, OVS_RUNDIR=self.pooshe, OVS_LOGDIR=self.pooshe, OVS_DBDIR=self.pooshe, LD_PRELOAD=shim,
                          LD_LIBRARY_PATH=os.path.join(OSSL, "lib"), DRSYNTH_GORUHHA=self.goruhha)
        self.vasl_peyvand, self.kelid, self.bala = {}, {}, asyncio.Event()

    def siasat(self, goruhha):
        with open(self.goruhha + ".n", "w") as f:
            f.write(goruhha + "\n")
        os.replace(self.goruhha + ".n", self.goruhha)

    async def rah_andaz(self, rishe):
        kelid, gov = os.path.join(rishe, "kelid.pem"), os.path.join(rishe, "govahi.pem")
        paye = ["--pidfile", "--detach", "--no-chdir", "--log-file"]
        bastan = [f"--{a}=db:Open_vSwitch,SSL,{b}" for a, b in (("private-key", "private_key"), ("certificate", "certificate"), ("ca-cert", "ca_cert"))]
        dakhel = ["ip", "netns", "exec", self.fazaye_nam]
        await asyncio.to_thread(ejrakon, *dakhel, "ovsdb-server", os.path.join(self.pooshe, "conf.db"), f"--remote=punix:{self.sock}",
                                "--remote=db:Open_vSwitch,Open_vSwitch,manager_options", *bastan, *paye, mohit=self.mohit)
        vsctl = ["ovs-vsctl", f"--db=unix:{self.sock}"]
        await asyncio.to_thread(ejrakon, *vsctl, "--no-wait", "init", mohit=self.mohit)
        await asyncio.to_thread(ejrakon, *dakhel, "ovs-vswitchd", f"unix:{self.sock}", "--disable-system", *paye, mohit=self.mohit)
        farman = ["set-ssl", kelid, gov, gov, "--", "add-br", "br", "--", "set", "bridge", "br", "datapath_type=netdev", "protocols=OpenFlow13",
                  "fail_mode=secure", f"other_config:datapath-id={self.s + 1:016x}"]
        for nam, dar in self.dargahha.items():
            farman += ["--", "add-port", "br", nam, "--", "set", "interface", nam, f"ofport_request={dar}"]
        farman += ["--", "set-controller", "br", f"ssl:10.{self.s + 1}.0.1:9", "--", "set", "controller", "br", "connection_mode=out-of-band", "max_backoff=1000",
                   "--", "--id=@m", "create", "manager", f'target="ssl:10.{self.s + 1}.0.1:9"', "connection_mode=out-of-band", "max_backoff=1000",
                   "--", "set", "open_vswitch", ".", "manager_options=@m"]
        await asyncio.to_thread(ejrakon, *vsctl, *farman, mohit=self.mohit)
        r, w = await asyncio.open_unix_connection(self.sock, limit=2 ** 22)
        self.db = Jsonrpc(r, w, self._ettela)
        self._ettela(await self.db.darkhast("monitor", "Open_vSwitch", "m", {"Interface": {"columns": ["name", "options", "link_state"]}}))
        ctl = next(x for x in os.listdir(self.pooshe) if x.startswith("ovs-vswitchd.") and x.endswith(".ctl"))
        r, w = await asyncio.open_unix_connection(os.path.join(self.pooshe, ctl))
        self.ctl = Jsonrpc(r, w)

    def _ettela(self, taghir):
        for radif in taghir.get("Interface", {}).values():
            jadid = radif.get("new")
            if not jadid:
                continue
            nam = jadid["name"]
            self.vasl_peyvand[nam] = jadid["link_state"] == "up"
            psk = dict(jadid["options"][1]).get("psk")
            if psk and psk != self.kelid.get(nam):
                self.kelid[nam] = psk
                self.kelid_taze(self.s, nam, psk)
        self.bala.set()

    async def hadaf(self, neshani, dargah_of, dargah_db):
        amal = [{"op": "update", "table": j, "where": [], "row": {"target": f"ssl:{neshani}:{d}"}} for j, d in (("Controller", dargah_of), ("Manager", dargah_db))]
        await self.db.darkhast("transact", "Open_vSwitch", *amal)

    async def bidar(self):
        while True:
            await self.ctl.darkhast("version")
            await asyncio.sleep(0.02)

    def bekosh(self):
        for nam in ("ovs-vswitchd", "ovsdb-server"):
            try:
                os.kill(int(open(os.path.join(self.pooshe, nam + ".pid")).read()), signal.SIGKILL)
            except (OSError, ValueError):
                pass
        subprocess.run(["ip", "netns", "del", self.fazaye_nam], capture_output=True)


class ReleTakhir(Rele):
    def __init__(self, amar, tls, takhir):
        self.takhir, self.neshani = takhir, None
        super().__init__(amar, tls)

    async def shoroo(self):
        self.server = await asyncio.start_server(self._kar, "0.0.0.0", 0)
        self.dargah = self.server.sockets[0].getsockname()[1]

    async def _kar(self, r, w):
        if self.neshani is not None and w.get_extra_info("sockname")[0] != self.neshani:
            w.transport.abort()
            return
        await super()._kar(r, w)

    async def _pomp(self, r, w):
        halghe, saf = asyncio.get_running_loop(), asyncio.Queue()

        async def benevis():
            avval = 2 * self.takhir
            while True:
                zaman, dade = await saf.get()
                dirang = zaman + avval - halghe.time()
                if dirang > 0:
                    await asyncio.sleep(dirang)
                avval = 0
                if not dade:
                    return
                w.write(dade)
                await w.drain()

        kar = asyncio.create_task(benevis())
        try:
            while True:
                dade = await r.read(65536)
                saf.put_nowait((halghe.time() + self.takhir, dade))
                if not dade:
                    break
            await kar
        except KHATAHA:
            pass
        finally:
            kar.cancel()
            w.transport.abort()


class ReleHamrah(ReleTakhir):
    def __init__(self, asli):
        self.asli = asli
        super().__init__(asli.amar, asli.tls, asli.takhir)

    kharab = property(lambda self: self.asli.kharab, lambda self, v: None)
    koshte = property(lambda self: self.asli.koshte, lambda self, v: None)
    dastdad = property(lambda self: self.asli.dastdad, lambda self, v: None)


class KanalOvs(Kanal):
    def __init__(self, shabake, x):
        super().__init__(shabake, x)
        self.rele = ReleTakhir(shabake.amar, self.tls, shabake.takhir[x])
        self.noobat = 0
        self.zaman_barpa = None

    async def amade(self, artegha, sanjagh):
        if not self.kontrol:
            await super().amade(artegha, sanjagh)
            return
        self.jadid, self.sanjagh = (artegha[self.do_sar[0]], artegha[self.do_sar[1]]), sanjagh
        zamine = self.sh.zamineha.server[HIBRID if sanjagh else (HIBRID + ":" + KLASIK if self.jadid[1] else KLASIK)]
        self.rele_db = ReleHamrah(self.rele)
        self.serverha = []
        for rele, paziresh in ((self.rele, self._paziresh_of), (self.rele_db, self._paziresh_db)):
            await rele.shoroo()
            server = await asyncio.start_server(paziresh, MIZBAN, 0, ssl=zamine, ssl_handshake_timeout=5)
            rele.maghsad = server.sockets[0].getsockname()[1]
            self.serverha.append(server)
        self.server, self.dargah = self.serverha[0], self.rele.maghsad
        self.of = self.db = None
        self.amade_of, self.amade_db = asyncio.Event(), asyncio.Event()

    async def _paziresh_of(self, r, w):
        try:
            goruh = w.get_extra_info("ssl_object").group()
            w.write(payam_of(0) + payam_of(5, xid=1))
            while True:
                _, noe, tul, xid = struct.unpack("!BBHI", await r.readexactly(8))
                badane = await r.readexactly(tul - 8)
                if noe == 2:
                    w.write(payam_of(3, badane, xid))
                elif noe == 6:
                    self.of = (w, goruh)
                    self.amade_of.set()
                elif noe == 21:
                    self.manea.set()
                elif noe == 1:
                    self.sh.amar["khata_of"] += 1
        except KHATAHA:
            pass
        finally:
            w.transport.abort()

    async def _paziresh_db(self, r, w):
        try:
            goruh = w.get_extra_info("ssl_object").group()
            db = Jsonrpc(r, w)
            await db.darkhast("list_dbs")
            self.db = (db, goruh, w)
            self.amade_db.set()
            await db.kar
        except (*KHATAHA, RuntimeError):
            pass
        finally:
            w.transport.abort()

    async def _goosh(self, r, taraf):
        try:
            while True:
                dade = await bekhan_ghab(r)
                if not self.tls:
                    dade = shabihsaz.AESGCM(self.sh.kelidha[(self.do_sar[taraf], self.x)][0]).decrypt(*self._joda(dade), None)
                self.sh.az_peyvand(self, taraf, dade)
        except (*KHATAHA, KeyError):
            pass

    def ghat(self):
        super().ghat()
        if self.kontrol:
            self.rele_db.ghat()
            self.of = self.db = None

    async def _talash(self, goruhha):
        shoroo = time.perf_counter()
        if self.kontrol:
            svich = self.sh.bastar.svichha[self.do_sar[0]]
            svich.siasat(goruhha)
            self.noobat = self.noobat % 200 + 1
            neshani = f"10.{self.do_sar[0] + 1}.0.{self.noobat}"
            self.amade_of.clear()
            self.amade_db.clear()
            self.rele.neshani = self.rele_db.neshani = neshani
            await svich.hadaf(neshani, self.rele.dargah, self.rele_db.dargah)
            bidar = asyncio.create_task(svich.bidar())
            try:
                async with asyncio.timeout(MOHLAT_AVAL if KLASIK in goruhha.split(":") and goruhha != KLASIK else MOHLAT_AKHAR):
                    await self.amade_of.wait()
                    await self.amade_db.wait()
            except asyncio.TimeoutError:
                return False
            finally:
                bidar.cancel()
            self.asl = [HIBRID if self.of[1] == self.db[1] == HIBRID else KLASIK] * 2
            self.bala = True
        elif not await super()._talash(goruhha):
            return False
        self.zaman_barpa = time.perf_counter() - shoroo
        return True

    def ersal(self, taraf, dade):
        if not self.kontrol:
            return super().ersal(taraf, dade)
        if not self.bala or self.db is None or self.db[2].is_closing():
            return False
        bast = json.loads(dade)
        nam = self.sh.bastar.nam_dar(bast["l"], self.do_sar[0])
        amal = {"op": "mutate", "table": "Interface", "where": [["name", "==", nam]],
                "mutations": [["options", "delete", ["set", ["psk"]]], ["options", "insert", ["map", [["psk", bast["k"]]]]]]}
        self.karha.append(asyncio.create_task(self._benevis_db(amal)))
        return True

    async def _benevis_db(self, amal):
        try:
            await self.db[0].darkhast("transact", "Open_vSwitch", amal)
        except (*KHATAHA, TypeError):
            pass

    async def azmoon_manfi(self):
        if not self.kontrol:
            return await super().azmoon_manfi()
        javab = set()
        for rele in (self.rele, self.rele_db):
            try:
                async with asyncio.timeout(2.0):
                    _, w = await asyncio.open_connection(MIZBAN, rele.maghsad, ssl=self.sh.zamineha.moshtari[KLASIK], server_hostname="drsynth")
                w.transport.abort()
                javab.add("ghabul")
            except KHATAHA:
                javab.add("rad")
        return javab.pop() if len(javab) == 1 else "nahamahang"

    async def payan(self):
        if self.kontrol:
            for q in (self.serverha[1], self.rele_db.server):
                q.close()
        await super().payan()


class ShabakeOvs(Shabake):
    def __init__(self, dade, zamineha, amar, bastar):
        super().__init__(dade, zamineha, amar)
        self.bastar, self.takhir, self.shomare = bastar, bastar.takhir, 0
        self.rad, self.resid_kavosh, self.resid_dade = {}, set(), {}
        self.taze = asyncio.Event()

    async def barpa(self, barname, t):
        self.t = t
        self.nasb = {f: [i for i in range(len(j["masirha"])) if barname["nasb"][f"{f},{i}"][t]] for f, j in self.jaryanha.items()}
        artegha = {int(d): (v is not None and v <= t) for d, v in barname["artegha"].items()}
        sanjagh = {int(x): (v is not None and v <= t) for x, v in barname["sanjagh"].items()}
        self.kanalha = {x: KanalOvs(self, x) for x in range(self.m + self.n)}
        await asyncio.gather(*(k.amade(artegha, sanjagh.get(x, False)) for x, k in self.kanalha.items()))
        await self.bazsazi(set(self.kanalha))
        await self.nasb_ghavaed()

    async def nasb_ghavaed(self):
        b = self.bastar
        payamha = {s: [ghaede([], b"", farman=3, jadval=0xFF), goruh_of(0xFFFFFFFC, [], farman=2)] for s in range(self.n)}
        self.shomare_masir = {}
        for f, nasb in self.nasb.items():
            j, satlha = self.jaryanha[f], []
            mabda = j["masirha_gereh"][0][0]
            for i in nasb:
                q = b.shomare_masir[(f, i)]
                gereh, masir = j["masirha_gereh"][i], j["masirha"][i]
                self.shomare_masir[q] = (f, i)
                dar = [b.dar(l, v) for l, v in zip(masir, gereh)]
                vorud = [None] + [b.dar(l, v) for l, v in zip(masir, gereh[1:])]
                h = len(masir)
                satlha.append((b.dar_payesh[(f, i)], AFZOODAN_VLAN + neshandan_vlan(DADE + q) + khoruj(dar[0])))
                payamha[mabda].append(ghaede([oxm(0, struct.pack("!I", SERVIS)), oxm(6, struct.pack("!H", 0x1000 | KAVOSH + q))], khoruj(dar[0])))
                for k in range(1, h + 1):
                    for paye in (DADE, KAVOSH):
                        tatbigh = [oxm(0, struct.pack("!I", vorud[k])), oxm(6, struct.pack("!H", 0x1000 | paye + q))]
                        if k < h:
                            amal = khoruj(dar[k])
                        elif paye == DADE:
                            amal = HAZF_VLAN + khoruj(MIZBAN_OF)
                        else:
                            amal = neshandan_vlan(BARGASHT + q) + khoruj(HAMAN_DAR)
                        payamha[gereh[k]].append(ghaede(tatbigh, amal))
                    tatbigh = [oxm(0, struct.pack("!I", dar[k - 1])), oxm(6, struct.pack("!H", 0x1000 | BARGASHT + q))]
                    payamha[gereh[k - 1]].append(ghaede(tatbigh, khoruj(vorud[k - 1] if k > 1 else SERVIS)))
            payamha[mabda].append(goruh_of(f + 1, satlha))
            tatbigh = [oxm(0, struct.pack("!I", MIZBAN_OF)), oxm(5, b"\x08\x00"), oxm(10, b"\x11"), oxm(16, struct.pack("!H", 20000 + f))]
            payamha[mabda].append(ghaede(tatbigh, struct.pack("!HHI", 22, 8, f + 1)))
        self.amar["ghavaed"] += sum(len(p) - 2 for p in payamha.values())
        mande = payamha
        for _ in range(TEKRAR_GHAVAED):
            anjam = await asyncio.gather(*(self._nasb_svich(s, p) for s, p in mande.items()))
            mande = {s: p for (s, p), khob in zip(mande.items(), anjam) if not khob}
            if not mande:
                return
            self.amar["tekrar_ghavaed"] += len(mande)
            await self.bazsazi({self.m + s for s in mande})
        raise RuntimeError(sorted(mande))

    async def _nasb_svich(self, s, payamha):
        kanal = self.kanalha[self.m + s]
        kanal.manea = asyncio.Event()
        if kanal.of is None:
            return False
        kanal.of[0].write(b"".join(payamha) + payam_of(20, xid=2))
        try:
            async with asyncio.timeout(MOHLAT_GHAVAED):
                await kanal.manea.wait()
        except asyncio.TimeoutError:
            return False
        return True

    def kelid_taze(self, s, nam, psk):
        l = self.bastar.peyvand_dar[nam][0]
        kanal = self.kanalha[self.m + s]
        self.kelid_resid(s, l, bytes.fromhex(psk), kanal.asl[0])

    def _sabt(self, dade, radd):
        bast = baz_ghab(dade)
        if bast is not None and bast[0] == 1:
            self.rad.setdefault(bast[3], []).append(radd)

    def be_peyvand(self, l, taraf, dade):
        kanal = self.kanalha[l]
        if baz_ghab(dade) is not None and kanal.ersal(taraf, dade):
            self._sabt(dade, (kanal.x, kanal.asl[taraf]))

    def az_peyvand(self, kanal, taraf, dade):
        self._sabt(dade, (kanal.x, kanal.asl[taraf]))
        os.write(self.bastar.tap_peyvand[(kanal.x, taraf)], dade)

    def servis(self, dade):
        bast = baz_ghab(dade)
        if bast is not None and bast[0] == 2 and bast[3] == self.shomare:
            self.resid_kavosh.add(bast[2])
            self.taze.set()

    def mizban(self, dade):
        bast = baz_ghab(dade)
        if bast is not None and bast[0] == 1 and bast[3] in self.dar_rah_dade:
            self.resid_dade.setdefault(bast[1], bast[3])
            self.taze.set()

    async def _ta(self, sharti, mohlat):
        halghe = asyncio.get_running_loop()
        payan = halghe.time() + mohlat
        while not sharti():
            self.taze.clear()
            try:
                async with asyncio.timeout_at(payan):
                    await self.taze.wait()
            except asyncio.TimeoutError:
                return sharti()
        return True

    async def arzyabi(self):
        b = self.bastar
        self.shomare += 1
        self.dorha = [1, 1]
        self.resid_kavosh = set()
        bala = {q for q, (f, i) in self.shomare_masir.items() if all(self.kanalha[l].bala for l in self.jaryanha[f]["masirha"][i])}
        for _ in range(TEKRAR_KAVOSH):
            for q, (f, i) in self.shomare_masir.items():
                if q not in self.resid_kavosh:
                    os.write(b.tap_servis[self.jaryanha[f]["masirha_gereh"][i][0]], ghab_ip(f, 2, q, self.shomare, vlan=KAVOSH + q))
            if await self._ta(lambda: bala <= self.resid_kavosh, b.rtt + 0.2):
                break
            self.amar["tekrar_kavosh"] += 1
            self.dorha[0] += 1
        await asyncio.sleep(0.01)
        await b.payesh({self.shomare_masir[q]: q in self.resid_kavosh for q in self.shomare_masir})
        self.rad, self.resid_dade, self.dar_rah_dade = {}, {}, set()
        zende = {self.shomare_masir[q][0] for q in self.resid_kavosh}
        for _ in range(TEKRAR_KAVOSH):
            for f, j in self.jaryanha.items():
                if f not in self.resid_dade:
                    self.shomare += 1
                    self.dar_rah_dade.add(self.shomare)
                    os.write(b.tap_mizban[j["masirha_gereh"][0][0]], ghab_ip(f, 1, 0, self.shomare))
            if await self._ta(lambda: zende <= set(self.resid_dade), b.rtt + 0.2):
                break
            self.amar["tekrar_dade"] += 1
            self.dorha[1] += 1
        await asyncio.sleep(0.01)
        khoruji = []
        for f in sorted(self.jaryanha):
            if f not in self.resid_dade:
                khoruji.append(-1)
                continue
            radd = self.rad[self.resid_dade[f]]
            i = next(i for i in self.nasb[f] if [x for x, _ in radd[::2]] == self.jaryanha[f]["masirha"][i])
            khoruji.append(2 * i + int(all(g == HIBRID for _, g in radd)))
        return khoruji


class Bastar:
    def __init__(self, dade, takhir, rishe):
        self.dade, self.takhir, self.rishe, self.shabake = dade, takhir, rishe, None
        self.n = dade["tedad_svich"]
        self.dargahha = {s: {} for s in range(self.n)}
        self.peyvand_dar, self.tap_peyvand, self.dar_payesh, self.shomare_masir = {}, {}, {}, {}
        self.tap_servis, self.tap_mizban, self.tap_payesh, self.hal_payesh = {}, {}, {}, {}
        for l, do_sar in enumerate(dade["peyvandha"]):
            for taraf, s in enumerate(do_sar):
                nam = f"dl{l}{'ab'[taraf]}"
                self.dargahha[s][nam] = len(self.dargahha[s]) + 1
                self.peyvand_dar[nam] = (l, taraf)
        for s in range(self.n):
            self.dargahha[s][f"dp{s}"], self.dargahha[s][f"dh{s}"] = SERVIS, MIZBAN_OF
        masirha = 0.0
        for j in dade["jaryanha"]:
            for i, masir in enumerate(j["masirha"]):
                kelid = (j["shenase"], i)
                q = self.shomare_masir[kelid] = len(self.shomare_masir) + 1
                self.dar_payesh[kelid] = AVAL_PAYESH + q
                self.dargahha[j["masirha_gereh"][i][0]][f"dm{q}"] = AVAL_PAYESH + q
                masirha = max(masirha, sum(takhir[l] for l in masir))
        self.rtt = 2 * masirha

    def nam_dar(self, l, s):
        return f"dl{l}{'ab'[self.dade['peyvandha'][l].index(s)]}"

    def dar(self, l, s):
        return self.dargahha[s][self.nam_dar(l, s)]

    def _khanande(self, fd, kar):
        def bekhan():
            while True:
                try:
                    dade = os.read(fd, 65536)
                except BlockingIOError:
                    return
                if self.shabake is not None:
                    kar(dade)
        asyncio.get_running_loop().add_reader(fd, bekhan)

    async def rah_andaz(self, ghaleb, shim):
        for s, d in self.dargahha.items():
            for nam in d:
                fd = tap(nam)
                if nam in self.peyvand_dar:
                    l, taraf = self.peyvand_dar[nam]
                    self.tap_peyvand[(l, taraf)] = fd
                    self._khanande(fd, lambda dade, l=l, taraf=taraf: self.shabake.be_peyvand(l, taraf, dade))
                elif nam[1] == "p":
                    self.tap_servis[s] = fd
                    self._khanande(fd, lambda dade: self.shabake.servis(dade))
                elif nam[1] == "h":
                    self.tap_mizban[s] = fd
                    self._khanande(fd, lambda dade: self.shabake.mizban(dade))
                else:
                    self.tap_payesh[int(nam[2:])] = (fd, s)
                    self.hal_payesh[int(nam[2:])] = True
        self.svichha = {s: Svich(self.rishe, s, ghaleb, shim, d) for s, d in self.dargahha.items()}
        for s, svich in self.svichha.items():
            fazaye_nam, shabake = svich.fazaye_nam, f"10.{s + 1}"
            ejrakon("ip", "netns", "add", fazaye_nam)
            birun = [f"link add dv{s} type veth peer name mg0 netns {fazaye_nam}", f"addr add {shabake}.255.1/16 dev dv{s}", f"link set dv{s} up",
                     f"route add local {shabake}.0.0/17 dev lo"] + [f"link set {nam} netns {fazaye_nam}" for nam in self.dargahha[s]]
            darun = ["link set lo up", f"addr add {shabake}.255.2/16 dev mg0", "link set mg0 up"] + [f"link set {nam} up" for nam in self.dargahha[s]]
            subprocess.run(["ip", "-batch", "-"], input="\n".join(birun) + "\n", text=True, check=True)
            subprocess.run(["ip", "-n", fazaye_nam, "-batch", "-"], input="\n".join(darun) + "\n", text=True, check=True)
        dar = asyncio.Semaphore(4)

        async def yeki(svich):
            async with dar:
                await svich.rah_andaz(self.rishe)

        for svich in self.svichha.values():
            svich.kelid_taze = lambda s, nam, psk: self.shabake.kelid_taze(s, nam, psk)
        await asyncio.gather(*(yeki(x) for x in self.svichha.values()))

    async def payesh(self, zende):
        avaz = {}
        for kelid, hal in zende.items():
            q = self.shomare_masir[kelid]
            if self.hal_payesh[q] != hal:
                fd, s = self.tap_payesh[q]
                fcntl.ioctl(fd, TUNSETCARRIER, struct.pack("I", int(hal)))
                self.hal_payesh[q] = hal
                avaz.setdefault(s, {})[f"dm{q}"] = hal

        async def yeki(svich, namha):
            async with asyncio.timeout(10):
                while any(svich.vasl_peyvand.get(nam) != hal for nam, hal in namha.items()):
                    svich.bala.clear()
                    await svich.bala.wait()
                await svich.ctl.darkhast("revalidator/wait")

        await asyncio.gather(*(yeki(self.svichha[s], namha) for s, namha in avaz.items()))

    def payan(self):
        for fd in [*self.tap_peyvand.values(), *self.tap_servis.values(), *self.tap_mizban.values()]:
            asyncio.get_running_loop().remove_reader(fd)
        for svich in self.svichha.values():
            svich.bekosh()


async def ejra(dade, takhir, zamineha, rishe, saghf, faghat, parvande):
    amar = {"salam_hibrid": set(), "salam_klasik": set(), "dastdad_gerefte": 0, "bi_aramesh": 0, "tekrar": 0, "tekrar_dade": 0, "tekrar_kavosh": 0, "tekrar_ghavaed": 0, "khata_of": 0, "ghavaed": 0}
    ghaleb, shim = os.path.join(rishe, "ghaleb.db"), os.path.join(rishe, "goruh_ovs.so")
    ejrakon("ovsdb-tool", "create", ghaleb, TARH)
    ejrakon("gcc", "-shared", "-fPIC", "-O2", f"-I{OSSL}/include", os.path.join(INJA, "goruh_ovs.c"), "-o", shim, "-ldl")
    bastar = Bastar(dade, takhir, rishe)
    tamam = 0
    try:
        await bastar.rah_andaz(ghaleb, shim)
        goroohha = {}
        for shomare, e in enumerate(dade["ejraha"]):
            if not faghat or e["rahbord"] in faghat:
                goroohha.setdefault((e["rahbord"], e["t"]), []).append((shomare, e))
        for (rahbord, t), ejraha in sorted(goroohha.items()):
            shabake = ShabakeOvs(dade, zamineha, amar, bastar)
            bastar.shabake = shabake
            shoroo = time.perf_counter()
            await shabake.barpa(dade["barnameha"][rahbord], t)
            zaman = time.perf_counter() - shoroo
            goruh = [k.asl[0] for k in shabake.kanalha.values() if k.tls and k.bala]
            sabt = {"noe": "barpa", "rahbord": rahbord, "t": t, "bala": sum(k.bala for k in shabake.kanalha.values()), "kanal": len(shabake.kanalha),
                    "hibrid": sum(g == HIBRID for g in goruh), "tls": len(goruh), "zaman": round(zaman, 3),
                    "zaman_kanal": {str(x): round(k.zaman_barpa, 4) for x, k in shabake.kanalha.items() if k.zaman_barpa}}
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
                parvande.write(json.dumps({"noe": "ejra", "shomare": shomare, "natije": natije, "paeen": [x for x, k in shabake.kanalha.items() if not k.bala], "dorha": shabake.dorha}) + "\n")
                await shabake.bazgasht(kanalha)
                tamam += 1
                if saghf and tamam >= saghf:
                    break
            parvande.flush()
            await shabake.payan()
            bastar.shabake = None
            if saghf and tamam >= saghf:
                break
    finally:
        bastar.payan()
    noskhe = subprocess.run(["ovs-vswitchd", "--version"], capture_output=True, text=True).stdout.split("\n")[0]
    parvande.write(json.dumps({"noe": "amar", **{k: sorted(v) if isinstance(v, set) else v for k, v in amar.items()},
                               "openssl": ssl.OPENSSL_VERSION, "python": sys.version.split()[0], "ovs": noskhe}) + "\n")
    return tamam


def main():
    p = argparse.ArgumentParser()
    p.add_argument("topoloji")
    p.add_argument("--vorudi", default=os.path.join(NATAYEJ, "shabihsaz_vorudi"))
    p.add_argument("--takhir", default=os.path.join(NATAYEJ, "bastar_vorudi"))
    p.add_argument("--khoruji", default=os.path.join(NATAYEJ, "bastar"))
    p.add_argument("--saghf", type=int, default=0)
    p.add_argument("--faghat", nargs="*")
    p.add_argument("--dakhel", action="store_true")
    a = p.parse_args()
    if not a.dakhel:
        raise SystemExit(subprocess.run(["unshare", "-n", sys.executable, os.path.abspath(__file__), *sys.argv[1:], "--dakhel"]).returncode)
    ejrakon("ip", "link", "set", "lo", "up")
    ipv6 = "/proc/sys/net/ipv6/conf/default/disable_ipv6"
    if os.path.exists(ipv6):
        with open(ipv6, "w") as f:
            f.write("1")
    shabihsaz.MOHLAT_DAST = 1.2
    os.makedirs(a.khoruji, exist_ok=True)
    dade = json.load(open(os.path.join(a.vorudi, a.topoloji + ".json")))
    takhir = json.load(open(os.path.join(a.takhir, a.topoloji + ".json")))["takhir"]
    shoroo = time.time()
    with tempfile.TemporaryDirectory(prefix="ovs") as pooshe:
        zamineha = Zamineha(*govahi(pooshe))
        with open(os.path.join(a.khoruji, a.topoloji + ".jsonl"), "w") as parvande:
            tedad = asyncio.run(ejra(dade, takhir, zamineha, pooshe, a.saghf, a.faghat, parvande))
    print(a.topoloji, "runs", tedad, "time", round(time.time() - shoroo, 1), flush=True)


if __name__ == "__main__":
    main()
