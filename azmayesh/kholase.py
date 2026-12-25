from __future__ import annotations

import json
import os
import statistics
import sys
from collections import Counter

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
NATAYEJ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RISHE, "natayej")


def khandan(nam):
    masir = os.path.join(NATAYEJ, nam + ".jsonl")
    if not os.path.exists(masir):
        return []
    return [json.loads(khat) for khat in open(masir) if khat.strip()]


def amar(meghdarha, raghm=2):
    m = list(meghdarha)
    if not m:
        return {}
    return {"n": len(m), "miangin": round(statistics.mean(m), raghm), "miane": round(statistics.median(m), raghm),
            "kamine": round(min(m), raghm), "bishine": round(max(m), raghm), "jam": round(sum(m), raghm)}


def chap(onvan, meghdar):
    print(f"{onvan}: {json.dumps(meghdar, ensure_ascii=False)}")


def bakhsh_etebar():
    e = khandan("etebar")
    if not e:
        return
    print("== etebar")
    chap("tedad", len(e))
    chap("hokmha", Counter(f"{r['drsynth']}/{r['drsynth_smt']}/{r['yekparche']}/{r['surdar']}" for r in e))
    chap("senario_kol", sum(r["senarioha"] for r in e))
    chap("senario_baze", [min(r["senarioha"] for r in e), max(r["senarioha"] for r in e)])
    chap("tarh_momayezi", sum(r["kol"] for r in e))
    chap("tavafogh_smt", sum(r["movafegh"] for r in e))
    chap("tavafogh_tarkibi", sum(r["movafegh_tarkibi"] for r in e))
    chap("tamiz", Counter(f"{r['tamiz']}/{r['tamiz_smt']}" for r in e))


