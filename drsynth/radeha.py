from __future__ import annotations

import time

from .madel import ADI, MAHALLI, Nemune, Siasat
from .manashenasi import AGAR, VA
from .sahih import SazandeSahih
from .sazande import Sazande
from .tarkibi import RastiazmaTarkibi

RADEHA = ("tartib", "peyvand", "hame", "darvaze")


def kanalhaye_masir(nemune: Nemune, masir):
    kanalha = set()
    for l in masir:
        if nemune.tozi_kelid[l] == MAHALLI:
            kanalha.add(l)
        else:
            a, b = nemune.peyvandha[l]
            kanalha |= {nemune.kanal_kontrol(a), nemune.kanal_kontrol(b)}
    return sorted(kanalha)


def bedune_sanjagh(nemune: Nemune, rade: str, x) -> bool:
    return rade == "tartib" or (rade == "peyvand" and not nemune.peyvand_ast(x))


class SazandeRade(Sazande):
    def __init__(self, nemune: Nemune, rade: str, **tanzim):
        self.rade = rade
        super().__init__(nemune, haras=rade != "hame", **tanzim)

    def _paye(self):
        nemune = self.nemune
        for x, radif in self.SNJ.items():
            if bedune_sanjagh(nemune, self.rade, x):
                self.SNJ[x] = [False] * len(radif)
            elif self.rade == "hame" and x in nemune.damane_dastdad:
                a, b = nemune.doo_sar(x)
                self.SNJ[x] = [VA(self.ART[a][t], self.ART[b][t]) for t in self.T]
        super()._paye()
        if self.rade == "darvaze":
            for f in nemune.hassasha:
                for i, masir in enumerate(f.masirha):
                    kanalha = kanalhaye_masir(nemune, masir)
                    for t in self.T:
                        shart = [VA(*[self.ART[d][t] for d in nemune.doo_sar(x)]) for x in kanalha]
                        shart += [self.SNJ[x][t] for x in kanalha if x in nemune.damane_dastdad]
                        self._afzudan(AGAR(VA(self.TAH[f.shenase][t], self.NSB[(f.shenase, i)][t]), VA(*shart)))


class SazandeSahihRade(SazandeSahih):
    def __init__(self, nemune: Nemune, rade: str):
        self.rade = rade
        super().__init__(nemune, haras=rade != "hame")

    def _paye(self):
        nemune = self.nemune
        for x, radif in self.SNJ.items():
            if bedune_sanjagh(nemune, self.rade, x):
                self.SNJ[x] = [False] * len(radif)
        super()._paye()
        if self.rade == "hame":
            for x, radif in self.SNJ.items():
                a, b = nemune.doo_sar(x)
                for t in self.T:
                    if type(radif[t]) is not bool:
                        self._kamtar_mosavi([(self.ART[a][t], 1), (self.ART[b][t], 1), (radif[t], -1)], 0, 1)
        if self.rade == "darvaze":
            for f in nemune.hassasha:
                for i, masir in enumerate(f.masirha):
                    kanalha = kanalhaye_masir(nemune, masir)
                    for t in self.T:
                        if self.TAH[f.shenase][t] is True:
                            shart = [self.ART[d][t] for x in kanalha for d in nemune.doo_sar(x)]
                            shart += [self.SNJ[x][t] for x in kanalha if x in nemune.damane_dastdad]
                            for u in shart:
                                self._kamtar_mosavi([(self.NSB[(f.shenase, i)][t], 1), (u, -1)], 0, 0)


def dar_rade(nemune: Nemune, siasat: Siasat, rade: str) -> bool:
    def tavana(x, t):
        a, b = nemune.doo_sar(x)
        return siasat.artegha[a][t] and siasat.artegha[b][t]

    for x in nemune.kanalhaye_sanjaghpazir:
        for t in nemune.T:
            if bedune_sanjagh(nemune, rade, x) and siasat.sanjagh[x][t]:
                return False
            if rade == "hame" and x in nemune.damane_dastdad and siasat.sanjagh[x][t] != tavana(x, t):
                return False
    if rade == "darvaze":
        for f in nemune.hassasha:
            for t in nemune.T:
                if siasat.taahod[f.shenase][t]:
                    for i, masir in enumerate(f.masirha):
                        if siasat.nasb[(f.shenase, i)][t]:
                            for x in kanalhaye_masir(nemune, masir):
                                if not tavana(x, t) or (x in nemune.damane_dastdad and not siasat.sanjagh[x][t]):
                                    return False
    return True


def ejraye_rade(nemune: Nemune, rade: str, motor: str = "fd", halat: str = "emkan", mohlat: float = 600.0):
    shoroo = time.time()
    sazande = SazandeSahihRade(nemune, rade) if motor == "sahih" else SazandeRade(nemune, rade, halat=halat)
    rastiazma = RastiazmaTarkibi(nemune)
    sazande.afzudan_senario(ADI)
    dide = {ADI}
    dor = 0
    while True:
        dor += 1
        baghi = mohlat - (time.time() - shoroo)
        vaziat, siasat = sazande.hal(baghi) if baghi > 0 else ("unknown", None)
        if vaziat != "sat":
            hokm = "infeasible" if vaziat == "unsat" else "timeout"
            return {"vaziat": hokm, "tekrar": dor, "senario": len(dide), "zaman": round(time.time() - shoroo, 3), "siasat": None}
        jadid = [m.senario for m in rastiazma.peyda(siasat) if m.senario not in dide]
        if not jadid:
            return {"vaziat": "verified", "tekrar": dor, "senario": len(dide), "zaman": round(time.time() - shoroo, 3), "siasat": siasat}
        for senario in dict.fromkeys(jadid):
            dide.add(senario)
            sazande.afzudan_senario(senario)
