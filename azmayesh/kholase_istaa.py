from __future__ import annotations

import json
import os
import statistics
import sys
from collections import defaultdict

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)

from kholase_gostarde import bootstrap

NATAYEJ = os.path.join(RISHE, "natayej")
PAYEHA = ("OPP", "LINK", "PIN", "GREEDY")


def khandan(nam):
    return [json.loads(l) for l in open(os.path.join(NATAYEJ, nam))]


def darsad(a, b):
    return 100.0 * a / b if b else 0.0


def main():
    khat = []

    def p(*x):
        khat.append(" ".join(str(y) for y in x))

    asli = {(r["topoloji"], r["bazr"]): r for r in khandan("asli.jsonl")}
    istaa = khandan("payeh_istaa.jsonl")
    p("== Main experiment, 48 instances")
    barabar = [r for r in istaa if all(r[n] == [asli[(r["topoloji"], r["bazr"])][n]["r1"],
                                                 asli[(r["topoloji"], r["bazr"])][n]["r2"]] for n in PAYEHA)]
    barabar_r1 = [r for r in istaa if all(r[n][0] == asli[(r["topoloji"], r["bazr"])][n]["r1"] for n in PAYEHA)]
    p("stored baselines reproduced exactly:", len(barabar), "of", len(istaa),
      "| exposures reproduced:", len(barabar_r1), "of", len(istaa),
      "| differing:", sorted({(r["topoloji"], r["bazr"]) for r in istaa} - {(r["topoloji"], r["bazr"]) for r in barabar}))
    p("SMT verifier agrees on every instance:", all(r["STATIC"]["tavafogh"] for r in istaa),
      "| constraint violations:", sum(r["STATIC"]["khata_ghid"] for r in istaa))
    for vaziat in ("verified", "infeasible"):
        g = [r for r in istaa if asli[(r["topoloji"], r["bazr"])]["drsynth"]["vaziat"] == vaziat]
        taahod = sum(r["joft_taahod"] for r in g)
        kol = sum(r["joft_kol"] for r in g)
        r1 = sum(r["STATIC"]["r1"] for r in g)
        r2 = sum(r["STATIC"]["r2"] for r in g)
        dorost = sum(1 for r in g if r["STATIC"]["r1"] == 0 and r["STATIC"]["r2"] == 0 and r["STATIC"]["khata_ghid"] == 0)
        p(f"{vaziat}: n {len(g)} | exposure {r1} of {taahod} = {darsad(r1, taahod):.1f} % | "
          f"outage {r2} of {kol} = {darsad(r2, kol):.1f} % | correct {dorost} of {len(g)}")
        for n in ("OPP", "PIN"):
            a = sum(asli[(r["topoloji"], r["bazr"])][n]["r1"] for r in g)
            b = sum(asli[(r["topoloji"], r["bazr"])][n]["r2"] for r in g)
            p(f"   stored {n}: exposure {darsad(a, taahod):.1f} %, outage {darsad(b, kol):.1f} %")
    r1 = sum(r["STATIC"]["r1"] for r in istaa)
    taahod = sum(r["joft_taahod"] for r in istaa)
    p(f"all 48: exposure {r1} of {taahod} = {darsad(r1, taahod):.1f} %")
    bordar = defaultdict(int)
    for r in istaa:
        for k, v in r["STATIC"]["bordar"].items():
            bordar[k] += v
    p("vectors of the exposed pairs, all 48 instances:",
      {k: f"{v} = {darsad(v, r1):.1f} %" for k, v in bordar.items()})
    tak = sorted(darsad(r["STATIC"]["r1"], r["joft_taahod"]) for r in istaa)
    p(f"single instances: min {tak[0]:.1f} %, median {statistics.median(tak):.1f} %, max {tak[-1]:.1f} %, "
      f"fully exposed {sum(1 for x in tak if x == 100.0)} of {len(tak)}")
    sabet = sum(1 for r in istaa if r["STATIC"]["r2"] == asli[(r["topoloji"], r["bazr"])]["PIN"]["r2"])
    p("instances on which STATIC and PIN disconnect the same number of pairs:", sabet, "of", len(istaa))

    if os.path.exists(os.path.join(NATAYEJ, "payeh_istaa_hash.jsonl")):
        p("== Garr201201, seeds 1 to 3, hash seeds 0 to 12")
        h = khandan("payeh_istaa_hash.jsonl")
        for bazr in (1, 2, 3):
            g = [r for r in h if r["bazr"] == bazr]
            p(f"seed {bazr}: STATIC r1 values {sorted({r['STATIC']['r1'] for r in g})}, "
              f"r2 values {sorted({r['STATIC']['r2'] for r in g})}, runs {len(g)}, "
              f"stored exposures of the four baselines reproduced in "
              f"{sum(1 for r in g if all(r[n][0] == asli[('Garr201201', bazr)][n]['r1'] for n in PAYEHA))} runs")

    if os.path.exists(os.path.join(NATAYEJ, "payeh_istaa_gostarde.jsonl")):
        p("== Extended benchmark, 160 instances")
        zakhire = {(r["topoloji"], r["bazr"]): r for r in khandan("bazrha_gostarde.jsonl")
                   if r.get("model", "pishfarz") == "pishfarz"}
        g = khandan("payeh_istaa_gostarde.jsonl")
        barabar = sum(1 for r in g if all(r[n] == [zakhire[(r["topoloji"], r["bazr"])][n]["r1"],
                                                   zakhire[(r["topoloji"], r["bazr"])][n]["r2"]] for n in PAYEHA))
        p("stored baselines reproduced exactly:", barabar, "of", len(g),
          "| SMT verifier agrees on every instance:", all(r["STATIC"]["tavafogh"] for r in g),
          "| constraint violations:", sum(r["STATIC"]["khata_ghid"] for r in g))
        r1 = sum(r["STATIC"]["r1"] for r in g)
        taahod = sum(r["joft_taahod"] for r in g)
        payin, bala = bootstrap(g, "STATIC")
        p(f"exposure {r1} of {taahod} = {darsad(r1, taahod):.1f} % [{payin:.1f}, {bala:.1f}]")
        for vaziat in ("verified", "infeasible"):
            gg = [r for r in g if zakhire[(r["topoloji"], r["bazr"])]["drsynth"]["vaziat"] == vaziat]
            a = sum(r["STATIC"]["r1"] for r in gg)
            b = sum(r["joft_taahod"] for r in gg)
            o = sum(r["STATIC"]["r2"] for r in gg)
            k = sum(r["joft_kol"] for r in gg)
            dorost = sum(1 for r in gg if r["STATIC"]["r1"] == 0 and r["STATIC"]["r2"] == 0 and r["STATIC"]["khata_ghid"] == 0)
            p(f"  {vaziat}: n {len(gg)} exposure {darsad(a, b):.1f} % outage {darsad(o, k):.1f} % correct {dorost}")
        tak = sorted(darsad(r["STATIC"]["r1"], r["joft_taahod"]) for r in g)
        p(f"single instances: min {tak[0]:.1f} %, median {statistics.median(tak):.1f} %, "
          f"fully exposed {sum(1 for x in tak if x == 100.0)} of {len(tak)}")
        har = defaultdict(lambda: [0, 0])
        for r in g:
            har[r["topoloji"]][0] += r["STATIC"]["r1"]
            har[r["topoloji"]][1] += r["joft_taahod"]
        per = sorted((darsad(a, b), t) for t, (a, b) in har.items())
        p("per topology: lowest", f"{per[0][1]} {per[0][0]:.1f} %", "highest", f"{per[-1][1]} {per[-1][0]:.1f} %")
        p("per topology:", ", ".join(f"{t} {x:.1f}" for x, t in sorted(per, key=lambda z: z[1])))

    with open(os.path.join(NATAYEJ, "kholase_istaa.txt"), "w") as f:
        f.write("\n".join(khat) + "\n")
    print("\n".join(khat))


if __name__ == "__main__":
    main()
