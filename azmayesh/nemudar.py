from __future__ import annotations

import json
import math
import os
import statistics as amar
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullFormatter
from matplotlib.transforms import Bbox

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
NATAYEJ = os.path.join(RISHE, "natayej")
POOSHE = os.path.join(RISHE, "nemudarha")

MATN, KAMRANG, SHABAKE, MEHVAR, ZAMINE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
RANG = {"DRSynth": "#257de0", "OPP": "#f47230", "LINK": "#00b894", "PIN": "#f2a600", "GREEDY": "#ee7fac",
        "QSMT": "#5c5c5c", "MONO": "#a3a3a3", "STATIC": "#8e5bd6", "DEPEND": "#c1272d", "GATE": "#a86a0f"}
PELLE = ["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
NOE = {"mohlat": ("deadline", "#008a17"), "budje": ("phase budget", "#6a4ce2"),
       "dastresi": ("availability", "#ec4647")}
KHONSA = "#8a8a8a"
RAHNAMA = {"frameon": True, "facecolor": ZAMINE, "edgecolor": "none", "framealpha": 1.0, "borderpad": 0.15}
ZIR_MATN = {"facecolor": ZAMINE, "edgecolor": "none", "pad": 0.7}
ZIR_ADAD = {**ZIR_MATN, "pad": 0.2}

plt.rcParams.update({
    "font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 9, "axes.titlesize": 9.8, "axes.labelsize": 9,
    "xtick.labelsize": 8.4, "ytick.labelsize": 8.4, "legend.fontsize": 8.6, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True, "grid.color": SHABAKE,
    "grid.linewidth": 0.6, "axes.edgecolor": MEHVAR, "axes.linewidth": 0.8, "axes.labelcolor": KAMRANG,
    "xtick.color": KAMRANG, "ytick.color": KAMRANG, "text.color": MATN, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.titlecolor": MATN, "lines.linewidth": 1.5, "pdf.fonttype": 42,
    "ps.fonttype": 42, "savefig.dpi": 300, "figure.dpi": 150, "figure.facecolor": ZAMINE,
    "legend.labelcolor": KAMRANG, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
})


def khandan(nam):
    masir = os.path.join(NATAYEJ, nam + ".jsonl")
    if not os.path.exists(masir):
        return []
    radifha = [json.loads(satr) for satr in open(masir) if satr.strip()]
    return [r for r in radifha if "khata" not in r]


def zakhire(shekl, nam, panelha=None):
    os.makedirs(POOSHE, exist_ok=True)
    khali = {"Creator": None, "Producer": None, "CreationDate": None}
    shekl.savefig(os.path.join(POOSHE, nam + ".png"), bbox_inches="tight", pad_inches=0.03, metadata={"Software": None})
    shekl.savefig(os.path.join(POOSHE, nam + ".pdf"), bbox_inches="tight", pad_inches=0.03, metadata=khali)
    if panelha:
        rasm = shekl.canvas.get_renderer()
        kol = shekl.get_tightbbox(rasm).padded(0.03)
        ghab = [ax.get_tightbbox(rasm).transformed(shekl.dpi_scale_trans.inverted()) for ax in panelha.values()]
        assert all(p.x1 <= q.x0 for p, q in zip(ghab, ghab[1:])), (nam, [(round(p.x0, 3), round(p.x1, 3)) for p in ghab])
        marz = [kol.x0] + [(p.x1 + q.x0) / 2 for p, q in zip(ghab, ghab[1:])] + [kol.x1]
        for i, harf in enumerate(panelha):
            for ax in panelha.values():
                ax.set_visible(ax is panelha[harf])
            shekl.savefig(os.path.join(POOSHE, f"{nam}_{harf}.pdf"), metadata=khali,
                          bbox_inches=Bbox([[marz[i], kol.y0], [marz[i + 1], kol.y1]]))
    plt.close(shekl)


def onvan(ax, harf, neveshte):
    ax.annotate(harf, (0, 1), xycoords="axes fraction", xytext=(1, 11), textcoords="offset points", ha="left", va="center",
                fontsize=9.4, fontweight="bold", color="white",
                bbox={"boxstyle": "round,pad=0.24", "facecolor": "#1A202C", "edgecolor": "none"}, annotation_clip=False)
    ax.annotate(neveshte, (0, 1), xycoords="axes fraction", xytext=(15, 11), textcoords="offset points", ha="left", va="center",
                fontsize=9.8, fontweight="bold", color=MATN, annotation_clip=False)


def khat_marja(ax, meghdar, neveshte, ofoghi=True, jaygah=None, taraz="right", zir=False):
    if ofoghi:
        ax.axhline(meghdar, color=KAMRANG, linewidth=1.0, linestyle=(0, (6, 4)), zorder=1.5)
        x = jaygah if jaygah is not None else ax.get_xlim()[1]
        ax.annotate(neveshte, (x, meghdar), xytext=(0, -4 if zir else 3), textcoords="offset points", ha=taraz,
                    va="top" if zir else "bottom", fontsize=8, color=KAMRANG, bbox=ZIR_MATN)
    else:
        ax.axvline(meghdar, color=KAMRANG, linewidth=1.0, linestyle=(0, (6, 4)), zorder=1.5)
        y = jaygah if jaygah is not None else ax.get_ylim()[1]
        ax.annotate(neveshte, (meghdar, y), xytext=(3, -2), textcoords="offset points", ha="left", va="top",
                    fontsize=8, color=KAMRANG)


def tartib_topoloji(radifha):
    andaze = {}
    for r in radifha:
        andaze[r["topoloji"]] = r["N"]
    return sorted(andaze, key=lambda t: (andaze[t], t))


def shodani(radifha):
    return [r for r in radifha if r["drsynth"]["vaziat"] == "verified"]


def ba_istaa(asli):
    istaa = {(r["topoloji"], r["bazr"]): r["STATIC"] for r in khandan("payeh_istaa")}
    if istaa:
        for r in asli:
            r["STATIC"] = istaa[(r["topoloji"], r["bazr"])]
    moshabeh = {(r["topoloji"], r["bazr"]): r["DEPEND"] for r in khandan("payeh_moshabeh")}
    if moshabeh:
        for r in asli:
            r["DEPEND"] = moshabeh[(r["topoloji"], r["bazr"])]
    return asli


def shekl_payeha(asli):
    radifha = shodani(asli)
    topha = tartib_topoloji(asli)
    gorooh = defaultdict(list)
    for r in radifha:
        gorooh[r["topoloji"]].append(r)
    ba = ["STATIC"] if "STATIC" in asli[0] else []
    shekl, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.46))
    tarhha = [(ax1, ["OPP"] + ba + ["LINK"], "r1", "joft_taahod", "Committed pairs open to downgrade",
               "Exposed committed pairs, %"),
              (ax2, ["LINK", "PIN"] + ba + ["GREEDY"], "r2", "joft_kol", "Flow and phase pairs without connectivity",
               "Disconnected pairs, %")]
    for ax, namha, kelid, makhraj, neveshte, mehvar in tarhha:
        pahna = 0.72 / len(namha)
        for j, nam in enumerate(namha):
            meghdar = [100 * sum(r[nam][kelid] for r in gorooh[t]) / max(1, sum(r[makhraj] for r in gorooh[t]))
                       for t in topha]
            x = [i + (j - (len(namha) - 1) / 2) * pahna for i in range(len(topha))]
            ax.bar(x, meghdar, pahna * 0.86, color=RANG[nam], label=nam, linewidth=0, zorder=3,
                   hatch="//////" if nam == "LINK" else None, edgecolor=ZAMINE)
        ax.set_ylabel(mehvar)
        ax.set_xticks(range(len(topha)))
        ax.set_xticklabels(topha, rotation=55, ha="right", rotation_mode="anchor", fontsize=8)
        ax.grid(axis="x", visible=False)
        ax.set_xlim(-0.6, len(topha) - 0.4)
        if "STATIC" in namha:
            ax.legend(frameon=False, ncol=len(namha), loc="upper center", bbox_to_anchor=(0.46, -0.495),
                      handlelength=1.0, columnspacing=1.0)
        else:
            ax.legend(frameon=False, ncol=len(namha), loc="lower right", bbox_to_anchor=(1.0, 1.0),
                      borderaxespad=0.2, handlelength=1.0, columnspacing=1.0)
    onvan(ax1, "a", "Downgrade exposure")
    onvan(ax2, "b", "Outage")
    ax1.set_ylim(0, 105)
    ax2.set_ylim(0, max(12, ax2.get_ylim()[1]))
    ax1.set_yticks(range(0, 101, 20))
    ax2.set_yticks(range(0, int(ax2.get_ylim()[1]) + 1, 2))
    shekl.tight_layout(w_pad=2.0)
    zakhire(shekl, "shekl5_payeha")


