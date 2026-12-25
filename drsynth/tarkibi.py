from __future__ import annotations

import time
from typing import List, Optional

from .madel import ADI, MAHALLI, Nemune, Senario, Siasat, marja_takhalofat
from .rastiazma import MesalNaghz


def barkhord(majmooeha, budje: int) -> Optional[list]:
    if not majmooeha:
        return []
    if budje <= 0:
        return None
    avval = min(majmooeha, key=lambda s: (len(s), sorted(s)))
    for e in sorted(avval):
        zir = barkhord([s for s in majmooeha if e not in s], budje - 1)
        if zir is not None:
            return [e] + zir
    return None


def barkhord_zirmajmooe(majmooeha, budje: int) -> Optional[list]:
    if not majmooeha:
        return []
    if budje <= 0:
        return None
    tedad = len(majmooeha)
    pooshesh = {}
    for i, s in enumerate(majmooeha):
        bit = 1 << i
        for e in s:
            pooshesh[e] = pooshesh.get(e, 0) | bit
    namayande = {}
    for e in sorted(pooshesh):
        namayande.setdefault(pooshesh[e], e)
    kamel = (1 << tedad) - 1
    behtarin = {0: ()}
    laye = [0]
    for _ in range(min(budje, tedad)):
        jadid = []
        for S in laye:
            for M, e in namayande.items():
                T = S | M
                if T not in behtarin:
                    behtarin[T] = behtarin[S] + (e,)
                    if T == kamel:
                        return list(behtarin[T])
                    jadid.append(T)
        laye = jadid
        if not laye:
            break
    return None


RAVESHHA = {"derakht": barkhord, "zirmajmooe": barkhord_zirmajmooe}


def pooshesh_harisane(fehrestha) -> set:
    mande = [set(s) for s in fehrestha]
    entekhab = set()
    while mande:
        shomar = {}
        for s in mande:
            for e in s:
                shomar[e] = shomar.get(e, 0) + 1
        behtarin = min(shomar, key=lambda e: (-shomar[e], e))
        entekhab.add(behtarin)
        mande = [s for s in mande if behtarin not in s]
    return entekhab


