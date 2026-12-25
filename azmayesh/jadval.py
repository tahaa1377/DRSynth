from __future__ import annotations

import json
import os
import statistics
import sys

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]
PAYEHA = ["OPP", "LINK", "PIN", "GREEDY"]
GUNEHA = [("rastigar_smt", "SMT verifier in the loop"), ("bedune_gozinesh", "No scenario filtering"),
          ("bedune_anbashte", "No cumulative budget"), ("bedune_tamim", "No phase generalization"),
          ("daste_3", "Batch of three"), ("bedune_haras", "No relevance pruning"),
          ("motor_smt", "SMT engine for synthesis"), ("shahed_bishine", "Maximal witnesses")]
GUNE_MOKAMEL = ("rastigar_smt_bedune_tamim", "SMT verifier, no generalization", "rastigar_smt")
AKHAR = ">{\\Centering\\arraybackslash}p{0.08\\linewidth}"


def khandan(nam):
    masir = os.path.join(NATAYEJ, nam + ".jsonl")
    if not os.path.exists(masir):
        return []
    return [json.loads(khat) for khat in open(masir) if khat.strip()]


def miangin(meghdarha):
    meghdarha = list(meghdarha)
    return sum(meghdarha) / len(meghdarha) if meghdarha else 0.0


def adad(x, raghm=2):
    return f"{x:.{raghm}f}"


def darsad(surat, makhraj, raghm=1):
    return f"{100.0 * surat / makhraj:.{raghm}f}" if makhraj else "0.0"


def neveshtan(pushe, nam, sotunha, radifha, tamam=True):
    arz = "\\linewidth" if tamam else "\\columnwidth"
    khatha = [f"\\begin{{tabularx}}{{{arz}}}{{@{{}}{sotunha}@{{}}}}", "\\toprule"]
    khatha += radifha
    khatha += ["\\bottomrule", "\\end{tabularx}"]
    with open(os.path.join(pushe, nam + ".tex"), "w") as parvande:
        parvande.write("\n".join(khatha) + "\n")


def sar(*onvanha):
    return " & ".join(f"\\textbf{{{o}}}" for o in onvanha) + " \\\\\n\\midrule"


def jadval_topoloji(pushe, asli):
    radifha = [sar("Topology", "Switches", "Links", "Controllers", "Exposed channels", "Fragile channels",
                   "\\ctrl{} links", "Across domains", "Scenarios, $\\log_{10}$")]
    for t in TOPOLOJIHA:
        gorooh = [r for r in asli if r["topoloji"] == t]
        a = gorooh[0]
        radifha.append(" & ".join([
            t, str(a["N"]), str(a["L"]), str(a["C"]), adad(miangin(r["darmaraz"] for r in gorooh), 0),
            adad(miangin(r["shekanande"] for r in gorooh), 0),
            adad(miangin(r["peyvand_kontroler"] for r in gorooh), 0),
            adad(miangin(r["peyvand_bein"] for r in gorooh), 1),
            adad(miangin(r["log10_senario"] for r in gorooh), 1)]) + " \\\\")
    neveshtan(pushe, "jadval_topoloji", "l" + "Z" * 8, radifha)


def jadval_natije(pushe, asli):
    radifha = [sar("Topology", "Verified", "Infeasible", "Mean time, s", "Max time, s", "Iterations",
                   "Scenarios in $\\Sigma'$", "Synthesis, \\%", "Encoding, \\%", "Verification, \\%",
                   "Diagnosis, \\%")]

    def satr(nam, gorooh):
        d = [r["drsynth"] for r in gorooh]
        kol = sum(x["zaman_kol"] for x in d)
        return " & ".join([
            nam, str(sum(x["vaziat"] == "verified" for x in d)), str(sum(x["vaziat"] == "infeasible" for x in d)),
            adad(miangin(x["zaman_kol"] for x in d)), adad(max(x["zaman_kol"] for x in d)),
            adad(miangin(x["tekrar"] for x in d), 1), adad(miangin(x["senario"] for x in d), 0),
            darsad(sum(x["zaman_sakht"] for x in d), kol), darsad(sum(x["zaman_ramz"] for x in d), kol),
            darsad(sum(x["zaman_rasti"] for x in d), kol), darsad(sum(x["zaman_tashkhis"] for x in d), kol)]) + " \\\\"

    for t in TOPOLOJIHA:
        radifha.append(satr(t, [r for r in asli if r["topoloji"] == t]))
    radifha.append("\\midrule")
    radifha.append(satr("All instances", asli))
    neveshtan(pushe, "jadval_natije", "l" + "Z" * 10, radifha)