def shekl_bordarha(asli):
    kelidha = [("istaa", "Static\nexposure"), ("aghabneshini", "Fallback\nV1"), ("jaygozini", "Failover\nV2"),
               ("tozi_kelid", "Key distribution\nV3")]
    namha = [n for n in ("OPP", "DEPEND", "STATIC", "LINK") if n in asli[0]]
    shekl, ax = plt.subplots(figsize=(4.3, 3.0))
    pahna = 0.8 / len(namha)
    for j, nam in enumerate(namha):
        kol = sum(r[nam]["r1"] for r in asli)
        meghdar = [100 * sum(r[nam]["bordar"][k] for r in asli) / max(1, kol) for k, _ in kelidha]
        x = [i + (j - (len(namha) - 1) / 2) * pahna for i in range(len(kelidha))]
        ax.bar(x, meghdar, pahna * 0.88, color=RANG[nam], label=f"{nam}, {kol:,} exposed pairs", linewidth=0, zorder=3)
        for xi, m in zip(x, meghdar):
            ax.text(xi, m + 1.5, f"{m:.0f}", ha="center", fontsize=8.3, color=MATN,
                    bbox=ZIR_ADAD if m >= 1 else None)
    ax.set_xticks(range(len(kelidha)))
    ax.set_xticklabels([b for _, b in kelidha], fontsize=8.4)
    ax.set_ylabel("Exposed pairs reachable by vector, %")
    ax.set_ylim(0, 108)
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.46, 1.0), ncol=2, handlelength=1.0, columnspacing=1.0)
    shekl.tight_layout()
    zakhire(shekl, "shekl6_bordarha")


