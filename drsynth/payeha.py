from __future__ import annotations

import itertools
import time
from typing import List

import networkx as nx
import z3

from .madel import MAHALLI, Nemune, Senario, Siasat
from .manashenasi import VA, Manashenasi, SenarioNamadin, be_z3
from .sazande import Sazande, SiasatNamadin


def graf_az(nemune: Nemune) -> nx.Graph:
    G = nx.Graph()
    G.add_nodes_from(range(nemune.tedad_svich))
    G.add_edges_from(nemune.peyvandha)
    return G


def zamanbandi(nemune: Nemune, tartib: List[int]):
    tau = nemune.marahel
    baghi = list(nemune.budje)
    artegha = {d: [d in nemune.artegha_avalie] * (tau + 1) for d in nemune.dastgahha}
    dide = set()
    for d in tartib:
        if d in dide or d in nemune.artegha_avalie or d in nemune.ghadimi:
            continue
        dide.add(d)
        for t in range(max(1, nemune.zoodtarin.get(d, 1)), tau + 1):
            if baghi[t] > 0:
                baghi[t] -= 1
                for t2 in range(t, tau + 1):
                    artegha[d][t2] = True
                break
    return artegha


def tartib_markaziat(nemune: Nemune) -> List[int]:
    bc = nx.betweenness_centrality(graf_az(nemune))
    bar = {c: sum(1 for s in range(nemune.tedad_svich) if nemune.kontroler_svich[s] == c) for c in nemune.kontrolerha}
    kontrolerha = sorted(nemune.kontrolerha, key=lambda c: (-bar[c], c))
    return kontrolerha + sorted(range(nemune.tedad_svich), key=lambda s: (-bc[s], s))


def _tavan(nemune, artegha, x, t):
    a, b = nemune.doo_sar(x)
    return artegha[a][t] and artegha[b][t]


def masir_tavana(nemune, artegha, masir, t, peyvandmehvar=False):
    for l in masir:
        if nemune.tozi_kelid[l] == MAHALLI or peyvandmehvar:
            if not _tavan(nemune, artegha, l, t):
                return False
        else:
            a, b = nemune.peyvandha[l]
            if not (_tavan(nemune, artegha, nemune.kanal_kontrol(a), t)
                    and _tavan(nemune, artegha, nemune.kanal_kontrol(b), t)):
                return False
    return True


def _besaz(nemune, artegha, tabe_sanjagh, tabe_masir, nam) -> Siasat:
    T = nemune.T
    sanjagh = {x: [bool(tabe_sanjagh(x, t)) and _tavan(nemune, artegha, x, t) for t in T]
               for x in nemune.kanalhaye_sanjaghpazir}
    for x in sanjagh:
        for t in T[1:]:
            sanjagh[x][t] = sanjagh[x][t] or sanjagh[x][t - 1]
    nasb = {}
    for f in nemune.jaryanha:
        for i in range(len(f.masirha)):
            nasb[(f.shenase, i)] = [False] * len(T)
        for t in T:
            entekhab = tabe_masir(f, t) if f.hassas else range(len(f.masirha))
            for i in entekhab:
                nasb[(f.shenase, i)][t] = True
    taahod = {f.shenase: [bool(f.hassas and t >= f.mohlat) for t in T] for f in nemune.jaryanha}
    return Siasat(artegha, sanjagh, nasb, taahod, nam)


def entekhab_jodaa(nemune: Nemune, f, bedune_ghadimi: bool = True) -> List[int]:
    namzadha = [i for i, mg in enumerate(f.masirha_gereh)
                if not (bedune_ghadimi and any(v in nemune.ghadimi for v in mg))]
    entekhab, estefade = [], set()
    behtarin = None
    for i in namzadha:
        for j in namzadha:
            if i < j and not (set(f.masirha[i]) & set(f.masirha[j])):
                kelid = (len(f.masirha[i]) + len(f.masirha[j]), i, j)
                if behtarin is None or kelid < behtarin:
                    behtarin = kelid
    if behtarin is not None and nemune.hadd_masir >= 2:
        entekhab = [behtarin[1], behtarin[2]]
        estefade = set(f.masirha[behtarin[1]]) | set(f.masirha[behtarin[2]])
        namzadha = [i for i in namzadha if i not in entekhab]
    while namzadha and len(entekhab) < nemune.hadd_masir:
        behtarin = min(namzadha, key=lambda i: (len(set(f.masirha[i]) & estefade), len(f.masirha[i]), i))
        entekhab.append(behtarin)
        namzadha.remove(behtarin)
        estefade |= set(f.masirha[behtarin])
    return sorted(entekhab)


def _masir_pishfarz(nemune, f):
    return entekhab_jodaa(nemune, f, bedune_ghadimi=False)


def forsat_talab(nemune: Nemune) -> Siasat:
    artegha = zamanbandi(nemune, tartib_markaziat(nemune))
    return _besaz(nemune, artegha, lambda x, t: False, lambda f, t: _masir_pishfarz(nemune, f), "OPP")


