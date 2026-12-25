import os
import random
import sys
from dataclasses import replace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

from drsynth.edame import TAGHIRHA, nemune_edame, taghir_tasadofi
from drsynth.gozar import (BARDASHT, SANJAGH, Gozar, RastiazmaGozar, jaryanhaye_jadid, pinhaye_gam, sakht_gozar, sanjagh_nakhost,
                           taahod_mande, vaziat_gam, vaziat_gozar)
from drsynth.halghe import ejraye_halghe
from drsynth.madel import ADI, KONTROLER, MAHALLI, Siasat, barresi_ghiud
from drsynth.panjere import barresi_kamel_vaziat, pinhaye_bohrani
from drsynth.payeha import fehrest_khasmane
from drsynth.rastiazma import barresi_kamel
from drsynth.sahih import SazandeSahih, ejraye_halghe_sahih
from drsynth.sazande import Sazande
from test_edame import barnameha
from test_etebar import nemune_kuchak


def naghzha(jadid, gozar, jaryanha, vaziat, senarioha):
    return barresi_kamel_vaziat(replace(jadid, jaryanha=list(jaryanha)), vaziat, senarioha) & gozar.salem


def gamhaye_tasadofi(jadid, gozar, siasat, tasadofi):
    bohrani, nakhost = set(pinhaye_bohrani(jadid)), sanjagh_nakhost(siasat)
    gamha = []
    for gam, pinha in ((SANJAGH, nakhost - gozar.sanjagh), (BARDASHT, gozar.sanjagh - nakhost)):
        sade = [x for x in pinha if x not in bohrani]
        tasadofi.shuffle(sade)
        sakht = sorted(x for x in pinha if x in bohrani)
        gamha.append([(gam, x) for x in (sade + sakht if gam == SANJAGH else sakht + sade)])
    masirha = [("masir", f.shenase) for f in jadid.jaryanha]
    tasadofi.shuffle(masirha)
    return gamha[0] + masirha + gamha[1]


def donbal(jadid, gozar, siasat, tasadofi, senarioha):
    taahod = taahod_mande(gozar, siasat)
    ghadimi = {f.shenase: f for f in gozar.jaryanha}
    taze = {f.shenase: f for f in jaryanhaye_jadid(jadid, siasat)}
    sanjagh, jaryan = set(gozar.sanjagh), dict(ghadimi)
    bad, tedad = set(), 0
    for noe, e in gamhaye_tasadofi(jadid, gozar, siasat, tasadofi):
        if noe == "masir":
            jaryan[e] = taze[e]
        elif noe == SANJAGH:
            sanjagh.add(e)
        else:
            sanjagh.discard(e)
        jaryanha = tuple(jaryan.values())
        naghz = naghzha(jadid, gozar, jaryanha, vaziat_gozar(jadid, jaryanha, sanjagh, taahod), senarioha)
        tedad += 1
        if naghz:
            bad.add((noe, e))
    assert sanjagh == sanjagh_nakhost(siasat)
    return bad, tedad


def mavared(tedad):
    for shomare, (nemune, siasat) in enumerate(barnameha(tedad)):
        tasadofi = random.Random(900 + shomare)
        for t0 in nemune.T[1:-1]:
            for noe in TAGHIRHA:
                taghir = taghir_tasadofi(nemune, siasat, t0, noe, tasadofi)
                if taghir is None:
                    continue
                if noe == "shekanande":
                    digar = [x for x in range(nemune.tedad_peyvand, nemune.tedad_kanal)
                             if x not in nemune.shekanande and siasat.sanjagh[x][t0]]
                    taghir = {"shekanande": taghir["shekanande"] | frozenset(tasadofi.sample(digar, min(2, len(digar))))}
                jadid = nemune_edame(nemune, siasat, t0, **taghir)
                yield tasadofi, jadid, sakht_gozar(nemune, siasat, t0, jadid, taghir.get("peyvand"))