def shekl_hamgarayi(asli):
    entekhab = ["Abilene", "Geant2012", "Cogentco"]
    shekl, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.8))
    rangha = [PELLE[0], PELLE[2], PELLE[3]]
    for rang, t in zip(rangha, entekhab):
        rr = sorted((r for r in shodani(asli) if r["topoloji"] == t), key=lambda r: r["bazr"])
        if not rr:
            continue
        r = rr[0]
        tarikh = r["drsynth"]["tarikhche"]
        ax1.plot([h["dor"] for h in tarikh], [h["mesal"] for h in tarikh], marker="o", markersize=4.2,
                 markeredgecolor=ZAMINE, markeredgewidth=0.7, color=rang, label=f"{t}, {r['N']} switches", zorder=3)
    ax1.set_xlabel("Iteration of the loop")
    ax1.set_ylabel("Counterexamples returned")
    ax1.set_ylim(bottom=0)
    ax1.legend(loc="upper right", handlelength=1.6, **RAHNAMA)
    onvan(ax1, "a", "Counterexamples per iteration")
    for vaziat, nishan, barchasb in [("verified", "o", "verified plan"), ("infeasible", "X", "infeasibility proved")]:
        rr = [r for r in asli if r["drsynth"]["vaziat"] == vaziat]
        ax2.scatter([r["log10_senario"] for r in rr], [r["drsynth"]["senario"] for r in rr], marker=nishan,
                    s=26 if nishan == "o" else 30, color=RANG["DRSynth"] if nishan == "o" else ZAMINE,
                    edgecolors=ZAMINE if nishan == "o" else RANG["DRSynth"], linewidths=0.7 if nishan == "o" else 1.1,
                    label=barchasb, zorder=3)
    ax2.set_xlabel("Size of the adversarial scenario space, log10")
    ax2.set_ylabel("Scenarios in the store at termination")
    ax2.set_ylim(bottom=0)
    ax2.legend(loc="upper left", handletextpad=0.3, **RAHNAMA)
    onvan(ax2, "b", "Scenarios needed and possible")
    shekl.tight_layout(w_pad=2.0)
    zakhire(shekl, "shekl7_hamgarayi")


