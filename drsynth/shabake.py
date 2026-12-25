from __future__ import annotations

import dataclasses
import json
import math
import os
import random
from typing import Dict, Optional

import networkx as nx

from .madel import KONTROLER, MAHALLI, Jaryan, Nemune

MASIR_ZOO = os.environ.get("ZOO_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dade", "topologyzoo"))

MASIR_VAGHEI = os.path.join(os.path.dirname(MASIR_ZOO), "vaghei")

VAGHEI = dict(
    model_darmaraz="fasele",
    model_jaryan="jazebe",
    model_ghadimi="hamegani",
    model_shekanande="nerkh",
    marz_fasele=50.0,
    nesbat_ghadimi=0.039,
    nesbat_shekanande=0.0034,
    nesbat_shekanande_kontrol=0.0034,
)

PISHFARZ = dict(
    marahel=6,
    k=1,
    hadd_masir=3,
    tedad_masir=4,
    gereh_har_kontroler=25,
    nesbat_darmaraz_peyvand=0.3,
    nesbat_darmaraz_kontrol=0.3,
    nesbat_kelid_kontroler=0.3,
    nesbat_shekanande=0.15,
    nesbat_shekanande_kontrol=0.03,
    nesbat_ghadimi=0.05,
    nesbat_dirras=0.1,
    tedad_jaryan=40,
    nesbat_hassas=0.25,
    mohlatha=(3, 4, 5),
    zarib_budje=1.0,
    faghat_mahfuzpazir=True,
    model_darmaraz="joghrafia",
    model_jaryan="yeknavakht",
    model_ghadimi="kamdaraje",
    model_shekanande="sahm",
)


def kilometr(a, b) -> float:
    lon1, lat1, lon2, lat2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def fasele_kontrol(G: nx.Graph, mokhtasat: Dict, mahal: int):
    vazn = {(u, v): kilometr(mokhtasat[u], mokhtasat[v]) for u, v in G.edges()}
    return nx.single_source_dijkstra(G, mahal, weight=lambda u, v, _: vazn[(u, v) if (u, v) in vazn else (v, u)] + 1e-6)


def _hasteh(G):
    G = nx.Graph(G)
    G.remove_edges_from(list(nx.selfloop_edges(G)))
    ajza = [c for c in nx.k_edge_subgraphs(G, k=2) if len(c) > 1]
    behtarin = max(ajza, key=lambda c: (len(c), sorted(map(str, c))))
    return G.subgraph(behtarin).copy()


def bargozari_zoo(nam: str):
    G0 = nx.read_graphml(os.path.join(MASIR_ZOO, nam + ".graphml"))
    G = nx.Graph()
    for u, v in G0.edges():
        if u != v:
            G.add_edge(u, v)
    H = _hasteh(G)
    tartib = sorted(H.nodes(), key=lambda x: (len(str(x)), str(x)))
    naghshe = {g: i for i, g in enumerate(tartib)}
    mokhtasat, barchasb = {}, {}
    for g in H.nodes():
        dade = G0.nodes[g]
        barchasb[naghshe[g]] = dade.get("label", str(g))
        if "Longitude" in dade and "Latitude" in dade:
            mokhtasat[naghshe[g]] = (float(dade["Longitude"]), -float(dade["Latitude"]))
        elif "x" in dade and "y" in dade:
            mokhtasat[naghshe[g]] = (float(dade["x"]), float(dade["y"]))
    return nx.relabel_nodes(H, naghshe), mokhtasat, barchasb


def masnooi(n: int, bazr: int, noe: str = "ba"):
    if noe == "ba":
        G = nx.barabasi_albert_graph(n, 2, seed=bazr)
    elif noe == "ba3":
        G = nx.barabasi_albert_graph(n, 3, seed=bazr)
    elif noe == "ba4":
        G = nx.barabasi_albert_graph(n, 4, seed=bazr)
    elif noe == "ws":
        G = nx.connected_watts_strogatz_graph(n, 4, 0.2, seed=bazr)
    else:
        raise ValueError(noe)
    H = _hasteh(G)
    naghshe = {v: i for i, v in enumerate(sorted(H.nodes()))}
    return nx.relabel_nodes(H, naghshe), {}, {i: f"s{i}" for i in range(H.number_of_nodes())}


def _yalha(masir):
    return {(min(a, b), max(a, b)) for a, b in zip(masir, masir[1:])}