def bakhsh_asli():
    asli = khandan("asli")
    if not asli:
        return {}
    print("== asli")
    d = [r["drsynth"] for r in asli]
    chap("hokmha", Counter(x["vaziat"] for x in d))
    chap("zaman", amar(x["zaman_kol"] for x in d))
    chap("tekrar", amar(x["tekrar"] for x in d))
    chap("senario", amar(x["senario"] for x in d))
    chap("log10_faza", amar((r["log10_senario"] for r in asli), 1))
    chap("ghid", amar(x["ghid"] for x in d))
    for noe in (None, "verified", "infeasible"):
        g = [x for x in d if noe is None or x["vaziat"] == noe]
        kol = sum(x["zaman_kol"] for x in g)
        chap(f"sahm_zaman_{noe}", {k: round(100 * sum(x[k] for x in g) / kol, 1)
                                    for k in ("zaman_sakht", "zaman_ramz", "zaman_rasti", "zaman_tashkhis")})
        chap(f"zaman_{noe}", amar(x["zaman_kol"] for x in g))
        chap(f"zaman_bedune_tashkhis_{noe}", amar(x["zaman_kol"] - x["zaman_tashkhis"] for x in g))
    chap("kondtarin", sorted(((x["zaman_kol"], r["topoloji"], r["bazr"], x["vaziat"]) for r, x in zip(asli, d)))[-4:])
    chap("mesal_dor_avval", amar(x["tarikhche"][0]["mesal"] for x in d if x["tarikhche"]))
    chap("khata_ghid", sum(x.get("khata_ghid", 0) for x in d))
    chap("momayezi_drsynth", [sum(x.get(k, 0) for x in d) for k in ("momayez_r1", "momayez_r2", "tarkibi_r1", "tarkibi_r2")])
    chap("peyvand_bein", {"kol": sum(r["peyvand_bein"] for r in asli), "kontroleri": sum(r["peyvand_kontroler"] for r in asli)})
    chap("jaryan", {"hassas": Counter(r["hassas"] for r in asli), "joft_taahod": sum(r["joft_taahod"] for r in asli),
                    "joft_kol": sum(r["joft_kol"] for r in asli), "tul_masir": amar(r["tul_masir"] for r in asli),
                    "masirha": amar(r["masirha"] for r in asli), "budje": amar(r["budje"] for r in asli)})
    for nam in ("OPP", "LINK", "PIN", "GREEDY"):
        for noe in (None, "verified", "infeasible"):
            g = [r for r in asli if noe is None or r["drsynth"]["vaziat"] == noe]
            taahod = sum(r["joft_taahod"] for r in g)
            kol = sum(r["joft_kol"] for r in g)
            r1 = sum(r[nam]["r1"] for r in g)
            chap(f"{nam}_{noe}", {
                "r1": r1, "darmaraz": round(100 * r1 / taahod, 1), "r2": sum(r[nam]["r2"] for r in g),
                "ghat": round(100 * sum(r[nam]["r2"] for r in g) / kol, 1),
                "r2_hassas": sum(r[nam]["r2_hassas"] for r in g),
                "dorost": sum(1 for r in g if r[nam]["r1"] == 0 and r[nam]["r2"] == 0 and r[nam]["khata_ghid"] == 0),
                "bedune_takhalof": sum(1 for r in g if r[nam]["r1"] == 0 and r[nam]["r2"] == 0),
                "bordar": {k: round(100 * sum(r[nam]["bordar"][k] for r in g) / max(r1, 1), 1)
                           for k in ("istaa", "aghabneshini", "jaygozini", "tozi_kelid")},
                "tavafogh": sum(1 for r in g if r[nam]["tavafogh"]),
                "zaman_smt": round(sum(r[nam]["zaman_momayez_smt"] for r in g), 1),
                "zaman_tarkibi": round(sum(r[nam]["zaman_momayez_tarkibi"] for r in g), 2)})
    hastehha = []
    for r in asli:
        if r["drsynth"]["vaziat"] != "infeasible":
            continue
        sh = Counter(k[0] for k in r["drsynth"]["hasteh"] or [])
        hastehha.append({"nemune": f"{r['topoloji']} {r['bazr']}", **sh,
                         "marahel_budje": sorted(int(k[1]) for k in r["drsynth"]["hasteh"] if k[0] == "budje"),
                         "tarmim": (r.get("tarmim") or {}).get("vaziat"),
                         "tarmim_zaman": (r.get("tarmim") or {}).get("zaman_kol"),
                         "tarmim_momayezi": [(r.get("tarmim") or {}).get(k) for k in
                                             ("momayez_r1", "momayez_r2", "tarkibi_r1", "tarkibi_r2", "khata_ghid")]})
    for h in hastehha:
        chap("hasteh", h)
    chap("andaze_hasteh", amar(sum(v for k, v in h.items() if k in ("mohlat", "budje", "dastresi", "takmil"))
                                for h in hastehha))
    takhir = []
    for r in asli:
        t = r.get("tarmim") or {}
        if t.get("taahod") is None:
            continue
        m = r["marahel"]
        kam = [(m + 1 if avval is None else avval) - mohlat for mohlat, avval in t["taahod"]]
        takhir.append({"joft": sum(kam), "jaryan": sum(1 for x in kam if x > 0), "lazem": sum(m + 1 - mo for mo, _ in t["taahod"])})
    chap("tarmim_takhir", {"joft": amar(x["joft"] for x in takhir), "jaryan": amar(x["jaryan"] for x in takhir),
                           "sahm": round(100 * sum(x["joft"] for x in takhir) / max(1, sum(x["lazem"] for x in takhir)), 1)})
    chap("tarmim_zaman", amar((r.get("tarmim") or {}).get("zaman_kol") for r in asli if r.get("tarmim")))
    return {(r["topoloji"], r["bazr"]): r for r in asli}


def bakhsh_surdar(asli):
    s = khandan("surdar_zoo")
    if not s or not asli:
        return
    print("== surdar_zoo")
    nesbat, radifha = [], []
    for r in s:
        a = asli[(r["topoloji"], r["bazr"])]["drsynth"]
        radifha.append((a["vaziat"], a["zaman_kol"], a["zaman_kol"] - a["zaman_tashkhis"], r["surdar"]["vaziat"],
                        r["surdar"]["zaman"], r["topoloji"], r["bazr"], r["surdar"].get("zaman_ramz")))
        nesbat.append(r["surdar"]["zaman"] / a["zaman_kol"])
    chap("tavafogh", sum(1 for x in radifha if x[0] == x[3]))
    chap("mohlat", sum(1 for x in radifha if x[3] == "timeout"))
    chap("zaman_surdar", amar(x[4] for x in radifha))
    chap("nesbat", amar(nesbat))
    chap("drsynth_saritar", sum(1 for x in nesbat if x > 1))
    if all(x[7] is not None for x in radifha):
        chap("sahm_ramz_surdar", round(100 * sum(x[7] for x in radifha) / sum(x[4] for x in radifha), 1))
    for noe in ("verified", "infeasible"):
        g = [x for x in radifha if x[0] == noe]
        chap(f"{noe}", {"drsynth": amar(x[1] for x in g), "surdar": amar(x[4] for x in g),
                        "nesbat": amar(x[4] / x[1] for x in g),
                        "surdar_saritar": sum(1 for x in g if x[4] < x[1]),
                        "nesbat_bedune_tashkhis": amar(x[4] / x[2] for x in g),
                        "surdar_saritar_bedune_tashkhis": [(x[5], x[6], round(x[2], 2), x[4]) for x in g if x[4] < x[2]]})
    chap("momayezi_surdar", Counter(str(r["surdar"].get("tavafogh")) for r in s))