def peyvand_mehvar(nemune: Nemune) -> Siasat:
    artegha = zamanbandi(nemune, tartib_markaziat(nemune))

    def masir(f, t):
        if t < f.mohlat:
            return _masir_pishfarz(nemune, f)
        return [i for i, p in enumerate(f.masirha) if masir_tavana(nemune, artegha, p, t, True)][: nemune.hadd_masir]

    return _besaz(nemune, artegha, lambda x, t: nemune.peyvand_ast(x), masir, "LINK")


def sakhtgir(nemune: Nemune) -> Siasat:
    artegha = zamanbandi(nemune, tartib_markaziat(nemune))

    def masir(f, t):
        if t < f.mohlat:
            return _masir_pishfarz(nemune, f)
        return [i for i, p in enumerate(f.masirha) if masir_tavana(nemune, artegha, p, t)][: nemune.hadd_masir]

    return _besaz(nemune, artegha, lambda x, t: True, masir, "PIN")


def harisane(nemune: Nemune) -> Siasat:
    entekhabi = {f.shenase: entekhab_jodaa(nemune, f) for f in nemune.hassasha}
    tartib = list(tartib_markaziat(nemune)[: nemune.tedad_kontroler])
    mortabet = set()
    for f in sorted(nemune.hassasha, key=lambda f: (f.mohlat, f.shenase)):
        for i in entekhabi[f.shenase]:
            for v in f.masirha_gereh[i]:
                tartib.append(v)
            for l in f.masirha[i]:
                if nemune.tozi_kelid[l] == MAHALLI:
                    mortabet.add(l)
                else:
                    a, b = nemune.peyvandha[l]
                    mortabet |= {nemune.kanal_kontrol(a), nemune.kanal_kontrol(b)}
    tartib += tartib_markaziat(nemune)[nemune.tedad_kontroler:]
    artegha = zamanbandi(nemune, tartib)

    def sanjagh(x, t):
        return x in mortabet and (x in nemune.darmaraz or x in nemune.shekanande)

    def masir(f, t):
        if t < f.mohlat:
            return _masir_pishfarz(nemune, f)
        return [i for i in entekhabi[f.shenase] if masir_tavana(nemune, artegha, f.masirha[i], t)]

    return _besaz(nemune, artegha, sanjagh, masir, "GREEDY")


PAYEHA = {"OPP": forsat_talab, "LINK": peyvand_mehvar, "PIN": sakhtgir, "GREEDY": harisane}


def istaa(nemune: Nemune) -> Siasat:
    artegha = zamanbandi(nemune, tartib_markaziat(nemune))

    def masir(f, t):
        if t < f.mohlat:
            return _masir_pishfarz(nemune, f)
        return [i for i, p in enumerate(f.masirha) if masir_tavana(nemune, artegha, p, t)][: nemune.hadd_masir]

    return _besaz(nemune, artegha, lambda x, t: False, masir, "STATIC")


def vabastegi(nemune: Nemune) -> Siasat:
    vazn = {d: 0 for d in nemune.dastgahha}
    for f in nemune.hassasha:
        niaz = set()
        for i, masir in enumerate(f.masirha):
            niaz |= set(f.masirha_gereh[i])
            for l in masir:
                if nemune.tozi_kelid[l] != MAHALLI:
                    a, b = nemune.peyvandha[l]
                    niaz |= {nemune.kontroler_svich[a], nemune.kontroler_svich[b]}
        for d in niaz:
            vazn[d] += 1
    rotbe = {d: i for i, d in enumerate(tartib_markaziat(nemune))}
    artegha = zamanbandi(nemune, sorted(nemune.dastgahha, key=lambda d: (-vazn[d], rotbe[d])))

    def masir(f, t):
        if t < f.mohlat:
            return _masir_pishfarz(nemune, f)
        return [i for i, p in enumerate(f.masirha) if masir_tavana(nemune, artegha, p, t)][: nemune.hadd_masir]

    return _besaz(nemune, artegha, lambda x, t: False, masir, "DEPEND")


def vabaste_jaryan(nemune: Nemune, masir) -> set:
    kanalha = set()
    for l in masir:
        if nemune.tozi_kelid[l] == MAHALLI:
            kanalha.add(l)
        else:
            a, b = nemune.peyvandha[l]
            kanalha |= {nemune.kanal_kontrol(a), nemune.kanal_kontrol(b)}
    return kanalha


