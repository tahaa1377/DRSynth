from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, RISHE)

from drsynth.madel import Jaryan, Nemune, Senario, Siasat, marja_natije_jaryan

NATAYEJ = os.path.join(RISHE, "natayej")
TOPOLOJIHA = ["Abilene", "Garr201201", "AttMpls", "Bics", "Janetbackbone", "Geant2012", "Bellcanada",
              "Surfnet", "Dfn", "Uninett2011", "Colt", "Interoute", "Deltacom", "Ion", "GtsCe", "Cogentco"]


def nemune_az(dade):
    jaryanha = [Jaryan(f["shenase"], f["masirha_gereh"][0][0], f["masirha_gereh"][0][-1], f["hassas"], f["mohlat"],
                       tuple(tuple(p) for p in f["masirha"]), tuple(tuple(p) for p in f["masirha_gereh"]))
                for f in dade["jaryanha"]]
    return Nemune(dade["topoloji"], dade["tedad_svich"], dade["tedad_kontroler"], [tuple(e) for e in dade["peyvandha"]],
                  dade["tozi_kelid"], dade["kontroler_svich"], frozenset(dade["darmaraz"]), frozenset(dade["shekanande"]),
                  frozenset(), {}, frozenset(), jaryanha, dade["marahel"], [])


def siasat_az(barname, T):
    def radif(v):
        return [v is not None and t >= v for t in T]
    nasb = {tuple(int(q) for q in k.split(",")): [bool(x) for x in v] for k, v in barname["nasb"].items()}
    return Siasat({int(d): radif(v) for d, v in barname["artegha"].items()},
                  {int(x): radif(v) for x, v in barname["sanjagh"].items()}, nasb,
                  {int(f): [bool(x) for x in v] for f, v in barname["taahod"].items()})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--vorudi", default=os.path.join(NATAYEJ, "shabihsaz_vorudi"))
    p.add_argument("--natije", default=os.path.join(NATAYEJ, "shabihsaz"))
    p.add_argument("--khoruji", default=os.path.join(NATAYEJ, "kholase_shabihsaz.txt"))
    p.add_argument("--jadval", default=os.path.join(RISHE, "jadvalha", "jadval_shabihsaz.tex"))
    a = p.parse_args()
    khat = []

    def b(*x):
        khat.append(" ".join(str(y) for y in x))

    kol = Counter()
    natije_rahbord = defaultdict(Counter)
    salam = {"salam_hibrid": set(), "salam_klasik": set()}
    noskhe, miyani = set(), set()
    radifha = []
    for topoloji in TOPOLOJIHA:
        masir = os.path.join(a.natije, topoloji + ".jsonl")
        if not os.path.exists(masir):
            continue
        dade = json.load(open(os.path.join(a.vorudi, topoloji + ".json")))
        nemune = nemune_az(dade)
        siasatha = {k: siasat_az(v, nemune.T) for k, v in dade["barnameha"].items()}
        shomar, mahalli = Counter(), defaultdict(Counter)
        for line in open(masir):
            r = json.loads(line)
            if r["noe"] == "barpa":
                shomar["barpa"] += 1
                shomar["tls_barpa"] += r["tls"]
                shomar["barpa_naghes"] += int(r["bala"] != r["kanal"])
                if "sanjagh_rad" in r:
                    shomar["sanjagh_rad"] += r["sanjagh_rad"][0]
                    shomar["sanjagh_kol"] += r["sanjagh_rad"][1]
                    shomar["azad_ghabul"] += r["azad_ghabul"][0]
                    shomar["azad_kol"] += r["azad_ghabul"][1]
                continue
            if r["noe"] == "amar":
                for k in salam:
                    salam[k] |= set(r[k])
                shomar["bi_aramesh"] += r["bi_aramesh"]
                shomar["tekrar"] += r.get("tekrar", 0)
                shomar["dastdad_gerefte"] += r["dastdad_gerefte"]
                shomar["miyani_gerefte"] += r.get("miyani_gerefte", 0)
                shomar["esp"] += r.get("esp", 0)
                shomar["ike"] += sum(r.get("ike", {}).values())
                miyani |= set(r.get("miyani_andaze", ()))
                noskhe.add((r["openssl"], r["python"]) + ((r["ovs"],) if "ovs" in r else ()))
                shomar["tekrar_kavosh"] += r.get("tekrar_kavosh", 0)
                shomar["khata_of"] += r.get("khata_of", 0)
                shomar["tekrar_ghavaed"] += r.get("tekrar_ghavaed", 0)
                shomar["ghavaed"] += r.get("ghavaed", 0)
                continue
            if r["noe"] == "noskhe":
                noskhe.add((r["strongswan"],))
                shomar["charon"] += r["charon"]
                shomar["mahalli"] += r["mahalli"]
                continue
            e = dade["ejraha"][r["shomare"]]
            siasat = siasatha[e["rahbord"]]
            s = Senario(*(frozenset(e["senario"][k]) for k in ("kharab", "dastdad", "koshte")))
            shomar["ejra"] += 1
            for f, kod in zip(nemune.jaryanha, r["natije"]):
                resid, i, mahfuz = marja_natije_jaryan(nemune, siasat, f, e["t"], s)
                pishbini = 2 * i + int(mahfuz) if resid else -1
                shomar["natije"] += 1
                shomar["hamkhan"] += int(pishbini == kod)
                motaahed = siasat.taahod[f.shenase][e["t"]]
                afsha = motaahed and kod >= 0 and kod % 2 == 0
                if e["rahbord"] == "DRSynth":
                    shomar["afsha_drsynth"] += int(afsha)
                    if e["noe"] != "hamle":
                        shomar["ghat_drsynth"] += int(kod == -1)
                if f.shenase == e["jaryan"]:
                    natije_rahbord[e["rahbord"]][e["noe"]] += 1
                    movafagh = int(afsha if e["noe"] == "hamle" else kod == -1)
                    natije_rahbord[e["rahbord"]][e["noe"] + "_movafagh"] += movafagh
                    mahalli[e["rahbord"]]["movafagh"] += movafagh
                    mahalli[e["rahbord"]]["kol"] += 1
            natije_rahbord[e["rahbord"]]["ejra_" + e["noe"]] += 1
        b(f"{topoloji} seed {dade['bazr']}: networks {shomar['barpa']}, runs {shomar['ejra']}, flow outcomes {shomar['natije']}, "
          f"equal to the model {shomar['hamkhan']}, incomplete set-ups {shomar['barpa_naghes']}, waits that hit the time limit {shomar['bi_aramesh']}, repeated session set-ups {shomar['tekrar']}")
        kol.update(shomar)
        khaneha = [f"{topoloji} {dade['bazr']}", str(dade["tedad_svich"]), str(len(dade["peyvandha"]) + dade["tedad_svich"]),
                   f"{shomar['ejra']:,}", f"{shomar['natije']:,}", f"{shomar['hamkhan']:,}"]
        khaneha += [f"{mahalli[n]['movafagh']} of {mahalli[n]['kol']}" for n in ("OPP", "DEPEND", "STATIC", "LINK", "PIN", "DRSynth")]
        radifha.append(" & ".join(khaneha) + " \\\\")
    b(f"all: networks {kol['barpa']}, runs {kol['ejra']}, flow outcomes {kol['natije']}, equal to the model {kol['hamkhan']}, "
      f"differing {kol['natije'] - kol['hamkhan']}")
    if kol["ghavaed"]:
        b(f"rules and groups installed over OpenFlow {kol['ghavaed']}, OpenFlow errors {kol['khata_of']}, "
          f"repeated installations {kol['tekrar_ghavaed']}, repeated probing rounds {kol['tekrar_kavosh']}")
        zamanha = sorted(z for t in TOPOLOJIHA if os.path.exists(os.path.join(a.natije, t + ".jsonl")) for z in
                         (json.loads(x).get("zaman") for x in open(os.path.join(a.natije, t + ".jsonl")) if '"barpa"' in x))
        b(f"change to a new phase in seconds: median {zamanha[len(zamanha) // 2]:.2f}, longest {zamanha[-1]:.2f}")
    if kol["charon"]:
        b(f"IKE daemons {kol['charon']}, IPsec links {kol['mahalli']}, IKE messages {kol['ike']}, ESP packets {kol['esp']}, "
          f"dropped messages with the ML-KEM exchange {kol['miyani_gerefte']}, their largest datagram {max(miyani)} bytes")
    b(f"TLS sessions of the set-ups {kol['tls_barpa']}, disrupted hybrid handshakes {kol['dastdad_gerefte']}")
    for rahbord, c in natije_rahbord.items():
        b(f"{rahbord}: attack runs {c['ejra_hamle']}, target exposed {c['hamle_movafagh']} of {c['hamle']} | "
          f"benign runs {c['ejra_bikhatar']}, target disconnected {c['bikhatar_movafagh']} of {c['bikhatar']} | nominal runs {c['ejra_adi']}")
    b(f"DRSynth: committed flows exposed in any run {kol['afsha_drsynth']}, flows disconnected in nominal or benign runs {kol['ghat_drsynth']}")
    b(f"negative test: pinned channels that refuse a classical offer {kol['sanjagh_rad']} of {kol['sanjagh_kol']}, "
      f"unpinned capable channels that accept it {kol['azad_ghabul']} of {kol['azad_kol']}")
    b(f"ClientHello bytes: hybrid {sorted(salam['salam_hibrid'])}, classical {sorted(salam['salam_klasik'])}")
    b("versions:", sorted(noskhe))
    with open(a.khoruji, "w") as f:
        f.write("\n".join(khat) + "\n")
    paye = os.path.splitext(a.khoruji)[0]
    natije = {n: [natije_rahbord[n]["bikhatar_movafagh" if n == "PIN" else "hamle_movafagh"], natije_rahbord[n]["bikhatar" if n == "PIN" else "hamle"]]
              for n in ("OPP", "STATIC", "DEPEND", "LINK", "PIN", "DRSynth")}
    natije["kol"] = {k: kol[k] for k in ("ejra", "natije", "hamkhan", "sanjagh_rad", "sanjagh_kol", "azad_ghabul", "azad_kol", "barpa", "tls_barpa",
                                         "afsha_drsynth", "ghat_drsynth", "barpa_naghes", "bi_aramesh", "tekrar", "tekrar_kavosh", "tekrar_ghavaed", "khata_of", "ghavaed", "charon", "mahalli", "ike", "esp", "miyani_gerefte")}
    natije["kol"]["shabake"] = len(radifha)
    if miyani:
        natije["kol"]["miyani_andaze"] = max(miyani)
    natije["salam"] = {k: sorted(v) for k, v in salam.items()}
    with open(paye + ".json", "w") as f:
        json.dump(natije, f, indent=1)
    jam = ["All networks", "", "", f"{kol['ejra']:,}", f"{kol['natije']:,}", f"{kol['hamkhan']:,}"]
    jam += [f"{natije[n][0]:,} of {natije[n][1]:,}" for n in ("OPP", "DEPEND", "STATIC", "LINK", "PIN", "DRSynth")]
    sar_ha = ["& & & & \\multicolumn{2}{c}{\\textbf{Flow outcomes}} & \\multicolumn{4}{c}{\\textbf{Attacks that exposed their target}} & \\textbf{Outages} & \\textbf{Exposed} \\\\",
              "\\cmidrule(lr){5-6}\\cmidrule(lr){7-10}\\cmidrule(lr){11-11}\\cmidrule(l){12-12}",
              " & ".join("\\textbf{" + x + "}" for x in ("Instance", "Switches", "Channels", "Runs", "Total", "As modeled", "OPP", "DEPEND",
                                                       "STATIC", "LINK", "PIN", "DRSynth")) + " \\\\"]
    with open(a.jadval, "w") as f:
        f.write("\n".join(["\\begin{tabularx}{\\linewidth}{@{}lZZZZZZZZZZ>{\\Centering\\arraybackslash}p{0.08\\linewidth}@{}}", "\\toprule"] + sar_ha + ["\\midrule"] + radifha
                          + ["\\midrule", " & ".join(jam) + " \\\\", "\\bottomrule", "\\end{tabularx}"]) + "\n")
    print("\n".join(khat))


if __name__ == "__main__":
    main()
