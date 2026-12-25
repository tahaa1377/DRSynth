from __future__ import annotations

import time
from typing import Dict, Optional, Tuple

import z3

from .gozar import SANJAGH, Gozar
from .madel import MAHALLI, Nemune, Senario, Siasat, dar_bikhatar, dar_khasmane
from .manashenasi import AGAR, NA, VA, Manashenasi, SenarioSabet, be_z3
from .panjere import pinhaye_bohrani


class SiasatNamadin:
    def __init__(self, sazande: "Sazande", t: int):
        self.sazande, self.t = sazande, t
        self.anbar = sazande.anbar.setdefault(t, {}) if sazande.gozinesh else None

    def artegha(self, d):
        return self.sazande.ART[d][self.t]

    def sanjagh(self, x):
        radif = self.sazande.SNJ.get(x)
        return radif[self.t] if radif is not None else False

    def nasb(self, shenase, i):
        return self.sazande.NSB[(shenase, i)][self.t]

    def taahod(self, shenase):
        return self.sazande.TAH[shenase][self.t]


class SiasatNamadinPanjere(SiasatNamadin):
    def __init__(self, sazande: "Sazande", t: int, x: int, bohrani: frozenset):
        super().__init__(sazande, t)
        self.x, self.bohrani = x, bohrani

    def sanjagh(self, x):
        radif = self.sazande.SNJ.get(x)
        if radif is None:
            return False
        return radif[self.t - 1 if x in self.bohrani and x > self.x else self.t]

    def nasb(self, shenase, i):
        return self.sazande.NSB[(shenase, i)][self.t - 1]

    def taahod(self, shenase):
        return self.sazande.TAH[shenase][self.t - 1]


class SiasatNamadinGozar(SiasatNamadin):
    def __init__(self, sazande: "Sazande", gozar: Gozar, gam: str, x: int, bohrani: frozenset):
        super().__init__(sazande, 0)
        self.gozar, self.gam, self.x, self.bohrani = gozar, gam, x, bohrani

    def sanjagh(self, x):
        radif = self.sazande.SNJ.get(x)
        if radif is None:
            return False
        dar_ja = x in self.gozar.sanjagh
        if self.gam == SANJAGH:
            return True if dar_ja else (radif[0] if x not in self.bohrani or x <= self.x else False)
        return True if dar_ja and (x not in self.bohrani or x >= self.x) else radif[0]

    def nasb(self, shenase, i):
        return True if self.gam == SANJAGH else self.sazande.NSB[(shenase, i)][0]


def mortabet(nemune: Nemune):
    dastgah, kanal = set(), set()
    for f in nemune.hassasha:
        for masir in f.masirha:
            for l in masir:
                a, b = nemune.peyvandha[l]
                dastgah |= {a, b, nemune.kontroler_svich[a], nemune.kontroler_svich[b]}
                if nemune.tozi_kelid[l] == MAHALLI:
                    kanal.add(l)
                else:
                    kanal |= {nemune.kanal_kontrol(a), nemune.kanal_kontrol(b)}
    return dastgah, kanal


def vabaste_jaryan(nemune: Nemune, f) -> frozenset:
    kanalha = set()
    for masir in f.masirha:
        for l in masir:
            kanalha.add(l)
            if nemune.tozi_kelid[l] != MAHALLI:
                a, b = nemune.peyvandha[l]
                kanalha |= {nemune.kanal_kontrol(a), nemune.kanal_kontrol(b)}
    return frozenset(kanalha)