def barresi_gozar(tedad=160, tekrar=3):
    amar = {"gozar": 0, "vaziat": 0, "bohrani": 0, "bardasht": 0, "naamn": 0, "bad": 0}
    for tasadofi, jadid, gozar in mavared(tedad):
        siasat = ejraye_halghe(jadid, ba_tashkhis=False, panjere=True).siasat
        if siasat is None:
            continue
        senarioha = list(fehrest_khasmane(jadid))
        peyda = {(m.gam, m.pin, m.vizhegi, m.jaryan) for m in RastiazmaGozar(jadid, gozar).peyda(siasat, daste=10 ** 6)}
        kamel = set()
        for gam in (SANJAGH, BARDASHT):
            for pin in pinhaye_gam(jadid, gozar, siasat, gam):
                jaryanha, vaziat = vaziat_gam(jadid, gozar, siasat, gam, pin)
                kamel |= {(gam, pin, v, f) for v, f in naghzha(jadid, gozar, jaryanha, vaziat, senarioha)}
                amar["bohrani"] += gam == SANJAGH
                amar["bardasht"] += gam == BARDASHT
        assert peyda == kamel
        amar["gozar"] += 1
        amar["naamn"] += bool(peyda)
        for _ in range(tekrar):
            bad, shomar = donbal(jadid, gozar, siasat, tasadofi, senarioha)
            amar["vaziat"] += shomar
            amar["bad"] += len(bad)
            assert bool(bad) == bool(peyda)
    return amar


def test_ghazie_gozar():
    amar = barresi_gozar()
    assert amar["gozar"] > 400 and amar["vaziat"] > 6000


def vaziathaye_gozar(jadid, gozar, siasat, tasadofi):
    taahod = taahod_mande(gozar, siasat)
    taze = {f.shenase: f for f in jaryanhaye_jadid(jadid, siasat)}
    sanjagh, jaryan = set(gozar.sanjagh), {f.shenase: f for f in gozar.jaryanha}
    for noe, e in gamhaye_tasadofi(jadid, gozar, siasat, tasadofi):
        if noe == "masir":
            jaryan[e] = taze[e]
        elif noe == SANJAGH:
            sanjagh.add(e)
        else:
            sanjagh.discard(e)
        jaryanha = tuple(jaryan.values())
        yield jaryanha, vaziat_gozar(jadid, jaryanha, sanjagh, taahod)


def gozar_tasadofi(bazr):
    tasadofi = random.Random(7000 + bazr)
    nemune = nemune_kuchak(bazr, n=tasadofi.randint(4, 6))
    kontrol = [x for x in range(nemune.tedad_peyvand, nemune.tedad_kanal)]
    shekanande = {x for x in nemune.shekanande if x < nemune.tedad_peyvand} | {x for x in kontrol if tasadofi.random() < 0.6}
    artegha = frozenset(d for d in nemune.dastgahha if tasadofi.random() < 0.85)
    kelid = [KONTROLER if tasadofi.random() < 0.6 else MAHALLI for _ in range(nemune.tedad_peyvand)]
    jadid = replace(nemune, shekanande=frozenset(x for x in shekanande if x >= nemune.tedad_peyvand or kelid[x] == MAHALLI),
                    tozi_kelid=kelid, artegha_avalie=artegha, k=tasadofi.choice((0, 1, 1, 2)))
    tavana = [x for x in jadid.kanalhaye_sanjaghpazir if set(jadid.doo_sar(x)) <= artegha]
    ghadim = frozenset(x for x in tavana if tasadofi.random() < 0.5)
    taze = frozenset(x for x in tavana if tasadofi.random() < 0.5)

    def nasb(f):
        tedad = len(f.masirha)
        return set(tasadofi.sample(range(tedad), tasadofi.randint(1, tedad)))

    jaryanha = []
    for f in jadid.jaryanha:
        n = sorted(nasb(f))
        jaryanha.append(replace(f, masirha=tuple(f.masirha[i] for i in n), masirha_gereh=tuple(f.masirha_gereh[i] for i in n)))
    entekhab = {f.shenase: nasb(f) for f in jadid.jaryanha}
    siasat = Siasat({d: [d in artegha] for d in jadid.dastgahha}, {x: [x in taze] for x in jadid.kanalhaye_sanjaghpazir},
                    {(f.shenase, i): [i in entekhab[f.shenase]] for f in jadid.jaryanha for i in range(len(f.masirha))},
                    {f.shenase: [bool(f.hassas)] for f in jadid.jaryanha}, "tasadofi")
    taahod = frozenset(f.shenase for f in jadid.jaryanha if f.hassas)
    return tasadofi, jadid, siasat, Gozar(ghadim, tuple(jaryanha), taahod, frozenset())


