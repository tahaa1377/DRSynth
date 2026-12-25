from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

INJA = os.path.dirname(os.path.abspath(__file__))
RISHE = os.path.dirname(INJA)
sys.path.insert(0, INJA)
sys.path.insert(0, RISHE)

from payeh_istaa import TOPOLOJIHA

NATAYEJ = os.path.join(RISHE, "natayej")
NAMHA = {1: "vaghei", 3: "vaghei_se_barabar"}
RAHBORDHA = ("OPP", "DEPEND", "STATIC", "LINK", "PIN", "GATE", "GREEDY")


def kar(topoloji, bazr, zarib=1):
    from drsynth import ejraye_halghe
    from drsynth.madel import barresi_ghiud
    from drsynth.payeha import PAYEHA, PAYEHA_EZAFE
    from drsynth.rastiazma import Rastiazma
    from drsynth.sahih import ejraye_halghe_sahih
    from drsynth.shabake import VAGHEI, nemune_vaghei
    from drsynth.tarkibi import RastiazmaTarkibi
    from tashkhis_gostarde import momayezi

    shoroo = time.time()
    nemune = nemune_vaghei(topoloji, bazr=bazr, nesbat_ghadimi=round(zarib * VAGHEI["nesbat_ghadimi"], 6))
    m = nemune.tedad_peyvand
    lazem = {(f.shenase, t) for f in nemune.hassasha for t in nemune.T if t >= f.mohlat}
    khoruji = {"topoloji": topoloji, "bazr": bazr, "N": nemune.tedad_svich, "L": m, "hassas": len(nemune.hassasha),
               "darmaraz_peyvand": sum(x < m for x in nemune.darmaraz), "darmaraz_kontrol": sum(x >= m for x in nemune.darmaraz),
               "shekanande": len(nemune.shekanande), "ghadimi": len(nemune.ghadimi),
               "joft_lazem": len(lazem), "joft_kol": len(nemune.jaryanha) * len(nemune.T)}
    natije = ejraye_halghe(nemune)
    khoruji["drsynth"] = {"vaziat": natije.vaziat, "tekrar": natije.tekrar, "senario": natije.tedad_senario, "zaman": round(natije.zaman_kol, 3)}
    if natije.siasat is not None:
        khoruji["drsynth"]["momayez"] = momayezi(nemune, natije.siasat, False)
    dovom = ejraye_halghe_sahih(nemune)
    khoruji["sahih"] = {"vaziat": dovom["vaziat"], "zaman": round(dovom["zaman"], 3)}
    if natije.vaziat == "infeasible":
        khoruji["hasteh"] = [list(map(str, x)) for x in natije.hasteh]
        tarmim = ejraye_halghe(nemune, halat="tarmim", ba_tashkhis=False)
        khoruji["tarmim"] = {"vaziat": tarmim.vaziat}
        if tarmim.siasat is not None:
            khoruji["tarmim"].update(joft=sum(tarmim.siasat.taahod[f.shenase][t] for f in nemune.hassasha for t in nemune.T),
                                     momayez=momayezi(nemune, tarmim.siasat, True))
    tarkibi, rastiazma = RastiazmaTarkibi(nemune), Rastiazma(nemune)
    tabeha = {**PAYEHA, **PAYEHA_EZAFE}
    for nam in RAHBORDHA:
        siasat = tabeha[nam](nemune)
        a, b = tarkibi.momayezi(siasat), rastiazma.momayezi_sari(siasat)
        motaahed = {(f.shenase, t) for f in nemune.hassasha for t in nemune.T if siasat.taahod[f.shenase][t]}
        khataha = barresi_ghiud(nemune, siasat)
        khoruji[nam] = {"r1": len(a["r1"]), "r2": len(a["r2"]), "motaahed": len(motaahed), "dir": len(lazem - motaahed),
                        "khata_digar": sum(not x.startswith("mohlat") for x in khataha),
                        "tavafogh": set(a["r1"]) == set(b["r1"]) and set(a["r2"]) == set(b["r2"])}
    khoruji["zaman_divar"] = round(time.time() - shoroo, 1)
    return khoruji


def ejra_dar_process(topoloji, bazr, zarib):
    khorooji = subprocess.run([sys.executable, os.path.abspath(__file__), "--kar", topoloji, str(bazr), "--zarib", str(zarib)], env=dict(os.environ, PYTHONHASHSEED="0"),
                              capture_output=True, text=True, check=True).stdout
    return json.loads(khorooji.strip().splitlines()[-1])


def baze(radifha, meghdar, bazr=0, tekrar=4000):
    tasadofi = random.Random(bazr)
    goroohha = {}
    for r in radifha:
        goroohha.setdefault(r["topoloji"], []).append(r)
    kelidha = sorted(goroohha)
    natije = []
    for _ in range(tekrar):
        nemune = [x for k in tasadofi.choices(kelidha, k=len(kelidha)) for x in goroohha[k]]
        natije.append(meghdar(nemune))
    natije.sort()
    return natije[int(0.025 * tekrar)], natije[int(0.975 * tekrar) - 1]