def shekl_meghyas(asli, surdar_zoo, meghyas, meghyas_surdar, hallalha):
    shekl, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.1))
    S = {(r["topoloji"], r["bazr"]): r for r in surdar_zoo}
    for r in asli:
        s = S.get((r["topoloji"], r["bazr"]))
        if s is not None and s["surdar"]["vaziat"] != "timeout":
            ax1.scatter(r["N"], s["surdar"]["zaman"], marker="^", s=20, color=RANG["QSMT"], linewidths=0.5,
                        edgecolors=ZAMINE, zorder=2)
    paye_s = [r for r in meghyas_surdar if set(r["taghirat"]) <= {"noe"}]
    mohlat_dide = False
    for r in paye_s:
        if r["surdar"]["vaziat"] == "timeout":
            ax1.scatter(r["N"], 600, marker="^", s=22, facecolors="none", edgecolors=RANG["QSMT"], linewidths=1.0,
                        zorder=2)
            mohlat_dide = True
        else:
            ax1.scatter(r["N"], r["surdar"]["zaman"], marker="^", s=22, facecolors="none", edgecolors=RANG["QSMT"],
                        linewidths=1.0, zorder=2)
    for r in asli:
        d = r["drsynth"]
        if d["vaziat"] == "verified":
            ax1.scatter(r["N"], d["zaman_kol"] - d["zaman_tashkhis"], marker="o", s=22, color=RANG["DRSynth"],
                        linewidths=0.6, edgecolors=ZAMINE, zorder=4)
        else:
            ax1.scatter(r["N"], d["zaman_kol"] - d["zaman_tashkhis"], marker="X", s=26, color=ZAMINE,
                        linewidths=1.0, edgecolors=RANG["DRSynth"], zorder=4)
    paye = [r for r in meghyas if set(r["taghirat"]) <= {"noe"}]
    for r in paye:
        ax1.scatter(r["N"], r["drsynth"]["zaman_kol"], marker="o", s=22, facecolors=ZAMINE,
                    edgecolors=RANG["DRSynth"], linewidths=1.1, zorder=3)
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlim(8, 2400)
    ax1.set_ylim(0.05, 1500)
    ax1.xaxis.set_major_locator(FixedLocator([10, 25, 50, 100, 200, 400, 800, 1600]))
    ax1.set_xticklabels(["10", "25", "50", "100", "200", "400", "800", "1600"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.set_yticks([0.1, 1, 10, 100, 1000])
    ax1.set_yticklabels(["0.1", "1", "10", "100", "1000"])
    ax1.yaxis.set_minor_formatter(NullFormatter())
    khat_marja(ax1, 600, "time limit, 600 s", jaygah=9, taraz="left", zir=True)
    ax1.scatter([], [], marker="o", color=RANG["DRSynth"], s=22, label="DRSynth, Topology Zoo, verified")
    ax1.scatter([], [], marker="X", color=ZAMINE, edgecolors=RANG["DRSynth"], linewidths=1.0, s=26,
                label="DRSynth, Topology Zoo, infeasible")
    ax1.scatter([], [], marker="o", facecolors=ZAMINE, edgecolors=RANG["DRSynth"], linewidths=1.1, s=22,
                label="DRSynth, synthetic")
    ax1.scatter([], [], marker="^", color=RANG["QSMT"], s=20, label="QSMT, Topology Zoo")
    ax1.scatter([], [], marker="^", facecolors="none", edgecolors=RANG["QSMT"], linewidths=1.0, s=22,
                label="QSMT, synthetic" + (", on the limit when timed out" if mohlat_dide else ""))
    ax1.set_xlabel("Switches")
    ax1.set_ylabel("Time to verdict, s")
    onvan(ax1, "a", "Time to verdict")
    ax1.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2,
               handletextpad=0.3, columnspacing=0.9)
    noghte = sorted({(r["N"], r["log10_senario"]) for r in asli} | {(r["N"], r["log10_senario"]) for r in paye})
    ax2.scatter([n for n, _ in noghte], [s for _, s in noghte], s=16, color=KHONSA, linewidths=0.5,
                edgecolors=ZAMINE, zorder=3, label="instance")
    hal = [r for r in hallalha if r["yekparche"]["vaziat"] in ("verified", "infeasible")]
    ax2.scatter([r["N"] for r in hal], [r["log10_senario"] for r in hal], s=46, facecolors="none",
                edgecolors=RANG["DRSynth"], linewidths=1.2, zorder=4, label="decided by the explicit encoding")
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_xlim(8, 2400)
    ax2.set_ylim(1, 1500)
    ax2.xaxis.set_major_locator(FixedLocator([10, 25, 50, 100, 200, 400, 800, 1600]))
    ax2.set_xticklabels(["10", "25", "50", "100", "200", "400", "800", "1600"])
    ax2.xaxis.set_minor_formatter(NullFormatter())
    ax2.set_yticks([1, 10, 100, 1000])
    ax2.set_yticklabels(["$10^{1}$", "$10^{10}$", "$10^{100}$", "$10^{1000}$"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.axhline(math.log10(2_000_000), color=KAMRANG, linewidth=1.0, linestyle=(0, (6, 4)), zorder=1.5)
    ax2.annotate("limit of the explicit encoding", (2300, math.log10(2_000_000)),
                 xytext=(0, -4), textcoords="offset points", ha="right", va="top", fontsize=8, color=KAMRANG, bbox=ZIR_MATN)
    ax2.set_xlabel("Switches")
    ax2.set_ylabel("Number of adversarial scenarios")
    onvan(ax2, "b", "Size of the scenario space")
    ax2.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2,
               handletextpad=0.3)
    shekl.tight_layout(w_pad=2.0)
    zakhire(shekl, "shekl8_meghyas", {"a": ax1, "b": ax2})


GUNEHA = [("rastigar_smt", "SMT verifier in the loop"), ("bedune_gozinesh", "No scenario filtering"),
          ("bedune_anbashte", "No cumulative budget"), ("bedune_tamim", "No phase generalization"),
          ("daste_3", "Batch of three"), ("bedune_haras", "No relevance pruning"),
          ("motor_smt", "SMT engine for synthesis"), ("shahed_bishine", "Maximal witnesses")]


def shekl_hazf(hazf):
    payeh = {(r["topoloji"], r["bazr"]): r for r in hazf if r["gune"] == "kamel"}
    shekl, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1.25, 1]})
    tedad = len(GUNEHA)
    for j, (g, _) in enumerate(GUNEHA):
        y = tedad - 1 - j
        nesbat_zaman, nesbat_dor, mohlat = [], [], 0
        for r in hazf:
            if r["gune"] != g:
                continue
            p = payeh.get((r["topoloji"], r["bazr"]))
            if p is None:
                continue
            if r["vaziat"] == "timeout":
                mohlat += 1
            nesbat_zaman.append(r["zaman_kol"] / max(p["zaman_kol"], 0.01))
            if r["vaziat"] != "timeout":
                nesbat_dor.append(r["tekrar"] / max(p["tekrar"], 1))
        for ax, dade in ((ax1, nesbat_zaman), (ax2, nesbat_dor)):
            if not dade:
                continue
            ax.boxplot(dade, positions=[y], widths=0.56, orientation="horizontal", showfliers=True, patch_artist=True,
                       whis=(5, 95),
                       boxprops=dict(facecolor=PELLE[0], edgecolor=PELLE[2], linewidth=0.9),
                       medianprops=dict(color=PELLE[3], linewidth=1.4),
                       whiskerprops=dict(color=PELLE[2], linewidth=0.9), capprops=dict(color=PELLE[2], linewidth=0.9),
                       flierprops=dict(marker="o", markersize=2.2, markerfacecolor=PELLE[2], markeredgecolor="none"))
        if mohlat:
            ax1.annotate(f"{mohlat} timeout" + ("s" if mohlat > 1 else ""), (max(nesbat_zaman), y), xytext=(4, 0),
                         textcoords="offset points", va="center", fontsize=8, color=KAMRANG, bbox=ZIR_MATN)
    for ax in (ax1, ax2):
        ax.set_yticks(range(tedad))
        ax.set_ylim(-0.6, tedad - 0.4)
        ax.grid(axis="y", visible=False)
        ax.axvline(1, color=KAMRANG, linewidth=1.0, linestyle=(0, (6, 4)), zorder=1.5)
    ax1.set_yticklabels([b for _, b in reversed(GUNEHA)])
    ax2.set_yticklabels([])
    ax1.set_xscale("log")
    ax1.set_xticks([0.1, 0.5, 1, 2, 4, 8, 16, 64, 256, 1024])
    ax1.set_xticklabels(["0.1", "0.5", "1", "2", "4", "8", "16", "64", "256", "1024"])
    ax1.xaxis.set_minor_formatter(NullFormatter())
    ax1.tick_params(axis="x", which="minor", length=0)
    ax1.set_xlabel("Time to verdict relative to the default, log scale")
    ax2.set_xlabel("Iterations relative to the default")
    onvan(ax1, "a", "Run time")
    onvan(ax2, "b", "Iterations")
    shekl.tight_layout(w_pad=1.5)
    zakhire(shekl, "shekl10_hazf")


