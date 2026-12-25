from __future__ import annotations

import json
import os
import re
import sys

from jadval import AKHAR, NATAYEJ, RISHE, TOPOLOJIHA, adad, darsad, khandan, miangin, neveshtan, sar

ONVAN_TAGHIR = [("darmaraz", "10~\\% more exposed channels", "More exposed channels"),
                ("shekanande", "5~\\% more fragile channels", "More fragile channels"),
                ("ghadimi", "10~\\% of upgrades impossible", "Switches without an upgrade"),
                ("peyvand", "Lost link of a sensitive flow", "Lost link"),
                ("panjere", "Canceled maintenance window", "Canceled window"),
                ("hame", "All changes", "All changes")]


def kholase(nam):
    return json.load(open(os.path.join(NATAYEJ, f"kholase_{nam}.json")))


def bozorg(n):
    return f"{n:,}"


def siah(khaneha):
    return ["\\textbf{" + str(k) + "}" for k in khaneha]


def radif(khaneha):
    return " & ".join(str(k) for k in khaneha) + " \\\\"


def az(surat, makhraj):
    return f"{bozorg(surat)} of {bozorg(makhraj)}"


def jadval_bastarha(pushe):
    bastarha = [kholase(n) for n in ("shabihsaz", "bastar", "ipsec")]
    bikhatar = [int(re.search(r"^DRSynth: attack runs .*?benign runs (\d+)",
                              open(os.path.join(NATAYEJ, f"kholase_{n}.txt")).read(), re.M).group(1))
                for n in ("shabihsaz", "bastar", "ipsec")]
    kol = [b["kol"] for b in bastarha]
    ghat = [k["ghat_drsynth"] for k in kol]

    def jam(meghdarha):
        return [bozorg(m) for m in meghdarha] + [bozorg(sum(meghdarha))]

    def rahbord(nam):
        jofta = [b[nam] for b in bastarha]
        return [az(*j) for j in jofta] + [az(sum(j[0] for j in jofta), sum(j[1] for j in jofta))]

    radifha = [sar("Emulator", "Open vSwitch", "strongSwan", "All").replace("\\textbf{Emulator}", "& \\textbf{Emulator}", 1),
               radif(["Topologies"] + [k["shabake"] for k in kol] + [max(k["shabake"] for k in kol)]),
               radif(["Runs"] + jam([k["ejra"] for k in kol])),
               radif(["Flow outcomes"] + jam([k["natije"] for k in kol])),
               radif(["Not as modeled"] + jam([k["natije"] - k["hamkhan"] for k in kol])),
               "\\midrule", "\\multicolumn{5}{@{}l}{\\textbf{Attacks that exposed a committed flow}} \\\\"]
    radifha += [radif([nam] + rahbord(nam)) for nam in ("OPP", "DEPEND", "STATIC", "LINK")]
    radifha += [radif(siah(["DRSynth"] + rahbord("DRSynth"))), "\\midrule",
                "\\multicolumn{5}{@{}l}{\\textbf{Benign faults that disconnected a flow}} \\\\",
                radif(["PIN"] + rahbord("PIN")),
                radif(siah(["DRSynth"] + [az(g, b) for g, b in zip(ghat, bikhatar)] + [az(sum(ghat), sum(bikhatar))]))]
    neveshtan(pushe, "jadval_bastarha", "P{0.22\\columnwidth}ZZZZ", radifha, tamam=False)


def jadval_saghf(pushe):
    r = kholase("radeha")
    shodani = r["DRSynth"]["motabar"]
    radifha = [sar("Principle", "Valid plans", "Commitments kept, \\%")]
    for nam, onvan in (("tartib", "Any upgrade order and any paths, no pins"), ("peyvand", "Pins on data links only"),
                       ("hame", "Pins on every capable channel"), ("darvaze", "Staged gate with fully pinned paths"),
                       ("DRSynth", "DRSynth")):
        khaneha = [onvan, az(r[nam]["motabar"], shodani), darsad(r[nam]["joft"], r["lazem"])]
        radifha.append(radif(siah(khaneha) if nam == "DRSynth" else khaneha))
    neveshtan(pushe, "jadval_saghf", "YP{0.2\\columnwidth}P{0.22\\columnwidth}", radifha, tamam=False)


