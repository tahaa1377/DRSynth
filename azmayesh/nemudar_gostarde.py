from __future__ import annotations

import json
import math
import os
import random
import sys
from collections import defaultdict

INJA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, INJA)

from nemudar import KAMRANG, MATN, RANG, onvan, plt, zakhire

NATAYEJ = os.path.join(os.path.dirname(INJA), "natayej")
NAM_MODEL = {"pishfarz": "Default", "darmaraz_tasadofi": "Random\nexposure", "jaryan_daraje": "Weighted\nflows",
             "ghadimi_khoshe": "Clustered\nlegacy", "hame": "All\nchanges"}


def khandan(nam):
    return [r for r in (json.loads(s) for s in open(os.path.join(NATAYEJ, nam)) if s.strip()) if "khata" not in r]


def jam(g, nam, kelid="r1", makhraj="joft_taahod"):
    return sum(r[nam][kelid] for r in g) / sum(r[makhraj] for r in g)


def bootstrap(g, nam, kelid="r1", makhraj="joft_taahod", tedad=4000, bazr=1):
    tasadofi = random.Random(bazr)
    topha = sorted({r["topoloji"] for r in g})
    goroh = defaultdict(list)
    for r in g:
        goroh[r["topoloji"]].append(r)
    meghdarha = []
    for _ in range(tedad):
        nemune = [x for t in (tasadofi.choice(topha) for _ in topha) for x in goroh[t]]
        meghdarha.append(jam(nemune, nam, kelid, makhraj))
    meghdarha.sort()
    return meghdarha[int(0.025 * tedad)], meghdarha[int(0.975 * tedad)]


def bootstrap_shodani(g, tedad=4000, bazr=1):
    tasadofi = random.Random(bazr)
    topha = sorted({r["topoloji"] for r in g})
    goroh = defaultdict(list)
    for r in g:
        goroh[r["topoloji"]].append(r)
    meghdarha = []
    for _ in range(tedad):
        nemune = [x for t in (tasadofi.choice(topha) for _ in topha) for x in goroh[t]]
        meghdarha.append(sum(x["drsynth"]["vaziat"] == "verified" for x in nemune) / len(nemune))
    meghdarha.sort()
    return meghdarha[int(0.025 * tedad)], meghdarha[int(0.975 * tedad)]


def dorost(r, nam):
    return r[nam]["r1"] == 0 and r[nam]["r2"] == 0 and r[nam]["khata_ghid"] == 0


def shekl_bazrha():
    radifha = [r for r in khandan("bazrha_gostarde.jsonl") if r["model"] == "pishfarz"]
    masir_istaa = os.path.join(NATAYEJ, "payeh_istaa_gostarde.jsonl")
    namha = ("OPP", "LINK")
    if os.path.exists(masir_istaa):
        istaa = {(r["topoloji"], r["bazr"]): r["STATIC"] for r in khandan("payeh_istaa_gostarde.jsonl")}
        for r in radifha:
            r["STATIC"] = istaa[(r["topoloji"], r["bazr"])]
        namha = ("OPP", "STATIC", "LINK")
    andaze = {r["topoloji"]: r["N"] for r in radifha}
    topha = sorted(andaze, key=lambda t: (andaze[t], t))
    goroh = defaultdict(list)
    for r in radifha:
        goroh[r["topoloji"]].append(r)
    shekl, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.9), gridspec_kw={"width_ratios": [1.6, 1]})
    pahna = 0.72 / len(namha)
    for j, nam in enumerate(namha):
        dadeha = [[100 * r[nam]["r1"] / r["joft_taahod"] for r in goroh[t]] for t in topha]
        jaygah = [i + (j - (len(namha) - 1) / 2) * pahna for i in range(len(topha))]
        jabe = ax1.boxplot(dadeha, positions=jaygah, widths=pahna * 0.83, patch_artist=True, showfliers=False,
                           medianprops={"color": MATN, "linewidth": 1.0},
                           whiskerprops={"color": RANG[nam], "linewidth": 0.9},
                           capprops={"color": RANG[nam], "linewidth": 0.9})
        for b in jabe["boxes"]:
            b.set_facecolor(RANG[nam])
            b.set_alpha(0.55)
            b.set_edgecolor(RANG[nam])
        tasadofi = random.Random(j)
        for x, ys in zip(jaygah, dadeha):
            ax1.scatter([x + tasadofi.uniform(-pahna / 5, pahna / 5) for _ in ys], ys, s=4 if len(namha) > 2 else 5,
                        color=RANG[nam], alpha=0.85, linewidths=0, zorder=3)
        ax1.plot([], [], color=RANG[nam], linewidth=6, alpha=0.6, label=f"{nam}, {100 * jam(radifha, nam):.1f} %")
    ax1.set_xticks(range(len(topha)))
    ax1.set_xticklabels(topha, rotation=45, ha="right")
    ax1.set_ylim(-3, 104)
    ax1.set_ylabel("Exposed committed pairs, %")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.46, -0.30), frameon=False, ncol=len(namha),
               columnspacing=1.0, handlelength=1.2)
    onvan(ax1, "a", "Exposure over ten seeds per topology")
    shodani = [sum(1 for r in goroh[t] if r["drsynth"]["vaziat"] == "verified") for t in topha]
    hariss = [sum(1 for r in goroh[t] if r["drsynth"]["vaziat"] == "verified" and dorost(r, "GREEDY")) for t in topha]
    y = range(len(topha))
    ax2.barh([i - 0.18 for i in y], shodani, height=0.36, color=RANG["DRSynth"], label="valid plan exists")
    ax2.barh([i + 0.18 for i in y], hariss, height=0.36, color=RANG["GREEDY"], label="GREEDY plan is correct")
    ax2.set_yticks(list(y))
    ax2.set_yticklabels(topha, fontsize=8)
    ax2.set_xlim(0, 10.5)
    ax2.set_xticks(range(0, 11, 2))
    ax2.set_xlabel("Instances out of ten")
    ax2.grid(axis="y", visible=False)
    ax2.invert_yaxis()
    ax2.legend(loc="upper center", bbox_to_anchor=(0.45, -0.14), frameon=False, ncol=1)
    onvan(ax2, "b", "Valid and correct plans")
    shekl.tight_layout(w_pad=1.2)
    zakhire(shekl, "shekl14_bazrha", {"a": ax1, "b": ax2})