def dorost(p):
    return p["r1"] == 0 and p["r2"] == 0 and p.get("khata_ghid", 0) == 0


def shekl_budje(budje):
    zaribha = sorted({r["zarib"] for r in budje})
    shekl, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.7))
    seriha = [("DRSynth", "verified plan exists", "o", lambda r: r["vaziat"] == "verified"),
              ("GREEDY", "GREEDY correct", "s", lambda r: dorost(r["payeha"]["GREEDY"])),
              ("PIN", "PIN correct", "^", lambda r: dorost(r["payeha"]["PIN"]))]
    for nam, barchasb, nishan, tabe in seriha:
        meghdar = []
        for z in zaribha:
            rr = [r for r in budje if r["zarib"] == z]
            meghdar.append(100 * sum(tabe(r) for r in rr) / len(rr))
        ax1.plot(zaribha, meghdar, marker=nishan, markersize=5, markeredgecolor=ZAMINE, markeredgewidth=0.8,
                 color=RANG[nam], label=barchasb, zorder=3 if nam != "DRSynth" else 4)
    ax1.set_xlabel("Upgrade budget relative to the default")
    ax1.set_ylabel("Instances, %")
    ax1.set_ylim(-4, 104)
    ax1.set_xticks(zaribha)
    ax1.set_xticklabels([f"{z:g}" for z in zaribha])
    ax1.legend(loc="upper left", handlelength=1.6, **RAHNAMA)
    onvan(ax1, "a", "Feasibility and heuristic correctness")
    paye = [0.0] * len(zaribha)
    pahna = 0.5
    for kelid in ("mohlat", "budje", "dastresi"):
        barchasb, rang = NOE[kelid]
        meghdar = []
        for z in zaribha:
            nashodani = [r for r in budje if r["zarib"] == z and r["vaziat"] == "infeasible"]
            meghdar.append(sum(r["anva_hasteh"].get(kelid, 0) for r in nashodani) / len(nashodani) if nashodani else 0)
        por = [i for i, m in enumerate(meghdar) if m]
        ax2.bar(por, [meghdar[i] for i in por], pahna, bottom=[paye[i] for i in por], color=rang, label=barchasb,
                linewidth=0.9, edgecolor=ZAMINE, zorder=3)
        paye = [p + m for p, m in zip(paye, meghdar)]
    for i, z in enumerate(zaribha):
        tedad = sum(1 for r in budje if r["zarib"] == z and r["vaziat"] == "infeasible")
        ax2.text(i, paye[i] + 0.25, (f"{tedad} case" + ("s" if tedad > 1 else "")) if tedad else "none", ha="center",
                 fontsize=8, color=KAMRANG, bbox=ZIR_ADAD if tedad else None, zorder=4)
    ax2.set_xticks(range(len(zaribha)))
    ax2.set_xlim(-0.475, len(zaribha) - 0.525)
    ax2.set_xticklabels([f"{z:g}" for z in zaribha])
    ax2.set_xlabel("Upgrade budget relative to the default")
    ax2.set_ylabel("Requirements per minimal core, mean")
    ax2.set_ylim(0, max(paye) * 1.32 if max(paye) else 1)
    ax2.set_yticks(range(0, 17, 4))
    ax2.grid(axis="x", visible=False)
    ax2.legend(frameon=False, loc="upper right", ncol=3, handlelength=1.0, columnspacing=1.0)
    onvan(ax2, "b", "Composition of the minimal cores")
    shekl.tight_layout(w_pad=2.0)
    zakhire(shekl, "shekl11_budje")