def jadval_tartib(pushe):
    p, v = kholase("panjere")["pishfarz"], kholase("panjere")["vaghei"]
    radifha = [sar("Order", f"Default rules, {p['panjere']} windows", f"Public data, {v['panjere']} windows")]
    for onvan, gereftan in (("New paths before the upgrades", lambda d: d["masir_ghabl_artegha"]["panjere"]),
                            ("New paths before the pins", lambda d: d["masir_ghabl_pin"]["panjere"]),
                            ("Random order", lambda d: d["tasadofi"]["panjere"]),
                            ("Safe order without the window mode", lambda d: d["sade"]["panjere_naamn"])):
        radifha.append(radif([onvan, gereftan(p), gereftan(v)]))
    radifha.append(radif(siah(["Safe order with the window mode", p["jadid"]["panjere_naamn"], v["jadid"]["panjere_naamn"]])))
    neveshtan(pushe, "jadval_tartib", "YP{0.21\\columnwidth}P{0.21\\columnwidth}", radifha, tamam=False)


def jadval_edame(pushe):
    e, g = kholase("edame"), kholase("gozar")
    radifha = [sar("Change", "Cases", "Old plan fails", "Exposed at once", "New plan", "Repaired")]
    for nam, onvan, _ in ONVAN_TAGHIR:
        nashodani = g[nam]["mored"] - g[nam]["gozar"]["verified"]
        if nam == "hame":
            radifha.append("\\midrule")
        radifha.append(radif([onvan, g[nam]["mored"], e[nam]["mored"] - e[nam]["ghadim_salem"], g[nam]["shekaste_r1"],
                              g[nam]["gozar"]["verified"], az(g[nam]["gozar"]["tarmim"], nashodani) if nashodani else "--"]))
    neveshtan(pushe, "jadval_edame", "YP{0.085\\columnwidth}P{0.095\\columnwidth}P{0.125\\columnwidth}"
              "P{0.08\\columnwidth}P{0.155\\columnwidth}", radifha, tamam=False)


def jadval_talash(pushe):
    t = kholase("talash")["asli"]
    radifha = ["& \\multicolumn{5}{c}{\\textbf{No benign fault}} & \\multicolumn{4}{c}{\\textbf{One benign fault}} & \\textbf{Two paths} \\\\",
               "\\cmidrule(lr){2-6}\\cmidrule(lr){7-10}\\cmidrule(l){11-11}",
               sar("Strategy", "0", "1", "2", "3", "All", "0", "1", "2", "All", "or fewer")]
    for nam, onvan in [(n, n) for n in ("OPP", "DEPEND", "STATIC", "LINK", "PIN", "GATE", "GREEDY", "DRSynth")] + [
            ("DRSynth-MILP", "DRSynth, second engine")]:
        khaneha = [onvan]
        for khata, payan in (("0", 3), ("1", 2)):
            d = t[nam][khata]
            khaneha += [darsad(sum(v for k, v in d["shomar"].items() if int(k) <= x), d["kol"]) for x in range(payan + 1)]
            khaneha.append(darsad(sum(v for k, v in d["shomar"].items() if int(k) < 99), d["kol"]))
        d = t[nam]["nasb"]
        khaneha.append(darsad(sum(v for k, v in d["shomar"].items() if int(k) <= 2), d["kol"]))
        radifha.append(radif(khaneha))
    neveshtan(pushe, "jadval_talash", "P{0.17\\linewidth}" + "Z" * 10, radifha)


