import itertools
import os
import random
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from drsynth.halghe import ejraye_halghe
from drsynth.madel import Jaryan, KONTROLER, MAHALLI, Nemune


def masirha_sade(n, peyvandha, a, b):
    hamsaye = {v: [] for v in range(n)}
    for i, (x, y) in enumerate(peyvandha):
        hamsaye[x].append((y, i)); hamsaye[y].append((x, i))
    khoruji = []
    def boro(v, dide, yalha):
        if v == b:
            khoruji.append((tuple(yalha), tuple(dide))); return
        for w, i in hamsaye[v]:
            if w not in dide:
                boro(w, dide + [w], yalha + [i])
    boro(a, [a], [])
    return khoruji


def nemune_tasadofi(bazr):
    r = random.Random(bazr); aram = bazr % 3 > 0
    while True:
        n = r.choice((3, 4, 4)); hame = list(itertools.combinations(range(n), 2)); r.shuffle(hame)
        peyvandha = sorted(hame[:r.randint(n if not aram or n == 3 else 5, min(len(hame), 6 if aram else 5))])
        jofthaye = [(a, b) for a, b in itertools.combinations(range(n), 2) if masirha_sade(n, peyvandha, a, b)]
        if len(jofthaye) == n * (n - 1) // 2:
            break
    nk = r.choice((1, 1, 2)); m = len(peyvandha)
    halat = [r.choice((MAHALLI, MAHALLI, KONTROLER)) for _ in peyvandha]
    ktl = [n + r.randrange(nk) for _ in range(n)]
    pinpazir = [l for l in range(m) if halat[l] == MAHALLI] + [m + s for s in range(n)]
    darmaraz = frozenset(r.sample(range(m + n), r.randint(0, 2 if aram else 3)))
    shekanande = frozenset(r.sample(pinpazir, r.randint(0, min(2 if aram else 3, len(pinpazir)))))
    dastgah = list(range(n + nk))
    avalie = frozenset(d for d in dastgah if r.random() < .3)
    ghadimi = frozenset(d for d in dastgah if d not in avalie and r.random() < (.03 if aram else .08))
    tau = r.choice((1, 2, 2)); zood = {d: r.choice((1, 1, 1, 2)) if tau > 1 else 1 for d in dastgah}
    budje = [0] + [r.randint(1, 3) for _ in range(tau)]
    jaryanha = []
    for sh in range(r.choice((2, 2, 3))):
        a, b = r.choice(jofthaye); hme = masirha_sade(n, peyvandha, a, b); r.shuffle(hme); hme = sorted(hme, key=lambda p: len(p[0]))[:3]
        if r.random() < .3: r.shuffle(hme)
        hassas = sh == 0 or r.random() < .6
        jaryanha.append(Jaryan(sh, a, b, hassas, r.randint(0 if r.random() < .15 else 1, tau) if hassas else None, tuple(p[0] for p in hme), tuple(p[1] for p in hme)))
    def sarha(x):
        return peyvandha[x] if x < m else (x - m, ktl[x - m])
    dar_ja = frozenset(x for x in pinpazir if set(sarha(x)) <= avalie and r.random() < .3) if r.random() < .3 else frozenset()
    return Nemune(nam=f"t{bazr}", tedad_svich=n, tedad_kontroler=nk, peyvandha=peyvandha, tozi_kelid=halat, kontroler_svich=ktl,
                  darmaraz=darmaraz, shekanande=shekanande, ghadimi=ghadimi, zoodtarin=zood, artegha_avalie=avalie, jaryanha=jaryanha,
                  marahel=tau, budje=budje, k=r.choice((0, 0, 1, 1, 1) if aram else (0, 1, 1, 1, 2)), hadd_masir=r.choice((2, 3)) if aram else r.randint(1, 3), takmil_lazem=r.random() < .7, sanjagh_avalie=dar_ja)

GHALAT = os.environ.get("GHALAT", "")


