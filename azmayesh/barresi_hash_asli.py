import json
import os
import subprocess
import sys

RISHE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NATAYEJ = os.path.join(RISHE, "natayej")

KAR = r"""
import json, sys
sys.path[:0] = [sys.argv[1], sys.argv[1] + '/azmayesh']
import ejra

def bedune_zaman(o):
    if isinstance(o, dict):
        return {k: bedune_zaman(v) for k, v in o.items()
                if not (k.startswith('zaman') or k in ('tarikhche', 'kelid', 'ghid'))}
    if isinstance(o, list):
        return [bedune_zaman(v) for v in o]
    return o

bazr = int(sys.argv[2])
r = bedune_zaman(ejra.kar_asli('Garr201201', bazr))
o = [json.loads(l) for l in open(sys.argv[3])]
o = bedune_zaman([x for x in o if x['topoloji'] == 'Garr201201' and x['bazr'] == bazr][0])
payeha = ('OPP', 'LINK', 'PIN', 'GREEDY')
print(json.dumps({'bazr': bazr, 'yeksan': r == o,
                  'vaziat': r['drsynth']['vaziat'], 'vaziat_zakhire': o['drsynth']['vaziat'],
                  'hasteh': r['drsynth'].get('hasteh'), 'hasteh_zakhire': o['drsynth'].get('hasteh'),
                  'tarmim_joft': (r.get('tarmim') or {}).get('joft'),
                  'tarmim_joft_zakhire': (o.get('tarmim') or {}).get('joft'),
                  **{p + '_r1': r[p]['r1'] for p in payeha}, **{p + '_r2': r[p]['r2'] for p in payeha},
                  **{p + '_r1_zakhire': o[p]['r1'] for p in payeha},
                  **{p + '_r2_zakhire': o[p]['r2'] for p in payeha}}))
"""

if __name__ == "__main__":
    with open(os.path.join(NATAYEJ, "hash_garr_asli.jsonl"), "w") as khoruji:
        for bazr in (1, 2, 3):
            for hash_seed in range(13):
                env = dict(os.environ, PYTHONHASHSEED=str(hash_seed))
                javab = subprocess.run([sys.executable, "-c", KAR, RISHE, str(bazr),
                                        os.path.join(NATAYEJ, "asli.jsonl")],
                                       env=env, capture_output=True, text=True, check=True)
                sabt = json.loads(javab.stdout.strip().splitlines()[-1])
                sabt["hash"] = hash_seed
                khoruji.write(json.dumps(sabt) + "\n")
                khoruji.flush()
                print(bazr, hash_seed, sabt["vaziat"], sabt["yeksan"], flush=True)