def bakhsh_meghyas():
    m = khandan("meghyas")
    if not m:
        return
    print("== meghyas")
    s = {r["kelid"]: r for r in khandan("meghyas_surdar")}
    goroohha = {}
    for r in m:
        t = {k: v for k, v in r["taghirat"].items() if k not in ("noe", "mohlatha")}
        goroohha.setdefault((r["n"], json.dumps(t, sort_keys=True)), []).append(r)
    for kelid in sorted(goroohha):
        g = goroohha[kelid]
        d = [r["drsynth"] for r in g]
        su = [s[r["kelid"]]["surdar"] for r in g if r["kelid"] in s]
        chap(str(kelid), {"hokm": Counter(x["vaziat"] for x in d), "zaman": amar(x["zaman_kol"] for x in d),
                          "sakht": round(statistics.mean(x["zaman_sakht"] for x in d), 2),
                          "rasti": round(statistics.mean(x["zaman_rasti"] for x in d), 3),
                          "ramz": round(statistics.mean(x["zaman_ramz"] for x in d), 2),
                          "L": g[0]["L"], "log10": round(statistics.mean(r["log10_senario"] for r in g), 0),
                          "surdar": amar(x["zaman"] for x in su),
                          "surdar_hokm": Counter(x["vaziat"] for x in su),
                          "tavafogh": sum(1 for r in g if r["kelid"] in s and s[r["kelid"]]["surdar"]["vaziat"] == r["drsynth"]["vaziat"]),
                          "momayezi": [sum((x.get(k) or 0) for x in d) for k in ("momayez_r1", "momayez_r2", "tarkibi_r1", "tarkibi_r2")]})
    hame = [(s[r["kelid"]]["surdar"]["zaman"] / r["drsynth"]["zaman_kol"]) for r in m if r["kelid"] in s]
    chap("nesbat_surdar", amar(hame))
    chap("drsynth_saritar", [sum(1 for x in hame if x > 1), len(hame)])


def bakhsh_khata():
    kh = khandan("khata_k")
    if not kh:
        return
    print("== khata_k")
    goroohha = {}
    for r in kh:
        t = r["taghirat"]
        goroohha.setdefault((r["n"], t["k"], t["rastigar"]), []).append(r)
    for kelid in sorted(goroohha):
        d = [r["drsynth"] for r in goroohha[kelid]]
        chap(str(kelid), {"hokm": Counter(x["vaziat"] for x in d), "zaman": round(statistics.mean(x["zaman_kol"] for x in d), 2),
                          "rasti": round(statistics.mean(x["zaman_rasti"] for x in d), 3),
                          "sakht": round(statistics.mean(x["zaman_sakht"] for x in d), 2),
                          "tekrar": round(statistics.mean(x["tekrar"] for x in d), 1),
                          "log10": round(statistics.mean(r["log10_senario"] for r in goroohha[kelid]), 1)})
    hokm = {}
    for r in kh:
        t = r["taghirat"]
        hokm.setdefault((r["n"], r["bazr"], t["k"]), set()).add(r["drsynth"]["vaziat"])
    chap("hokm_yeksan", all(len(v) == 1 for v in hokm.values()))


