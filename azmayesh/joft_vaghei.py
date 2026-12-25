from __future__ import annotations

import json
import os
import sys

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)
sys.path.insert(0, RISHE)

import networkx as nx

from drsynth.shabake import VAGHEI, nemune_vaghei
from ejra_vaghei import NAMHA, NATAYEJ
from payeh_istaa import TOPOLOJIHA


def svich_joft(graf, mabda, maghsad):
    jahatdar = nx.DiGraph()
    for a, b in graf.edges():
        jahatdar.add_edge(a, b, capacity=1, weight=1)
        jahatdar.add_edge(b, a, capacity=1, weight=1)
    jahatdar.nodes[mabda]["demand"] = -2
    jahatdar.nodes[maghsad]["demand"] = 2
    jaryan = nx.min_cost_flow(jahatdar)
    return len({mabda, maghsad} | {x for a in jaryan for b, v in jaryan[a].items() if v for x in (a, b)})


def main():
    natije = {}
    for zarib, nam in sorted(NAMHA.items()):
        andazeha = []
        for topoloji in TOPOLOJIHA:
            for bazr in range(1, 11):
                nemune = nemune_vaghei(topoloji, bazr=bazr, nesbat_ghadimi=round(zarib * VAGHEI["nesbat_ghadimi"], 6))
                graf = nemune.etelaat["graf"]
                salem = graf.subgraph([v for v in graf if v not in nemune.ghadimi])
                andazeha += [svich_joft(salem, f.mabda, f.maghsad) for f in nemune.hassasha]
        natije[nam] = {"hassas": len(andazeha), "miangin": sum(andazeha) / len(andazeha), "bishine": max(andazeha)}
    khat = [f"{nam}: {x['hassas']} sensitive flows, switches on the shortest pair of link-disjoint paths without legacy devices: "
            f"mean {x['miangin']:.1f}, largest {x['bishine']}" for nam, x in natije.items()]
    with open(os.path.join(NATAYEJ, "kholase_joft_vaghei.txt"), "w") as f:
        f.write("\n".join(khat) + "\n")
    with open(os.path.join(NATAYEJ, "kholase_joft_vaghei.json"), "w") as f:
        json.dump(natije, f, indent=1)
    print("\n".join(khat))


if __name__ == "__main__":
    main()
