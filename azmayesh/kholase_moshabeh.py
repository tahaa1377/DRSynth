from __future__ import annotations

import json
import os
import sys
from collections import defaultdict

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)

from kholase_gostarde import bootstrap as bootstrap_payeh

NATAYEJ = os.path.join(RISHE, "natayej")
ZAKHIREHA = ("OPP", "LINK", "PIN", "GREEDY")
JADIDHA = ("DEPEND", "GATE")


def khandan(nam):
    return [json.loads(l) for l in open(os.path.join(NATAYEJ, nam))]


def darsad(a, b):
    return 100.0 * a / b if b else 0.0


def bootstrap(goruh, soorat, makhraj):
    return bootstrap_payeh([{"topoloji": r["topoloji"], "joft_taahod": makhraj(r), "x": {"r1": soorat(r)}} for r in goruh], "x")


def dorost(r, nam):
    s = r[nam]
    return s["r1"] == 0 and s["r2"] == 0 and s["khata_mohlat"] == 0 and s["khata_digar"] == 0


def main():
    khat = []

    def p(*x):
        khat.append(" ".join(str(y) for y in x))

    asli = {(r["topoloji"], r["bazr"]): r for r in khandan("asli.jsonl")}
    istaa = {(r["topoloji"], r["bazr"]): r for r in khandan("payeh_istaa.jsonl")}
    g = khandan("payeh_moshabeh.jsonl")
    barabar = sum(1 for r in g if all(r[n] == [asli[(r["topoloji"], r["bazr"])][n]["r1"], asli[(r["topoloji"], r["bazr"])][n]["r2"]]
                                      for n in ZAKHIREHA)
                  and r["STATIC"] == [istaa[(r["topoloji"], r["bazr"])]["STATIC"]["r1"], istaa[(r["topoloji"], r["bazr"])]["STATIC"]["r2"]])
    p("== Main experiment, 48 instances")
    p("stored results of OPP, LINK, PIN, GREEDY and STATIC reproduced exactly:", barabar, "of", len(g))
    p("SMT verifier agrees on every instance:", all(r[n]["tavafogh"] for r in g for n in JADIDHA),
      "| constraint violations other than deadlines:", sum(r[n]["khata_digar"] for r in g for n in JADIDHA),
      "| deadline violations of DEPEND:", sum(r["DEPEND"]["khata_mohlat"] for r in g))
    for vaziat in ("verified", "infeasible"):
        gg = [r for r in g if asli[(r["topoloji"], r["bazr"])]["drsynth"]["vaziat"] == vaziat]
        lazem, kol = sum(r["joft_lazem"] for r in gg), sum(r["joft_kol"] for r in gg)
        for n in JADIDHA:
            motaahed = sum(r[n]["motaahed"] for r in gg)
            r1, r2, dir_ = (sum(r[n][k] for r in gg) for k in ("r1", "r2", "dir"))
            p(f"{vaziat}, {n}: n {len(gg)} | exposure {r1} of {motaahed} committed = {darsad(r1, motaahed):.1f} % | "
              f"outage {r2} of {kol} = {darsad(r2, kol):.1f} % | missed {dir_} of {lazem} required = {darsad(dir_, lazem):.1f} % | "
              f"correct {sum(dorost(r, n) for r in gg)} of {len(gg)}")
    bordar, r1 = defaultdict(int), sum(r["DEPEND"]["r1"] for r in g)
    for r in g:
        for k, v in r["DEPEND"]["bordar"].items():
            bordar[k] += v
    p("vectors of the exposed pairs of DEPEND, all 48 instances:", {k: f"{v} of {r1} = {darsad(v, r1):.1f} %" for k, v in bordar.items()})

    zakhire = {(r["topoloji"], r["bazr"]): r for r in khandan("bazrha_gostarde.jsonl") if r.get("model", "pishfarz") == "pishfarz"}
    istaa_g = {(r["topoloji"], r["bazr"]): r for r in khandan("payeh_istaa_gostarde.jsonl")}
    g = khandan("payeh_moshabeh_gostarde.jsonl")
    p("== Extended benchmark, 160 instances")
    barabar = sum(1 for r in g if all(r[n] == [zakhire[(r["topoloji"], r["bazr"])][n]["r1"], zakhire[(r["topoloji"], r["bazr"])][n]["r2"]]
                                      for n in ZAKHIREHA)
                  and r["STATIC"] == [istaa_g[(r["topoloji"], r["bazr"])]["STATIC"]["r1"], istaa_g[(r["topoloji"], r["bazr"])]["STATIC"]["r2"]])
    p("stored results of OPP, LINK, PIN, GREEDY and STATIC reproduced exactly:", barabar, "of", len(g),
      "| SMT verifier agrees on every instance:", all(r[n]["tavafogh"] for r in g for n in JADIDHA),
      "| constraint violations other than deadlines:", sum(r[n]["khata_digar"] for r in g for n in JADIDHA))
    shodani = [r for r in g if zakhire[(r["topoloji"], r["bazr"])]["drsynth"]["vaziat"] == "verified"]
    kol = sum(r["joft_kol"] for r in g)
    lazem = sum(r["joft_lazem"] for r in g)
    p(f"feasible {len(shodani)}, infeasible {len(g) - len(shodani)}, required pairs {lazem}, all pairs {kol}")

    def jam(goruh, n, k):
        return sum(r[n][k] if isinstance(r[n], dict) else r[n]["r1r2".index(k) // 2] for r in goruh)

    jadval = {}
    for n in ("OPP", "STATIC", "DEPEND", "LINK", "PIN", "GATE", "GREEDY"):
        r1, r2 = jam(g, n, "r1"), jam(g, n, "r2")
        jadid = n in JADIDHA
        makhraj = (lambda r, n=n: r[n]["motaahed"]) if jadid else (lambda r: r["joft_lazem"])
        motaahed = sum(makhraj(r) for r in g)
        payin, bala = bootstrap(g, (lambda r, n=n: r[n]["r1"] if isinstance(r[n], dict) else r[n][0]), makhraj)
        payin2, bala2 = bootstrap(g, (lambda r, n=n: r[n]["r2"] if isinstance(r[n], dict) else r[n][1]), lambda r: r["joft_kol"])
        if jadid:
            d = sum(1 for r in shodani if dorost(r, n))
            dir_ = sum(r[n]["dir"] for r in g)
            dir_sh = sum(r[n]["dir"] for r in shodani)
            lz = sum(r["joft_lazem"] for r in shodani)
            edame = (f" | missed {dir_} of {lazem} = {darsad(dir_, lazem):.1f} % {[round(x, 1) for x in bootstrap(g, lambda r, n=n: r[n]['dir'], lambda r: r['joft_lazem'])]}"
                     f", feasible {dir_sh} of {lz} = {darsad(dir_sh, lz):.1f} %")
        else:
            d = sum(1 for r in shodani if r[n] == [0, 0])
            edame = ""
        r2_sh = jam(shodani, n, "r2")
        p(f"{n}: exposure {r1} of {motaahed} = {darsad(r1, motaahed):.1f} % [{payin:.1f}, {bala:.1f}] | outage {r2} of {kol} = "
          f"{darsad(r2, kol):.2f} % [{payin2:.2f}, {bala2:.2f}], feasible {darsad(r2_sh, sum(r['joft_kol'] for r in shodani)):.2f} %{edame} | "
          f"correct {d} of {len(shodani)}")
        jadval[n] = {"afsha": darsad(r1, motaahed), "ghat": darsad(r2, kol), "dir": darsad(dir_, lazem) if jadid else 0.0, "dorost": d}
    hameh = [r for r in shodani if any(r[n] == [0, 0] for n in ("OPP", "STATIC", "LINK", "PIN", "GREEDY")) or any(dorost(r, n) for n in JADIDHA)]
    p(f"portfolio of all seven strategies with an audit: solves {len(hameh)} of {len(shodani)} feasible and 0 of {len(g) - len(shodani)} infeasible instances")
    baghi = sorted((r["topoloji"], r["bazr"]) for r in shodani if r not in hameh)
    p("feasible instances that no strategy solves:", len(baghi), baghi)
    p("GREEDY correct but GATE not:", sum(1 for r in shodani if r["GREEDY"] == [0, 0] and not dorost(r, "GATE")),
      "| GATE correct but GREEDY not:", sum(1 for r in shodani if r["GREEDY"] != [0, 0] and dorost(r, "GATE")))
    jadval["DRSynth"] = {"afsha": 0.0, "ghat": 0.0, "dir": 0.0, "dorost": len(shodani)}
    jadval["sabad"] = {"dorost": len(hameh)}
    jadval["shodani"], jadval["nashodani"] = len(shodani), len(g) - len(shodani)
    with open(os.path.join(NATAYEJ, "kholase_moshabeh.json"), "w") as f:
        json.dump(jadval, f, indent=1)
    with open(os.path.join(NATAYEJ, "kholase_moshabeh.txt"), "w") as f:
        f.write("\n".join(khat) + "\n")
    print("\n".join(khat))


if __name__ == "__main__":
    main()