def shekl_behine(behine):
    rr = [r for r in behine if r.get("behine") and r["behine"]["vaziat"] == "verified"]
    topha = tartib_topoloji(rr)
    shekl, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(7.2, 2.8), gridspec_kw={"width_ratios": [2.0, 1, 1]})
    for i, t in enumerate(topha):
        nemuneha = sorted((r for r in rr if r["topoloji"] == t), key=lambda r: r["bazr"])
        for j, r in enumerate(nemuneha):
            x = i + (j - (len(nemuneha) - 1) / 2) * 0.24
            a = 100 * r["emkan"]["joft"] / r["joft_saghf"]
            b = 100 * r["behine"]["joft"] / r["joft_saghf"]
            ax1.plot([x, x], [a, b], color=PELLE[0], linewidth=1.6, zorder=2, solid_capstyle="round")
            ax1.scatter([x], [a], s=17, color=PELLE[0], edgecolors=ZAMINE, linewidths=0.6, zorder=3)
            ax1.scatter([x], [b], s=17, color=PELLE[3], edgecolors=ZAMINE, linewidths=0.6, zorder=4)
    ax1.scatter([], [], s=17, color=PELLE[0], label="deadlines only")
    ax1.scatter([], [], s=17, color=PELLE[3], label="optimized")
    ax1.set_xticks(range(len(topha)))
    ax1.set_xticklabels(topha, rotation=55, ha="right", rotation_mode="anchor", fontsize=8)
    ax1.set_xlim(-0.7, len(topha) - 0.3)
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("Committed pairs of sensitive flows, %")
    ax1.grid(axis="x", visible=False)
    ax1.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, borderaxespad=0.2,
               handletextpad=0.2, columnspacing=1.0)
    onvan(ax1, "a", "Coverage")
    zemni, behin = defaultdict(int), defaultdict(int)
    for r in rr:
        for mohlat, avval in r["emkan"]["zemni"]:
            zemni[mohlat - min(avval, mohlat)] += 1
        for mohlat, avval in r["behine"]["taahod"]:
            behin[mohlat - avval] += 1
    xha = list(range(0, max(max(zemni), max(behin)) + 1))
    kol = sum(behin.values())
    ax2.bar([x - 0.2 for x in xha], [100 * zemni[x] / kol for x in xha], 0.36, color=PELLE[0], linewidth=0,
            label="deadlines only", zorder=3)
    ax2.bar([x + 0.2 for x in xha], [100 * behin[x] / kol for x in xha], 0.36, color=PELLE[3], linewidth=0,
            label="optimized", zorder=3)
    ax2.set_xticks(xha)
    ax2.set_xlabel("Phases gained before the deadline")
    ax2.set_ylabel("Sensitive flows, %")
    ax2.grid(axis="x", visible=False)
    onvan(ax2, "b", "Early protection")
    za = [r["emkan"]["zaman_kol"] for r in rr]
    zb = [r["behine"]["zaman_kol"] for r in rr]
    ax3.scatter(za, zb, s=18, color=RANG["DRSynth"], edgecolors=ZAMINE, linewidths=0.6, zorder=3)
    kaf, saghf = min(za + zb) * 0.6, max(za + zb) * 1.6
    ax3.plot([kaf, saghf], [kaf, saghf], color=KAMRANG, linewidth=1.0, linestyle=(0, (6, 4)), zorder=1.5)
    ax3.annotate("equal time", (saghf, 1.4), xytext=(-2, 0), textcoords="offset points", ha="right", va="center",
                 fontsize=8, color=KAMRANG, bbox=ZIR_MATN)
    ax3.set_xscale("log")
    ax3.set_yscale("log")
    ax3.set_xlim(kaf, saghf)
    ax3.set_ylim(kaf, saghf)
    for mehvar in (ax3.xaxis, ax3.yaxis):
        mehvar.set_major_locator(FixedLocator([0.1, 1, 10]))
        mehvar.set_minor_formatter(NullFormatter())
    ax3.set_xticklabels(["0.1", "1", "10"])
    ax3.set_yticklabels(["0.1", "1", "10"])
    ax3.set_xlabel("Deadlines only, s")
    ax3.set_ylabel("Optimized, s")
    onvan(ax3, "c", "Cost")
    shekl.tight_layout(w_pad=1.2)
    zakhire(shekl, "shekl12_behine")


