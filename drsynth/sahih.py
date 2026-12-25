from __future__ import annotations

import time
from typing import Dict, List, Optional

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix

from .gozar import SANJAGH, Gozar, RastiazmaGozar
from .madel import MAHALLI, Nemune, Senario, Siasat, dar_bikhatar, dar_khasmane
from .panjere import RastiazmaPanjere, pinhaye_bohrani
from .sazande import mortabet, vabaste_jaryan


def _sabet(v):
    return type(v) is bool


class SazandeSahih:
    def __init__(self, nemune: Nemune, haras: bool = True, anbashte: bool = True, gozinesh: bool = True):
        self.nemune = nemune
        self.haras, self.anbashte, self.gozinesh = haras, anbashte, gozinesh
        self.T = nemune.T
        self.tedad = 0
        self.satrha: List[tuple] = []
        self.nashodani = False
        self.adi_kamel = False
        self.anbar_hamid: Dict = {}
        self.anbar_zende: Dict = {}
        self.vabaste_jaryan = {f.shenase: vabaste_jaryan(nemune, f) for f in nemune.jaryanha}
        self.dastgah_mortabet, self.kanal_mortabet = mortabet(nemune)
        T = self.T
        self.ART = {}
        for d in nemune.dastgahha:
            radif = []
            for t in T:
                if d in nemune.artegha_avalie:
                    radif.append(True)
                elif t == 0 or d in nemune.ghadimi or t < nemune.zoodtarin.get(d, 1):
                    radif.append(False)
                else:
                    radif.append(self._jadid())
            self.ART[d] = radif
        self.SNJ = {}
        damane = nemune.damane_dastdad
        for x in nemune.kanalhaye_sanjaghpazir:
            a, b = nemune.doo_sar(x)
            bijat = x not in damane or (haras and x not in self.kanal_mortabet)
            if x in nemune.sanjagh_avalie:
                self.SNJ[x] = [True] * len(T)
                continue
            radif = []
            for t in T:
                if bijat or self.ART[a][t] is False or self.ART[b][t] is False:
                    radif.append(False)
                else:
                    radif.append(self._jadid())
            self.SNJ[x] = radif
        self.NSB = {}
        for f in nemune.jaryanha:
            for i in range(len(f.masirha)):
                self.NSB[(f.shenase, i)] = [self._jadid() if f.hassas else True for _ in T]
        self.TAH = {f.shenase: [bool(f.hassas and t >= f.mohlat) for t in T] for f in nemune.jaryanha}
        self._paye()

    def _jadid(self) -> int:
        self.tedad += 1
        return self.tedad - 1

    def _satr(self, zarib: Dict[int, float], payin: float, bala: float):
        if not zarib:
            if payin > 1e-9 or bala < -1e-9:
                self.nashodani = True
            return
        self.satrha.append((zarib, payin, bala))

    def _kamtar_mosavi(self, adabiat, sabet_jam: float, hadd: float):
        zarib: Dict[int, float] = {}
        jam = sabet_jam
        for v, c in adabiat:
            if _sabet(v):
                jam += c if v else 0
            else:
                zarib[v] = zarib.get(v, 0) + c
        self._satr(zarib, -np.inf, hadd - jam)

    def _paye(self):
        nemune, T, ART = self.nemune, self.T, self.ART
        for d in nemune.dastgahha:
            for t in T[:-1]:
                a, b = ART[d][t], ART[d][t + 1]
                if _sabet(a) and _sabet(b):
                    continue
                self._kamtar_mosavi([(a, 1), (b, -1)], 0, 0)
        for t in T[1:]:
            adabiat = []
            for d in nemune.dastgahha:
                adabiat += [(ART[d][t], 1), (ART[d][t - 1], -1)]
            self._kamtar_mosavi(adabiat, 0, nemune.budje[t])
        if self.anbashte:
            jam = sum(1 for d in nemune.dastgahha if d in nemune.artegha_avalie)
            for t in T[1:]:
                jam += nemune.budje[t]
                self._kamtar_mosavi([(ART[d][t], 1) for d in nemune.dastgahha], 0, jam)
        if self.haras:
            gorooh = {}
            for d in nemune.dastgahha:
                if d not in self.dastgah_mortabet and nemune.arteghapazir(d) and d not in nemune.artegha_avalie:
                    gorooh.setdefault(nemune.zoodtarin.get(d, 1), []).append(d)
            for dastgahha in gorooh.values():
                dastgahha.sort()
                for a, b in zip(dastgahha, dastgahha[1:]):
                    for t in T:
                        if _sabet(ART[a][t]) and _sabet(ART[b][t]):
                            continue
                        self._kamtar_mosavi([(ART[b][t], 1), (ART[a][t], -1)], 0, 0)
        if nemune.takmil_lazem:
            for d in nemune.dastgahha:
                if nemune.arteghapazir(d):
                    v = ART[d][T[-1]]
                    if v is False:
                        self.nashodani = True
                    elif not _sabet(v):
                        self._satr({v: 1.0}, 1, 1)
        for x, radif in self.SNJ.items():
            a, b = nemune.doo_sar(x)
            for t in T:
                z = radif[t]
                if _sabet(z):
                    continue
                for u in (ART[a][t], ART[b][t]):
                    if not _sabet(u):
                        self._kamtar_mosavi([(z, 1), (u, -1)], 0, 0)
                if t < T[-1] and not _sabet(radif[t + 1]):
                    self._kamtar_mosavi([(z, 1), (radif[t + 1], -1)], 0, 0)
                elif t < T[-1] and radif[t + 1] is False:
                    self._satr({z: 1.0}, 0, 0)
        for f in nemune.hassasha:
            for t in T:
                motaghayerha = [self.NSB[(f.shenase, i)][t] for i in range(len(f.masirha))]
                if len(motaghayerha) > nemune.hadd_masir:
                    self._kamtar_mosavi([(v, 1) for v in motaghayerha], 0, nemune.hadd_masir)

    def _hamid(self, dastgahha, t):
        adabiat = []
        for d in dastgahha:
            u = self.ART[d][t]
            if u is False:
                return False
            if u is True:
                continue
            adabiat.append(u)
        if not adabiat:
            return True
        kelid = frozenset(adabiat)
        p = self.anbar_hamid.get(kelid)
        if p is None:
            p = self._jadid()
            for u in adabiat:
                self._kamtar_mosavi([(p, 1), (u, -1)], 0, 0)
            self.anbar_hamid[kelid] = p
        return p

    def _zende_nasb(self, nasb, sanjaghha):
        if nasb is False:
            return False
        if not sanjaghha:
            return nasb
        kelid = (_sabet(nasb), int(nasb), frozenset(sanjaghha))
        a = self.anbar_zende.get(kelid)
        if a is None:
            a = self._jadid()
            if not _sabet(nasb):
                self._kamtar_mosavi([(a, 1), (nasb, -1)], 0, 0)
            for z in sanjaghha:
                self._kamtar_mosavi([(a, 1), (z, 1)], 0, 1)
            self.anbar_zende[kelid] = a
        return a

    def _tahlil(self, masir, t, senario: Senario, sanjagh=None):
        nemune = self.nemune
        sanjaghha = set()
        dastgahha = set()
        amn = True
        for l in masir:
            if l in senario.kharab or l in senario.koshte:
                return None
            if nemune.tozi_kelid[l] == MAHALLI:
                kanalha = [l]
            else:
                a, b = nemune.peyvandha[l]
                kanalha = [nemune.kanal_kontrol(a), nemune.kanal_kontrol(b)]
            for x in kanalha:
                if x != l and x in senario.koshte:
                    return None
                if x in senario.dastdad:
                    amn = False
                    z = self.SNJ[x][t] if sanjagh is None else sanjagh(x)
                    if z is True:
                        return None
                    if z is not False:
                        sanjaghha.add(z)
                dastgahha.update(nemune.doo_sar(x))
        hamid = self._hamid(dastgahha, t) if amn else False
        return sanjaghha, hamid

    def _r1(self, f, t, senario, sanjagh=None, masir=None, hame_nasb=False):
        tahlilha = [self._tahlil(f.masirha[i], t, senario, sanjagh) for i in range(len(f.masirha))]
        zendeha = []
        for i, tah in enumerate(tahlilha):
            nasb = True if hame_nasb else self.NSB[(f.shenase, i)][t if masir is None else masir]
            if tah is None:
                zendeha.append(False)
                continue
            sanjaghha, hamid = tah
            if hamid is not True and nasb is not False:
                adabiat = [(nasb, 1)] + [(z, -1) for z in sanjaghha]
                if hamid is not False:
                    adabiat.append((hamid, -1))
                ghabli = [a for a in zendeha if a is not False]
                if any(a is True for a in ghabli):
                    pass
                else:
                    adabiat += [(a, -1) for a in ghabli]
                    self._kamtar_mosavi(adabiat, 0, 0)
            zendeha.append(self._zende_nasb(nasb, sanjaghha))

    def _r2(self, f, t, senario, sanjagh=None, masir=None, hame_nasb=False):
        zendeha = []
        for i in range(len(f.masirha)):
            tah = self._tahlil(f.masirha[i], t, senario, sanjagh)
            if tah is None:
                continue
            nasb = True if hame_nasb else self.NSB[(f.shenase, i)][t if masir is None else masir]
            zendeha.append(self._zende_nasb(nasb, tah[0]))
        if any(a is True for a in zendeha):
            return
        motaghayerha = [a for a in zendeha if a is not False]
        if not motaghayerha:
            self.nashodani = True
            return
        self._satr({a: 1.0 for a in motaghayerha}, 1, np.inf)

    def afzudan_senario(self, senario: Senario, marahel=None):
        nemune = self.nemune
        khasm, bikh = dar_khasmane(nemune, senario), dar_bikhatar(nemune, senario)
        asar = senario.kharab | senario.dastdad | senario.koshte
        if self.gozinesh and self.adi_kamel:
            jaryanha = [f for f in nemune.jaryanha if asar & self.vabaste_jaryan[f.shenase]]
        else:
            jaryanha = nemune.jaryanha
        for t in (marahel if marahel is not None else self.T):
            for f in jaryanha:
                if khasm and f.hassas and self.TAH[f.shenase][t] is True:
                    self._r1(f, t, senario)
                if bikh:
                    self._r2(f, t, senario)
        if not asar and marahel is None:
            self.adi_kamel = True

    def afzudan_panjere(self, pin: int, senario: Senario):
        nemune = self.nemune
        khasm, bikh = dar_khasmane(nemune, senario), dar_bikhatar(nemune, senario)
        asar = senario.kharab | senario.dastdad | senario.koshte
        jaryanha = [f for f in nemune.jaryanha if asar & self.vabaste_jaryan[f.shenase]]
        bohrani = frozenset(pinhaye_bohrani(nemune))
        for t in self.T[1:]:
            def sanjagh(x, t=t):
                return self.SNJ[x][t - 1 if x in bohrani and x > pin else t]
            for f in jaryanha:
                if khasm and f.hassas and self.TAH[f.shenase][t - 1] is True:
                    self._r1(f, t, senario, sanjagh, t - 1)
                if bikh:
                    self._r2(f, t, senario, sanjagh, t - 1)

    def afzudan_gozar(self, gozar: Gozar, gam: str, pin: int, senario: Senario):
        nemune = self.nemune
        khasm, bikh = dar_khasmane(nemune, senario), dar_bikhatar(nemune, senario)
        bohrani = frozenset(pinhaye_bohrani(nemune))
        aval = gam == SANJAGH

        def sanjagh(x):
            dar_ja = x in gozar.sanjagh
            if aval:
                return True if dar_ja else (self.SNJ[x][0] if x not in bohrani or x <= pin else False)
            return True if dar_ja and (x not in bohrani or x >= pin) else self.SNJ[x][0]
        for f in gozar.jaryanha if aval else nemune.jaryanha:
            if khasm and ("R1", f.shenase) in gozar.salem and self.TAH[f.shenase][0] is True:
                self._r1(f, 0, senario, sanjagh, 0, aval)
            if bikh and ("R2", f.shenase) in gozar.salem:
                self._r2(f, 0, senario, sanjagh, 0, aval)

    def hal(self, mohlat: Optional[float] = None):
        if self.nashodani:
            return "unsat", None
        n = self.tedad
        if not self.satrha:
            return "sat", self.estekhraj(np.zeros(n, dtype=int))
        satr, sotoon, meghdar, payin, bala = [], [], [], [], []
        for r, (zarib, lo, hi) in enumerate(self.satrha):
            for v, c in zarib.items():
                satr.append(r)
                sotoon.append(v)
                meghdar.append(c)
            payin.append(lo)
            bala.append(hi)
        A = csr_matrix((meghdar, (satr, sotoon)), shape=(len(self.satrha), n))
        gozineh = {"disp": False, "presolve": True}
        if mohlat is not None:
            gozineh["time_limit"] = max(1.0, float(mohlat))
        javab = milp(c=np.zeros(n), integrality=np.ones(n), bounds=Bounds(np.zeros(n), np.ones(n)),
                     constraints=[LinearConstraint(A, np.array(payin), np.array(bala))], options=gozineh)
        if javab.status == 0 and javab.x is not None:
            return "sat", self.estekhraj(np.round(javab.x).astype(int))
        if javab.status == 2:
            return "unsat", None
        return "unknown", None

    def estekhraj(self, x) -> Siasat:
        def arzyabi(v):
            return v if _sabet(v) else bool(x[v])
        return Siasat(
            artegha={d: [arzyabi(v) for v in radif] for d, radif in self.ART.items()},
            sanjagh={k: [arzyabi(v) for v in radif] for k, radif in self.SNJ.items()},
            nasb={k: [arzyabi(v) for v in radif] for k, radif in self.NSB.items()},
            taahod={k: list(radif) for k, radif in self.TAH.items()},
            nam="DRSynth-MILP")


