from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Tuple

from .madel import Nemune, Senario, Siasat, dar_bikhatar, dar_khasmane, marja_natije_jaryan
from .tarkibi import RastiazmaTarkibi


@dataclass(frozen=True)
class MesalPanjere:
    t: int
    pin: int
    vizhegi: str
    jaryan: int
    senario: Senario


def pinhaye_bohrani(nemune: Nemune) -> List[int]:
    return [x for x in range(nemune.tedad_peyvand, nemune.tedad_kanal) if x in nemune.shekanande]


def pinhaye_jadid(siasat: Siasat, t: int) -> List[int]:
    return [x for x in sorted(siasat.sanjagh) if siasat.sanjagh[x][t] and not siasat.sanjagh[x][t - 1]]


def dastgahhaye_jadid(siasat: Siasat, t: int) -> List[int]:
    return [d for d in sorted(siasat.artegha) if siasat.artegha[d][t] and not siasat.artegha[d][t - 1]]


def vaziat_miani(nemune: Nemune, siasat: Siasat, masir: int, taahod: int, artegha, sanjagh) -> Siasat:
    return Siasat(artegha={d: [bool(artegha(d))] for d in siasat.artegha},
                  sanjagh={x: [bool(sanjagh(x))] for x in siasat.sanjagh},
                  nasb={k: [radif[masir]] for k, radif in siasat.nasb.items()},
                  taahod={s: [radif[taahod]] for s, radif in siasat.taahod.items()}, nam="miani")


def vaziat_pin(nemune: Nemune, siasat: Siasat, t: int, x: int) -> Siasat:
    bohrani = set(pinhaye_bohrani(nemune))
    return vaziat_miani(nemune, siasat, t - 1, t - 1, lambda d: siasat.artegha[d][t],
                        lambda y: siasat.sanjagh[y][t if y not in bohrani or y <= x else t - 1])


class RastiazmaPanjere:
    def __init__(self, nemune: Nemune, bazr: int = 0):
        self.nemune = nemune
        self.tarkibi = RastiazmaTarkibi(nemune, bazr=bazr)
        self.bohrani = set(pinhaye_bohrani(nemune))
        self.zaman = 0.0
        self.tedad_vaziat = 0

    def vaziat(self, siasat: Siasat, t: int, x: int, daste: int = 1) -> List[MesalPanjere]:
        natije = []
        miani = vaziat_pin(self.nemune, siasat, t, x)
        self.tedad_vaziat += 1
        for vizhegi, shahed in (("R1", self.tarkibi.shahed_r1), ("R2", self.tarkibi.shahed_r2)):
            shomar = 0
            for f in self.nemune.jaryanha:
                if shomar >= daste:
                    break
                senario = shahed(miani, f, 0)
                if senario is None:
                    continue
                resid, _, mahfuz = marja_natije_jaryan(self.nemune, miani, f, 0, senario)
                if resid and (vizhegi == "R2" or mahfuz):
                    raise RuntimeError(f"shahed panjere namotabar f{f.shenase}@{t} {vizhegi}")
                natije.append(MesalPanjere(t, x, vizhegi, f.shenase, senario))
                shomar += 1
        return natije

    def peyda(self, siasat: Siasat, daste: int = 1) -> List[MesalPanjere]:
        shoroo = time.time()
        natije = []
        for t in self.nemune.T[1:]:
            for x in pinhaye_jadid(siasat, t):
                if x in self.bohrani:
                    natije.extend(self.vaziat(siasat, t, x, daste))
        self.zaman += time.time() - shoroo
        return natije


def barresi_kamel_vaziat(nemune: Nemune, miani: Siasat, senarioha) -> set:
    natije = set()
    for senario in senarioha:
        khasm, bikh = dar_khasmane(nemune, senario), dar_bikhatar(nemune, senario)
        for f in nemune.jaryanha:
            resid, _, mahfuz = marja_natije_jaryan(nemune, miani, f, 0, senario)
            if khasm and f.hassas and miani.taahod[f.shenase][0] and resid and not mahfuz:
                natije.add(("R1", f.shenase))
            if bikh and not resid:
                natije.add(("R2", f.shenase))
    return natije


def kanalhaye_dastgah(nemune: Nemune, d: int) -> FrozenSet[int]:
    return frozenset(x for x in range(nemune.tedad_kanal) if d in nemune.doo_sar(x))


def ba_khamooshi(nemune: Nemune, senario: Senario, dastgahha) -> Senario:
    khamoosh = frozenset().union(*[kanalhaye_dastgah(nemune, d) for d in dastgahha])
    return Senario(senario.kharab, senario.dastdad - khamoosh, senario.koshte | khamoosh)


def ghate_khamooshi(nemune: Nemune, siasat: Siasat, t: int, d: int) -> Tuple[int, int]:
    ghat = nagozir = 0
    for f in nemune.jaryanha:
        if d in (f.mabda, f.maghsad):
            continue
        if any(siasat.nasb[(f.shenase, i)][t - 1] and d not in g for i, g in enumerate(f.masirha_gereh)):
            continue
        ghat += 1
        nagozir += all(d in g for g in f.masirha_gereh)
    return ghat, nagozir


TARTIBHA: Dict[str, Tuple[int, int]] = {"masir_ghabl_pin": (0, -1), "masir_ghabl_artegha": (-1, -1)}


def tartib_ghalat(nemune: Nemune, siasat: Siasat, t: int, nam: str) -> Siasat:
    a, z = TARTIBHA[nam]
    return vaziat_miani(nemune, siasat, t, t - 1, lambda d: siasat.artegha[d][t + a], lambda y: siasat.sanjagh[y][t + z])