def shekl_hassasiat(hassasiat):
    sotunha = [("darmaraz", "Share of exposed channels"), ("kelid", "Share of CTRL links"),
               ("shekanande", "Share of fragile channels")]
    shekl, mehvarha = plt.subplots(2, 3, figsize=(7.2, 3.9), sharex="col")
    for j, (gune, barchasb) in enumerate(sotunha):
        zaribha = sorted({r["zarib"] for r in hassasiat if r["gune"] == gune})
        bala, payin = mehvarha[0][j], mehvarha[1][j]
        for nam, nishan in (("OPP", "o"), ("LINK", "s")):
            meghdar = []
            for z in zaribha:
                rr = [r for r in hassasiat if r["gune"] == gune and r["zarib"] == z]
                meghdar.append(100 * sum(r["payeha"][nam]["r1"] for r in rr) / sum(r["joft_taahod"] for r in rr))
            bala.plot(zaribha, meghdar, marker=nishan, markersize=4.6, markeredgecolor=ZAMINE, markeredgewidth=0.7,
                      color=RANG[nam], label=nam, zorder=3)
        for nam, nishan, tabe in (("DRSynth", "o", lambda r: r["drsynth"]["vaziat"] == "verified"),
                                  ("GREEDY", "s", lambda r: r["payeha"]["GREEDY"]["r1"] == 0
                                   and r["payeha"]["GREEDY"]["r2"] == 0)):
            meghdar = []
            for z in zaribha:
                rr = [r for r in hassasiat if r["gune"] == gune and r["zarib"] == z]
                meghdar.append(100 * sum(tabe(r) for r in rr) / len(rr))
            payin.plot(zaribha, meghdar, marker=nishan, markersize=4.6, markeredgecolor=ZAMINE, markeredgewidth=0.7,
                       color=RANG[nam], label="verified plan exists" if nam == "DRSynth" else "GREEDY plan is correct",
                       zorder=4 if nam == "DRSynth" else 3)
        bala.set_ylim(-4, 104)
        payin.set_ylim(-4, 104)
        payin.set_xticks(zaribha)
        payin.set_xticklabels([f"{100 * z:g}" for z in zaribha])
        payin.set_xlabel(barchasb + ", %")
        onvan(bala, "abc"[j], barchasb)
        if j == 0:
            bala.set_ylabel("Exposed committed pairs, %")
            payin.set_ylabel("Instances, %")
            bala.legend(loc="lower right", handlelength=1.6, **RAHNAMA)
            payin.legend(loc="lower left", handlelength=1.6, **RAHNAMA)
        else:
            bala.set_yticklabels([])
            payin.set_yticklabels([])
    shekl.tight_layout(w_pad=1.0, h_pad=0.8)
    zakhire(shekl, "shekl13_hassasiat")


