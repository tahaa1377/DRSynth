from __future__ import annotations

import time
from dataclasses import dataclass, replace
from typing import Dict, FrozenSet, List, Optional, Tuple

from .madel import Jaryan, Nemune, Senario, Siasat, marja_natije_jaryan
from .panjere import pinhaye_bohrani
from .tarkibi import RastiazmaTarkibi

SANJAGH, BARDASHT = "sanjagh", "bardasht"


@dataclass(frozen=True)
class MesalGozar:
    gam: str
    pin: int
    vizhegi: str
    jaryan: int
    senario: Senario


@dataclass(frozen=True)
class Gozar:
    sanjagh: FrozenSet[int]
    jaryanha: Tuple[Jaryan, ...]
    taahod: FrozenSet[int]
    salem: FrozenSet[Tuple[str, int]]

    def ghadimi(self, shenase: int) -> Jaryan:
        return next(f for f in self.jaryanha if f.shenase == shenase)


def jaryanhaye_ghadimi(nemune: Nemune, siasat: Siasat, t0: int, peyvand: Optional[int] = None) -> Tuple[Jaryan, ...]:
    natije = []
    for f in nemune.jaryanha:
        baghi = [i for i in siasat.nasb_shode(f, t0) if peyvand is None or peyvand not in f.masirha[i]]
        natije.append(replace(f, masirha=tuple(f.masirha[i] for i in baghi),
                              masirha_gereh=tuple(f.masirha_gereh[i] for i in baghi)))
    return tuple(natije)


def vaziat_gozar(jadid: Nemune, jaryanha, sanjagh, taahod) -> Siasat:
    return Siasat(artegha={d: [d in jadid.artegha_avalie] for d in jadid.dastgahha},
                  sanjagh={x: [x in sanjagh] for x in jadid.kanalhaye_sanjaghpazir},
                  nasb={(f.shenase, i): [True] for f in jaryanha for i in range(len(f.masirha))},
                  taahod={f.shenase: [f.shenase in taahod] for f in jaryanha}, nam="gozar")


def sakht_gozar(nemune: Nemune, siasat: Siasat, t0: int, jadid: Nemune, peyvand: Optional[int] = None) -> Gozar:
    jaryanha = jaryanhaye_ghadimi(nemune, siasat, t0, peyvand)
    sanjagh = frozenset(x for x, radif in siasat.sanjagh.items() if radif[t0])
    taahod = frozenset(f.shenase for f in nemune.hassasha if siasat.taahod[f.shenase][t0])
    tarkibi = RastiazmaTarkibi(jadid)
    vaziat = vaziat_gozar(jadid, jaryanha, sanjagh, taahod)
    salem = {("R1", f.shenase) for f in jaryanha if f.shenase in taahod and tarkibi.shahed_r1(vaziat, f, 0) is None}
    salem |= {("R2", f.shenase) for f in jaryanha if tarkibi.shahed_r2(vaziat, f, 0) is None}
    return Gozar(sanjagh, jaryanha, taahod, frozenset(salem))


def sanjagh_nakhost(siasat: Siasat) -> FrozenSet[int]:
    return frozenset(x for x, radif in siasat.sanjagh.items() if radif[0])


def jaryanhaye_jadid(jadid: Nemune, siasat: Siasat) -> Tuple[Jaryan, ...]:
    natije = []
    for f in jadid.jaryanha:
        nasb = siasat.nasb_shode(f, 0)
        natije.append(replace(f, masirha=tuple(f.masirha[i] for i in nasb),
                              masirha_gereh=tuple(f.masirha_gereh[i] for i in nasb)))
    return tuple(natije)


def taahod_mande(gozar: Gozar, siasat: Siasat) -> FrozenSet[int]:
    return frozenset(sh for sh in gozar.taahod if siasat.taahod[sh][0])