def ejraye_halghe_sahih(nemune: Nemune, mohlat_zamani: float = 600.0, daste: int = 1, kamine: bool = True,
                        panjere: bool = False, gozar: Optional[Gozar] = None):
    from .madel import ADI
    from .tarkibi import RastiazmaTarkibi
    shoroo = time.time()
    sazande = SazandeSahih(nemune)
    rastiazma = RastiazmaTarkibi(nemune, kamine=kamine)
    rastiazma_panjere = RastiazmaPanjere(nemune) if panjere else None
    rastiazma_gozar = RastiazmaGozar(nemune, gozar) if gozar is not None else None
    panjereha, gozarha = set(), set()
    sazande.afzudan_senario(ADI)
    senarioha = [ADI]
    dide = {ADI}
    dor = 0
    zs = zr = 0.0
    while True:
        dor += 1
        baghi = mohlat_zamani - (time.time() - shoroo)
        if baghi <= 0:
            return {"vaziat": "timeout", "tekrar": dor - 1, "senario": len(senarioha), "zaman": time.time() - shoroo}
        a = time.time()
        vaziat, siasat = sazande.hal(baghi)
        zs += time.time() - a
        if vaziat == "unknown":
            return {"vaziat": "timeout", "tekrar": dor, "senario": len(senarioha), "zaman": time.time() - shoroo}
        if vaziat == "unsat":
            return {"vaziat": "infeasible", "tekrar": dor, "senario": len(senarioha), "zaman": time.time() - shoroo,
                    "zaman_sakht": zs, "zaman_rasti": zr, "senarioha": senarioha}
        a = time.time()
        mesalha = rastiazma.peyda(siasat, daste=daste)
        mesalha_panjere = rastiazma_panjere.peyda(siasat, daste=daste) if panjere and not mesalha else []
        gozari = gozar is not None and not mesalha and not mesalha_panjere
        mesalha_gozar = rastiazma_gozar.peyda(siasat, daste=daste) if gozari else []
        zr += time.time() - a
        if mesalha_panjere:
            tazeha = {(m.pin, m.senario) for m in mesalha_panjere} - panjereha
            if not tazeha:
                raise RuntimeError("halghe panjere pishraft nakard")
            for pin, senario in sorted(tazeha, key=str):
                panjereha.add((pin, senario))
                sazande.afzudan_panjere(pin, senario)
            continue
        if mesalha_gozar:
            tazeha = {(m.gam, m.pin, m.senario) for m in mesalha_gozar} - gozarha
            if not tazeha:
                raise RuntimeError("halghe gozar pishraft nakard")
            for gam, pin, senario in sorted(tazeha, key=str):
                gozarha.add((gam, pin, senario))
                sazande.afzudan_gozar(gozar, gam, pin, senario)
            continue
        if not mesalha:
            return {"vaziat": "verified", "tekrar": dor, "senario": len(senarioha), "zaman": time.time() - shoroo,
                    "zaman_sakht": zs, "zaman_rasti": zr, "siasat": siasat, "senarioha": senarioha}
        jadid = 0
        for m in mesalha:
            if m.senario in dide:
                continue
            dide.add(m.senario)
            senarioha.append(m.senario)
            sazande.afzudan_senario(m.senario)
            jadid += 1
        if jadid == 0:
            raise RuntimeError("halghe pishraft nakard")
