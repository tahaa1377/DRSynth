from __future__ import annotations

import json
import math
import os
import random
import sys
from collections import defaultdict

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)

NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]
MODELHA = ["pishfarz", "darmaraz_tasadofi", "jaryan_daraje", "ghadimi_khoshe", "hame"]


def khandan(nam):
    return [json.loads(l) for l in open(os.path.join(NATAYEJ, nam))]


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return 100 * (c - h) / d, 100 * (c + h) / d


def jam(g, nam, kelid="r1", makhraj="joft_taahod"):
    return 100 * sum(r[nam][kelid] for r in g) / sum(r[makhraj] for r in g)


def bootstrap(g, nam, tedad=4000, bazr=1):
    tasadofi = random.Random(bazr)
    goroohha = defaultdict(list)
    for r in g:
        goroohha[r["topoloji"]].append(r)
    nam_ha = sorted(goroohha)
    meghdar = []
    for _ in range(tedad):
        nemune = [x for t in (tasadofi.choice(nam_ha) for _ in nam_ha) for x in goroohha[t]]
        meghdar.append(jam(nemune, nam))
    meghdar.sort()
    return meghdar[int(0.025 * tedad)], meghdar[int(0.975 * tedad)]


def bootstrap_shodani(g, tedad=4000, bazr=1):
    tasadofi = random.Random(bazr)
    goroohha = defaultdict(list)
    for r in g:
        goroohha[r["topoloji"]].append(r)
    nam_ha = sorted(goroohha)
    meghdar = []
    for _ in range(tedad):
        nemune = [x for t in (tasadofi.choice(nam_ha) for _ in nam_ha) for x in goroohha[t]]
        meghdar.append(100 * sum(shodani(x) for x in nemune) / len(nemune))
    meghdar.sort()
    return meghdar[int(0.025 * tedad)], meghdar[int(0.975 * tedad)]


def dorost(r, nam):
    return r[nam]["r1"] == 0 and r[nam]["r2"] == 0 and r[nam]["khata_ghid"] == 0


def shodani(r):
    return r["drsynth"]["vaziat"] == "verified"


def motore_dovom():
    r = khandan("sahih_asli.jsonl")
    print("motore dovom, 48 nemune")
    print("  hamkhan ba Z3:", sum(x["vaziat"] == x["vaziat_z3"] for x in r), "az", len(r))
    print("  verified:", sum(x["vaziat"] == "verified" for x in r))
    print("  momayezi mosbat:", sum(1 for x in r if x["vaziat"] == "verified"
                                    and (x["momayez_r1"] or x["momayez_r2"] or x["khata_ghid"])))
    print(f"  zaman: {min(x['zaman'] for x in r):.2f} ta {max(x['zaman'] for x in r):.2f} s")
    e = khandan("sahih_etebar.jsonl")
    print("motore dovom, 50 nemune kuchak")
    print("  hamkhan:", sum(x["vaziat_sarih"] == x["vaziat_halghe"] == x["vaziat_z3"] for x in e),
          "barresi kamel:", sum(x["barresi_kamel"] for x in e),
          "verified:", sum(x["vaziat_halghe"] == "verified" for x in e))