def shekl_khata(khata_k, hazf):
    shekl, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.7), gridspec_kw={"width_ratios": [1, 1.15]})
    gorooh = defaultdict(list)
    for r in khata_k:
        gorooh[(r["n"], r["taghirat"]["rastigar"], r["taghirat"]["k"])].append(r["drsynth"]["zaman_kol"])
    kha = sorted({k for _, _, k in gorooh})
    for n, nishan in ((100, "o"), (50, "s")):
        for rastigar, rang, nam in (("smt", KHONSA, "SMT verifier"), ("tarkibi", RANG["DRSynth"], "combinatorial")):
            meghdar = [amar.mean(gorooh[(n, rastigar, k)]) for k in kha]
            ax1.plot(kha, meghdar, marker=nishan, markersize=4.8, markeredgecolor=ZAMINE, markeredgewidth=0.7, color=rang,
                     label=f"{nam}, {n} switches", zorder=4 if rastigar == "tarkibi" else 3)
    ax1.set_yscale("log")
    ax1.set_yticks([0.1, 0.3, 1, 3, 10, 30])
    ax1.set_yticklabels(["0.1", "0.3", "1", "3", "10", "30"])
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_xticks(kha)
    ax1.set_xlabel("Fault budget k")
    ax1.set_ylabel("Time to verdict, s")
    ax1.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2,
               handlelength=1.6, columnspacing=1.0)
    onvan(ax1, "a", "Effect of the fault budget")
    tanzimha = [("kamel", "Default configuration"), ("bedune_gozinesh", "No scenario filtering"),
                ("rastigar_smt", "SMT verifier in the loop")]
    marhaleha = [("zaman_ramz", "encoding"), ("zaman_sakht", "synthesis"), ("zaman_rasti", "verification")]
    for i, (g, barchasb) in enumerate(tanzimha):
        rr = [r for r in hazf if r["gune"] == g and r["vaziat"] != "timeout"]
        if not rr:
            continue
        chap = 0.0
        for (kelid, nam), rang in zip(marhaleha, PELLE[:3]):
            m = amar.mean(r[kelid] for r in rr)
            ax2.barh(len(tanzimha) - 1 - i, m, 0.46, left=chap, color=rang, edgecolor=ZAMINE, linewidth=0.9,
                     label=nam if i == 0 else None, zorder=3)
            chap += m
        ax2.annotate(f"{chap:.2f} s", (chap, len(tanzimha) - 1 - i), xytext=(4, 0), textcoords="offset points",
                     va="center", fontsize=8, color=MATN, bbox=ZIR_MATN)
    ax2.set_yticks(range(len(tanzimha)))
    ax2.set_yticklabels([b for _, b in reversed(tanzimha)])
    ax2.set_ylim(-0.6, len(tanzimha) - 0.4)
    ax2.set_xlabel("Mean time per instance, s")
    ax2.set_xlim(0, ax2.get_xlim()[1] * 1.12)
    ax2.grid(axis="y", visible=False)
    ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3, handlelength=1.0,
               columnspacing=1.2)
    onvan(ax2, "b", "Where the time goes")
    shekl.tight_layout(w_pad=1.6)
    zakhire(shekl, "shekl9_khata", {"a": ax1, "b": ax2})


if __name__ == "__main__":
    asli = khandan("asli")
    if asli:
        ba_istaa(asli)
        shekl_payeha(asli)
        shekl_bordarha(asli)
        shekl_hamgarayi(asli)
    meghyas, hallalha = khandan("meghyas"), khandan("hallalha")
    if asli and meghyas:
        shekl_meghyas(asli, khandan("surdar_zoo"), meghyas, khandan("meghyas_surdar"), hallalha)
    hazf = khandan("hazf")
    if hazf:
        shekl_hazf(hazf)
    budje = khandan("budje")
    if budje:
        shekl_budje(budje)
    behine = khandan("behine")
    if behine:
        shekl_behine(behine)
    hassasiat = khandan("hassasiat")
    if hassasiat:
        shekl_hassasiat(hassasiat)
    khata_k = khandan("khata_k")
    if khata_k and hazf:
        shekl_khata(khata_k, hazf)
    print("ok")
