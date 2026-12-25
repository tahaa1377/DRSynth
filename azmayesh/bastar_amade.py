from __future__ import annotations

import json
import os
import sys

import networkx as nx

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)
sys.path.insert(0, INJA)

from drsynth.shabake import MASIR_VAGHEI, bargozari_zoo, fasele_kontrol, kilometr

NATAYEJ = os.path.join(RISHE, "natayej")
SORAT_FIBR = 200000.0
BASTAR = ("Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada", "Surfnet")


def jaygah(G, tedad):
    nazdiki = nx.closeness_centrality(G)
    fasele = dict(nx.all_pairs_shortest_path_length(G))
    mahalha = [max(sorted(G), key=lambda v: (nazdiki[v], -v))]
    while len(mahalha) < tedad:
        mahalha.append(max(sorted(G), key=lambda v: (min(fasele[v][s] for s in mahalha), -v)))
    return mahalha


def main():
    pooshe = os.path.join(NATAYEJ, "bastar_vorudi")
    os.makedirs(pooshe, exist_ok=True)
    for topoloji in BASTAR:
        dade = json.load(open(os.path.join(NATAYEJ, "shabihsaz_vorudi", topoloji + ".json")))
        G, _, _ = bargozari_zoo(topoloji)
        gereh = json.load(open(os.path.join(MASIR_VAGHEI, topoloji + ".json"), encoding="utf8"))["gereh"]
        mokhtasat = {i: (g["lon"], g["lat"]) for i, g in enumerate(gereh)}
        n = dade["tedad_svich"]
        mahalha = jaygah(G, dade["tedad_kontroler"])
        gam = [nx.single_source_shortest_path_length(G, v) for v in mahalha]
        assert dade["kontroler_svich"] == [n + min(range(len(mahalha)), key=lambda j: (gam[j][s], j)) for s in range(n)]
        dur = [fasele_kontrol(G, mokhtasat, v)[0] for v in mahalha]
        kilo = [kilometr(mokhtasat[a], mokhtasat[b]) for a, b in dade["peyvandha"]]
        kilo += [dur[dade["kontroler_svich"][s] - n][s] for s in range(n)]
        with open(os.path.join(pooshe, topoloji + ".json"), "w") as f:
            json.dump({"topoloji": topoloji, "kilometr": [round(q, 1) for q in kilo], "takhir": [round(q / SORAT_FIBR, 6) for q in kilo]}, f)
        print(topoloji, "switches", n, "one-way delay in ms: links up to", round(1000 * max(kilo[:-n]) / SORAT_FIBR, 1),
              "control channels up to", round(1000 * max(kilo[-n:]) / SORAT_FIBR, 1))


if __name__ == "__main__":
    main()