def ba_istaa(asli, nam_file="payeh_istaa"):
    istaa = {(r["topoloji"], r["bazr"]): r["STATIC"] for r in khandan(nam_file)}
    if istaa:
        for r in asli:
            r["STATIC"] = istaa[(r["topoloji"], r["bazr"])]
    return asli


RAHBORDHA = ("OPP", "DEPEND", "STATIC", "LINK", "PIN", "GATE", "GREEDY")


def ba_moshabeh(radifha, nam_file):
    moshabeh = {(r["topoloji"], r["bazr"]): r for r in khandan(nam_file)}
    for r in radifha:
        for nam in ("DEPEND", "GATE"):
            r[nam] = moshabeh[(r["topoloji"], r["bazr"])][nam]
    return radifha


def tedad_motaahed(r, nam):
    return r[nam].get("motaahed", r["joft_taahod"])


def barname_dorost(r, nam):
    s = r[nam]
    return s["r1"] == 0 and s["r2"] == 0 and s.get("khata_ghid", 0) == 0 and s.get("khata_mohlat", 0) == 0 and s.get("khata_digar", 0) == 0


def jadval_paye(pushe, asli):
    shodani = [r for r in asli if r["drsynth"]["vaziat"] == "verified"]
    nashodani = [r for r in asli if r["drsynth"]["vaziat"] == "infeasible"]
    radifha = ["& \\multicolumn{4}{c}{\\textbf{" + str(len(shodani)) + " feasible instances}} & "
               "\\multicolumn{3}{c}{\\textbf{" + str(len(nashodani)) + " infeasible instances}} \\\\",
               "\\cmidrule(lr){2-5}\\cmidrule(l){6-8}",
               sar("Strategy", "Exposed in \\%", "Outage in \\%", "Missed in \\%", f"Correct of {len(shodani)}", "Exposed in \\%", "Outage in \\%",
                   "Missed in \\%")]
    for nam in RAHBORDHA + ("DRSynth",):
        khaneha = [nam]
        for gorooh, ba_dorost in ((shodani, True), (nashodani, False)):
            if nam == "DRSynth":
                khaneha += ["0.0", "0.0", "0.0", str(len(gorooh))] if ba_dorost else ["no plan"] * 3
                continue
            khaneha += [darsad(sum(r[nam]["r1"] for r in gorooh), sum(tedad_motaahed(r, nam) for r in gorooh)),
                        darsad(sum(r[nam]["r2"] for r in gorooh), sum(r["joft_kol"] for r in gorooh)),
                        darsad(sum(r[nam].get("dir", 0) for r in gorooh), sum(r["joft_taahod"] for r in gorooh))]
            if ba_dorost:
                khaneha.append(str(sum(barname_dorost(r, nam) for r in gorooh)))
        if nam == "DRSynth":
            khaneha = [k if k == "no plan" else "\\textbf{" + k + "}" for k in khaneha]
        radifha.append(" & ".join(khaneha) + " \\\\")
    pahn, barik = ">{\\hsize=1.1\\hsize}Z", ">{\\hsize=.96\\hsize}Z"
    neveshtan(pushe, "jadval_paye", "l" + pahn + barik * 3 + pahn + barik * 2, radifha, tamam=False)


def jadval_hallal(pushe, hallalha):
    radifha = [sar("Instance", "Switches", "Scenarios, $\\log_{10}$", "Verdict", "DRSynth, s", "QSMT, s", "MONO")]
    for r in sorted(hallalha, key=lambda r: (r["N"], r["topoloji"])):
        y = r["yekparche"]
        if y["vaziat"] == "too-large":
            matn = "not attempted"
        elif y["vaziat"] == "timeout":
            matn = "no verdict within 600 s"
        else:
            matn = f"{y['vaziat']} in {y['zaman']:.0f} s"
        radifha.append(" & ".join([r["topoloji"], str(r["N"]), adad(r["log10_senario"], 1), r["drsynth"]["vaziat"],
                                   adad(r["drsynth"]["zaman_kol"]), adad(r["surdar"]["zaman"]), matn]) + " \\\\")
    neveshtan(pushe, "jadval_hallal", "lZZZZZl", radifha)