def bazrha():
    g = [r for r in khandan("bazrha_gostarde.jsonl") if r["model"] == "pishfarz"]
    v = [r for r in g if shodani(r)]
    i = [r for r in g if not shodani(r)]
    print("bazrha, nemune:", len(g), "khata:", sum("khata" in r for r in g))
    print("  shodani:", len(v), "nashodani:", len(i), "wilson %.1f %.1f" % wilson(len(v), len(g)),
          "khooshe %.1f %.1f" % bootstrap_shodani(g))
    asli = khandan("asli.jsonl")
    print("  asli, 48 nemune: shodani", sum(shodani(r) for r in asli), "khooshe %.1f %.1f" % bootstrap_shodani(asli))
    print("  momayezi mosbat:", sum(1 for r in v if r["drsynth"]["momayez_r1"] or r["drsynth"]["momayez_r2"]
                                    or r["drsynth"]["khata_ghid"]))
    for nam in ("OPP", "LINK", "PIN", "GREEDY"):
        payin, bala = bootstrap(g, nam)
        tak = sorted(100 * r[nam]["r1"] / r["joft_taahod"] for r in g)
        print(f"  {nam}: kol {jam(g, nam):.1f} [{payin:.1f}, {bala:.1f}] shodani {jam(v, nam):.1f} "
              f"nashodani {jam(i, nam):.1f} | tak min {tak[0]:.1f} miane {tak[len(tak) // 2]:.1f} "
              f"sad {sum(1 for x in tak if x >= 99.999)} | ghat shodani {jam(v, nam, 'r2', 'joft_kol'):.2f} "
              f"| dorost shodani {sum(dorost(r, nam) for r in v)} az {len(v)}")
    for lab, gg in (("bazr 1 ta 3", [r for r in g if r["bazr"] <= 3]), ("bazr 4 ta 10", [r for r in g if r["bazr"] > 3])):
        print(f"  {lab}: OPP {jam(gg, 'OPP'):.1f}")
    print("  har topoloji: OPP jam, shodani az 10")
    for t in TOPOLOJIHA:
        gt = [r for r in g if r["topoloji"] == t]
        print(f"    {t}: {jam(gt, 'OPP'):.1f} {sum(shodani(r) for r in gt)}")


def modelha():
    import networkx as nx
    from drsynth.madel import KONTROLER
    from drsynth.shabake import nemune_zoo
    hame = [r for r in khandan("bazrha_gostarde.jsonl") if r["bazr"] <= 5] + khandan("modelha.jsonl")
    goroohha = defaultdict(list)
    for r in hame:
        goroohha[r["model"]].append(r)
    pishfarz = {(r["topoloji"], r["bazr"]): shodani(r) for r in goroohha["pishfarz"]}
    tanzim = {"pishfarz": {}, "darmaraz_tasadofi": {"model_darmaraz": "tasadofi"},
              "jaryan_daraje": {"model_jaryan": "daraje"}, "ghadimi_khoshe": {"model_ghadimi": "khoshe"},
              "hame": {"model_darmaraz": "tasadofi", "model_jaryan": "daraje", "model_ghadimi": "khoshe"}}
    for m in MODELHA:
        g = goroohha[m]
        v = [r for r in g if shodani(r)]
        payin, bala = bootstrap(g, "OPP")
        lpayin, lbala = bootstrap(g, "LINK")
        taghir = sum(1 for r in g if shodani(r) != pishfarz[(r["topoloji"], r["bazr"])])
        print(f"{m}: nemune {len(g)} shodani {len(v)} | OPP {jam(g, 'OPP'):.1f} [{payin:.1f}, {bala:.1f}] "
              f"LINK {jam(g, 'LINK'):.1f} [{lpayin:.1f}, {lbala:.1f}] | GREEDY dorost {sum(dorost(r, 'GREEDY') for r in v)} "
              f"az {len(v)} | taghir hokm {taghir} | momayezi mosbat "
              f"{sum(1 for r in v if r['drsynth']['momayez_r1'] or r['drsynth']['momayez_r2'] or r['drsynth']['khata_ghid'])}")
        if m in ("pishfarz", "darmaraz_tasadofi", "jaryan_daraje"):
            kol = darmaraz = 0
            etesal = []
            for t in TOPOLOJIHA:
                for b in range(1, 6):
                    nemune = nemune_zoo(t, bazr=b, **tanzim[m])
                    tedad = len(nemune.peyvandha)
                    G = nx.Graph()
                    G.add_edges_from(nemune.peyvandha)
                    for f in nemune.jaryanha:
                        if not f.hassas:
                            continue
                        etesal.append(nx.edge_connectivity(G, f.mabda, f.maghsad))
                        for p in f.masirha:
                            for l in p:
                                if nemune.tozi_kelid[l] == KONTROLER:
                                    a, c = nemune.peyvandha[l]
                                    kol += 1
                                    darmaraz += (tedad + a in nemune.darmaraz or tedad + c in nemune.darmaraz)
            print(f"    peyvand kontroler ba kanal darmaraz roye masirha {100 * darmaraz / kol:.1f} %, "
                  f"etesal miangin {sum(etesal) / len(etesal):.2f}")


if __name__ == "__main__":
    motore_dovom()
    bazrha()
    modelha()