def shekl_modelha():
    a = [r for r in khandan("bazrha_gostarde.jsonl") if r["bazr"] <= 5]
    b = khandan("modelha.jsonl")
    goroh = defaultdict(list)
    for r in a + b:
        goroh[r["model"]].append(r)
    modelha = list(NAM_MODEL)
    shekl, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.9))
    x = range(len(modelha))
    for j, nam in enumerate(("OPP", "LINK")):
        meghdar = [100 * jam(goroh[m], nam) for m in modelha]
        baze = [bootstrap(goroh[m], nam) for m in modelha]
        khata = [[v - 100 * lo for v, (lo, hi) in zip(meghdar, baze)], [100 * hi - v for v, (lo, hi) in zip(meghdar, baze)]]
        jaygah = [i + (j - 0.5) * 0.38 for i in x]
        ax1.bar(jaygah, meghdar, width=0.36, color=RANG[nam], label=nam, yerr=khata, capsize=2,
                error_kw={"elinewidth": 0.8, "ecolor": KAMRANG})
        for xx, v in zip(jaygah, meghdar):
            ax1.annotate(f"{v:.0f}", (xx, 2), ha="center", va="bottom", fontsize=7.6, color="white", fontweight="bold")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels([NAM_MODEL[m] for m in modelha], fontsize=8)
    ax1.set_ylim(0, 108)
    ax1.set_ylabel("Exposed committed pairs, %")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False, ncol=2)
    onvan(ax1, "a", "Exposure with 95 % intervals")
    shodani, hariss, baze_sh = [], [], []
    for m in modelha:
        g = goroh[m]
        v = [r for r in g if r["drsynth"]["vaziat"] == "verified"]
        shodani.append(100 * len(v) / len(g))
        baze_sh.append(bootstrap_shodani(g))
        hariss.append(100 * sum(1 for r in v if dorost(r, "GREEDY")) / len(v))
    khata = [[v - 100 * lo for v, (lo, hi) in zip(shodani, baze_sh)], [100 * hi - v for v, (lo, hi) in zip(shodani, baze_sh)]]
    jaygah1 = [i - 0.19 for i in x]
    jaygah2 = [i + 0.19 for i in x]
    ax2.bar(jaygah1, shodani, width=0.36, color=RANG["DRSynth"], label="valid plan exists", yerr=khata, capsize=2,
            error_kw={"elinewidth": 0.8, "ecolor": KAMRANG})
    ax2.bar(jaygah2, hariss, width=0.36, color=RANG["GREEDY"], label="GREEDY correct, feasible")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels([NAM_MODEL[m] for m in modelha], fontsize=8)
    ax2.set_ylim(0, 108)
    ax2.set_ylabel("Instances, %")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False, ncol=2)
    onvan(ax2, "b", "Valid and correct plans")
    shekl.tight_layout(w_pad=1.5)
    zakhire(shekl, "shekl15_modelha")


if __name__ == "__main__":
    shekl_bazrha()
    shekl_modelha()