def barchasb_meghyas(taghirat):
    if "tedad_jaryan" in taghirat:
        return f"{taghirat['tedad_jaryan']} flows"
    if "marahel" in taghirat:
        return f"{taghirat['marahel']} phases"
    if "tedad_masir" in taghirat:
        return f"{taghirat['tedad_masir']} shortest paths"
    return "defaults"


def kelid_hasteh(n, taghirat):
    return (n, json.dumps({k: v for k, v in taghirat.items() if k not in ("noe", "mohlatha")}, sort_keys=True))


def jadval_meghyas(pushe, meghyas, surdar, hasteh=()):
    radifha = [sar("Network", "Setting", "Verified", "Infeasible", "DRSynth, s", "QSMT, s", "Speedup",
                   "Iterations", "Scenarios in $\\Sigma'$", "Scenarios, $\\log_{10}$", "$|D^{*}|$")]
    surdar_ba = {r["kelid"]: r for r in surdar}
    hasteh_ba = {}
    for r in hasteh:
        if r.get("azmayesh") == "meghyas":
            hasteh_ba.setdefault(kelid_hasteh(r["n"], r["taghirat"]), []).append(r["hasteh"])
    goroohha = {}
    for r in meghyas:
        taghirat = {k: v for k, v in r["taghirat"].items() if k not in ("noe", "mohlatha")}
        kelid = (0 if not taghirat else 1, json.dumps(taghirat, sort_keys=True), r["n"])
        goroohha.setdefault(kelid, []).append(r)

    def tartib(kelid):
        asl, matn, n = kelid
        taghirat = json.loads(matn)
        noe = 0 if not taghirat else (1 if "tedad_jaryan" in taghirat else 2 if "marahel" in taghirat else 3)
        return (noe, n, list(taghirat.values())[0] if taghirat else 0)

    ghabli = None
    for kelid in sorted(goroohha, key=tartib):
        gorooh = goroohha[kelid]
        taghirat = json.loads(kelid[1])
        noe = tartib(kelid)[0]
        if ghabli is not None and noe != ghabli:
            radifha.append("\\midrule")
        ghabli = noe
        d = [r["drsynth"] for r in gorooh]
        s = [surdar_ba[r["kelid"]]["surdar"] for r in gorooh if r["kelid"] in surdar_ba]
        zd = miangin(x["zaman_kol"] for x in d)
        zs = miangin(x["zaman"] for x in s) if s else None
        radifha.append(" & ".join([
            f"BA-{kelid[2]}", barchasb_meghyas(taghirat), str(sum(x["vaziat"] == "verified" for x in d)),
            str(sum(x["vaziat"] == "infeasible" for x in d)), adad(zd), adad(zs) if zs is not None else "--",
            adad(zs / zd, 1) if zs is not None else "--", adad(miangin(x["tekrar"] for x in d), 1),
            adad(miangin(x["senario"] for x in d), 0), adad(miangin(r["log10_senario"] for r in gorooh), 0),
            adad(miangin(hasteh_ba[kelid_hasteh(kelid[2], taghirat)]), 0)
            if kelid_hasteh(kelid[2], taghirat) in hasteh_ba else "--"]) + " \\\\")
    neveshtan(pushe, "jadval_meghyas", "llZZZZZZZZZ", radifha)


def nesbatha(hazf, asli, gune, meyar="zaman_kol", marja="kamel"):
    paye = {(r["topoloji"], r["bazr"]): r for r in hazf if r.get("gune") == marja}
    vaziat = {(r["topoloji"], r["bazr"]): r["drsynth"]["vaziat"] for r in asli}
    khoruji = {"verified": [], "infeasible": []}
    mohlat = {"verified": 0, "infeasible": 0}
    for r in hazf:
        if r.get("gune") != gune:
            continue
        k = (r["topoloji"], r["bazr"])
        if r["vaziat"] == "timeout":
            mohlat[vaziat[k]] += 1
            continue
        khoruji[vaziat[k]].append(r[meyar] / max(paye[k][meyar], 1e-9))
    return khoruji, mohlat