class Sazande:
    def __init__(self, nemune: Nemune, halat: str = "emkan", ba_farz: bool = False, bazr: int = 0,
                 tasahol: Optional[dict] = None, motor: str = "fd", haras: bool = True,
                 anbashte: bool = True, gozinesh: bool = True):
        self.nemune, self.halat, self.ba_farz = nemune, halat, ba_farz
        self.tasahol = tasahol or {}
        self.haras, self.anbashte, self.gozinesh = haras, anbashte, gozinesh
        self.adi_kamel = False
        self.anbar = {}
        self.vabaste_jaryan = {f.shenase: vabaste_jaryan(nemune, f) for f in nemune.jaryanha}
        if halat in ("behine", "tarmim"):
            self.hallal = z3.Optimize()
        elif motor == "fd":
            self.hallal = z3.SolverFor("QF_FD")
        else:
            self.hallal = z3.Solver()
            self.hallal.set("random_seed", bazr)
        T = nemune.T
        self.T = T
        self.farzha: Dict[Tuple, z3.BoolRef] = {}
        self.tedad_ghid = 0
        self.dastgah_mortabet, self.kanal_mortabet = mortabet(nemune)
        self.ART = {}
        for d in nemune.dastgahha:
            radif = []
            for t in T:
                if d in nemune.artegha_avalie:
                    radif.append(True)
                elif t == 0 or d in nemune.ghadimi or t < nemune.zoodtarin.get(d, 1):
                    radif.append(False)
                else:
                    radif.append(z3.Bool(f"art_{d}_{t}"))
            self.ART[d] = radif
        self.SNJ = {}
        damane = nemune.damane_dastdad
        for x in nemune.kanalhaye_sanjaghpazir:
            a, b = nemune.doo_sar(x)
            bijat = x not in damane or (haras and x not in self.kanal_mortabet)
            if x in nemune.sanjagh_avalie:
                self.SNJ[x] = [True] * len(T)
                continue
            self.SNJ[x] = [False if (bijat or VA(self.ART[a][t], self.ART[b][t]) is False)
                           else z3.Bool(f"snj_{x}_{t}") for t in T]
        self.NSB = {}
        for f in nemune.jaryanha:
            for i in range(len(f.masirha)):
                self.NSB[(f.shenase, i)] = [z3.Bool(f"nsb_{f.shenase}_{i}_{t}") if f.hassas else True for t in T]
        self.TAH = {}
        for f in nemune.jaryanha:
            if not f.hassas:
                self.TAH[f.shenase] = [False] * len(T)
                continue
            mohlat = f.mohlat + self.tasahol.get(("mohlat", f.shenase), 0)
            radif = []
            for t in T:
                if ba_farz:
                    radif.append(z3.Bool(f"tah_{f.shenase}_{t}"))
                elif halat == "emkan":
                    radif.append(t >= mohlat)
                elif halat == "tarmim":
                    radif.append(z3.Bool(f"tah_{f.shenase}_{t}") if t >= mohlat else False)
                else:
                    radif.append(True if t >= mohlat else z3.Bool(f"tah_{f.shenase}_{t}"))
            self.TAH[f.shenase] = radif
        self._paye()

    def _afzudan(self, ghid, farz=None):
        if ghid is True:
            return
        ghid = be_z3(ghid)
        if farz is not None:
            ghid = z3.Implies(farz, ghid)
        self.hallal.add(ghid)
        self.tedad_ghid += 1

    def _farz(self, kelid):
        if not self.ba_farz:
            return None
        if kelid not in self.farzha:
            self.farzha[kelid] = z3.Bool("farz_" + "_".join(str(k) for k in kelid))
        return self.farzha[kelid]

    def _paye(self):
        nemune, T, ART = self.nemune, self.T, self.ART
        for d in nemune.dastgahha:
            for t in T[:-1]:
                self._afzudan(AGAR(ART[d][t], ART[d][t + 1]))
        for t in T[1:]:
            jadidha = [VA(ART[d][t], NA(ART[d][t - 1])) for d in nemune.dastgahha]
            namadin = [j for j in jadidha if j is not False and j is not True]
            sabet = sum(1 for j in jadidha if j is True)
            saghf = nemune.budje[t] + self.tasahol.get(("budje", t), 0) - sabet
            if len(namadin) > saghf:
                self._afzudan(z3.PbLe([(j, 1) for j in namadin], max(saghf, 0)), self._farz(("budje", t)))
        if self.anbashte:
            jam = sum(1 for d in nemune.dastgahha if d in nemune.artegha_avalie)
            for t in T[1:]:
                jam += nemune.budje[t] + self.tasahol.get(("budje", t), 0)
                namadin = [ART[d][t] for d in nemune.dastgahha if not isinstance(ART[d][t], bool)]
                sabet = sum(1 for d in nemune.dastgahha if ART[d][t] is True)
                if len(namadin) > jam - sabet:
                    farz = z3.And([self._farz(("budje", t2)) for t2 in T[1:t + 1]]) if self.ba_farz else None
                    self._afzudan(z3.PbLe([(v, 1) for v in namadin], max(jam - sabet, 0)), farz)
        if self.haras:
            gorooh = {}
            for d in nemune.dastgahha:
                if d not in self.dastgah_mortabet and nemune.arteghapazir(d) and d not in nemune.artegha_avalie:
                    gorooh.setdefault(nemune.zoodtarin.get(d, 1), []).append(d)
            for dastgahha in gorooh.values():
                dastgahha.sort()
                for a, b in zip(dastgahha, dastgahha[1:]):
                    for t in T:
                        self._afzudan(AGAR(ART[b][t], ART[a][t]))
        if nemune.takmil_lazem:
            farz = self._farz(("takmil",))
            for d in nemune.dastgahha:
                if nemune.arteghapazir(d):
                    self._afzudan(ART[d][T[-1]], farz)
        for x, radif in self.SNJ.items():
            a, b = nemune.doo_sar(x)
            for t in T:
                if radif[t] is False:
                    continue
                self._afzudan(AGAR(radif[t], VA(ART[a][t], ART[b][t])))
                if t < T[-1]:
                    self._afzudan(AGAR(radif[t], radif[t + 1]))
        for f in nemune.hassasha:
            for t in T:
                motaghayerha = [self.NSB[(f.shenase, i)][t] for i in range(len(f.masirha))]
                if len(motaghayerha) > nemune.hadd_masir:
                    self.hallal.add(z3.AtMost(*motaghayerha, nemune.hadd_masir))
            radif = self.TAH[f.shenase]
            for t in T[:-1]:
                self._afzudan(AGAR(radif[t], radif[t + 1]))
            if self.ba_farz:
                farz = self._farz(("mohlat", f.shenase))
                mohlat = f.mohlat + self.tasahol.get(("mohlat", f.shenase), 0)
                for t in T:
                    if t >= mohlat:
                        self._afzudan(radif[t], farz)
            if self.halat in ("behine", "tarmim"):
                for t in T:
                    if not isinstance(radif[t], bool):
                        self.hallal.add_soft(radif[t], 1)

    def afzudan_senario(self, senario: Senario, marahel=None):
        nemune = self.nemune
        khasm, bikh = dar_khasmane(nemune, senario), dar_bikhatar(nemune, senario)
        S = SenarioSabet(senario)
        asar = senario.kharab | senario.dastdad | senario.koshte
        if self.gozinesh and self.adi_kamel:
            jaryanha = [f for f in nemune.jaryanha if asar & self.vabaste_jaryan[f.shenase]]
        else:
            jaryanha = nemune.jaryanha
        for t in (marahel if marahel is not None else self.T):
            mana = Manashenasi(nemune, SiasatNamadin(self, t), S)
            for f in jaryanha:
                if khasm and f.hassas:
                    self._afzudan(mana.r1_bargharar(f))
                if bikh:
                    self._afzudan(mana.r2_bargharar(f), self._farz(("dastresi", f.shenase)))
        if not asar and marahel is None:
            self.adi_kamel = True

    def afzudan_panjere(self, pin: int, senario: Senario):
        nemune = self.nemune
        khasm, bikh = dar_khasmane(nemune, senario), dar_bikhatar(nemune, senario)
        asar = senario.kharab | senario.dastdad | senario.koshte
        jaryanha = [f for f in nemune.jaryanha if asar & self.vabaste_jaryan[f.shenase]]
        bohrani = frozenset(pinhaye_bohrani(nemune))
        S = SenarioSabet(senario)
        for t in self.T[1:]:
            mana = Manashenasi(nemune, SiasatNamadinPanjere(self, t, pin, bohrani), S)
            for f in jaryanha:
                if khasm and f.hassas:
                    self._afzudan(mana.r1_bargharar(f))
                if bikh:
                    self._afzudan(mana.r2_bargharar(f), self._farz(("dastresi", f.shenase)))

    def afzudan_gozar(self, gozar: Gozar, gam: str, pin: int, senario: Senario):
        nemune = self.nemune
        khasm, bikh = dar_khasmane(nemune, senario), dar_bikhatar(nemune, senario)
        bohrani = frozenset(pinhaye_bohrani(nemune))
        mana = Manashenasi(nemune, SiasatNamadinGozar(self, gozar, gam, pin, bohrani), SenarioSabet(senario))
        for f in gozar.jaryanha if gam == SANJAGH else nemune.jaryanha:
            if khasm and ("R1", f.shenase) in gozar.salem:
                self._afzudan(mana.r1_bargharar(f))
            if bikh and ("R2", f.shenase) in gozar.salem:
                self._afzudan(mana.r2_bargharar(f), self._farz(("dastresi", f.shenase)))

    def hal(self, mohlat: Optional[float] = None, farzha=()):
        if mohlat is not None:
            self.hallal.set("timeout", max(1, int(mohlat * 1000)))
        javab = self.hallal.check(*farzha)
        if javab == z3.sat:
            return "sat", self.estekhraj(self.hallal.model())
        if javab == z3.unsat:
            return "unsat", None
        return "unknown", None

    def estekhraj(self, model) -> Siasat:
        def arzyabi(v):
            if isinstance(v, bool):
                return v
            return z3.is_true(model.eval(v, model_completion=True))
        return Siasat(
            artegha={d: [arzyabi(v) for v in radif] for d, radif in self.ART.items()},
            sanjagh={x: [arzyabi(v) for v in radif] for x, radif in self.SNJ.items()},
            nasb={k: [arzyabi(v) for v in radif] for k, radif in self.NSB.items()},
            taahod={sh: [arzyabi(v) for v in radif] for sh, radif in self.TAH.items()},
            nam="DRSynth")


