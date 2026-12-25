from __future__ import annotations

import time
from dataclasses import dataclass
from typing import List, Optional, Tuple

import z3

from .madel import ADI, KONTROLER, Nemune, Senario, Siasat, marja_takhalofat
from .manashenasi import NA, VA, YA, Manashenasi, SenarioNamadin, SiasatSabet, be_z3


@dataclass(frozen=True)
class MesalNaghz:
    t: int
    vizhegi: str
    jaryanha: Tuple[int, ...]
    senario: Senario


def _estekhraj(model, S: SenarioNamadin) -> Senario:
    def dorost(v):
        return z3.is_true(model.eval(v, model_completion=True))
    senario = Senario(frozenset(l for l, v in S.m_kharab.items() if dorost(v)),
                      frozenset(x for x, v in S.m_dastdad.items() if dorost(v)),
                      frozenset(x for x, v in S.m_koshte.items() if dorost(v)))
    return senario.ghanooni()


class Rastiazma:
    def __init__(self, nemune: Nemune, bazr: int = 0):
        self.nemune = nemune
        self.bazr = bazr
        self.tedad_porsesh = 0
        self.zaman = 0.0

    def porsesh(self, siasat: Siasat, t: int, vizhegi: str, daste: int = 1,
                mahdudiat: Optional[str] = None, jaryanha=None) -> List[MesalNaghz]:
        nemune = self.nemune
        shoroo = time.time()
        self.tedad_porsesh += 1
        S = SenarioNamadin(nemune)
        P = SiasatSabet(siasat, t)
        mana = Manashenasi(nemune, P, S)
        hallal = z3.Solver()
        hallal.set("random_seed", self.bazr)
        hallal.add(S.ghiud_khasmane() if vizhegi == "R1" else S.ghiud_bikhatar())
        if mahdudiat == "dastdad":
            hallal.add([z3.Not(v) for v in S.m_kharab.values()] + [z3.Not(v) for v in S.m_koshte.values()])
        elif mahdudiat == "kharabi":
            hallal.add([z3.Not(v) for v in S.m_dastdad.values()])
        elif mahdudiat == "adi":
            hallal.add([z3.Not(v) for v in S.hame_motaghayerha()])
        namzadha = jaryanha if jaryanha is not None else nemune.jaryanha
        if vizhegi == "R1":
            namzadha = [f for f in namzadha if f.hassas and P.taahod(f.shenase)]
        khoruji: List[MesalNaghz] = []
        neshangar = {}
        hamishe = []
        for f in namzadha:
            naghz = mana.r1_naghz(f) if vizhegi == "R1" else mana.r2_naghz(f)
            if naghz is False:
                continue
            if naghz is True:
                hamishe.append(f.shenase)
                continue
            b = z3.Bool(f"naghz_{f.shenase}")
            hallal.add(b == naghz)
            neshangar[f.shenase] = b
        if hamishe:
            khoruji.append(MesalNaghz(t, vizhegi, tuple(hamishe), ADI))
        mande = dict(neshangar)
        while mande and len(khoruji) < daste:
            hallal.push()
            hallal.add(z3.Or(list(mande.values())))
            if hallal.check() != z3.sat:
                hallal.pop()
                break
            model = hallal.model()
            naghzshode = tuple(sh for sh, b in mande.items()
                               if z3.is_true(model.eval(b, model_completion=True)))
            khoruji.append(MesalNaghz(t, vizhegi, naghzshode, _estekhraj(model, S)))
            hallal.pop()
            for sh in naghzshode:
                del mande[sh]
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
        r1, r2 = {}, {}
        for t in nemune.T:
            for f in nemune.jaryanha:
                if f.hassas and siasat.taahod[f.shenase][t]:
                    m = self.porsesh(siasat, t, "R1", 1, jaryanha=[f])
                    if m:
                        r1[(f.shenase, t)] = m[0].senario
                m = self.porsesh(siasat, t, "R2", 1, jaryanha=[f])
                if m:
                    r2[(f.shenase, t)] = m[0].senario
        return {"r1": r1, "r2": r2}

    def momayezi_sari(self, siasat: Siasat) -> dict:
        nemune = self.nemune
        r1, r2 = {}, {}
        for t in nemune.T:
            for m in self.porsesh(siasat, t, "R1", daste=10 ** 6):
                for sh in m.jaryanha:
                    r1.setdefault((sh, t), m.senario)
            for m in self.porsesh(siasat, t, "R2", daste=10 ** 6):
                for sh in m.jaryanha:
                    r2.setdefault((sh, t), m.senario)
        return {"r1": r1, "r2": r2}

    def dastebandi(self, siasat: Siasat, shenase: int, t: int) -> dict:
        f = next(x for x in self.nemune.jaryanha if x.shenase == shenase)
        khoruji = {}
        khoruji["istaa"] = bool(self.porsesh(siasat, t, "R1", 1, mahdudiat="adi", jaryanha=[f]))
        khoruji["aghabneshini"] = (not khoruji["istaa"]) and bool(
            self.porsesh(siasat, t, "R1", 1, mahdudiat="dastdad", jaryanha=[f]))
        khoruji["jaygozini"] = (not khoruji["istaa"]) and bool(
            self.porsesh(siasat, t, "R1", 1, mahdudiat="kharabi", jaryanha=[f]))
        khoruji["tozi_kelid"] = self._tozi_kelid(siasat, f, t)
        return khoruji

    def _tozi_kelid(self, siasat: Siasat, f, t: int) -> bool:
        nemune = self.nemune
        S = SenarioNamadin(nemune)
        P = SiasatSabet(siasat, t)
        mana = Manashenasi(nemune, P, S)
        if not P.taahod(f.shenase):
            return False
        entekhab = mana.entekhabi(f)
        ajza = []
        for i, masir in enumerate(f.masirha):
            penhan = []
            for l in masir:
                if nemune.tozi_kelid[l] != KONTROLER:
                    continue
                a, b = nemune.peyvandha[l]
                if P.artegha(a) and P.artegha(b):
                    penhan.append(NA(mana.peyvand_mahfuz(l)))
            if penhan:
                ajza.append(VA(entekhab[i], YA(*penhan)))
        hadaf = YA(*ajza)
        if hadaf is False:
            return False
        hallal = z3.Solver()
        hallal.add(S.ghiud_khasmane())
        hallal.add(be_z3(hadaf))
        return hallal.check() == z3.sat


def kamine_senario(nemune: Nemune, siasat: Siasat, t: int, shenase: int, vizhegi: str,
                   senario: Senario) -> Senario:
    def bad(s):
        a, b = marja_takhalofat(nemune, siasat, t, s)
        return shenase in (a if vizhegi == "R1" else b)
    feli = senario
    for noe in ("koshte", "dastdad", "kharab"):
        for e in sorted(getattr(feli, noe)):
            ajza = {"kharab": set(feli.kharab), "dastdad": set(feli.dastdad), "koshte": set(feli.koshte)}
            ajza[noe].discard(e)
            namzad = Senario(frozenset(ajza["kharab"]), frozenset(ajza["dastdad"]), frozenset(ajza["koshte"]))
            if bad(namzad):
                feli = namzad
    return feli


def barresi_kamel(nemune: Nemune, siasat: Siasat, senarioha) -> dict:
    r1, r2 = set(), set()
    for senario in senarioha:
        for t in nemune.T:
            a, b = marja_takhalofat(nemune, siasat, t, senario)
            r1.update((sh, t) for sh in a)
            r2.update((sh, t) for sh in b)
    return {"r1": r1, "r2": r2}
