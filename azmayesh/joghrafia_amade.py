from __future__ import annotations

import argparse
import json
import os
import re
import sys

import geonamescache
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, INJA)

from drsynth.shabake import MASIR_VAGHEI, MASIR_ZOO, _hasteh, bargozari_zoo, kilometr
from payeh_istaa import TOPOLOJIHA

SHOA, DURI, NESBAT = 25.0, 300.0, 3.0


def sade(nam):
    return re.sub(r"[^a-z0-9]", "", str(nam or "None").lower())


def bargozari_repetita(masir):
    khatha = open(masir, encoding="utf8").read().splitlines()
    gereh = []
    for khat in khatha[2:2 + int(khatha[0].split()[1])]:
        nam, x, y = khat.rsplit(" ", 2)
        gereh.append((nam.split("_", 1)[1], float(x), float(y)))
    aval = next(k for k, khat in enumerate(khatha) if khat.startswith("EDGES"))
    G = nx.Graph()
    G.add_nodes_from((k, {"nam": sade(nam)}) for k, (nam, _, _) in enumerate(gereh))
    for khat in khatha[aval + 2:]:
        bakhsh = khat.split()
        if len(bakhsh) >= 3 and bakhsh[1] != bakhsh[2]:
            G.add_edge(int(bakhsh[1]), int(bakhsh[2]))
    return gereh, G


def khali(p):
    return abs(p[0]) + abs(p[1]) < 1e-6


def kar(topoloji, pooshe, shahrha):
    gereh, R = bargozari_repetita(os.path.join(pooshe, topoloji + ".graph"))
    G0 = nx.read_graphml(os.path.join(MASIR_ZOO, topoloji + ".graphml"))
    Z = nx.Graph()
    Z.add_nodes_from((u, {"nam": sade(d.get("label"))}) for u, d in G0.nodes(data=True))
    Z.add_edges_from((u, v) for u, v in G0.edges() if u != v)
    tatbigh = GraphMatcher(Z, R, node_match=lambda a, b: a["nam"] == b["nam"])
    assert tatbigh.is_isomorphic(), topoloji
    G, _, _ = bargozari_zoo(topoloji)
    asli = nx.Graph()
    asli.add_edges_from((u, v) for u, v in G0.edges() if u != v)
    tartib = sorted(_hasteh(asli).nodes(), key=lambda x: (len(str(x)), str(x)))
    ja = {i: gereh[tatbigh.mapping[u]][1:] for i, u in enumerate(tartib)}
    namha = {i: sade(G0.nodes[u].get("label")) for i, u in enumerate(tartib)}
    eslah = []

    def miane(p, i):
        q = sorted(kilometr(p, ja[j]) for j in G.neighbors(i) if not khali(ja[j])) or [0]
        return q[len(q) // 2]

    def namzad(i):
        q = [(c["longitude"], c["latitude"]) for c in shahrha if sade(c["name"]) == namha[i]]
        return min(q, key=lambda p: miane(p, i)) if q and namha[i] != "none" else None

    mande = [i for i in sorted(ja) if khali(ja[i])]
    for i in list(mande):
        p = namzad(i)
        if p:
            ja[i] = p
            mande.remove(i)
            eslah.append([i, "az_nam"])
    while mande:
        for i in list(mande):
            q = [ja[j] for j in G.neighbors(i) if j not in mande]
            if q:
                ja[i] = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
                mande.remove(i)
                eslah.append([i, "miangin_hamsaye"])
    for i in sorted(ja):
        p = namzad(i)
        if p and miane(ja[i], i) > DURI and miane(p, i) < miane(ja[i], i) / NESBAT:
            eslah.append([i, "nam_mokhalef", round(miane(ja[i], i)), round(miane(p, i))])
            ja[i] = p
    khoruji = []
    for i, u in enumerate(tartib):
        nazdik = sorted(((kilometr(ja[i], (c["longitude"], c["latitude"])), c) for c in shahrha
                         if abs(c["latitude"] - ja[i][1]) < 1.2 and abs(c["longitude"] - ja[i][0]) < 2.5), key=lambda z: z[0])
        daroon = [c for d, c in nazdik if d <= SHOA]
        bozorg = max(daroon, key=lambda c: c["population"]) if daroon else None
        keshvar = bozorg or (nazdik[0][1] if nazdik else {"countrycode": ""})
        khoruji.append({"nam": G0.nodes[u].get("label") or "", "lon": ja[i][0], "lat": ja[i][1], "jamiat": bozorg["population"] if bozorg else 0,
                        "shahr": bozorg["name"] if bozorg else "", "keshvar": keshvar["countrycode"]})
    return {"topoloji": topoloji, "eslah": eslah, "gereh": khoruji}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("repetita")
    p.add_argument("--khoruji", default=MASIR_VAGHEI)
    a = p.parse_args()
    shahrha = list(geonamescache.GeonamesCache(min_city_population=15000).get_cities().values())
    os.makedirs(a.khoruji, exist_ok=True)
    for topoloji in TOPOLOJIHA:
        dade = kar(topoloji, a.repetita, shahrha)
        with open(os.path.join(a.khoruji, topoloji + ".json"), "w", encoding="utf8") as f:
            json.dump(dade, f, ensure_ascii=False, indent=0)
        print(topoloji, "switches", len(dade["gereh"]), "corrected positions", len(dade["eslah"]), "without a city", sum(g["jamiat"] == 0 for g in dade["gereh"]), flush=True)


if __name__ == "__main__":
    main()