def masirhaye_kandid(G, u, v, K, anbar=30, k=1):
    hame = []
    for masir in nx.shortest_simple_paths(G, u, v):
        hame.append(tuple(masir))
        if len(hame) >= anbar:
            break
    kandid = hame[:K]
    moshtarak = set.intersection(*[_yalha(p) for p in kandid])
    if moshtarak:
        behtarin = None
        for i, p in enumerate(hame):
            for q in hame[i + 1:]:
                if not (_yalha(p) & _yalha(q)):
                    kelid = (len(p) + len(q), p, q)
                    if behtarin is None or kelid < behtarin:
                        behtarin = kelid
        if behtarin is None:
            joda = sorted((tuple(p) for p in nx.edge_disjoint_paths(G, u, v)), key=lambda p: (len(p), p))
            joft = joda[:2]
        else:
            joft = [behtarin[1], behtarin[2]]
        for p in joft:
            if p not in kandid:
                kandid.append(p)
    if k >= 2:
        joda = sorted((tuple(p) for p in nx.edge_disjoint_paths(G, u, v, cutoff=k + 1)), key=lambda p: (len(p), p))
        for p in joda:
            if p not in kandid:
                kandid.append(p)
    return sorted(set(kandid), key=lambda p: (len(p), p))


def sakht_nemune(G: nx.Graph, nam: str, bazr: int = 1, mokhtasat: Optional[Dict] = None,
                 barchasb: Optional[Dict] = None, **taghirat) -> Nemune:
    P = dict(PISHFARZ)
    P.update(taghirat)
    tasadofi = random.Random(bazr)
    n = G.number_of_nodes()
    peyvandha = sorted((min(u, v), max(u, v)) for u, v in G.edges())
    shomare = {e: i for i, e in enumerate(peyvandha)}
    fasele = dict(nx.all_pairs_shortest_path_length(G))

    tedad_k = max(1, round(n / P["gereh_har_kontroler"]))
    nazdiki = nx.closeness_centrality(G)
    mahalha = [max(range(n), key=lambda v: (nazdiki[v], -v))]
    while len(mahalha) < tedad_k:
        mahalha.append(max(range(n), key=lambda v: (min(fasele[v][s] for s in mahalha), -v)))
    kontroler_svich = [n + min(range(tedad_k), key=lambda j: (fasele[s][mahalha[j]], j)) for s in range(n)]

    m = len(peyvandha)
    tedad_dm = round(P["nesbat_darmaraz_peyvand"] * m)
    if mokhtasat and all(v in mokhtasat for v in range(n)):
        rotbe = sorted(range(m), key=lambda i: (-math.dist(mokhtasat[peyvandha[i][0]], mokhtasat[peyvandha[i][1]]),
                                                tasadofi.random()))
    else:
        rotbe = tasadofi.sample(range(m), m)
    darmaraz = set(rotbe[:tedad_dm])
    tedad_dk = round(P["nesbat_darmaraz_kontrol"] * n)
    dur = sorted(range(n), key=lambda s: (-fasele[s][mahalha[kontroler_svich[s] - n]], tasadofi.random()))
    darmaraz |= {m + s for s in dur[:tedad_dk]}
    if P["model_darmaraz"] == "tasadofi":
        tasadofi_dm = random.Random(f"{nam}-{bazr}-darmaraz")
        darmaraz = set(tasadofi_dm.sample(range(m), tedad_dm)) | {m + s for s in tasadofi_dm.sample(range(n), tedad_dk)}
    elif P["model_darmaraz"] == "fasele":
        dur_az_ham = {i for i, (u, v) in enumerate(peyvandha) if kilometr(mokhtasat[u], mokhtasat[v]) > P["marz_fasele"]}
        masir_kontrol = [fasele_kontrol(G, mokhtasat, mahal)[1] for mahal in mahalha]
        darmaraz = set(dur_az_ham)
        for s in range(n):
            masir = masir_kontrol[kontroler_svich[s] - n][s]
            if any(shomare[(min(a, b), max(a, b))] in dur_az_ham for a, b in zip(masir, masir[1:])):
                darmaraz.add(m + s)
    elif P["model_darmaraz"] != "joghrafia":
        raise ValueError(P["model_darmaraz"])

    tozi_kelid = [MAHALLI] * m
    for i in tasadofi.sample(range(m), round(P["nesbat_kelid_kontroler"] * m)):
        tozi_kelid[i] = KONTROLER
    mahalli = [i for i in range(m) if tozi_kelid[i] == MAHALLI]
    shekanande = set(tasadofi.sample(mahalli, round(P["nesbat_shekanande"] * len(mahalli))))
    shekanande |= {m + s for s in tasadofi.sample(range(n), round(P["nesbat_shekanande_kontrol"] * n))}
    if P["model_shekanande"] == "nerkh":
        tasadofi_sh = random.Random(f"{nam}-{bazr}-shekanande")
        shekanande = {i for i in mahalli if tasadofi_sh.random() < P["nesbat_shekanande"]}
        shekanande |= {m + s for s in range(n) if tasadofi_sh.random() < P["nesbat_shekanande_kontrol"]}
    elif P["model_shekanande"] != "sahm":
        raise ValueError(P["model_shekanande"])
    darajeha = sorted(d for _, d in G.degree())
    miane = darajeha[len(darajeha) // 2]
    kamdaraje = [v for v in range(n) if G.degree(v) <= miane]
    ghadimi = set(tasadofi.sample(kamdaraje, min(len(kamdaraje), round(P["nesbat_ghadimi"] * n))))
    if P["model_ghadimi"] == "khoshe" and ghadimi:
        tasadofi_gh = random.Random(f"{nam}-{bazr}-ghadimi")
        markaz = tasadofi_gh.choice(sorted(kamdaraje))
        nazdik = sorted(range(n), key=lambda v: (fasele[markaz][v], tasadofi_gh.random()))
        ghadimi = set(nazdik[:len(ghadimi)])
    elif P["model_ghadimi"] == "hamegani":
        tasadofi_gh = random.Random(f"{nam}-{bazr}-ghadimi")
        ghadimi = set(tasadofi_gh.sample(range(n), round(P["nesbat_ghadimi"] * n)))
    elif P["model_ghadimi"] != "kamdaraje":
        raise ValueError(P["model_ghadimi"])
    dastgahha = list(range(n + tedad_k))
    arteghapazir = [d for d in dastgahha if d not in ghadimi]
    zoodtarin = {d: 1 for d in dastgahha}
    for d in tasadofi.sample([d for d in arteghapazir if d < n], round(P["nesbat_dirras"] * len(arteghapazir))):
        zoodtarin[d] = 2

    joftha = [(u, v) for u in range(n) for v in range(u + 1, n)]
    tasadofi.shuffle(joftha)
    if P["model_jaryan"] == "daraje":
        tasadofi_j = random.Random(f"{nam}-{bazr}-jaryan")
        vazn = {(u, v): G.degree(u) * G.degree(v) for (u, v) in joftha}
        joftha = sorted(joftha, key=lambda p: -tasadofi_j.random() ** (1.0 / vazn[p]))
    elif P["model_jaryan"] == "jazebe":
        tasadofi_j = random.Random(f"{nam}-{bazr}-jaryan")
        jamiat = P["jamiat"]
        joftha = sorted(joftha, key=lambda p: -math.log(1.0 - tasadofi_j.random()) / (jamiat[p[0]] * jamiat[p[1]]))
    elif P["model_jaryan"] != "yeknavakht":
        raise ValueError(P["model_jaryan"])
    tedad_j = min(P["tedad_jaryan"], len(joftha))
    tedad_h = max(1, round(P["nesbat_hassas"] * tedad_j))
    G_bedune_ghadimi = G.subgraph([v for v in range(n) if v not in ghadimi])
    joft_hassas = []
    for (u, v) in joftha:
        if len(joft_hassas) >= tedad_h:
            break
        if u in ghadimi or v in ghadimi:
            continue
        if P["faghat_mahfuzpazir"] and not (nx.has_path(G_bedune_ghadimi, u, v)
                                            and nx.edge_connectivity(G_bedune_ghadimi, u, v) >= P["k"] + 1):
            continue
        joft_hassas.append((u, v))
    baghimande = [p for p in joftha if p not in set(joft_hassas)][: tedad_j - len(joft_hassas)]
    Gq = G_bedune_ghadimi.copy()
    jaryanha = []
    for shenase, (u, v) in enumerate(joft_hassas + baghimande):
        masir_gereh = masirhaye_kandid(G, u, v, P["tedad_masir"], k=P["k"])
        if shenase < len(joft_hassas) and ghadimi and nx.has_path(Gq, u, v):
            ezafe = masirhaye_kandid(Gq, u, v, 1, k=P["k"])
            masir_gereh = sorted(set(masir_gereh) | set(ezafe), key=lambda p: (len(p), p))
        masir_yal = tuple(tuple(shomare[(min(a, b), max(a, b))] for a, b in zip(p, p[1:])) for p in masir_gereh)
        hassas = shenase < len(joft_hassas)
        jaryanha.append(Jaryan(shenase, u, v, hassas, tasadofi.choice(P["mohlatha"]) if hassas else None,
                               masir_yal, tuple(masir_gereh)))

    tau = P["marahel"]
    B = math.ceil(P["zarib_budje"] * len(arteghapazir) / max(1, tau - 1))
    budje = [0] + [B] * tau
    return Nemune(nam=nam, tedad_svich=n, tedad_kontroler=tedad_k, peyvandha=peyvandha, tozi_kelid=tozi_kelid,
                  kontroler_svich=kontroler_svich, darmaraz=frozenset(darmaraz), shekanande=frozenset(shekanande),
                  ghadimi=frozenset(ghadimi), zoodtarin=zoodtarin, artegha_avalie=frozenset(), jaryanha=jaryanha,
                  marahel=tau, budje=budje, k=P["k"], hadd_masir=P["hadd_masir"], takmil_lazem=True,
                  etelaat={"graf": G, "mokhtasat": mokhtasat or {}, "barchasb": barchasb or {},
                           "mahalha": mahalha, "parametrha": P, "bazr": bazr})


def nemune_zoo(nam: str, bazr: int = 1, **taghirat) -> Nemune:
    G, mokhtasat, barchasb = bargozari_zoo(nam)
    return sakht_nemune(G, nam, bazr, mokhtasat, barchasb, **taghirat)


def nemune_vaghei(nam: str, bazr: int = 1, **taghirat) -> Nemune:
    G, _, barchasb = bargozari_zoo(nam)
    with open(os.path.join(MASIR_VAGHEI, nam + ".json"), encoding="utf8") as f:
        gereh = json.load(f)["gereh"]
    assert [g["nam"] for g in gereh] == [barchasb[i] or "" for i in range(len(gereh))]
    mokhtasat = {i: (g["lon"], g["lat"]) for i, g in enumerate(gereh)}
    jamiat = [max(g["jamiat"], 1000) for g in gereh]
    return sakht_nemune(G, nam, bazr, mokhtasat, barchasb, **{**VAGHEI, "jamiat": jamiat, **taghirat})


def nemune_masnooi(n: int, bazr: int = 1, noe: str = "ba", **taghirat) -> Nemune:
    G, mokhtasat, barchasb = masnooi(n, bazr, noe)
    return sakht_nemune(G, f"{noe.upper()}-{n}", bazr, mokhtasat, barchasb, **taghirat)


def bazsazi_tahdid(nemune: Nemune, noe: str, nesbat: float) -> Nemune:
    P = nemune.etelaat["parametrha"]
    n, m = nemune.tedad_svich, nemune.tedad_peyvand
    tasadofi = random.Random(f"{nemune.nam}-{nemune.etelaat['bazr']}-{noe}")

    def berizam(fehrest):
        fehrest = sorted(fehrest)
        tasadofi.shuffle(fehrest)
        return fehrest

    if noe == "kelid":
        tartib = (berizam(l for l in range(m) if nemune.tozi_kelid[l] == KONTROLER)
                  + berizam(l for l in range(m) if nemune.tozi_kelid[l] == MAHALLI))
        kontroleri = set(tartib[:round(nesbat * m)])
        tozi_kelid = [KONTROLER if l in kontroleri else MAHALLI for l in range(m)]
        tartib_s = (berizam(x for x in nemune.shekanande if x < m)
                    + berizam(l for l in range(m) if l not in nemune.shekanande))
        mahalli = [l for l in tartib_s if l not in kontroleri]
        shekanande = set(mahalli[:round(P["nesbat_shekanande"] * len(mahalli))])
        shekanande |= {x for x in nemune.shekanande if x >= m}
        return dataclasses.replace(nemune, tozi_kelid=tozi_kelid, shekanande=frozenset(shekanande))
    if noe == "shekanande":
        mahalli = [l for l in range(m) if nemune.tozi_kelid[l] == MAHALLI]
        tartib = (berizam(x for x in nemune.shekanande if x < m)
                  + berizam(l for l in mahalli if l not in nemune.shekanande))
        shekanande = set(tartib[:round(nesbat * len(mahalli))])
        tartib_k = (berizam(x for x in nemune.shekanande if x >= m)
                    + berizam(m + s for s in range(n) if m + s not in nemune.shekanande))
        nesbat_k = nesbat * P["nesbat_shekanande_kontrol"] / P["nesbat_shekanande"]
        shekanande |= set(tartib_k[:round(nesbat_k * n)])
        return dataclasses.replace(nemune, shekanande=frozenset(shekanande))
    raise ValueError(noe)