class RastiazmaTarkibi:
    def __init__(self, nemune: Nemune, bazr: int = 0, kamine: bool = True, ravesh: str = "derakht", kahesh: bool = False):
        self.nemune = nemune
        self.bazr = bazr
        self.kamine = kamine
        self.ravesh = ravesh
        self.kahesh = kahesh
        self._barkhord = RAVESHHA[ravesh]
        self.tedad_porsesh = 0
        self.zaman = 0.0
        damane = nemune.damane_dastdad
        self.shekan_azad = frozenset(x for x in damane if x in nemune.darmaraz)
        self.shekan_budje = frozenset(x for x in damane if x not in nemune.darmaraz)
        self.shekan_bikhatar = frozenset(x for x in damane if x in nemune.shekanande)
        self._vabaste = {}

    def vabaste(self, masir):
        javab = self._vabaste.get(masir)
        if javab is None:
            nemune = self.nemune
            kanalha = set()
            for l in masir:
                kanalha.add(l)
                if nemune.tozi_kelid[l] != MAHALLI:
                    a, b = nemune.peyvandha[l]
                    kanalha.add(nemune.kanal_kontrol(a))
                    kanalha.add(nemune.kanal_kontrol(b))
            javab = (frozenset(masir), frozenset(kanalha))
            self._vabaste[masir] = javab
        return javab

    def _tavan(self, siasat: Siasat, x: int, t: int) -> bool:
        a, b = self.nemune.doo_sar(x)
        return siasat.artegha[a][t] and siasat.artegha[b][t]

    def _sanjagh(self, siasat: Siasat, x: int, t: int) -> bool:
        radif = siasat.sanjagh.get(x)
        return bool(radif[t]) if radif is not None else False

    def _tekrari(self, x: int) -> bool:
        return self.kahesh and x < self.nemune.tedad_peyvand

    def _masir_tavana(self, siasat: Siasat, masir, t: int) -> bool:
        nemune = self.nemune
        for l in masir:
            if nemune.tozi_kelid[l] == MAHALLI:
                if not self._tavan(siasat, l, t):
                    return False
            else:
                a, b = nemune.peyvandha[l]
                if not (self._tavan(siasat, nemune.kanal_kontrol(a), t)
                        and self._tavan(siasat, nemune.kanal_kontrol(b), t)):
                    return False
        return True

    def shahed_r1(self, siasat: Siasat, f, t: int) -> Optional[Senario]:
        nemune = self.nemune
        if not (f.hassas and siasat.taahod[f.shenase][t]):
            return None
        nasbha = siasat.nasb_shode(f, t)
        for jaygah, i in enumerate(nasbha):
            masir = f.masirha[i]
            peyvand_i, kanal_i = self.vabaste(masir)
            natavan = not self._masir_tavana(siasat, masir, t)
            azad = sorted(x for x in kanal_i if x in self.shekan_azad and not self._sanjagh(siasat, x, t))
            budjei = sorted(x for x in kanal_i if x in self.shekan_budje and not self._sanjagh(siasat, x, t))
            niaz_budje = not natavan and not azad
            if niaz_budje and not (budjei and nemune.k >= 1):
                continue
            majmooeha, azadha = [], []
            momken = True
            for j in nasbha[:jaygah]:
                peyvand_j, kanal_j = self.vabaste(f.masirha[j])
                rayegan = [x for x in kanal_j if x in nemune.darmaraz and x not in kanal_i]
                if rayegan:
                    azadha.append(rayegan)
                    continue
                namzad = {("F", l) for l in peyvand_j if l not in peyvand_i}
                namzad |= {("H", x) for x in kanal_j if x in self.shekan_budje and x not in kanal_i
                           and self._sanjagh(siasat, x, t) and not self._tekrari(x)}
                if not namzad:
                    momken = False
                    break
                majmooeha.append(namzad)
            if not momken:
                continue
            entekhab = self._barkhord(majmooeha, nemune.k - (1 if niaz_budje else 0))
            if entekhab is None:
                continue
            kharab = {e for noe, e in entekhab if noe == "F"}
            dastdad = {e for noe, e in entekhab if noe == "H"}
            if self.kamine:
                koshte = pooshesh_harisane(azadha)
                if niaz_budje:
                    dastdad.add(budjei[0])
                elif not natavan:
                    dastdad.add(azad[0])
            else:
                koshte = {x for x in nemune.darmaraz if x not in kanal_i}
                dastdad |= set(azad)
                if niaz_budje:
                    dastdad.add(budjei[0])
            return Senario(frozenset(kharab), frozenset(dastdad), frozenset(koshte)).ghanooni()
        return None

    def shahed_r2(self, siasat: Siasat, f, t: int) -> Optional[Senario]:
        nemune = self.nemune
        nasbha = siasat.nasb_shode(f, t)
        if not nasbha:
            return ADI
        majmooeha = []
        for j in nasbha:
            peyvand_j, kanal_j = self.vabaste(f.masirha[j])
            namzad = {("F", l) for l in peyvand_j}
            namzad |= {("H", x) for x in kanal_j if x in self.shekan_bikhatar and self._sanjagh(siasat, x, t)
                       and not self._tekrari(x)}
            majmooeha.append(namzad)
        entekhab = self._barkhord(majmooeha, nemune.k)
        if entekhab is None:
            return None
        return Senario(frozenset(e for noe, e in entekhab if noe == "F"),
                       frozenset(e for noe, e in entekhab if noe == "H"), frozenset())

    def porsesh(self, siasat: Siasat, t: int, vizhegi: str, daste: int = 1, jaryanha=None) -> List[MesalNaghz]:
        nemune = self.nemune
        shoroo = time.time()
        self.tedad_porsesh += 1
        namzadha = jaryanha if jaryanha is not None else nemune.jaryanha
        khoruji: List[MesalNaghz] = []
        dide = set()
        for f in namzadha:
            if len(khoruji) >= daste:
                break
            if f.shenase in dide:
                continue
            senario = self.shahed_r1(siasat, f, t) if vizhegi == "R1" else self.shahed_r2(siasat, f, t)
            if senario is None:
                continue
            r1, r2 = marja_takhalofat(nemune, siasat, t, senario)
            naghzshode = r1 if vizhegi == "R1" else r2
            if f.shenase not in naghzshode:
                raise RuntimeError(f"shahed namotabar f{f.shenase}@{t} {vizhegi}")
            jadid = tuple(sh for sh in naghzshode if sh not in dide)
            dide.update(jadid)
            khoruji.append(MesalNaghz(t, vizhegi, jadid, senario))
        self.zaman += time.time() - shoroo
        return khoruji

    def peyda(self, siasat: Siasat, daste: int = 1, marahel=None, vizhegiha=("R1", "R2")) -> List[MesalNaghz]:
        natije = []
        for t in (marahel if marahel is not None else self.nemune.T):
            for vizhegi in vizhegiha:
                natije.extend(self.porsesh(siasat, t, vizhegi, daste))
        return natije

    def momayezi(self, siasat: Siasat) -> dict:
        nemune = self.nemune
        shoroo = time.time()
        r1, r2 = {}, {}
        for t in nemune.T:
            for f in nemune.jaryanha:
                s = self.shahed_r1(siasat, f, t)
                if s is not None:
                    r1[(f.shenase, t)] = s
                s = self.shahed_r2(siasat, f, t)
                if s is not None:
                    r2[(f.shenase, t)] = s
        self.zaman += time.time() - shoroo
        return {"r1": r1, "r2": r2}