def kharabkari():
    import z3
    import drsynth.sazande as sz
    asl_mortabet, asl_paye, asl_va = sz.mortabet, sz.Sazande._paye, z3.And
    if GHALAT == "pin":
        def mortabet(nemune):
            dastgah, kanal = asl_mortabet(nemune)
            return dastgah, kanal - nemune.shekanande
        sz.mortabet = mortabet
    if GHALAT == "tartib":
        sz.mortabet = lambda nemune: (set(), asl_mortabet(nemune)[1])
    if GHALAT == "anbashte":
        def faghat_akhar(*a):
            farzha = len(a) == 1 and isinstance(a[0], list) and a[0] and str(a[0][0]).startswith("farz_budje")
            return a[0][-1] if farzha else asl_va(*a)
        def paye(self):
            sz.z3.And = faghat_akhar
            try:
                asl_paye(self)
            finally:
                sz.z3.And = asl_va
        sz.Sazande._paye = paye


if GHALAT:
    kharabkari()


def maske(s):
    return sum(1 << x for x in s)


def yek(bazr):
    ne = nemune_tasadofi(bazr); m = len(ne.peyvandha)
    khat = [f"{ne.tedad_svich} {ne.tedad_kontroler} {m}"]
    khat += [f"{a} {b} {int(h == KONTROLER)}" for (a, b), h in zip(ne.peyvandha, ne.tozi_kelid)]
    khat.append(" ".join(map(str, ne.kontroler_svich)))
    khat.append(" ".join(map(str, (maske(ne.darmaraz), maske(ne.shekanande), maske(ne.ghadimi), maske(ne.artegha_avalie), maske(ne.sanjagh_avalie)))))
    khat.append(" ".join(str(ne.zoodtarin[d]) for d in ne.dastgahha))
    khat.append(" ".join(map(str, [ne.marahel] + ne.budje[1:]))); khat.append(f"{ne.k} {ne.hadd_masir} {int(ne.takmil_lazem)}")
    khat.append(str(len(ne.jaryanha)))
    for f in ne.jaryanha:
        khat.append(f"{int(f.hassas)} {f.mohlat if f.hassas else 0} {len(f.masirha)} " + " ".join(f"{len(p)} " + " ".join(map(str, p)) for p in f.masirha))
    jaygah = {("mohlat", f.shenase): i for i, f in enumerate(ne.hassasha)}
    for f in ne.jaryanha: jaygah[("dastresi", f.shenase)] = len(jaygah)
    for t in ne.T[1:]: jaygah[("budje", t)] = len(jaygah)
    jaygah[("takmil",)] = len(jaygah)
    natayej, senarioha = [], []
    for panjere in (False, True):
        a = ejraye_halghe(ne, halat="emkan", panjere=panjere); b = ejraye_halghe(ne, halat="behine", panjere=panjere, ba_tashkhis=False)
        c = ejraye_halghe(ne, halat="tarmim", panjere=panjere, ba_tashkhis=False)
        assert a.vaziat in ("verified", "infeasible") and b.vaziat in ("verified", "infeasible") and c.vaziat in ("verified", "infeasible")
        if not panjere: senarioha = a.senarioha
        if GHALAT == 'hasteh' and a.hasteh: a.hasteh = a.hasteh[:-1]
        hasteh = -1 if a.vaziat == "verified" or a.hasteh is None else sum(1 << jaygah[k] for k in a.hasteh)
        natayej.append(f"{int(a.vaziat == 'verified')} {hasteh} {b.hadaf if b.vaziat == 'verified' else -1} {c.hadaf if c.vaziat == 'verified' else -1}")
    khat.append(str(len(senarioha)))
    khat += [f"{maske(s.kharab)} {maske(s.dastdad)} {maske(s.koshte)}" for s in senarioha]
    khat.append("2"); khat += natayej
    return "\n".join(khat) + "\n"


if __name__ == "__main__":
    az, ta = int(sys.argv[1]), int(sys.argv[2])
    with Pool(2) as hovz, open(sys.argv[3], "w") as f:
        for j in hovz.imap(yek, range(az, ta), chunksize=8):
            f.write(j)
