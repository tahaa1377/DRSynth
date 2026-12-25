from __future__ import annotations

import z3

from .madel import MAHALLI, Jaryan, Nemune


def VA(*ajza):
    baghi = []
    for x in ajza:
        if x is True:
            continue
        if x is False:
            return False
        baghi.append(x)
    if not baghi:
        return True
    return baghi[0] if len(baghi) == 1 else z3.And(baghi)


def YA(*ajza):
    baghi = []
    for x in ajza:
        if x is False:
            continue
        if x is True:
            return True
        baghi.append(x)
    if not baghi:
        return False
    return baghi[0] if len(baghi) == 1 else z3.Or(baghi)


def NA(x):
    if x is True:
        return False
    if x is False:
        return True
    return z3.Not(x)


def AGAR(a, b):
    return YA(NA(a), b)


def be_z3(x):
    if x is True:
        return z3.BoolVal(True)
    if x is False:
        return z3.BoolVal(False)
    return x


class SiasatSabet:
    def __init__(self, siasat, t):
        self.siasat, self.t = siasat, t

    def artegha(self, d):
        return bool(self.siasat.artegha[d][self.t])

    def sanjagh(self, x):
        radif = self.siasat.sanjagh.get(x)
        return bool(radif[self.t]) if radif is not None else False

    def nasb(self, shenase, i):
        return bool(self.siasat.nasb[(shenase, i)][self.t])

    def taahod(self, shenase):
        return bool(self.siasat.taahod[shenase][self.t])


class SenarioSabet:
    def __init__(self, senario):
        self.senario = senario

    def kharab(self, l):
        return l in self.senario.kharab

    def dastdad(self, x):
        return x in self.senario.dastdad

    def koshte(self, x):
        return x in self.senario.koshte


class SenarioNamadin:
    def __init__(self, nemune: Nemune, barchasb=""):
        self.nemune = nemune
        self.m_kharab = {l: z3.Bool(f"kh{barchasb}_{l}") for l in range(nemune.tedad_peyvand)}
        self.m_dastdad = {x: z3.Bool(f"dd{barchasb}_{x}") for x in sorted(nemune.damane_dastdad)}
        self.m_koshte = {x: z3.Bool(f"ko{barchasb}_{x}") for x in sorted(nemune.darmaraz)}

    def kharab(self, l):
        return self.m_kharab[l]

    def dastdad(self, x):
        return self.m_dastdad.get(x, False)

    def koshte(self, x):
        return self.m_koshte.get(x, False)

    def hame_motaghayerha(self):
        return list(self.m_kharab.values()) + list(self.m_dastdad.values()) + list(self.m_koshte.values())

    def _khataha_khasmane(self):
        return list(self.m_kharab.values()) + [self.m_dastdad[x] for x in self.m_dastdad
                                               if x not in self.nemune.darmaraz]

    def _khataha_bikhatar(self):
        return list(self.m_kharab.values()) + [self.m_dastdad[x] for x in self.m_dastdad
                                               if x in self.nemune.shekanande]

    def ghiud_khasmane(self):
        khataha = self._khataha_khasmane()
        return [z3.AtMost(*khataha, self.nemune.k)] if khataha else []

    def ghiud_bikhatar(self):
        nemune = self.nemune
        khataha = self._khataha_bikhatar()
        ghiud = [z3.AtMost(*khataha, nemune.k)] if khataha else []
        ghiud += [z3.Not(v) for v in self.m_koshte.values()]
        ghiud += [z3.Not(self.m_dastdad[x]) for x in self.m_dastdad if x not in nemune.shekanande]
        return ghiud

    def formul_khasmane(self):
        khataha = self._khataha_khasmane()
        if not khataha:
            return z3.BoolVal(True)
        return z3.Sum([z3.If(v, 1, 0) for v in khataha]) <= self.nemune.k

    def formul_bikhatar(self):
        nemune = self.nemune
        khataha = self._khataha_bikhatar()
        ajza = [z3.Sum([z3.If(v, 1, 0) for v in khataha]) <= nemune.k] if khataha else []
        ajza += [z3.Not(v) for v in self.m_koshte.values()]
        ajza += [z3.Not(self.m_dastdad[x]) for x in self.m_dastdad if x not in nemune.shekanande]
        return z3.And(ajza) if ajza else z3.BoolVal(True)