def darvazeha(nemune: Nemune) -> Siasat:
    def dar_maraz(f):
        kanalha = set()
        for masir in f.masirha:
            kanalha |= set(masir) | vabaste_jaryan(nemune, masir)
        return len(kanalha & nemune.darmaraz)

    tartib = list(tartib_markaziat(nemune)[: nemune.tedad_kontroler])
    for f in sorted(nemune.hassasha, key=lambda f: (-dar_maraz(f), f.mohlat, f.shenase)):
        for i in entekhab_jodaa(nemune, f):
            tartib.extend(f.masirha_gereh[i])
    tartib += tartib_markaziat(nemune)[nemune.tedad_kontroler:]
    artegha = zamanbandi(nemune, tartib)
    ghabul, entekhabi = {}, {}
    for f in nemune.hassasha:
        for t in nemune.T:
            tavana = [i for i, p in enumerate(f.masirha) if masir_tavana(nemune, artegha, p, t)]
            for gozine in ([i for i in entekhab_jodaa(nemune, f) if i in tavana], tavana[: nemune.hadd_masir]):
                if f.shenase not in ghabul and gozine and not set.intersection(*[set(f.masirha[i]) for i in gozine]):
                    ghabul[f.shenase], entekhabi[f.shenase] = t, gozine
            if f.shenase in ghabul:
                break
    aval = {}
    for f in nemune.hassasha:
        if f.shenase in ghabul:
            for i in entekhabi[f.shenase]:
                for x in vabaste_jaryan(nemune, f.masirha[i]):
                    aval[x] = min(aval.get(x, ghabul[f.shenase]), ghabul[f.shenase])

    def masir(f, t):
        if f.shenase not in ghabul or t < ghabul[f.shenase]:
            return _masir_pishfarz(nemune, f)
        return entekhabi[f.shenase]

    siasat = _besaz(nemune, artegha, lambda x, t: x in aval and t >= aval[x], masir, "GATE")
    for f in nemune.hassasha:
        siasat.taahod[f.shenase] = [f.shenase in ghabul and t >= ghabul[f.shenase] for t in nemune.T]
    return siasat


PAYEHA_EZAFE = {"STATIC": istaa, "DEPEND": vabastegi, "GATE": darvazeha}


def _majmooe_khataha(nemune: Nemune):
    faghat_shekanande = sorted(x for x in nemune.damane_dastdad if x not in nemune.darmaraz)
    ajza = [("l", l) for l in range(nemune.tedad_peyvand)] + [("h", x) for x in faghat_shekanande]
    for i in range(nemune.k + 1):
        for c in itertools.combinations(ajza, i):
            yield (frozenset(v for noe, v in c if noe == "l"), frozenset(v for noe, v in c if noe == "h"))


def shomaresh_khasmane(nemune: Nemune) -> int:
    from math import comb
    damane = nemune.damane_dastdad
    n = 1
    for x in nemune.darmaraz:
        n *= 3 if x in damane else 2
    m = nemune.tedad_peyvand + len([x for x in damane if x not in nemune.darmaraz])
    return n * sum(comb(m, i) for i in range(nemune.k + 1))


def fehrest_khasmane(nemune: Nemune):
    damane = nemune.damane_dastdad
    darmaraz = sorted(nemune.darmaraz)
    gozineha = [("n", "k", "h") if x in damane else ("n", "k") for x in darmaraz]
    khataha = list(_majmooe_khataha(nemune))
    for tarkib in itertools.product(*gozineha):
        dd = frozenset(x for x, o in zip(darmaraz, tarkib) if o == "h")
        ko = frozenset(x for x, o in zip(darmaraz, tarkib) if o == "k")
        for kh, khd in khataha:
            yield Senario(kh, dd | khd, ko)


def ejraye_yekparche(nemune: Nemune, mohlat: float = 600.0, saghf: int = 2_000_000):
    shoroo = time.time()
    n = shomaresh_khasmane(nemune)
    if n > saghf:
        return {"vaziat": "too-large", "senarioha": n, "zaman": time.time() - shoroo}
    sazande = Sazande(nemune)
    for i, senario in enumerate(fehrest_khasmane(nemune)):
        sazande.afzudan_senario(senario)
        if i % 200 == 0 and time.time() - shoroo > mohlat:
            return {"vaziat": "timeout", "senarioha": n, "zaman": time.time() - shoroo}
    baghi = mohlat - (time.time() - shoroo)
    if baghi <= 0:
        return {"vaziat": "timeout", "senarioha": n, "zaman": time.time() - shoroo}
    vaziat, siasat = sazande.hal(baghi)
    vaziat = {"sat": "verified", "unsat": "infeasible", "unknown": "timeout"}[vaziat]
    return {"vaziat": vaziat, "senarioha": n, "zaman": time.time() - shoroo, "siasat": siasat}


def ejraye_surdar(nemune: Nemune, mohlat: float = 600.0):
    shoroo = time.time()
    sazande = Sazande(nemune, motor="smt")
    for t in nemune.T:
        S = SenarioNamadin(nemune, barchasb=f"_{t}")
        mana = Manashenasi(nemune, SiasatNamadin(sazande, t), S)
        r1 = VA(*[mana.r1_bargharar(f) for f in nemune.hassasha])
        r2 = VA(*[mana.r2_bargharar(f) for f in nemune.jaryanha])
        badane = z3.And(z3.Implies(S.formul_khasmane(), be_z3(r1)), z3.Implies(S.formul_bikhatar(), be_z3(r2)))
        motaghayerha = S.hame_motaghayerha()
        sazande.hallal.add(z3.ForAll(motaghayerha, badane) if motaghayerha else badane)
    zaman_ramz = time.time() - shoroo
    vaziat, siasat = sazande.hal(mohlat)
    vaziat = {"sat": "verified", "unsat": "infeasible", "unknown": "timeout"}[vaziat]
    return {"vaziat": vaziat, "zaman": time.time() - shoroo, "zaman_ramz": zaman_ramz, "siasat": siasat}