def bakhsh_hazf(asli):
    h = khandan("hazf")
    if not h or not asli:
        return
    print("== hazf")
    paye = {(r["topoloji"], r["bazr"]): r for r in h if r["gune"] == "kamel"}
    chap("tedad", Counter(r["gune"] for r in h))
    for gune in sorted({r["gune"] for r in h} - {"kamel"}):
        marja = paye
        if gune == "rastigar_smt_bedune_tamim":
            marja = {(r["topoloji"], r["bazr"]): r for r in h if r["gune"] == "rastigar_smt"}
        khoruji = {}
        for noe in ("verified", "infeasible"):
            g = [r for r in h if r["gune"] == gune and asli[(r["topoloji"], r["bazr"])]["drsynth"]["vaziat"] == noe]
            tamam = [r for r in g if r["vaziat"] != "timeout"]
            khoruji[noe] = {"zaman": amar(r["zaman_kol"] / marja[(r["topoloji"], r["bazr"])]["zaman_kol"] for r in g),
                            "tekrar": amar(r["tekrar"] / marja[(r["topoloji"], r["bazr"])]["tekrar"] for r in tamam),
                            "senario": amar(r["senario"] / marja[(r["topoloji"], r["bazr"])]["senario"] for r in tamam),
                            "mohlat": [(r["topoloji"], r["bazr"]) for r in g if r["vaziat"] == "timeout"],
                            "hokm_motafavet": [(r["topoloji"], r["bazr"]) for r in tamam
                                               if r["vaziat"] != marja[(r["topoloji"], r["bazr"])]["vaziat"]]}
        g = [r for r in h if r["gune"] == gune]
        khoruji["jam"] = [round(sum(r["zaman_kol"] for r in g), 1),
                          round(sum(marja[(r["topoloji"], r["bazr"])]["zaman_kol"] for r in g), 1)]
        khoruji["senario"] = [round(statistics.mean(r["senario"] for r in g), 1),
                              round(statistics.mean(marja[(r["topoloji"], r["bazr"])]["senario"] for r in g), 1)]
        ghatebe = sorted(((r["zaman_kol"] / marja[(r["topoloji"], r["bazr"])]["zaman_kol"], r["topoloji"], r["bazr"],
                           r["zaman_kol"], marja[(r["topoloji"], r["bazr"])]["zaman_kol"]) for r in g))
        khoruji["kamtarin"] = [(round(a, 2), b, c, d, e) for a, b, c, d, e in ghatebe[:2]]
        khoruji["bishtarin"] = [(round(a, 2), b, c, d, e) for a, b, c, d, e in ghatebe[-2:]]
        chap(gune, khoruji)


def bakhsh_budje():
    b = khandan("budje")
    if not b:
        return
    print("== budje")
    for z in sorted({r["zarib"] for r in b}):
        g = [r for r in b if r["zarib"] == z]
        nash = [r for r in g if r["vaziat"] == "infeasible"]
        anva = Counter()
        for r in nash:
            anva.update(r["anva_hasteh"])
        chap(str(z), {"verified": sum(r["vaziat"] == "verified" for r in g), "kol": len(g),
                      "GREEDY": sum(1 for r in g if r["payeha"]["GREEDY"]["r1"] == 0 and r["payeha"]["GREEDY"]["r2"] == 0
                                    and r["payeha"]["GREEDY"]["khata_ghid"] == 0),
                      "GREEDY_r1": sum(r["payeha"]["GREEDY"]["r1"] for r in g),
                      "PIN": sum(1 for r in g if r["payeha"]["PIN"]["r1"] == 0 and r["payeha"]["PIN"]["r2"] == 0
                                 and r["payeha"]["PIN"]["khata_ghid"] == 0),
                      "hasteh": {k: round(v / max(1, len(nash)), 1) for k, v in anva.items()},
                      "zaman": amar(r["zaman_kol"] for r in g)})
    nash = [r for r in b if r["vaziat"] == "infeasible"]
    chap("nashodani", {"tedad": len(nash), "andaze_hasteh": amar(sum(r["anva_hasteh"].values()) for r in nash),
                       "zaman": amar(r["zaman_kol"] for r in nash)})
    shod = [r for r in b if r["vaziat"] == "verified"]
    chap("shodani", {"tedad": len(shod),
                     "GREEDY": sum(1 for r in shod if r["payeha"]["GREEDY"]["r1"] == 0 and r["payeha"]["GREEDY"]["r2"] == 0
                                   and r["payeha"]["GREEDY"]["khata_ghid"] == 0)})