def pinhaye_gam(jadid: Nemune, gozar: Gozar, siasat: Siasat, gam: str) -> List[int]:
    bohrani, nakhost = set(pinhaye_bohrani(jadid)), sanjagh_nakhost(siasat)
    pinha = nakhost - gozar.sanjagh if gam == SANJAGH else gozar.sanjagh - nakhost
    return sorted(x for x in pinha if x in bohrani)


def sanjagh_gam(jadid: Nemune, gozar: Gozar, siasat: Siasat, gam: str, pin: Optional[int]) -> FrozenSet[int]:
    bohrani, nakhost = set(pinhaye_bohrani(jadid)), sanjagh_nakhost(siasat)
    if gam == SANJAGH:
        return gozar.sanjagh | {y for y in nakhost if y not in bohrani or pin is None or y <= pin}
    return nakhost | {y for y in gozar.sanjagh if y not in bohrani or (pin is not None and y >= pin)}


def vaziat_gam(jadid: Nemune, gozar: Gozar, siasat: Siasat, gam: str, pin: Optional[int]):
    jaryanha = gozar.jaryanha if gam == SANJAGH else jaryanhaye_jadid(jadid, siasat)
    return jaryanha, vaziat_gozar(jadid, jaryanha, sanjagh_gam(jadid, gozar, siasat, gam, pin), taahod_mande(gozar, siasat))


class RastiazmaGozar:
    def __init__(self, jadid: Nemune, gozar: Gozar, bazr: int = 0):
        self.jadid, self.gozar = jadid, gozar
        self.tarkibi = RastiazmaTarkibi(jadid, bazr=bazr)
        self.zaman = 0.0
        self.tedad_vaziat = 0

    def naghzha(self, jaryanha, vaziat: Siasat, gam: str, pin: int, daste: int) -> List[MesalGozar]:
        natije = []
        self.tedad_vaziat += 1
        for vizhegi, shahed in (("R1", self.tarkibi.shahed_r1), ("R2", self.tarkibi.shahed_r2)):
            shomar = 0
            for f in jaryanha:
                if shomar >= daste:
                    break
                if (vizhegi, f.shenase) not in self.gozar.salem:
                    continue
                senario = shahed(vaziat, f, 0)
                if senario is None:
                    continue
                resid, _, mahfuz = marja_natije_jaryan(self.jadid, vaziat, f, 0, senario)
                if resid and (vizhegi == "R2" or mahfuz):
                    raise RuntimeError(f"shahed gozar namotabar f{f.shenase} {gam} {pin} {vizhegi}")
                natije.append(MesalGozar(gam, pin, vizhegi, f.shenase, senario))
                shomar += 1
        return natije

    def peyda(self, siasat: Siasat, daste: int = 1) -> List[MesalGozar]:
        shoroo = time.time()
        natije = []
        for gam in (SANJAGH, BARDASHT):
            for pin in pinhaye_gam(self.jadid, self.gozar, siasat, gam):
                jaryanha, vaziat = vaziat_gam(self.jadid, self.gozar, siasat, gam, pin)
                natije.extend(self.naghzha(jaryanha, vaziat, gam, pin, daste))
        self.zaman += time.time() - shoroo
        return natije


def tartib_ghalat_gozar(jadid: Nemune, gozar: Gozar, siasat: Siasat, nam: str):
    nakhost = sanjagh_nakhost(siasat)
    if nam == "bardasht_aval":
        jaryanha, sanjagh = gozar.jaryanha, gozar.sanjagh & nakhost
    elif nam == "masir_aval":
        jaryanha, sanjagh = jaryanhaye_jadid(jadid, siasat), gozar.sanjagh
    else:
        raise ValueError(nam)
    return jaryanha, vaziat_gozar(jadid, jaryanha, sanjagh, taahod_mande(gozar, siasat))


TARTIBHAYE_GOZAR: Dict[str, str] = {"bardasht_aval": "R1", "masir_aval": "R1"}