def jadval_motenaseb(pushe):
    r = khandan("motenaseb_dogane")
    radifha = [sar("Network", "Flows", "Sensitive", "Verified", "Infeasible", "Devices", "$|D^{*}|$", "Scenarios, $\\log_{10}$",
                   "Iterations", "Scenarios in $\\Sigma'$", "DRSynth, s", "Max., s", "QSMT, s")]
    for n in sorted({x["n"] for x in r}):
        q = [x for x in r if x["n"] == n and x["ravesh"] == "drsynth"]
        s = [x for x in r if x["n"] == n and x["ravesh"] != "drsynth"]
        qsmt = "--" if not s else "timeout" if any(x["vaziat"] == "timeout" for x in s) else adad(miangin(x["zaman_kol"] for x in s), 1)
        radifha.append(radif([f"BA-{n}", q[0]["jaryan"], q[0]["hassas"], sum(x["vaziat"] == "verified" for x in q),
                              sum(x["vaziat"] == "infeasible" for x in q), bozorg(q[0]["dastgah"]),
                              adad(miangin(x["hasteh"] for x in q), 0), adad(miangin(x["log10_senario"] for x in q), 0),
                              adad(miangin(x["tekrar"] for x in q), 1), adad(miangin(x["senario"] for x in q), 0),
                              adad(miangin(x["zaman_kol"] for x in q), 1), adad(max(x["zaman_kol"] for x in q), 1), qsmt]))
    neveshtan(pushe, "jadval_motenaseb", "l" + "Z" * 9 + ">{\\Centering\\arraybackslash}p{0.085\\linewidth}ZZ", radifha)


def jadval_vaghei(pushe):
    r = khandan("vaghei")
    radifha = ["& \\multicolumn{4}{c}{\\textbf{Attributes}} & & \\multicolumn{4}{c}{\\textbf{Exposed pairs, \\%}} & "
               "\\multicolumn{2}{c}{\\textbf{Correct plans}} & \\\\",
               "\\cmidrule(lr){2-5}\\cmidrule(lr){7-10}\\cmidrule(lr){11-12}",
               sar("Topology", "Links, \\%", "Control, \\%", "Fragile", "Legacy, \\%", "Feasible", "OPP", "DEPEND", "STATIC", "LINK",
                   "GATE", "GREEDY", "Mean time, s")]

    def dorost(x, nam):
        return x[nam]["r1"] == x[nam]["r2"] == x[nam]["dir"] == x[nam]["khata_digar"] == 0

    for topoloji in TOPOLOJIHA + ["All topologies"]:
        q = [x for x in r if topoloji in (x["topoloji"], "All topologies")]
        shodani = [x for x in q if x["drsynth"]["vaziat"] == "verified"]
        if topoloji == "All topologies":
            radifha.append("\\midrule")
        radifha.append(radif([topoloji, darsad(sum(x["darmaraz_peyvand"] for x in q), sum(x["L"] for x in q)),
                              darsad(sum(x["darmaraz_kontrol"] for x in q), sum(x["N"] for x in q)),
                              sum(x["shekanande"] for x in q), darsad(sum(x["ghadimi"] for x in q), sum(x["N"] for x in q)),
                              len(shodani)] +
                             [darsad(sum(x[n]["r1"] for x in q), sum(x[n]["motaahed"] for x in q))
                              for n in ("OPP", "DEPEND", "STATIC", "LINK")] +
                             [sum(dorost(x, n) for x in shodani) for n in ("GATE", "GREEDY")] +
                             [adad(miangin(x["drsynth"]["zaman"] for x in q))]))
    neveshtan(pushe, "jadval_vaghei", "l" + "Z" * 6 + ">{\\Centering\\arraybackslash}p{0.079\\linewidth}"
              ">{\\Centering\\arraybackslash}p{0.071\\linewidth}ZZ>{\\Centering\\arraybackslash}p{0.079\\linewidth}Z", radifha)


