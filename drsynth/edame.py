from __future__ import annotations

import dataclasses
import random
from typing import Optional

import networkx as nx

from .madel import Nemune, Siasat
from .shabake import masirhaye_kandid

TAGHIRHA = ("darmaraz", "shekanande", "ghadimi", "peyvand", "panjere")


def _kandidha(nemune: Nemune, G, ghadimi):
    shomare = {e: i for i, e in enumerate(nemune.peyvandha)}
    G_bedune = G.subgraph([v for v in G if v not in ghadimi])
    P = nemune.etelaat["parametrha"]
    jaryanha = []
    for f in nemune.jaryanha:
        masir_gereh = masirhaye_kandid(G, f.mabda, f.maghsad, P["tedad_masir"], k=nemune.k)
        if f.hassas and ghadimi and nx.has_path(G_bedune, f.mabda, f.maghsad):
            ezafe = masirhaye_kandid(G_bedune, f.mabda, f.maghsad, 1, k=nemune.k)
            masir_gereh = sorted(set(masir_gereh) | set(ezafe), key=lambda p: (len(p), p))
        masir_yal = tuple(tuple(shomare[(min(a, b), max(a, b))] for a, b in zip(p, p[1:])) for p in masir_gereh)
        jaryanha.append(dataclasses.replace(f, masirha=masir_yal, masirha_gereh=tuple(masir_gereh)))
    return jaryanha


def nemune_edame(nemune: Nemune, siasat: Siasat, t0: int, darmaraz=frozenset(), shekanande=frozenset(),
                 ghadimi=frozenset(), peyvand: Optional[int] = None, panjere_az_dast: bool = False) -> Nemune:
    ghadimi = nemune.ghadimi | frozenset(ghadimi)
    G = nemune.etelaat["graf"]
    if peyvand is not None:
        G = G.copy()
        G.remove_edge(*nemune.peyvandha[peyvand])
    jaryanha = [dataclasses.replace(f, mohlat=0 if siasat.taahod[f.shenase][t0] else f.mohlat - t0) if f.hassas else f
                for f in _kandidha(nemune, G, ghadimi)]
    baghi = list(nemune.budje[t0 + 1:])
    if panjere_az_dast:
        baghi = [0] + baghi
    return dataclasses.replace(
        nemune, darmaraz=nemune.darmaraz | frozenset(darmaraz), shekanande=nemune.shekanande | frozenset(shekanande),
        ghadimi=ghadimi, zoodtarin={d: max(1, e - t0) for d, e in nemune.zoodtarin.items()},
        artegha_avalie=frozenset(d for d in nemune.dastgahha if siasat.artegha[d][t0]),
        sanjagh_avalie=frozenset(x for x, radif in siasat.sanjagh.items() if radif[t0] and x not in shekanande),
        jaryanha=jaryanha, marahel=len(baghi), budje=[0] + baghi,
        etelaat={**nemune.etelaat, "graf": G, "t0": t0})


def taghir_tasadofi(nemune: Nemune, siasat: Siasat, t0: int, noe: str, tasadofi: random.Random) -> Optional[dict]:
    m, n = nemune.tedad_peyvand, nemune.tedad_svich
    if noe == "darmaraz":
        digar = [x for x in range(m + n) if x not in nemune.darmaraz]
        return {"darmaraz": frozenset(tasadofi.sample(digar, max(1, round(0.1 * (m + n)))))}
    if noe == "shekanande":
        digar = [x for x in nemune.kanalhaye_sanjaghpazir if x not in nemune.shekanande]
        return {"shekanande": frozenset(tasadofi.sample(digar, max(1, round(0.05 * len(nemune.kanalhaye_sanjaghpazir)))))}
    if noe == "ghadimi":
        sar = {s for f in nemune.hassasha for s in (f.mabda, f.maghsad)}
        digar = [d for d in range(n) if d not in sar and d not in nemune.ghadimi and not siasat.artegha[d][t0]]
        if not digar:
            return None
        return {"ghadimi": frozenset(tasadofi.sample(digar, max(1, round(0.1 * len(digar)))))}
    if noe == "peyvand":
        G = nemune.etelaat["graf"]

        def beja(l):
            H = G.copy()
            H.remove_edge(*nemune.peyvandha[l])
            return nx.is_connected(H) and nx.edge_connectivity(H) >= 2
        aval = sorted({l for f in nemune.hassasha for i in siasat.nasb_shode(f, t0)[:1] for l in f.masirha[i]})
        tasadofi.shuffle(aval)
        l = next((l for l in aval if beja(l)), None)
        return None if l is None else {"peyvand": l}
    if noe == "panjere":
        return {"panjere_az_dast": True}
    raise ValueError(noe)


def edame_ghadim(nemune: Nemune, siasat: Siasat, t0: int, jadid: Nemune) -> Siasat:
    aghab = jadid.marahel - (nemune.marahel - t0)
    fazha = [max(t0, t0 + j - aghab) for j in jadid.T]
    asli = {f.shenase: f for f in nemune.jaryanha}
    artegha = {d: [siasat.artegha[d][t] and (d not in jadid.ghadimi) for t in fazha] for d in nemune.dastgahha}
    sanjagh = {}
    for x, radif in siasat.sanjagh.items():
        a, b = nemune.doo_sar(x)
        sanjagh[x] = [radif[t] and artegha[a][j] and artegha[b][j] for j, t in enumerate(fazha)]
    nasb = {}
    for f in jadid.jaryanha:
        ghabl = {p: i for i, p in enumerate(asli[f.shenase].masirha)}
        for i, p in enumerate(f.masirha):
            nasb[(f.shenase, i)] = [True if not f.hassas else (p in ghabl and siasat.nasb[(f.shenase, ghabl[p])][t]) for t in fazha]
    taahod = {f.shenase: [bool(f.hassas and j >= f.mohlat) for j in jadid.T] for f in jadid.jaryanha}
    return Siasat(artegha, sanjagh, nasb, taahod, "edame")