def bakhsh_behine():
    b = [r for r in khandan("behine") if r.get("behine")]
    if not b:
        return
    print("== behine")
    saghf = sum(r["joft_saghf"] for r in b)
    chap("tedad", len(b))
    chap("joft", {"mohlat": sum(r["joft_mohlat"] for r in b), "zemni": sum(r["emkan"]["joft_zemni"] for r in b),
                  "behine": sum(r["behine"]["joft"] for r in b), "saghf": saghf})
    chap("sahm", {"mohlat": round(100 * sum(r["joft_mohlat"] for r in b) / saghf, 1),
                  "zemni": round(100 * sum(r["emkan"]["joft_zemni"] for r in b) / saghf, 1),
                  "behine": round(100 * sum(r["behine"]["joft"] for r in b) / saghf, 1)})
    chap("har_nemune", {"mohlat": amar(r["joft_mohlat"] for r in b), "behine": amar(r["behine"]["joft"] for r in b),
                        "afzayesh_darsad": amar((100 * (r["behine"]["joft"] - r["joft_mohlat"]) / r["joft_mohlat"] for r in b), 0)})
    chap("zaman", {"emkan": amar(r["emkan"]["zaman_kol"] for r in b), "behine": amar(r["behine"]["zaman_kol"] for r in b),
                   "nesbat": amar(r["behine"]["zaman_kol"] / r["emkan"]["zaman_kol"] for r in b)})
    zood_b = [mohlat - avval for r in b for mohlat, avval in r["behine"]["taahod"]]
    zood_z = [max(0, mohlat - avval) for r in b for mohlat, avval in r["emkan"]["zemni"]]
    chap("zoodtar", {"behine": amar(zood_b), "zemni": amar(zood_z), "nemudar_behine": sorted(Counter(zood_b).items()),
                     "nemudar_zemni": sorted(Counter(zood_z).items())})
    chap("momayezi", [sum((r["behine"].get(k) or 0) for r in b) for k in ("momayez_r1", "momayez_r2", "tarkibi_r1", "tarkibi_r2", "khata_ghid")])
    bozorg = [r for r in b if r["N"] > 92]
    chap("bozorg", {"tedad": len(bozorg), "mohlat": sum(r["joft_mohlat"] for r in bozorg),
                    "behine": sum(r["behine"]["joft"] for r in bozorg), "saghf": sum(r["joft_saghf"] for r in bozorg),
                    "zaman": amar(r["behine"]["zaman_kol"] for r in bozorg)})


def bakhsh_hassasiat():
    h = khandan("hassasiat")
    if not h:
        return
    print("== hassasiat")
    for gune in ("darmaraz", "kelid", "shekanande"):
        for z in sorted({r["zarib"] for r in h if r["gune"] == gune}):
            g = [r for r in h if r["gune"] == gune and r["zarib"] == z]
            taahod = sum(r["joft_taahod"] for r in g)
            kol = sum(r["joft_kol"] for r in g)
            shod = [r for r in g if r["drsynth"]["vaziat"] == "verified"]
            chap(f"{gune} {z}", {
                "verified": len(shod), "kol": len(g),
                "zaman": round(statistics.mean(r["drsynth"]["zaman_kol"] for r in g), 2),
                "tekrar": round(statistics.mean(r["drsynth"]["tekrar"] for r in g), 1),
                "log10": round(statistics.mean(r["log10_senario"] for r in g), 0),
                "OPP": round(100 * sum(r["payeha"]["OPP"]["r1"] for r in g) / taahod, 1),
                "LINK": round(100 * sum(r["payeha"]["LINK"]["r1"] for r in g) / taahod, 1),
                "LINK_ghat": round(100 * sum(r["payeha"]["LINK"]["r2"] for r in g) / kol, 1),
                "PIN_ghat": round(100 * sum(r["payeha"]["PIN"]["r2"] for r in g) / kol, 1),
                "GREEDY_dorost": sum(1 for r in g if r["payeha"]["GREEDY"]["r1"] == 0 and r["payeha"]["GREEDY"]["r2"] == 0),
                "GREEDY_dorost_shodani": sum(1 for r in shod if r["payeha"]["GREEDY"]["r1"] == 0 and r["payeha"]["GREEDY"]["r2"] == 0),
                "tozi_kelid_OPP": round(100 * sum(r["payeha"]["OPP"]["bordar"]["tozi_kelid"] for r in g)
                                        / max(1, sum(r["payeha"]["OPP"]["r1"] for r in g)), 1),
                "drsynth_takhalof": sum((r["drsynth"].get("tarkibi_r1") or 0) + (r["drsynth"].get("tarkibi_r2") or 0) for r in g)})


def bakhsh_hallal():
    h = khandan("hallalha")
    if not h:
        return
    print("== hallalha")
    for r in sorted(h, key=lambda r: r["N"]):
        chap(r["topoloji"], {"N": r["N"], "log10": r["log10_senario"], "drsynth": r["drsynth"], "surdar": r["surdar"],
                             "yekparche": r["yekparche"]})


if __name__ == "__main__":
    bakhsh_etebar()
    asli = bakhsh_asli()
    bakhsh_surdar(asli)
    bakhsh_hallal()
    bakhsh_meghyas()
    bakhsh_khata()
    bakhsh_hazf(asli)
    bakhsh_budje()
    bakhsh_behine()
    bakhsh_hassasiat()
