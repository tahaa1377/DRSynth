from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, List, Optional, Tuple

MAHALLI = "MAHALLI"
KONTROLER = "KONTROLER"


@dataclass(frozen=True)
class Jaryan:
    shenase: int
    mabda: int
    maghsad: int
    hassas: bool
    mohlat: Optional[int]
    masirha: Tuple[Tuple[int, ...], ...]
    masirha_gereh: Tuple[Tuple[int, ...], ...]


@dataclass
class Nemune:
    nam: str
    tedad_svich: int
    tedad_kontroler: int
    peyvandha: List[Tuple[int, int]]
    tozi_kelid: List[str]
    kontroler_svich: List[int]
    darmaraz: FrozenSet[int]
    shekanande: FrozenSet[int]
    ghadimi: FrozenSet[int]
    zoodtarin: Dict[int, int]
    artegha_avalie: FrozenSet[int]
    jaryanha: List[Jaryan]
    marahel: int
    budje: List[int]
    k: int = 1
    hadd_masir: int = 3
    takmil_lazem: bool = True
    etelaat: Dict = field(default_factory=dict)
    sanjagh_avalie: FrozenSet[int] = frozenset()

    @property
    def tedad_peyvand(self) -> int:
        return len(self.peyvandha)

    @property
    def dastgahha(self) -> List[int]:
        return list(range(self.tedad_svich + self.tedad_kontroler))

    @property
    def kontrolerha(self) -> List[int]:
        return list(range(self.tedad_svich, self.tedad_svich + self.tedad_kontroler))

    @property
    def tedad_kanal(self) -> int:
        return self.tedad_peyvand + self.tedad_svich

    def kanal_kontrol(self, s: int) -> int:
        return self.tedad_peyvand + s

    def peyvand_ast(self, x: int) -> bool:
        return x < self.tedad_peyvand

    def doo_sar(self, x: int) -> Tuple[int, int]:
        if x < self.tedad_peyvand:
            return self.peyvandha[x]
        s = x - self.tedad_peyvand
        return (s, self.kontroler_svich[s])

    def sanjaghpazir(self, x: int) -> bool:
        return (not self.peyvand_ast(x)) or self.tozi_kelid[x] == MAHALLI

    @property
    def kanalhaye_sanjaghpazir(self) -> List[int]:
        return [x for x in range(self.tedad_kanal) if self.sanjaghpazir(x)]

    @property
    def damane_dastdad(self) -> FrozenSet[int]:
        return frozenset(x for x in (self.darmaraz | self.shekanande) if self.sanjaghpazir(x))

    @property
    def T(self) -> List[int]:
        return list(range(self.marahel + 1))

    @property
    def hassasha(self) -> List[Jaryan]:
        return [f for f in self.jaryanha if f.hassas]

    def arteghapazir(self, d: int) -> bool:
        return d not in self.ghadimi


@dataclass
class Siasat:
    artegha: Dict[int, List[bool]]
    sanjagh: Dict[int, List[bool]]
    nasb: Dict[Tuple[int, int], List[bool]]
    taahod: Dict[int, List[bool]]
    nam: str = "siasat"

    def nasb_shode(self, f: Jaryan, t: int) -> List[int]:
        return [i for i in range(len(f.masirha)) if self.nasb[(f.shenase, i)][t]]

    def marhale_artegha(self, d: int) -> Optional[int]:
        for t, meghdar in enumerate(self.artegha[d]):
            if meghdar:
                return t
        return None


@dataclass(frozen=True)
class Senario:
    kharab: FrozenSet[int] = frozenset()
    dastdad: FrozenSet[int] = frozenset()
    koshte: FrozenSet[int] = frozenset()

    def ghanooni(self) -> "Senario":
        return Senario(self.kharab, self.dastdad - self.koshte, self.koshte)

    def andaze(self) -> int:
        return len(self.kharab) + len(self.dastdad) + len(self.koshte)

    def sharh(self, nemune: "Nemune", barchasb=None) -> str:
        def esm(x):
            if nemune.peyvand_ast(x):
                a, b = nemune.peyvandha[x]
                if barchasb:
                    return f"link {barchasb.get(a, a)}-{barchasb.get(b, b)}"
                return f"link {a}-{b}"
            s = x - nemune.tedad_peyvand
            return f"control channel of {barchasb.get(s, s) if barchasb else s}"
        tikkeha = [f"fail {esm(x)}" for x in sorted(self.kharab)]
        tikkeha += [f"disrupt handshake on {esm(x)}" for x in sorted(self.dastdad)]
        tikkeha += [f"blackhole {esm(x)}" for x in sorted(self.koshte)]
        return ", ".join(tikkeha) if tikkeha else "nominal"


ADI = Senario()


def dar_khasmane(nemune: Nemune, senario: Senario) -> bool:
    return (all(nemune.peyvand_ast(l) for l in senario.kharab)
            and len(senario.kharab) + len(senario.dastdad - nemune.darmaraz) <= nemune.k
            and senario.dastdad <= nemune.damane_dastdad
            and senario.koshte <= nemune.darmaraz)


def dar_bikhatar(nemune: Nemune, senario: Senario) -> bool:
    return (all(nemune.peyvand_ast(l) for l in senario.kharab)
            and not senario.koshte
            and senario.dastdad <= (nemune.shekanande & nemune.damane_dastdad)
            and len(senario.kharab) + len(senario.dastdad) <= nemune.k)