def jadval_panjere(pushe):
    r = [x for x in khandan("panjere") if x.get("amar")]
    radifha = ["& & & & \\multicolumn{4}{c}{\\textbf{Unsafe windows}} & \\textbf{Unsafe} & \\multicolumn{3}{c}{\\textbf{Restarts}} \\\\",
               "\\cmidrule(lr){5-8}\\cmidrule(lr){9-9}\\cmidrule(l){10-12}",
               sar("Topology", "Plans", "Windows", "With critical pins", "Default mode", "Window mode", "Paths before upgrades",
                   "Paths before pins", "random orders, \\%", "Switches", "With interruption, \\%", "Interrupted flows")]
    for topoloji in TOPOLOJIHA + ["All topologies"]:
        q = [x["amar"] for x in r if topoloji in (x["topoloji"], "All topologies")]

        def jam(*kelidha):
            hasel = 0
            for x in q:
                for k in kelidha:
                    x = x[k]
                hasel += x
            return hasel

        if topoloji == "All topologies":
            radifha.append("\\midrule")
        radifha.append(radif([topoloji, len(q), jam("panjere"), jam("jadid", "panjere_bohrani"), jam("sade", "panjere_naamn"),
                              jam("jadid", "panjere_naamn"), jam("masir_ghabl_artegha", "panjere"), jam("masir_ghabl_pin", "panjere"),
                              darsad(jam("tasadofi", "afsha"), jam("tasadofi", "tartib")), bozorg(jam("khamooshi", "svich")),
                              darsad(jam("khamooshi", "ba_ghat"), jam("khamooshi", "svich")), bozorg(jam("khamooshi", "ghat"))]))
    neveshtan(pushe, "jadval_panjere", "l" + "Z" * 11, radifha)


def jadval_gozar(pushe):
    r = khandan("gozar")
    radifha = ["& \\multicolumn{2}{c}{\\textbf{Exposed at once}} & & \\multicolumn{2}{c}{\\textbf{Repair}} & "
               "\\multicolumn{5}{c}{\\textbf{Transition}} & \\multicolumn{3}{c}{\\textbf{Time, s}} \\\\",
               "\\cmidrule(lr){2-3}\\cmidrule(lr){5-6}\\cmidrule(lr){7-11}\\cmidrule(l){12-14}",
               sar("Change", "Cases", "Flows", "Infea\\-sible", "Relaxed pairs", "With\\-drawn", "Critical new pins",
                   "Critical with\\-drawn pins", "Paths first", "With\\-draw first", "States", "Mean", "Max.", "Max. repair")]
    for nam, _, onvan in ONVAN_TAGHIR:
        q = [t for x in r for n, t in x.get("taghirha", {}).items() if t and nam in (n, "hame")]
        g = [t["gozar"] for t in q]
        a = [x["amar"] for x in g if x.get("amar")]
        m = [x["tarmim"] for x in g if x.get("tarmim", {}).get("vaziat") == "verified"]
        zamanha = [x["zaman"] for x in g]
        if nam == "hame":
            radifha.append("\\midrule")
        radifha.append(radif([onvan, sum(t["shekaste_r1"] > 0 for t in q), sum(t["shekaste_r1"] for t in q),
                              sum(x["vaziat"] == "infeasible" for x in g),
                              az(sum(x["rahi"] for x in m), sum(x["lazem"] for x in m)), sum(x["pas"] for x in m),
                              az(sum(x["afzoode_bohrani"] for x in a), sum(x["afzoode"] for x in a)),
                              az(sum(x["bardashte_bohrani"] for x in a), sum(x["bardashte"] for x in a)),
                              sum(x["masir_aval"] > 0 for x in a), sum(x["bardasht_aval"] > 0 for x in a),
                              bozorg(sum(x["miani"] for x in a)), adad(miangin(zamanha)), adad(max(zamanha), 1),
                              adad(max(x["zaman"] for x in m), 1) if m else "--"]))
    neveshtan(pushe, "jadval_gozar", "P{0.125\\linewidth}ZZZ>{\\Centering\\arraybackslash}p{0.085\\linewidth}Z"
              ">{\\Centering\\arraybackslash}p{0.066\\linewidth}" + "Z" * 7, radifha)


if __name__ == "__main__":
    pushe = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RISHE, "jadvalha")
    os.makedirs(pushe, exist_ok=True)
    for sakht in (jadval_bastarha, jadval_saghf, jadval_tartib, jadval_edame, jadval_talash, jadval_motenaseb, jadval_vaghei,
                  jadval_panjere, jadval_gozar):
        sakht(pushe)
    print("ok")