def kholase(zarib):
    nam_file = NAMHA[zarib]
    r = [json.loads(x) for x in open(os.path.join(NATAYEJ, nam_file + ".jsonl"))]
    lazem, kol = sum(x["joft_lazem"] for x in r), sum(x["joft_kol"] for x in r)
    shodani = [x for x in r if x["drsynth"]["vaziat"] == "verified"]
    khat = [f"instances {len(r)}, feasible {len(shodani)}, equal to the second engine {sum(x['drsynth']['vaziat'] == x['sahih']['vaziat'] for x in r)}, "
            f"plans without violation {sum(not any(x['drsynth']['momayez'].values()) for x in shodani)}, "
            f"infeasible with core and verified repair {sum(bool(x['hasteh']) and x['tarmim']['vaziat'] == 'verified' and not any(x['tarmim']['momayez'].values()) for x in r if 'tarmim' in x)}",
            f"time mean {sum(x['drsynth']['zaman'] for x in r) / len(r):.2f} s, longest {max(x['drsynth']['zaman'] for x in r):.2f} s, iterations up to {max(x['drsynth']['tekrar'] for x in r)}, "
            f"scenarios up to {max(x['drsynth']['senario'] for x in r)}",
            f"exposed links {100 * sum(x['darmaraz_peyvand'] for x in r) / sum(x['L'] for x in r):.1f} %, exposed control channels {100 * sum(x['darmaraz_kontrol'] for x in r) / sum(x['N'] for x in r):.1f} %, "
            f"fragile channels {sum(x['shekanande'] for x in r)}, legacy {100 * sum(x['ghadimi'] for x in r) / sum(x['N'] for x in r):.1f} %"]
    natije = {"shodani": len(shodani), "tedad": len(r)}
    for nam in RAHBORDHA:
        afsha = lambda q: 100 * sum(x[nam]["r1"] for x in q) / max(1, sum(x[nam]["motaahed"] for x in q))
        ghat = lambda q: 100 * sum(x[nam]["r2"] for x in q) / sum(x["joft_kol"] for x in q)
        dir_ = lambda q: 100 * sum(x[nam]["dir"] for x in q) / sum(x["joft_lazem"] for x in q)
        dorost = sum(x[nam]["r1"] == x[nam]["r2"] == x[nam]["dir"] == x[nam]["khata_digar"] == 0 for x in shodani)
        a, b = baze(r, afsha)
        khat.append(f"{nam}: exposed {afsha(r):.1f} [{a:.1f}, {b:.1f}], outage {ghat(r):.2f}, missed {dir_(r):.1f}, correct {dorost} of {len(shodani)}, "
                    f"verifiers agree {sum(x[nam]['tavafogh'] for x in r)}, other violations {sum(x[nam]['khata_digar'] for x in r)}")
        natije[nam] = {"afsha": afsha(r), "baze": [a, b], "ghat": ghat(r), "dir": dir_(r), "dorost": dorost}
    hame = sum(any(x[n]["r1"] == x[n]["r2"] == x[n]["dir"] == x[n]["khata_digar"] == 0 for n in RAHBORDHA) for x in shodani)
    khat.append(f"portfolio of all seven strategies correct on {hame} of {len(shodani)}")
    natije["hame"] = hame
    with open(os.path.join(NATAYEJ, f"kholase_{nam_file}.txt"), "w") as f:
        f.write("\n".join(khat) + "\n")
    with open(os.path.join(NATAYEJ, f"kholase_{nam_file}.json"), "w") as f:
        json.dump(natije, f, indent=1)
    print("\n".join(khat))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kar", nargs=2)
    p.add_argument("--kholase", action="store_true")
    p.add_argument("--kargar", type=int, default=2)
    p.add_argument("--zarib", type=int, choices=sorted(NAMHA), default=1)
    a = p.parse_args()
    if a.kar:
        print(json.dumps(kar(a.kar[0], int(a.kar[1]), a.zarib)))
        return
    if not a.kholase:
        with ThreadPoolExecutor(max_workers=a.kargar) as ex, open(os.path.join(NATAYEJ, NAMHA[a.zarib] + ".jsonl"), "w") as khoruji:
            for r in ex.map(lambda k: ejra_dar_process(*k), [(t, b, a.zarib) for t in TOPOLOJIHA for b in range(1, 11)]):
                khoruji.write(json.dumps(r) + "\n")
                khoruji.flush()
                print(r["topoloji"], r["bazr"], r["drsynth"]["vaziat"], r["sahih"]["vaziat"], *(f"{n} {r[n]['r1']}/{r[n]['motaahed']}" for n in RAHBORDHA), r["zaman_divar"], flush=True)
    kholase(a.zarib)


if __name__ == "__main__":
    main()