def jofthaye_mahfuz(nemune: Nemune, siasat: Siasat) -> int:
    return sum(1 for f in nemune.hassasha for t in nemune.T if siasat.taahod[f.shenase][t])


def tashkhis(nemune: Nemune, senarioha, tasahol=None, mohlat: float = 60.0, panjereha=(), gozar: Optional[Gozar] = None,
             gozarha=()):
    sazande = Sazande(nemune, halat="emkan", ba_farz=True, tasahol=tasahol)
    for senario in senarioha:
        sazande.afzudan_senario(senario)
    for pin, senario in panjereha:
        sazande.afzudan_panjere(pin, senario)
    for gam, pin, senario in gozarha:
        sazande.afzudan_gozar(gozar, gam, pin, senario)
    sazande.hallal.set("timeout", int(mohlat * 1000))
    kelidha = list(sazande.farzha.keys())
    adabiat = [sazande.farzha[k] for k in kelidha]
    if sazande.hallal.check(*adabiat) != z3.unsat:
        return None
    hasteh = {str(c) for c in sazande.hallal.unsat_core()}
    hamm = [k for k in kelidha if str(sazande.farzha[k]) in hasteh]
    shoroo = time.time()
    for k in list(hamm):
        baghi = mohlat - (time.time() - shoroo)
        if baghi <= 0:
            break
        sazande.hallal.set("timeout", max(1, int(baghi * 1000)))
        azmoon = [sazande.farzha[x] for x in hamm if x != k]
        if sazande.hallal.check(*azmoon) == z3.unsat:
            hamm.remove(k)
    return hamm