def jadval_hazf(pushe, hazf, asli):
    radifha = ["& \\multicolumn{3}{c}{\\textbf{Time ratio, feasible}} & "
               "\\multicolumn{3}{c}{\\textbf{Time ratio, infeasible}} & "
               "\\multicolumn{2}{c}{\\textbf{Iteration ratio}} & \\\\",
               "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\\cmidrule(lr){8-9}",
               sar("Variant", "Median", "Min", "Max", "Median", "Min", "Max", "Feasible", "Infeasible", "Timeouts")]
    for gune, nam, marja in [(g, n, "kamel") for g, n in GUNEHA] + [GUNE_MOKAMEL]:
        if marja != "kamel":
            radifha.append("\\midrule")
        zaman, mohlat = nesbatha(hazf, asli, gune, marja=marja)
        tekrar, _ = nesbatha(hazf, asli, gune, "tekrar", marja)
        khaneha = [nam]
        for noe in ("verified", "infeasible"):
            m = zaman[noe]
            khaneha += [adad(statistics.median(m)), adad(min(m)), adad(max(m))] if m else ["--"] * 3
        for noe in ("verified", "infeasible"):
            khaneha.append(adad(statistics.median(tekrar[noe])) if tekrar[noe] else "--")
        khaneha.append(str(mohlat["verified"] + mohlat["infeasible"]))
        radifha.append(" & ".join(khaneha) + " \\\\")
    neveshtan(pushe, "jadval_hazf", "l" + "Z" * 9, radifha)


def noe_hasteh(hasteh):
    shomar = {}
    for k in hasteh or []:
        shomar[k[0]] = shomar.get(k[0], 0) + 1
    return shomar


def jadval_nashodani(pushe, asli):
    radifha = [sar("Instance", "Deadlines", "Phase budgets", "Availability", "Completion", "Class",
                   "Diagnosis, s", "Relaxed pairs", "Postponed flows", "Waived flows", "Repair, s")]
    for r in sorted(asli, key=lambda r: (TOPOLOJIHA.index(r["topoloji"]), r["bazr"])):
        d = r["drsynth"]
        if d["vaziat"] != "infeasible":
            continue
        sh = noe_hasteh(d["hasteh"])
        tarmim = r.get("tarmim") or {}
        takhir, aghab, raha = "--", "--", "--"
        if tarmim.get("taahod") is not None:
            marahel = r["marahel"]
            kam = [(marahel + 1 if avval is None else avval) - mohlat for mohlat, avval in tarmim["taahod"]]
            takhir = str(sum(kam))
            aghab = str(sum(1 for (mohlat, avval), x in zip(tarmim["taahod"], kam) if x > 0 and avval is not None))
            raha = str(sum(1 for mohlat, avval in tarmim["taahod"] if avval is None))
        radifha.append(" & ".join([
            f"{r['topoloji']} {r['bazr']}", str(sh.get("mohlat", 0)), str(sh.get("budje", 0)),
            str(sh.get("dastresi", 0)), str(sh.get("takmil", 0)),
            "budget" if sh.get("budje", 0) or sh.get("takmil", 0) else "structural",
            adad(d["zaman_tashkhis"]), takhir, aghab, raha, adad(tarmim.get("zaman_kol", 0.0))]) + " \\\\")
    neveshtan(pushe, "jadval_nashodani", "l" + "Z" * 10, radifha)


def jadval_nemuneha(pushe, asli, surdar):
    surdar_ba = {(r["topoloji"], r["bazr"]): r["surdar"] for r in surdar}
    ba = "STATIC" in asli[0]
    radifha = [sar("Instance", "Verdict", "Time, s", "Iterations", "Scenarios in $\\Sigma'$", "QSMT, s",
                   "OPP exposed", "LINK exposed", *(["STATIC exposed"] if ba else []), "LINK outage", "PIN outage",
                   "GREEDY outage")]
    nime = len(TOPOLOJIHA) // 2
    for shomare, daste in ((1, TOPOLOJIHA[:nime]), (2, TOPOLOJIHA[nime:])):
        badane = list(radifha)
        for r in sorted(asli, key=lambda r: (TOPOLOJIHA.index(r["topoloji"]), r["bazr"])):
            if r["topoloji"] not in daste:
                continue
            d = r["drsynth"]
            s = surdar_ba.get((r["topoloji"], r["bazr"]))
            badane.append(" & ".join([
                f"{r['topoloji']} {r['bazr']}", d["vaziat"], adad(d["zaman_kol"]), str(d["tekrar"]), str(d["senario"]),
                adad(s["zaman"]) if s else "--", f"{r['OPP']['r1']} of {r['joft_taahod']}",
                f"{r['LINK']['r1']} of {r['joft_taahod']}",
                *([f"{r['STATIC']['r1']} of {r['joft_taahod']}"] if ba else []), str(r["LINK"]["r2"]),
                str(r["PIN"]["r2"]), str(r["GREEDY"]["r2"])]) + " \\\\")
        neveshtan(pushe, f"jadval_nemuneha_{shomare}", "l" + ("Z" * 10 + AKHAR if ba else "Z" * 10), badane)