class Manashenasi:
    def __init__(self, nemune: Nemune, P, S):
        self.nemune, self.P, self.S = nemune, P, S
        self._tavan, self._kz, self._ka, self._pz, self._pm = {}, {}, {}, {}, {}
        self.anbar = getattr(P, "anbar", None) if isinstance(S, SenarioSabet) else None

    def tavan(self, x):
        if x not in self._tavan:
            kelid = ("tavan", x)
            if self.anbar is not None and kelid in self.anbar:
                self._tavan[x] = self.anbar[kelid]
            else:
                a, b = self.nemune.doo_sar(x)
                self._tavan[x] = VA(self.P.artegha(a), self.P.artegha(b))
                if self.anbar is not None:
                    self.anbar[kelid] = self._tavan[x]
        return self._tavan[x]

    def peyvand_tavana(self, l):
        nemune = self.nemune
        if nemune.tozi_kelid[l] == MAHALLI:
            return self.tavan(l)
        a, b = nemune.peyvandha[l]
        return VA(self.tavan(nemune.kanal_kontrol(a)), self.tavan(nemune.kanal_kontrol(b)))

    def masir_dastdade(self, masir):
        nemune = self.nemune
        for l in masir:
            if nemune.tozi_kelid[l] == MAHALLI:
                if self.S.dastdad(l):
                    return True
            else:
                a, b = nemune.peyvandha[l]
                if self.S.dastdad(nemune.kanal_kontrol(a)) or self.S.dastdad(nemune.kanal_kontrol(b)):
                    return True
        return False

    def kanal_zende(self, x):
        if x not in self._kz:
            nemune = self.nemune
            ajza = [NA(self.S.koshte(x))]
            if nemune.peyvand_ast(x):
                ajza.append(NA(self.S.kharab(x)))
            if nemune.sanjaghpazir(x):
                ajza.append(NA(VA(self.P.sanjagh(x), self.S.dastdad(x))))
            self._kz[x] = VA(*ajza)
        return self._kz[x]

    def kanal_amn(self, x):
        if x not in self._ka:
            dd = self.S.dastdad(x) if self.nemune.sanjaghpazir(x) else False
            self._ka[x] = VA(self.tavan(x), NA(dd))
        return self._ka[x]

    def peyvand_zende(self, l):
        if l not in self._pz:
            nemune = self.nemune
            if nemune.tozi_kelid[l] == MAHALLI:
                meghdar = self.kanal_zende(l)
            else:
                a, b = nemune.peyvandha[l]
                meghdar = VA(NA(self.S.kharab(l)), NA(self.S.koshte(l)),
                             self.kanal_zende(nemune.kanal_kontrol(a)), self.kanal_zende(nemune.kanal_kontrol(b)))
            self._pz[l] = meghdar
        return self._pz[l]

    def peyvand_mahfuz(self, l):
        if l not in self._pm:
            nemune = self.nemune
            if nemune.tozi_kelid[l] == MAHALLI:
                meghdar = self.kanal_amn(l)
            else:
                a, b = nemune.peyvandha[l]
                meghdar = VA(self.kanal_amn(nemune.kanal_kontrol(a)), self.kanal_amn(nemune.kanal_kontrol(b)))
            self._pm[l] = meghdar
        return self._pm[l]

    def masir_zende(self, masir):
        return VA(*[self.peyvand_zende(l) for l in masir])

    def masir_mahfuz(self, masir):
        if self.anbar is None:
            return VA(*[self.peyvand_mahfuz(l) for l in masir])
        if self.masir_dastdade(masir):
            return False
        kelid = ("masir", masir)
        if kelid not in self.anbar:
            self.anbar[kelid] = VA(*[self.peyvand_tavana(l) for l in masir])
        return self.anbar[kelid]

    def zendeha(self, f: Jaryan):
        return [VA(self.P.nasb(f.shenase, i), self.masir_zende(masir)) for i, masir in enumerate(f.masirha)]

    def ajza(self, f: Jaryan):
        return [(zende, self.masir_mahfuz(masir)) for zende, masir in zip(self.zendeha(f), f.masirha)]

    def r1_bargharar(self, f: Jaryan):
        c = self.P.taahod(f.shenase)
        if c is False:
            return True
        jozha = self.ajza(f)
        bandha = []
        for i, (zende, mahfuz) in enumerate(jozha):
            bandha.append(AGAR(VA(c, zende, NA(mahfuz)), YA(*[jozha[j][0] for j in range(i)])))
        return VA(*bandha)

    def r1_naghz(self, f: Jaryan):
        c = self.P.taahod(f.shenase)
        if c is False:
            return False
        jozha = self.ajza(f)
        return VA(c, YA(*[VA(zende, NA(mahfuz), *[NA(jozha[j][0]) for j in range(i)])
                          for i, (zende, mahfuz) in enumerate(jozha)]))

    def r2_bargharar(self, f: Jaryan):
        return YA(*self.zendeha(f))

    def r2_naghz(self, f: Jaryan):
        return NA(self.r2_bargharar(f))

    def entekhabi(self, f: Jaryan):
        zendeha = self.zendeha(f)
        return [VA(zende, *[NA(zendeha[j]) for j in range(i)]) for i, zende in enumerate(zendeha)]