def marja_tavan(nemune: Nemune, siasat: Siasat, x: int, t: int) -> bool:
    a, b = nemune.doo_sar(x)
    return siasat.artegha[a][t] and siasat.artegha[b][t]


def marja_kanal_zende(nemune, siasat, x, t, senario) -> bool:
    if x in senario.koshte:
        return False
    if nemune.peyvand_ast(x) and x in senario.kharab:
        return False
    if nemune.sanjaghpazir(x) and x in senario.dastdad and siasat.sanjagh[x][t]:
        return False
    return True


def marja_kanal_amn(nemune, siasat, x, t, senario) -> bool:
    return marja_tavan(nemune, siasat, x, t) and not (nemune.sanjaghpazir(x) and x in senario.dastdad)


def marja_peyvand_zende(nemune, siasat, l, t, senario) -> bool:
    if nemune.tozi_kelid[l] == MAHALLI:
        return marja_kanal_zende(nemune, siasat, l, t, senario)
    if l in senario.kharab or l in senario.koshte:
        return False
    a, b = nemune.peyvandha[l]
    return (marja_kanal_zende(nemune, siasat, nemune.kanal_kontrol(a), t, senario)
            and marja_kanal_zende(nemune, siasat, nemune.kanal_kontrol(b), t, senario))


def marja_peyvand_mahfuz(nemune, siasat, l, t, senario) -> bool:
    if nemune.tozi_kelid[l] == MAHALLI:
        return marja_kanal_amn(nemune, siasat, l, t, senario)
    a, b = nemune.peyvandha[l]
    return (marja_kanal_amn(nemune, siasat, nemune.kanal_kontrol(a), t, senario)
            and marja_kanal_amn(nemune, siasat, nemune.kanal_kontrol(b), t, senario))


def marja_natije_jaryan(nemune, siasat, f: Jaryan, t: int, senario: Senario):
    for i in range(len(f.masirha)):
        if not siasat.nasb[(f.shenase, i)][t]:
            continue
        masir = f.masirha[i]
        if all(marja_peyvand_zende(nemune, siasat, l, t, senario) for l in masir):
            return True, i, all(marja_peyvand_mahfuz(nemune, siasat, l, t, senario) for l in masir)
    return False, None, None


def marja_takhalofat(nemune: Nemune, siasat: Siasat, t: int, senario: Senario):
    khasm, bikh = dar_khasmane(nemune, senario), dar_bikhatar(nemune, senario)
    r1, r2 = [], []
    for f in nemune.jaryanha:
        resid, _, mahfuz = marja_natije_jaryan(nemune, siasat, f, t, senario)
        if khasm and f.hassas and siasat.taahod[f.shenase][t] and resid and not mahfuz:
            r1.append(f.shenase)
        if bikh and not resid:
            r2.append(f.shenase)
    return r1, r2


def barresi_ghiud(nemune: Nemune, siasat: Siasat) -> List[str]:
    khataha = []
    T = nemune.T
    for d in nemune.dastgahha:
        radif = siasat.artegha[d]
        if radif[0] != (d in nemune.artegha_avalie):
            khataha.append(f"avalie {d}")
        for t in T[:-1]:
            if radif[t] and not radif[t + 1]:
                khataha.append(f"yekanavakht artegha {d}@{t}")
        for t in T:
            if radif[t] and d not in nemune.artegha_avalie and (d in nemune.ghadimi or t < nemune.zoodtarin.get(d, 1)):
                khataha.append(f"zood ya ghadimi {d}@{t}")
        if nemune.takmil_lazem and nemune.arteghapazir(d) and not radif[-1]:
            khataha.append(f"takmil {d}")
    for t in T[1:]:
        jadid = sum(1 for d in nemune.dastgahha if siasat.artegha[d][t] and not siasat.artegha[d][t - 1])
        if jadid > nemune.budje[t]:
            khataha.append(f"budje@{t}: {jadid}>{nemune.budje[t]}")
    for x in nemune.kanalhaye_sanjaghpazir:
        for t in T:
            if siasat.sanjagh[x][t] and not marja_tavan(nemune, siasat, x, t):
                khataha.append(f"sanjagh bedune tavan {x}@{t}")
            if x in nemune.sanjagh_avalie and not siasat.sanjagh[x][t]:
                khataha.append(f"sanjagh avalie {x}@{t}")
            if t < T[-1] and siasat.sanjagh[x][t] and not siasat.sanjagh[x][t + 1]:
                khataha.append(f"yekanavakht sanjagh {x}@{t}")
    for f in nemune.jaryanha:
        for t in T:
            if f.hassas and len(siasat.nasb_shode(f, t)) > nemune.hadd_masir:
                khataha.append(f"masir ziad f{f.shenase}@{t}")
            if f.hassas and f.mohlat is not None and t >= f.mohlat and not siasat.taahod[f.shenase][t]:
                khataha.append(f"mohlat f{f.shenase}@{t}")
            if f.hassas and t < T[-1] and siasat.taahod[f.shenase][t] and not siasat.taahod[f.shenase][t + 1]:
                khataha.append(f"yekanavakht taahod f{f.shenase}@{t}")
    return khataha