def jadval_gostarde(pushe, gostarde):
    goroh = {}
    for r in gostarde:
        goroh.setdefault(r["topoloji"], []).append(r)

    def satr(nam, rr, N):
        shodani = [r for r in rr if r["drsynth"]["vaziat"] == "verified"]
        lazem, kol = sum(r["joft_taahod"] for r in rr), sum(r["joft_kol"] for r in rr)
        khaneha = [nam, N, str(len(shodani)), str(len(rr) - len(shodani))]
        khaneha += [darsad(sum(r[n]["r1"] for r in rr), lazem) for n in ("OPP", "DEPEND", "STATIC", "LINK")]
        khaneha += [darsad(sum(r[n]["r2"] for r in rr), kol) for n in ("LINK", "PIN", "GATE")]
        khaneha.append(darsad(sum(r["GATE"]["dir"] for r in rr), lazem))
        khaneha += [str(sum(barname_dorost(r, n) for r in shodani)) for n in ("GATE", "GREEDY")]
        return " & ".join(khaneha) + " \\\\"

    badane = ["& & \\multicolumn{2}{c}{\\textbf{DRSynth}} & \\multicolumn{4}{c}{\\textbf{Exposure, \\%}} & "
              "\\multicolumn{3}{c}{\\textbf{Outage, \\%}} & \\textbf{Missed, \\%} & \\multicolumn{2}{c}{\\textbf{Correct plans}} \\\\",
              "\\cmidrule(lr){3-4}\\cmidrule(lr){5-8}\\cmidrule(lr){9-11}\\cmidrule(lr){12-12}\\cmidrule(l){13-14}",
              sar("Topology", "Switches", "Verified", "Infeasible", "OPP", "DEPEND", "STATIC", "LINK", "LINK", "PIN", "GATE", "GATE", "GATE", "GREEDY")]
    for t in TOPOLOJIHA:
        badane.append(satr(t, goroh[t], str(goroh[t][0]["N"])))
    badane.append("\\midrule")
    badane.append(satr("All instances", gostarde, ""))
    neveshtan(pushe, "jadval_gostarde", "l" + "Z" * 12 + AKHAR, badane)


if __name__ == "__main__":
    pushe = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RISHE, "jadvalha")
    os.makedirs(pushe, exist_ok=True)
    asli = ba_istaa(khandan("asli"))
    surdar = khandan("surdar_zoo")
    if khandan("bazrha_gostarde"):
        gostarde = [r for r in khandan("bazrha_gostarde") if r.get("model", "pishfarz") == "pishfarz"]
        jadval_gostarde(pushe, ba_moshabeh(ba_istaa(gostarde, "payeh_istaa_gostarde"), "payeh_moshabeh_gostarde"))
    if asli:
        jadval_topoloji(pushe, asli)
        jadval_natije(pushe, asli)
        jadval_paye(pushe, ba_moshabeh(asli, "payeh_moshabeh"))
        jadval_nashodani(pushe, asli)
        jadval_nemuneha(pushe, asli, surdar)
    if khandan("hallalha"):
        jadval_hallal(pushe, khandan("hallalha"))
    if khandan("meghyas"):
        jadval_meghyas(pushe, khandan("meghyas"), khandan("meghyas_surdar"), khandan("hasteh_faal"))
    if khandan("hazf") and asli:
        jadval_hazf(pushe, khandan("hazf"), asli)
    print("ok")