def barresi_gozar_tasadofi(tedad=4000, tekrar=2, saghf=400):
    amar = {"gozar": 0, "joft": 0, "vaziat": 0, "sanjagh_bohrani": 0, "bardasht_bohrani": 0, "joft_naamn": 0, "vaziat_naamn": 0}
    for bazr in range(1, tedad + 1):
        tasadofi, jadid, siasat, gozar = gozar_tasadofi(bazr)
        senarioha = list(fehrest_khasmane(jadid))
        if len(senarioha) > saghf:
            continue
        hame = {("R1", f) for f in gozar.taahod} | {("R2", f.shenase) for f in jadid.jaryanha}
        aval = barresi_kamel_vaziat(replace(jadid, jaryanha=list(gozar.jaryanha)),
                                    vaziat_gozar(jadid, gozar.jaryanha, gozar.sanjagh, gozar.taahod), senarioha)
        payan = jaryanhaye_jadid(jadid, siasat)
        akhar = barresi_kamel_vaziat(replace(jadid, jaryanha=list(payan)),
                                     vaziat_gozar(jadid, payan, sanjagh_nakhost(siasat), gozar.taahod), senarioha)
        gozar = replace(gozar, salem=frozenset(hame - aval - akhar))
        if not gozar.salem:
            continue
        amar["gozar"] += 1
        amar["joft"] += len(gozar.salem)
        amar["sanjagh_bohrani"] += len(pinhaye_gam(jadid, gozar, siasat, SANJAGH))
        amar["bardasht_bohrani"] += len(pinhaye_gam(jadid, gozar, siasat, BARDASHT))
        peyda = {(m.vizhegi, m.jaryan) for m in RastiazmaGozar(jadid, gozar).peyda(siasat, daste=10 ** 6)}
        amar["joft_naamn"] += len(peyda)
        for _ in range(tekrar):
            bad = set()
            for jaryanha, vaziat in vaziathaye_gozar(jadid, gozar, siasat, tasadofi):
                naghz = naghzha(jadid, gozar, jaryanha, vaziat, senarioha)
                amar["vaziat"] += 1
                amar["vaziat_naamn"] += bool(naghz)
                bad |= naghz
            assert bad == peyda
    return amar


def test_ghazie_gozar_tasadofi():
    amar = barresi_gozar_tasadofi()
    assert amar["gozar"] > 2000 and amar["sanjagh_bohrani"] > 1000 and amar["bardasht_bohrani"] > 1000 and amar["joft_naamn"] > 10


def barresi_halghe_gozar(tedad=110):
    vaziatha = {"verified": 0, "infeasible": 0, "kamel": 0, "taghir": 0}
    for tasadofi, jadid, gozar in mavared(tedad):
        bedune = ejraye_halghe(jadid, ba_tashkhis=False, panjere=True)
        natije = ejraye_halghe(jadid, ba_tashkhis=False, panjere=True, gozar=gozar)
        dovom = ejraye_halghe_sahih(jadid, panjere=True, gozar=gozar)
        assert dovom["vaziat"] == natije.vaziat
        vaziatha["taghir"] += bedune.vaziat != natije.vaziat
        senarioha = list(fehrest_khasmane(jadid))
        if len(senarioha) <= 160:
            vaziatha["kamel"] += 1
            for kelas in (Sazande, SazandeSahih):
                kamel = kelas(jadid)
                kamel.afzudan_senario(ADI)
                for s in senarioha:
                    if s != ADI:
                        kamel.afzudan_senario(s)
                    for x in pinhaye_bohrani(jadid):
                        kamel.afzudan_panjere(x, s)
                        for gam in (SANJAGH, BARDASHT):
                            kamel.afzudan_gozar(gozar, gam, x, s)
                assert (kamel.hal(60.0)[0] == "sat") == (natije.vaziat == "verified")
        vaziatha[natije.vaziat] += 1
        for siasat in (natije.siasat, dovom.get("siasat")):
            if siasat is None:
                continue
            m = barresi_kamel(jadid, siasat, senarioha)
            assert not m["r1"] and not m["r2"] and not barresi_ghiud(jadid, siasat)
            assert not donbal(jadid, gozar, siasat, tasadofi, senarioha)[0]
        if natije.vaziat == "verified":
            assert bedune.vaziat == "verified"
    return vaziatha


def test_halghe_gozar_ba_formul_kamel():
    vaziatha = barresi_halghe_gozar()
    assert vaziatha["verified"] > 60 and vaziatha["infeasible"] > 20 and vaziatha["kamel"] > 20
