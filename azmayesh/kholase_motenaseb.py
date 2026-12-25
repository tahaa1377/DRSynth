from __future__ import annotations

import json
import os
from collections import defaultdict

INJA = os.path.dirname(os.path.abspath(__file__))
NATAYEJ = os.path.join(os.path.dirname(INJA), "natayej")


def main():
    radifha = [json.loads(l) for l in open(os.path.join(NATAYEJ, "meghyas_motenaseb.jsonl")) if l.strip()]
    khata = [r for r in radifha if r.get("khata")]
    goroh = defaultdict(list)
    for r in radifha:
        if not r.get("khata"):
            goroh[r["n"]].append(r)
    khat = [f"runs {len(radifha)}, failed runs {len(khata)}"]
    for n in sorted(goroh):
        g = sorted(goroh[n], key=lambda r: r["bazr"])
        d = [r["drsynth"] for r in g]
        zaman = [x["zaman_kol"] for x in d]
        hokm = defaultdict(int)
        for x in d:
            hokm[x["vaziat"]] += 1
        momayez = [(x.get("momayez_r1"), x.get("momayez_r2"), x.get("tarkibi_r1"), x.get("tarkibi_r2"),
                    x.get("khata_ghid")) for x in d if x["vaziat"] == "verified"]
        khat.append(f"BA-{n}, {g[0]['taghirat'].get('tedad_jaryan')} flows: verdicts {dict(hokm)}, "
                    f"time mean {sum(zaman) / len(zaman):.2f} min {min(zaman):.2f} max {max(zaman):.2f} s, "
                    f"iterations {[x['tekrar'] for x in d]}, scenarios {[x['senario'] for x in d]}, "
                    f"audits of verified plans (SMT r1, r2, combinatorial r1, r2, constraint violations) {momayez}")
    with open(os.path.join(NATAYEJ, "kholase_motenaseb.txt"), "w") as f:
        f.write("\n".join(khat) + "\n")
    print("\n".join(khat))


if __name__ == "__main__":
    main()
