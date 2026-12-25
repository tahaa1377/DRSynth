from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import List, Optional

from .gozar import Gozar, RastiazmaGozar
from .madel import ADI, Nemune, Senario, Siasat
from .panjere import RastiazmaPanjere
from .rastiazma import Rastiazma
from .sazande import Sazande, jofthaye_mahfuz, tashkhis
from .tarkibi import RastiazmaTarkibi


@dataclass
class Natije:
    vaziat: str
    siasat: Optional[Siasat]
    tekrar: int
    tedad_senario: int
    zaman_kol: float
    zaman_sakht: float
    zaman_rasti: float
    tarikhche: List[dict] = field(default_factory=list)
    hadaf: Optional[int] = None
    hasteh: Optional[list] = None
    senarioha: List[Senario] = field(default_factory=list)
    tedad_ghid: int = 0
    zaman_ramz: float = 0.0
    zaman_tashkhis: float = 0.0
    panjereha: List[tuple] = field(default_factory=list)
    tekrar_panjere: int = 0
    zaman_panjere: float = 0.0
    vaziat_panjere: int = 0
    gozarha: List[tuple] = field(default_factory=list)
    tekrar_gozar: int = 0
    zaman_gozar: float = 0.0
    vaziat_gozar: int = 0


def senariohaye_avalie(nemune: Nemune, bazrha) -> List[Senario]:
    khoruji = []
    if "adi" in bazrha:
        khoruji.append(ADI)
    if "dastdad" in bazrha:
        khoruji.append(Senario(dastdad=frozenset(x for x in nemune.damane_dastdad if x in nemune.darmaraz)))
    return khoruji


def ejraye_halghe(nemune: Nemune, halat: str = "emkan", tamim: bool = True, daste: int = 1,
                  bazrha=("adi",), mohlat_zamani: float = 600.0, ba_tashkhis: bool = True,
                  gozaresh: bool = False, bazr: int = 0, motor: str = "fd", haras: bool = True,
                  anbashte: bool = True, rastigar: str = "tarkibi", kamine: bool = True,
                  gozinesh: bool = True, panjere: bool = False, gozar: Optional[Gozar] = None) -> Natije:
    shoroo = time.time()
    sazande = Sazande(nemune, halat=halat, bazr=bazr, motor=motor, haras=haras, anbashte=anbashte,
                      gozinesh=gozinesh)
    if rastigar == "tarkibi":
        rastiazma = RastiazmaTarkibi(nemune, bazr=bazr, kamine=kamine)
    else:
        rastiazma = Rastiazma(nemune, bazr=bazr)
    rastiazma_panjere = RastiazmaPanjere(nemune, bazr=bazr) if panjere else None
    rastiazma_gozar = RastiazmaGozar(nemune, gozar, bazr=bazr) if gozar is not None else None
    panjereha: List[tuple] = []
    gozarha: List[tuple] = []
    dor_panjere = dor_gozar = 0
    kelidha = set()
    senarioha: List[Senario] = []
    for senario in senariohaye_avalie(nemune, bazrha):
        sazande.afzudan_senario(senario)
        kelidha.add((senario, None))
        senarioha.append(senario)
    tarikhche: List[dict] = []
    zs = zr = 0.0
    zamanha = {"ramz": time.time() - shoroo, "tashkhis": 0.0}
    dor = 0

    def payan(vaziat, siasat=None, hasteh=None, hadaf=None):
        return Natije(vaziat, siasat, dor, len(senarioha), time.time() - shoroo, zs, zr, tarikhche,
                      hadaf=hadaf, hasteh=hasteh, senarioha=senarioha, tedad_ghid=sazande.tedad_ghid,
                      zaman_ramz=zamanha["ramz"], zaman_tashkhis=zamanha["tashkhis"], panjereha=panjereha,
                      tekrar_panjere=dor_panjere, zaman_panjere=rastiazma_panjere.zaman if panjere else 0.0,
                      vaziat_panjere=rastiazma_panjere.tedad_vaziat if panjere else 0, gozarha=gozarha,
                      tekrar_gozar=dor_gozar, zaman_gozar=rastiazma_gozar.zaman if rastiazma_gozar else 0.0,
                      vaziat_gozar=rastiazma_gozar.tedad_vaziat if rastiazma_gozar else 0)

    while True:
        dor += 1
        baghi = mohlat_zamani - (time.time() - shoroo)
        if baghi <= 0:
            dor -= 1
            return payan("timeout")
        a = time.time()
        vaziat, siasat = sazande.hal(baghi)
        zs += time.time() - a
        if vaziat == "unknown":
            return payan("timeout")
        if vaziat == "unsat":
            a = time.time()
            hasteh = tashkhis(nemune, senarioha, panjereha=panjereha, gozar=gozar, gozarha=gozarha) if ba_tashkhis else None
            zamanha["tashkhis"] = time.time() - a
            return payan("infeasible", hasteh=hasteh)
        a = time.time()
        mesalha = rastiazma.peyda(siasat, daste=daste)
        zr += time.time() - a
        tarikhche.append({"dor": dor, "mesal": len(mesalha), "r1": sum(m.vizhegi == "R1" for m in mesalha),
                          "r2": sum(m.vizhegi == "R2" for m in mesalha), "zaman": time.time() - shoroo,
                          "hadaf": jofthaye_mahfuz(nemune, siasat)})
        if gozaresh:
            print(f"  dor {dor}: {len(mesalha)} mesal, sakht {zs:.2f}s rasti {zr:.2f}s")
        if not mesalha and panjere:
            mesalha_panjere = rastiazma_panjere.peyda(siasat, daste=daste)
            if mesalha_panjere:
                dor_panjere += 1
                a = time.time()
                jadid = 0
                for m in mesalha_panjere:
                    if (m.pin, m.senario) in panjereha:
                        continue
                    panjereha.append((m.pin, m.senario))
                    sazande.afzudan_panjere(m.pin, m.senario)
                    jadid += 1
                zamanha["ramz"] += time.time() - a
                if jadid == 0:
                    raise RuntimeError("halghe panjere pishraft nakard")
                continue
        if not mesalha and rastiazma_gozar is not None:
            tazeha = {(m.gam, m.pin, m.senario) for m in rastiazma_gozar.peyda(siasat, daste=daste)}
            if tazeha:
                dor_gozar += 1
                a = time.time()
                if tazeha <= set(gozarha):
                    raise RuntimeError("halghe gozar pishraft nakard")
                for gam, pin, senario in sorted(tazeha - set(gozarha), key=str):
                    gozarha.append((gam, pin, senario))
                    sazande.afzudan_gozar(gozar, gam, pin, senario)
                zamanha["ramz"] += time.time() - a
                continue
        if not mesalha:
            return payan("verified", siasat=siasat, hadaf=jofthaye_mahfuz(nemune, siasat))
        jadid = 0
        a = time.time()
        for m in mesalha:
            kelid = (m.senario, None) if tamim else (m.senario, m.t)
            if kelid in kelidha:
                continue
            kelidha.add(kelid)
            sazande.afzudan_senario(m.senario, None if tamim else [m.t])
            if m.senario not in senarioha:
                senarioha.append(m.senario)
            jadid += 1
        zamanha["ramz"] += time.time() - a
        if jadid == 0:
            raise RuntimeError("halghe pishraft nakard")
