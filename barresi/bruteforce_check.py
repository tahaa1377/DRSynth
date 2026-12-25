import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import random, sys, time
from itertools import combinations, permutations, product
import numpy as np

INF = 10 ** 9
CNT = {}
BAD = []
NOTE = []
MUT = None

def cnt(name, n=1):
    CNT[name] = CNT.get(name, 0) + n

def bad(name, info):
    cnt("COUNTEREXAMPLE " + name)
    if len(BAD) < 40:
        BAD.append((name, info))

def bits(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m ^= b

def subsets(items):
    items = list(items)
    for r in range(len(items) + 1):
        for c in combinations(items, r):
            yield c

def msk(it):
    r = 0
    for x in it:
        r |= 1 << x
    return r

class Net:
    def __init__(s, nS, nK, ctl, links, mode, E, W, k):
        s.nS, s.nK, s.ctl, s.links, s.mode, s.k = nS, nK, ctl, links, mode, k
        s.nL = len(links)
        s.nD = nS + nK
        s.nX = s.nL + nS
        s.L = (1 << s.nL) - 1
        s.C = ((1 << nS) - 1) << s.nL
        s.Lctl = msk(l for l in range(s.nL) if mode[l])
        s.Xp = s.C | (s.L & ~s.Lctl)
        s.ends = list(links) + [(v, nS + ctl[v]) for v in range(nS)]
        s.E, s.W = E, W & s.Xp

    def chi(s, v):
        return s.nL + v

    def capmask(s, U):
        return msk(x for x in range(s.nX) if (U >> s.ends[x][0]) & 1 and (U >> s.ends[x][1]) & 1)

    def delivered(s, rk):
        r = 0
        for l in bits(s.Lctl):
            a, b = s.links[l]
            if (rk >> s.chi(a)) & 1 and (rk >> s.chi(b)) & 1:
                r |= 1 << l
        return r

    def show(s):
        def nm(x):
            return ("%d-%d%s" % (s.links[x][0], s.links[x][1], "(ctrl)" if s.mode[x] else "")) if x < s.nL \
                else "chi_%d" % (x - s.nL)
        return "k=%d ctl=%s links=[%s] E={%s} W={%s}" % (
            s.k, s.ctl, ", ".join(nm(l) for l in range(s.nL)),
            ", ".join(nm(x) for x in bits(s.E)), ", ".join(nm(x) for x in bits(s.W)))

    def names(s, m):
        return "{" + ", ".join(("%d-%d" % s.links[x]) if x < s.nL else "chi_%d" % (x - s.nL) for x in bits(m)) + "}"

class Path:
    def __init__(s, net, links):
        s.links = tuple(links)
        s.lm = msk(links)
        d = s.lm
        for l in links:
            if net.mode[l]:
                a, b = net.links[l]
                d |= (1 << net.chi(a)) | (1 << net.chi(b))
        s.dep = d
        s.depX = d & net.Xp
        s.dc = s.lm & net.Lctl

def ref_cap(net, st, x):
    a, b = net.ends[x]
    U, rk, dl, z = st
    return bool((U >> a) & 1 and (U >> b) & 1 and (rk >> x) & 1)

def ref_up(net, st, x, sig):
    F, H, Z = sig
    return not (Z >> x) & 1 and not (F >> x) & 1 and not ((st[3] >> x) & 1 and (H >> x) & 1)

def ref_safe(net, st, x, sig):
    return ref_cap(net, st, x) and not (sig[1] >> x) & 1

def ref_alive(net, st, l, sig):
    if not net.mode[l]:
        return ref_up(net, st, l, sig)
    a, b = net.links[l]
    return not ((sig[0] | sig[2]) >> l) & 1 and ref_up(net, st, net.chi(a), sig) and ref_up(net, st, net.chi(b), sig)

def ref_prot(net, st, l, sig):
    if not net.mode[l]:
        return ref_safe(net, st, l, sig)
    a, b = net.links[l]
    return ref_safe(net, st, net.chi(a), sig) and ref_safe(net, st, net.chi(b), sig) and bool((st[2] >> l) & 1)

def ref_outcome(net, st, paths, inst, sig):
    for i in inst:
        if all(ref_alive(net, st, l, sig) for l in paths[i].links):
            return i, all(ref_prot(net, st, l, sig) for l in paths[i].links)
    return None, None

def in_adv(net, sig):
    F, H, Z = sig
    return (Z & ~net.E) == 0 and (H & ~((net.E | net.W) & net.Xp)) == 0 and (F & ~net.L) == 0 \
        and bin(F).count("1") + bin(H & ~net.E).count("1") <= net.k

class Scen:
    def __init__(s, net):
        k = net.k
        ev = [(1 << l, 0) for l in range(net.nL)] + [(0, 1 << x) for x in bits(net.W & ~net.E)]
        bF, bH = [], []
        for r in range(k + 1):
            for c in combinations(ev, r):
                bF.append(sum(e[0] for e in c))
                bH.append(sum(e[1] for e in c))
        He = [msk(c) for c in subsets(bits(net.E & net.Xp))]
        Zs = [msk(c) for c in subsets(bits(net.E))]
        nb, nh, nz = len(bF), len(He), len(Zs)
        s.F = np.repeat(np.array(bF, dtype=np.int32), nh * nz)
        s.H = np.repeat(np.array(bH, dtype=np.int32), nh * nz) | np.tile(np.repeat(np.array(He, dtype=np.int32), nz), nb)
        s.Z = np.tile(np.array(Zs, dtype=np.int32), nb * nh)
        s.n = nb * nh * nz
        ev = [(1 << l, 0) for l in range(net.nL)] + [(0, 1 << x) for x in bits(net.W)]
        bF, bH = [], []
        for r in range(k + 1):
            for c in combinations(ev, r):
                bF.append(sum(e[0] for e in c))
                bH.append(sum(e[1] for e in c))
        s.BF = np.array(bF, dtype=np.int32)
        s.BH = np.array(bH, dtype=np.int32)
        s.bn = len(bF)
        s.FZ = s.F | s.Z

class FlowEval:

    def __init__(s, net, sc, paths):
        s.net, s.sc, s.paths = net, sc, paths
        s.A = [(sc.FZ & p.dep) == 0 for p in paths]
        s.HX = [sc.H & p.depX for p in paths]
        s.HN = [h != 0 for h in s.HX]
        s.BA = [(sc.BF & p.dep) == 0 for p in paths]
        s.BHX = [sc.BH & p.depX for p in paths]
        s.c1, s.c2 = {}, {}

    def alive(s, i, z):
        zi = z & s.paths[i].depX
        return s.A[i] & ((s.HX[i] & zi) == 0) if zi else s.A[i]

    def r1(s, inst, z, capok):
        key = tuple((i, z & s.paths[i].depX, capok[i]) for i in inst)
        v = s.c1.get(key)
        if v is None:
            v = s._r1(inst, z, capok)
            s.c1[key] = v
        return v

    def _r1(s, inst, z, capok):
        cnt("evaluations of R1 (complete adversarial space)")
        cnt("adversarial scenarios evaluated", s.sc.n)
        notsel = None
        for i in inst:
            al = s.alive(i, z)
            cur = al if notsel is None else (al & notsel)
            if (np.any(cur & s.HN[i]) if capok[i] else np.any(cur)):
                return False
            notsel = ~al if notsel is None else (notsel & ~al)
        return True

    def r2(s, inst, z):
        key = tuple((i, z & s.paths[i].depX) for i in inst)
        v = s.c2.get(key)
        if v is None:
            cnt("evaluations of R2 (complete benign space)")
            cnt("benign scenarios evaluated", s.sc.bn)
            dead = np.ones(s.sc.bn, dtype=bool)
            for i in inst:
                dead &= ~(s.BA[i] & ((s.BHX[i] & z) == 0))
            v = not dead.any()
            s.c2[key] = v
        return v

def capvec(paths, rk, dl):
    return tuple((p.depX & ~rk) == 0 and (p.dc & ~dl) == 0 for p in paths)

def rand_net(rng, maxE=4, k=None, pc=None, pw=None):
    nS, nK = rng.randint(4, 6), rng.randint(1, 2)
    nodes = list(range(nS))
    rng.shuffle(nodes)
    ed = set()
    for i in range(1, nS):
        a, b = nodes[i], nodes[rng.randrange(i)]
        ed.add((min(a, b), max(a, b)))
    rest = [(a, b) for a in range(nS) for b in range(a + 1, nS) if (a, b) not in ed]
    rng.shuffle(rest)
    tot = rng.randint(min(nS, len(ed) + len(rest)), min(9, len(ed) + len(rest)))
    links = sorted(ed) + rest[:max(0, tot - len(ed))]
    pc = rng.choice([0.0, 0.3, 0.5, 0.8, 1.0]) if pc is None else pc
    pw = rng.choice([0.2, 0.5, 0.8]) if pw is None else pw
    mode = [1 if rng.random() < pc else 0 for _ in links]
    nX = len(links) + nS
    E = msk(rng.sample(range(nX), rng.randint(0, maxE)))
    W = msk(x for x in range(nX) if rng.random() < pw)
    return Net(nS, nK, [rng.randrange(nK) for _ in range(nS)], links, mode, E, W,
               rng.randint(0, 2) if k is None else k)

def simple_paths(net, s, d):
    adj = {}
    for l, (a, b) in enumerate(net.links):
        adj.setdefault(a, []).append((b, l))
        adj.setdefault(b, []).append((a, l))
    out = []

    def rec(v, seen, acc):
        if v == d:
            out.append(tuple(acc))
            return
        for w, l in adj.get(v, []):
            if w not in seen:
                rec(w, seen | {w}, acc + [l])
    rec(s, {s}, [])
    return out

def rand_flow(rng, net, nmin=1):
    s, d = rng.sample(range(net.nS), 2)
    ps = simple_paths(net, s, d)
    rng.shuffle(ps)
    n = rng.choice([1, 2, 3, 4, 4, 4])
    return [Path(net, p) for p in ps[:max(n, nmin)]]

def rand_U(rng, net, p):
    return msk(d for d in range(net.nD) if rng.random() < (p if d < net.nS else max(p, 0.85)))

def rand_sub(rng, m, p):
    return msk(x for x in bits(m) if rng.random() < p)

def rand_inst(rng, n, p=0.75):
    r = tuple(i for i in range(n) if rng.random() < p)
    return r if r else (rng.randrange(n),)

def unprotection_cost(net, p, z, capable):
    Ep = net.E & p.depX & ~z
    if not capable or (net.E & p.dep & ~z if MUT == "exposed-ctrl-link-costs-zero" else Ep):
        return 0
    return 1 if net.W & p.dep & ~z & ~net.E else INF

def kill_set(net, q, p, z):
    if MUT == "kill-set-unpinned":
        z = net.Xp
    if MUT == "kill-set-shared" and p is not None:
        return frozenset([("F", l) for l in bits(q.lm & ~p.lm)] + [("H", x) for x in bits(q.dep & net.W & z)])
    lm = q.lm if p is None else q.lm & ~p.lm
    dx = q.dep if p is None else q.dep & ~p.dep
    return frozenset([("F", l) for l in bits(lm)] + [("H", x) for x in bits(dx & net.W & z)])

def reduce_ks(net, ks):
    if MUT == "drop-control-handshakes":
        return frozenset(e for e in ks if e[0] == "F")
    return frozenset(e for e in ks if not (e[0] == "H" and e[1] < net.nL))

def min_hit(sets):
    if not sets:
        return 0
    if any(not s for s in sets):
        return INF
    ev = sorted(set().union(*sets))
    m = [sum(1 << j for j, s in enumerate(sets) if e in s) for e in ev]
    full = (1 << len(sets)) - 1
    for r in range(1, len(sets) + 1):
        for c in combinations(m, r):
            u = 0
            for x in c:
                u |= x
            if u == full:
                return r
    return INF

def dp_hit(sets):
    full = (1 << len(sets)) - 1
    masks = set()
    for e in set().union(*sets) if sets else ():
        masks.add(sum(1 << j for j, s in enumerate(sets) if e in s))
    level, seen, d = {0}, {0}, 0
    while level:
        if full in level:
            return d
        nxt = {a | m for a in level for m in masks} - seen
        seen |= nxt
        level = nxt
        d += 1
    return INF

def tree_hit(sets, budget, stat):
    if not sets:
        stat[0] += 1
        return frozenset()
    if budget == 0:
        stat[0] += 1
        return None
    for e in sorted(sets[0]):
        r = tree_hit([t for t in sets if e not in t], budget - 1, stat)
        if r is not None:
            return r | {e}
    return None

def greedy_cover(sets):
    left, out = [s for s in sets], 0
    while left:
        c = {}
        for s in left:
            for x in bits(s):
                c[x] = c.get(x, 0) + 1
        x = max(sorted(c), key=lambda y: c[y])
        out |= 1 << x
        left = [s for s in left if not (s >> x) & 1]
    return out

def algorithm2(net, paths, inst, z, capok, reduced):
    for i in inst:
        p = paths[i]
        b = unprotection_cost(net, p, z, capok[i])
        if b > net.k:
            continue
        Cc, N, blocked = [], [], False
        for j in inst:
            if j >= i:
                break
            q = paths[j]
            fr = net.E & (q.dep & ~p.dep)
            ks = kill_set(net, q, p, z)
            if reduced:
                ks = reduce_ks(net, ks)
            if fr:
                Cc.append(fr)
            elif not ks:
                blocked = True
            else:
                N.append(ks)
        if not blocked:
            A = tree_hit(N, net.k - b, [0])
            if A is not None:
                Z = greedy_cover(Cc)
                Hp = 0
                if capok[i] and b == 0:
                    Hp = msk(list(bits(net.E & p.depX & ~z))[:1])
                if b == 1:
                    Hp = msk(list(bits(net.W & ~net.E & p.dep & net.Xp & ~z))[:1])
                if not capok[i]:
                    Hp = 0
                return i, (msk(e[1] for e in A if e[0] == "F"), msk(e[1] for e in A if e[0] == "H") | Hp, Z)
    return None

def check_A(rng, cpu, ncross):
    t0 = time.process_time()
    pc = np.bitwise_count
    cross = 0
    while time.process_time() - t0 < cpu:
        net = rand_net(rng, maxE=rng.choice([3, 4, 4, 5]))
        sc = Scen(net)
        for _ in range(2):
            paths = rand_flow(rng, net)
            fe = FlowEval(net, sc, paths)
            for _ in range(4):
                U = rand_U(rng, net, rng.choice([0.6, 0.8, 0.95, 1.0]))
                rk = net.capmask(U)
                dl = net.delivered(rk)
                z = rand_sub(rng, rk & net.Xp, rng.choice([0.2, 0.5, 0.9]))
                inst = rand_inst(rng, len(paths))
                ck = capvec(paths, rk, dl)
                cnt("A: random cases (network, plan state, flow)")
                notsel = np.ones(sc.n, dtype=bool)
                by = {}
                for i in inst:
                    al = fe.alive(i, z)
                    cur = notsel & al
                    by[i] = cur & fe.HN[i] if ck[i] else cur
                    notsel &= ~al
                if fe.r1(inst, z, ck) != (not any(v.any() for v in by.values())):
                    raise SystemExit("two evaluations of R1 differ")
                if cross < ncross and 60 <= sc.n <= 3000:
                    cross += 1
                    st = (U, rk, dl, z)
                    lit = all(ref_outcome(net, st, paths, inst, (int(a), int(b), 0))[0] is not None
                              for a, b in zip(sc.BF, sc.BH))
                    if lit != fe.r2(inst, z):
                        raise SystemExit("vectorised and literal R2 differ")
                    for a in range(sc.n):
                        sig = (int(sc.F[a]), int(sc.H[a]), int(sc.Z[a]))
                        i, pr = ref_outcome(net, st, paths, inst, sig)
                        v = [j for j in inst if by[j][a]]
                        want = [i] if (i is not None and not pr) else []
                        if v != want or (i is None) != bool(notsel[a]) or not in_adv(net, sig):
                            raise SystemExit("vectorised and literal semantics differ")
                        cnt("A: scenarios compared with the literal scalar semantics")
                anyviol = False
                for i in inst:
                    p = paths[i]
                    idx = np.flatnonzero(by[i])
                    b = unprotection_cost(net, p, z, ck[i])
                    pre = [paths[j] for j in inst if j < i]
                    nf = [q for q in pre if not net.E & (q.dep & ~p.dep)]
                    full_sets = [kill_set(net, q, p, z) for q in nf]
                    red_sets = [reduce_ks(net, s) for s in full_sets]
                    h = min_hit(full_sets)
                    cnt("A: Corollary 1 (R1), path-level equivalences checked")
                    if (b + h <= net.k) != (idx.size > 0):
                        bad("Corollary 1 R1", net.show())
                    cnt("A: Proposition 1, h_p with and without redundant events compared")
                    if min_hit(red_sets) != h:
                        bad("Proposition 1 h_p", net.show())
                    if dp_hit(red_sets) != h or dp_hit(full_sets) != h:
                        bad("dynamic program", net.show())
                    for q, s, r in zip(nf, full_sets, red_sets):
                        l = len(q.links)
                        nF = sum(1 for e in r if e[0] == "F")
                        if len(r) > 2 * l + 1 or nF > l or len(r) - nF > l + 1:
                            bad("Proposition 1 size", net.show())
                        if not s:
                            cnt("A: empty kill sets seen (distinct simple paths)")
                    stat = [0]
                    kk = net.k - b
                    if kk >= 0:
                        lam = max(len(x.links) for x in paths)
                        t = tree_hit(red_sets, kk, stat)
                        if (t is not None) != (h <= kk) or stat[0] > (2 * lam + 1) ** net.k:
                            bad("search tree", net.show())
                    if idx.size:
                        anyviol = True
                        F, H = sc.F[idx], sc.H[idx]
                        Ep = net.E & p.depX & ~z
                        Zc = net.E & ~p.dep
                        if MUT == "canon-pinned":
                            Ep = net.E & p.depX
                        if MUT == "canon-blackhole-all":
                            Zc = net.E
                        if MUT == "canon-no-blackhole":
                            Zc = 0
                        Hc = (H & ~net.E) | Ep
                        ok = bool(np.all((Hc & ~((net.E | net.W) & net.Xp)) == 0)) and \
                            bool(np.all(pc(F) + pc(Hc & ~net.E) <= net.k))
                        ok &= bool(np.all((((F | Zc) & p.dep) == 0) & ((Hc & z & p.dep) == 0)))
                        for q in pre:
                            ok &= not np.any((((F | Zc) & q.dep) == 0) & ((Hc & z & q.dep) == 0))
                        ok &= (not ck[i]) or bool(np.all((Hc & p.depX) != 0))
                        cnt("A: Lemma 1, violating (scenario, path) pairs extended and rechecked", int(idx.size))
                        cnt("A: Lemma 1, violating (state, path) pairs")
                        if not ok:
                            bad("Lemma 1", net.show())
                        if net.E & p.depX & z:
                            cnt("A:   of these with an exposed pinned channel in dep(p)")
                        if net.E & net.W & p.dep:
                            cnt("A:   of these with a channel of E and W in dep(p)")
                        if any(q.dep & p.dep & net.C for q in pre):
                            cnt("A:   of these with a control channel shared by p and a preferred path")
                        if net.E & p.dep & ~net.Xp:
                            cnt("A:   of these with an exposed CTRL data link on p")
                        if any(net.E & net.W & q.dep & ~p.dep & z for q in pre):
                            cnt("A:   of these with a pinned channel of E and W in dep(q) minus dep(p)")
                st = (U, rk, dl, z)
                for red in (False, True):
                    r = algorithm2(net, paths, inst, z, ck, red)
                    cnt("A: runs of Algorithm 2")
                    if (r is not None) != anyviol:
                        bad("Algorithm 2 verdict", net.show())
                    if r is not None:
                        i, sig = r
                        j, pr = ref_outcome(net, st, paths, inst, sig)
                        if not in_adv(net, sig) or j != i or pr:
                            bad("Algorithm 2 witness", net.show())
                ks = [kill_set(net, paths[i], None, z) for i in inst]
                cnt("A: Corollary 1 (R2), equivalences checked")
                hold = fe.r2(inst, z)
                if (min_hit(ks) <= net.k) == hold:
                    bad("Corollary 1 R2", net.show())
                rs = [reduce_ks(net, s) for s in ks]
                if (min_hit(rs) <= net.k) == hold or dp_hit(rs) != min_hit(ks):
                    bad("Proposition 1 R2", net.show())
                if any(len(r) > 2 * len(paths[i].links) + 1 for i, r in zip(inst, rs)):
                    bad("Proposition 1 size R2", net.show())

def tightness():
    for l in range(1, 5):
        links = [(i, i + 1) for i in range(l)] + [(0, l + 1), (l, l + 1)]
        net = Net(l + 2, 1, [0] * (l + 2), links, [1] * l + [0, 0], 0, (1 << 40) - 1, 1)
        q, p = Path(net, range(l)), Path(net, [l, l + 1])
        z = net.Xp
        a, b = len(reduce_ks(net, kill_set(net, q, None, z))), len(reduce_ks(net, kill_set(net, q, p, z)))
        cnt("A: tightness examples (2l+1 reached for R2 and for N_p(q))", int(a == b == 2 * l + 1))

def check_B(rng, cpu):
    t0 = time.process_time()
    while time.process_time() - t0 < cpu:
        net = rand_net(rng, maxE=rng.choice([2, 3, 4]))
        sc = Scen(net)
        for _ in range(2):
            paths = rand_flow(rng, net, 2)
            fe = FlowEval(net, sc, paths)
            for _ in range(5):
                U = rand_U(rng, net, rng.choice([0.6, 0.8, 0.95]))
                capm = net.capmask(U)
                rk = rand_sub(rng, capm, rng.choice([0.7, 0.9, 1.0]))
                dl = rand_sub(rng, net.delivered(rk), rng.choice([0.7, 1.0]))
                z = rand_sub(rng, rk & net.Xp, rng.choice([0.2, 0.5, 0.9]))
                inst = rand_inst(rng, len(paths))
                ck = capvec(paths, rk, dl)
                base = {"R1": fe.r1(inst, z, ck), "R2": fe.r2(inst, z)}
                if CNT.get("B: window states compared with the literal scalar semantics", 0) < 60 and 60 <= sc.n <= 1500:
                    st = (U, rk, dl, z)
                    l1 = all(pr is not False for _, pr in (
                        ref_outcome(net, st, paths, inst, (int(a), int(b), int(c))) for a, b, c in zip(sc.F, sc.H, sc.Z)))
                    if l1 != base["R1"]:
                        raise SystemExit("vectorised and literal R1 differ on a window state")
                    cnt("B: window states compared with the literal scalar semantics")
                if not (base["R1"] or base["R2"]):
                    continue
                cnt("B: window states with R1 or R2")
                ops = []
                for d in range(net.nD):
                    if not (U >> d) & 1:
                        ops.append(("upgrade", rk, dl, z))
                for x in bits(capm & ~rk):
                    ops.append(("rekey channel", rk | 1 << x, dl, z))
                for l in bits(net.delivered(rk) & ~dl):
                    ops.append(("rekey link", rk, dl | 1 << l, z))
                for x in bits(rk & net.Xp & ~z):
                    ops.append(("critical pin" if (net.W & net.C) >> x & 1 else "other pin", rk, dl, z | 1 << x))
                for name, rk2, dl2, z2 in ops:
                    c2 = capvec(paths, rk2, dl2)
                    for req in ("R1", "R2"):
                        if not base[req]:
                            continue
                        ok = fe.r1(inst, z2, c2) if req == "R1" else fe.r2(inst, z2)
                        cnt("B: %s kept after %s: checked" % (req, name))
                        if not ok:
                            if name == "critical pin":
                                cnt("B: %s broken by a critical pin (allowed by Lemma 4)" % req)
                                if req == "R1":
                                    bad("stronger claim: a pin never breaks R1", net.show())
                            else:
                                bad("Lemma 4 %s %s" % (req, name), net.show())
                if base["R1"]:
                    off = [d for d in range(net.nD) if not (U >> d) & 1]
                    subs = [s for s in subsets(off) if s]
                    if len(subs) > 7:
                        subs = rng.sample(subs, 7)
                    for A in subs:
                        am = msk(A)
                        dead = msk(x for x in range(net.nX) if (am >> net.ends[x][0]) & 1 or (am >> net.ends[x][1]) & 1)
                        left = tuple(i for i in inst if not paths[i].dep & dead)
                        cnt("B: R1 during an outage of not yet upgraded devices: checked")
                        if left and not fe.r1(left, z, ck):
                            bad("Lemma 4 outage", net.show())

def rekey_vectors(rng, net, paths, inst, rk0, dl0, rk1, dl1, limit=8):
    dep = 0
    dcl = 0
    for i in inst:
        dep |= paths[i].depX
        dcl |= paths[i].dc
    ch = list(bits(rk1 & ~rk0 & dep))
    ln = list(bits(dl1 & ~dl0 & dcl))
    out = set()
    if len(ch) + len(ln) <= limit:
        for c in subsets(ch):
            rk = rk0 | msk(c)
            can = [l for l in ln if net.delivered(rk) >> l & 1]
            for d in subsets(can):
                out.add(capvec(paths, rk, dl0 | msk(d)))
    else:
        for _ in range(30):
            rng.shuffle(ch)
            rk, dl = rk0, dl0
            out.add(capvec(paths, rk, dl))
            for x in ch:
                rk |= 1 << x
                out.add(capvec(paths, rk, dl))
                for l in ln:
                    if net.delivered(rk) >> l & 1 and not dl >> l & 1:
                        dl |= 1 << l
                        out.add(capvec(paths, rk, dl))
    return out

def pin_subsets(rng, items, limit=7):
    items = list(items)
    if len(items) <= limit:
        return [msk(c) for c in subsets(items)]
    return [0, msk(items)] + [rand_sub(rng, msk(items), rng.random()) for _ in range(60)]

def draw_window(rng, net):
    pu = rng.choice([0.5, 0.7, 0.9, 1.0])
    U0 = rand_U(rng, net, pu)
    U1 = U0 | rand_U(rng, net, rng.choice([0.3, 0.7, 1.0]))
    r0, r1 = net.capmask(U0), net.capmask(U1)
    z0 = rand_sub(rng, r0 & net.Xp, rng.choice([0.2, 0.5, 0.8]))
    z1 = z0 | rand_sub(rng, r1 & net.Xp, rng.choice([0.4, 0.7, 1.0]))
    return U0, U1, r0, r1, net.delivered(r0), net.delivered(r1), z0, z1

def check_C(rng, cpu):
    t0 = time.process_time()
    while time.process_time() - t0 < cpu:
        net = rand_net(rng, maxE=rng.choice([1, 2, 3, 4]), k=rng.choice([0, 1, 1, 1, 2, 2]),
                       pc=rng.choice([0.3, 0.6, 0.8, 1.0]), pw=rng.choice([0.4, 0.7, 0.9]))
        sc = Scen(net)
        flows = []
        for _ in range(3):
            paths = rand_flow(rng, net, 2)
            flows.append((paths, FlowEval(net, sc, paths), rng.random() < 0.75))
        for _ in range(6):
            U0, U1, r0, r1, d0, d1, z0, z1 = draw_window(rng, net)
            newp = z1 & ~z0
            crit = sorted(bits(newp & net.W & net.C))
            nonc = newp & ~(net.W & net.C)
            plan = []
            for paths, fe, sens in flows:
                n = len(paths)
                y0 = rand_inst(rng, n) if sens else tuple(range(n))
                y1 = (rand_inst(rng, n) if rng.random() < 0.7 else y0) if sens else tuple(range(n))
                k0, k1 = capvec(paths, r0, d0), capvec(paths, r1, d1)
                e2 = fe.r2(y0, z0) and fe.r2(y1, z1)
                e1 = sens and fe.r1(y0, z0, k0) and fe.r1(y1, z1, k1)
                dep = 0
                for i in y0:
                    dep |= paths[i].depX
                for req, elig in (("R1", e1), ("R2", e2)):
                    if not elig:
                        continue
                    ev = (lambda y, z, c: fe.r1(y, z, c)) if req == "R1" else (lambda y, z, c: fe.r2(y, z))
                    states = []
                    for v in (rekey_vectors(rng, net, paths, y0, r0, d0, r1, d1) if req == "R1" else {k0}):
                        states.append(ev(y0, z0, v))
                    for s in pin_subsets(rng, bits(nonc & dep)):
                        states.append(ev(y0, z0 | s, k1))
                    after = []
                    z = z0 | nonc
                    for x in crit:
                        z |= 1 << x
                        after.append(ev(y0, z, k1))
                    if MUT == "window-paths-before-pins":
                        states.append(ev(y1, z0, k1))
                    if MUT == "window-ignore-critical":
                        states, after = states + after, []
                    last = ev(y1, z1, k1)
                    allok = all(states) and all(after) and last
                    cnt("C: Theorem 4, (window, flow, requirement) triples checked")
                    cnt("C:   states of these windows", len(states) + len(after) + 1)
                    if crit:
                        cnt("C:   of the triples with at least one critical pin")
                    if allok != all(after) or (not crit and not allok):
                        bad("Theorem 4 " + req, net.show())
                    if not allok:
                        cnt("C:   unsafe windows because of " + req)
                        if req == "R1":
                            bad("stronger claim: R1 holds in every window state", net.show())
                        elif sens is False or y0 == y1:
                            bad("stronger claim: only flows with changed paths can fail", net.show())
                    if after and allok != after[-1]:
                        bad("stronger claim: the state after the last pin decides", net.show())
                if e2:
                    c0 = e1 and rng.random() < 0.8
                    plan.append((paths, fe, y0, y1, k0, c0))
            if len(plan) >= 2 and rng.random() < 0.5:
                cnt("C: plan-level windows with 2 or 3 flows replayed in a random order")

                def ok_all(cur, z, rk, dl):
                    return all(fe.r2(y, z) and (not c0 or fe.r1(y, z, capvec(paths, rk, dl)))
                               for (paths, fe, _, _, _, c0), y in zip(plan, cur))
                cur = [p[2] for p in plan]
                rk, dl, z = r0, d0, z0
                res = [ok_all(cur, z, rk, dl)]
                for _d in bits(U1 & ~U0):
                    res.append(ok_all(cur, z, rk, dl))
                todo = list(bits(r1 & ~r0))
                rng.shuffle(todo)
                for x in todo:
                    rk |= 1 << x
                    res.append(ok_all(cur, z, rk, dl))
                    for l in bits(net.delivered(rk) & ~dl):
                        dl |= 1 << l
                        res.append(ok_all(cur, z, rk, dl))
                todo = list(bits(nonc))
                rng.shuffle(todo)
                for x in todo:
                    z |= 1 << x
                    res.append(ok_all(cur, z, rk, dl))
                aft = []
                for x in crit:
                    z |= 1 << x
                    aft.append(ok_all(cur, z, rk, dl))
                order = list(range(len(plan)))
                rng.shuffle(order)
                for f in order:
                    cur[f] = plan[f][3]
                    res.append(ok_all(cur, z, rk, dl))
                cnt("C:   states of these windows (plan level)", len(res) + len(aft))
                if (all(res) and all(aft)) != all(aft):
                    bad("Theorem 4 plan level", net.show())
                if not all(aft):
                    cnt("C:   unsafe plan-level windows")

def check_D(rng, cpu):
    t0 = time.process_time()
    while time.process_time() - t0 < cpu:
        net = rand_net(rng, maxE=rng.choice([1, 2, 3, 4]), k=rng.choice([0, 1, 1, 1, 2, 2]),
                       pc=rng.choice([0.3, 0.6, 0.8, 1.0]), pw=rng.choice([0.4, 0.7, 0.9]))
        sc = Scen(net)
        flows = []
        for _ in range(3):
            paths = rand_flow(rng, net, 2)
            flows.append((paths, FlowEval(net, sc, paths), rng.random() < 0.75))
        for _ in range(8):
            U = rand_U(rng, net, rng.choice([0.6, 0.8, 0.95, 1.0]))
            rk = net.capmask(U)
            dl = net.delivered(rk)
            zo = rand_sub(rng, rk & net.Xp, rng.choice([0.3, 0.6, 0.9]))
            wd = rand_sub(rng, zo & net.W, rng.choice([0.0, 0.5, 1.0]))
            zn = (zo & ~wd) | rand_sub(rng, rk & net.Xp & ~zo, rng.choice([0.0, 0.4, 0.8]))
            CR = net.W & net.C
            newp, wdp = zn & ~zo, zo & ~zn
            nc, nn = sorted(bits(newp & CR)), newp & ~CR
            wc, wn = sorted(bits(wdp & CR)), wdp & ~CR
            plan = []
            for paths, fe, sens in flows:
                n = len(paths)
                yo = rand_inst(rng, n) if sens else tuple(range(n))
                yn = (rand_inst(rng, n) if rng.random() < 0.7 else yo) if sens else tuple(range(n))
                ck = capvec(paths, rk, dl)
                for req in ("R1", "R2"):
                    if req == "R1" and not sens:
                        continue
                    ev = (lambda y, z: fe.r1(y, z, ck)) if req == "R1" else (lambda y, z: fe.r2(y, z))
                    if not (ev(yo, zo) and ev(yn, zn)):
                        continue
                    dep = 0
                    for i in range(n):
                        dep |= paths[i].depX
                    st = [ev(yo, zo | s) for s in pin_subsets(rng, bits(nn & dep), 6)]
                    chk1, chk2 = [], []
                    z = zo | nn
                    for x in nc:
                        z |= 1 << x
                        chk1.append(ev(yo, z))
                    if MUT == "transition-withdraw-first":
                        st.append(ev(yo, zn))
                    st.append(ev(yn, z))
                    first = ev(yn, z)
                    for x in wc:
                        chk2.append(ev(yn, z))
                        z &= ~(1 << x)
                        st.append(ev(yn, z))
                    for s in pin_subsets(rng, bits(wn & dep), 6):
                        st.append(ev(yn, z & ~s))
                    allok = all(st) and all(chk1) and all(chk2)
                    pred = all(chk1) and all(chk2)
                    cnt("D: Theorem 7, (transition, flow, requirement) triples checked")
                    cnt("D:   states of these transitions", len(st) + len(chk1) + len(chk2))
                    if nc or wc:
                        cnt("D:   of the triples with a critical pin or a critical withdrawal")
                    if allok != pred:
                        bad("Theorem 7 " + req, net.show())
                    if not allok:
                        cnt("D:   transitions that open a gap for " + req)
                        if req == "R1":
                            bad("stronger claim: R1 holds in every transition state", net.show())
                    if req == "R2":
                        sharp = (chk1[-1] if chk1 else True) and first
                        if sharp != allok:
                            bad("stronger claim: two states decide R2 in a transition", net.show())
                if fe.r2(yn, zn):
                    c = sens and fe.r1(yn, zn, ck)
                    plan.append((paths, fe, yo, yn, ck, c))
            if len(plan) >= 2 and rng.random() < 0.4:
                hyp = [(fe.r2(yo, zo), c and fe.r1(yo, zo, ck)) for paths, fe, yo, yn, ck, c in plan]
                cnt("D: plan-level transitions with 2 or 3 flows replayed in a random order")

                def vec(cur, z):
                    return [(not h2 or fe.r2(y, z), not h1 or fe.r1(y, z, ck))
                            for (paths, fe, _, _, ck, _), y, (h2, h1) in zip(plan, cur, hyp)]
                cur = [p[2] for p in plan]
                z = zo
                seq, chk = [vec(cur, z)], []
                todo = list(bits(nn))
                rng.shuffle(todo)
                for x in todo:
                    z |= 1 << x
                    seq.append(vec(cur, z))
                for x in nc:
                    z |= 1 << x
                    v = vec(cur, z)
                    seq.append(v)
                    chk.append(v)
                order = list(range(len(plan)))
                rng.shuffle(order)
                for f in order:
                    cur[f] = plan[f][3]
                    seq.append(vec(cur, z))
                for x in wc:
                    chk.append(vec(cur, z))
                    z &= ~(1 << x)
                    seq.append(vec(cur, z))
                todo = list(bits(wn))
                rng.shuffle(todo)
                for x in todo:
                    z &= ~(1 << x)
                    seq.append(vec(cur, z))
                for f in range(len(plan)):
                    for r in (0, 1):
                        if all(v[f][r] for v in seq) != all(v[f][r] for v in chk):
                            bad("Theorem 7 plan level", net.show())

def r1_stale(net, sc, paths, inst, z, ck, T):
    pc = np.bitwise_count
    freeT = T & net.E
    for R in subsets(bits(T & net.W & ~net.E)):
        Rm = msk(R)
        if len(R) > net.k:
            continue
        ok = pc(sc.F) + pc((sc.H | Rm) & ~net.E) <= net.k
        notsel = ok
        for i in inst:
            p = paths[i]
            al = ((sc.FZ & p.dep) == 0) & ((sc.H & z & p.dep) == 0)
            cur = notsel & al
            if ck[i] and not (p.dep & net.C & (freeT | Rm)):
                cur = cur & ((sc.H & p.depX) != 0)
            if cur.any():
                return False
            notsel = notsel & ~al
    return True

def check_E(rng, cpu):
    t0 = time.process_time()
    best = None
    while time.process_time() - t0 < cpu:
        net = rand_net(rng, maxE=rng.choice([2, 3, 4]), k=rng.choice([0, 1, 1, 2]),
                       pc=rng.choice([0.5, 0.8, 1.0]), pw=rng.choice([0.2, 0.5, 0.8]))
        sc = Scen(net)
        for _ in range(3):
            paths = rand_flow(rng, net, 2)
            fe = FlowEval(net, sc, paths)
            for _ in range(5):
                U = rand_U(rng, net, rng.choice([0.7, 0.9, 1.0]))
                rk = net.capmask(U)
                dl = net.delivered(rk)
                z0 = rand_sub(rng, rk & net.Xp, rng.choice([0.2, 0.5, 0.8]))
                z1 = z0 | rand_sub(rng, rk & net.Xp, rng.choice([0.5, 1.0]))
                yo, yn = rand_inst(rng, len(paths)), rand_inst(rng, len(paths))
                ck = capvec(paths, rk, dl)
                if not (z1 & ~z0 & net.C) or not fe.r1(yo, z0, ck):
                    continue
                new = list(bits(z1 & ~z0))
                rng.shuffle(new)
                z = z0
                for x in new:
                    z |= 1 << x
                    T = z & ~z0 & net.C
                    if not T:
                        continue
                    cnt("E: states with new pins and link keys not yet delivered again: checked")
                    if not r1_stale(net, sc, paths, yo, z, ck, T):
                        bad("old keys after a pin expose a committed flow", net.show())
                if fe.r1(yn, z1, ck):
                    cnt("E: new paths installed while such keys are pending: checked")
                    if not r1_stale(net, sc, paths, yn, z1, ck, z1 & ~z0 & net.C):
                        cnt("E: new paths installed while such keys are pending: R1 violated")
                        size = net.nL * 10 + bin(net.E).count("1") + bin(net.W).count("1") + len(paths) * 3
                        if best is None or size < best[0]:
                            best = (size, "%s | U=%s old pins=%s new pins=%s | candidate paths %s | old set %s new set %s" % (
                                net.show(), bin(U), net.names(z0), net.names(z1 & ~z0),
                                [[net.links[l] for l in p.links] for p in paths], yo, yn))
    if best:
        NOTE.append(("Smallest random example in which pending keys expose a newly installed path", best[1]))

def window_ok(net, flows, Ua, Ub, za, zb, ya, yb, c):
    ra, rb = net.capmask(Ua), net.capmask(Ub)
    db = net.delivered(rb)
    crit = sorted(bits(zb & ~za & net.W & net.C))
    z = za | (zb & ~(net.W & net.C))
    for x in crit:
        z |= 1 << x
        for f, (paths, fe, sens) in enumerate(flows):
            if not fe.r2(ya[f], z) or (c[f] and not fe.r1(ya[f], z, capvec(paths, rb, db))):
                return False
    return True

def check_F(rng, cpu):
    t0 = time.process_time()
    tau = 2
    while time.process_time() - t0 < cpu:
        net = rand_net(rng, maxE=rng.choice([1, 2, 3]), k=rng.choice([0, 1, 1, 2]))
        sc = Scen(net)
        pool = []
        for _ in range(3):
            paths = rand_flow(rng, net, 2)
            pool.append((paths, FlowEval(net, sc, paths), rng.random() < 0.6))
        for _ in range(4):
            rel, g, legacy, U0set = {}, {}, set(), set()
            for d in range(net.nD):
                r = rng.random()
                if r < 0.35 or (d >= net.nS and r < 0.7):
                    U0set.add(d)
                    g[d] = 0
                elif r > 0.93:
                    legacy.add(d)
                    g[d] = 99
                else:
                    rel[d] = rng.choice([1, 1, 2])
                    g[d] = rng.choice([t for t in (1, 2, 99) if t >= rel[d]])
            U = [msk(d for d in g if g[d] <= t) for t in range(tau + 1)]
            caps = [net.capmask(u) for u in U]
            zz = [0] * (tau + 1)
            zz[0] = rand_sub(rng, caps[0] & net.Xp, 0.5)
            for t in range(1, tau + 1):
                zz[t] = zz[t - 1] | rand_sub(rng, caps[t] & net.Xp, 0.5)
            cks = [[capvec(p[0], caps[t], net.delivered(caps[t])) for t in range(tau + 1)] for p in pool]
            flows, ys, dl_ = [], [], []
            for f, (paths, fe, sens) in enumerate(pool):
                n = len(paths)
                y = []
                for t in range(tau + 1):
                    for _try in range(4):
                        cand = rand_inst(rng, n, 0.85) if sens else tuple(range(n))
                        if fe.r2(cand, zz[t]):
                            y.append(cand)
                            break
                if len(y) <= tau:
                    continue
                if sens:
                    tc = tau + 1
                    while tc > 0 and fe.r1(y[tc - 1], zz[tc - 1], cks[f][tc - 1]):
                        tc -= 1
                    if tc > tau:
                        continue
                    dl_.append((tc, rng.randint(tc, tau)))
                else:
                    dl_.append(None)
                flows.append(pool[f])
                ys.append(y)
            if not flows:
                continue
            cnt("F: valid plans over 3 phases transformed (Lemma 2, Theorem 3)")
            sw, xs = set(), 0
            for (paths, fe, sens) in flows:
                if sens:
                    for p in paths:
                        xs |= p.depX
                        for l in p.links:
                            sw |= set(net.links[l])
            dstar = sw | {net.nS + net.ctl[v] for v in sw}
            keep = rand_sub(rng, zz[0], rng.choice([0.0, 0.5, 1.0]))
            z2 = [z & ((xs & (net.E if MUT == "prune-fragile" else net.E | net.W)) | keep) for z in zz]
            if MUT == "exchange-relevant-devices":
                dstar = set()
            g2 = dict(g)
            for r in (1, 2):
                cl = sorted(d for d in rel if rel[d] == r and d not in dstar)
                for d, ph in zip(cl, sorted(g[d] for d in cl)):
                    g2[d] = ph
            U2 = [msk(d for d in g2 if g2[d] <= t) for t in range(tau + 1)]
            caps2 = [net.capmask(u) for u in U2]
            ok = all(g2[d] >= rel[d] for d in rel) and U2[0] == U[0]
            ok &= all(bin(U2[t]).count("1") == bin(U[t]).count("1") for t in range(tau + 1))
            ok &= all((z2[t] & ~(caps2[t] & net.Xp)) == 0 for t in range(tau + 1))
            for f, (paths, fe, sens) in enumerate(flows):
                for t in range(tau + 1):
                    ok &= fe.r2(ys[f][t], z2[t])
                    if sens and t >= dl_[f][1]:
                        ok &= fe.r1(ys[f][t], z2[t], capvec(paths, caps2[t], net.delivered(caps2[t])))
            if not ok:
                bad("Lemma 2 / transformations of Theorem 3", net.show())
            for t in range(1, tau + 1):
                a = [ys[f][t - 1] for f in range(len(flows))]
                b = [ys[f][t] for f in range(len(flows))]
                c1 = [x is not None and t - 1 >= x[0] for x in dl_]
                c2 = [x is not None and t - 1 >= x[1] for x in dl_]
                if window_ok(net, flows, U[t - 1], U[t], zz[t - 1], zz[t], a, b, c1):
                    cnt("F: safe windows that must stay safe after the transformation")
                    if not window_ok(net, flows, U2[t - 1], U2[t], z2[t - 1], z2[t], a, b, c2):
                        bad("transformations keep a window safe", net.show())

def local_viol(paths, capable, nlinks, k, want):
    pm = [msk(p) for p in paths]
    for r in range(k + 1):
        for c in combinations(range(nlinks), r):
            F = msk(c)
            sel = next((i for i, m in enumerate(pm) if not m & F), None)
            if want == "R2" and sel is None:
                return True
            if want == "R1" and sel is not None and not capable[sel]:
                return True
    return False

def check_G(rng, cpu):
    t0 = time.process_time()
    for nu in (1, 2, 3, 4):
        sets_all = [c for c in subsets(range(nu)) if c]
        for ns in (1, 2, 3):
            fam = list(combinations(sets_all, ns))
            if len(fam) > 130:
                fam = rng.sample(fam, 130)
            for S in fam:
                if set().union(*map(set, S)) != set(range(nu)):
                    continue
                paths, nl = [], nu
                for Sj in S:
                    p = list(Sj)
                    for _ in range(len(Sj) + 1):
                        p += [nl, nl + 1]
                        nl += 2
                    paths.append(p)
                    assert len(p) == 3 * len(Sj) + 2
                assert nl == nu + 2 * sum(len(x) + 1 for x in S)
                for h in (0, 1, 2):
                    pos = any(all(set(c) & set(x) for x in S) for r in range(h + 1) for c in combinations(range(nu), r))
                    v2 = local_viol(paths, None, nl, h, "R2")
                    v1 = local_viol(paths + [[nl, nl + 1]], [True] * ns + [False], nl + 2, h, "R1")
                    cnt("G: hitting set instances reduced to R2 and to R1")
                    if v2 != pos or v1 != pos:
                        bad("reduction of Theorem 1", (S, h))
                    if time.process_time() - t0 > cpu:
                        return
    feas = {}
    for k in (0, 1, 2):
        n = k + 2
        paths = [[2 * i, 2 * i + 1] for i in range(n)]
        for uv, uw in product((0, 1), repeat=2):
            capb = [True] * k + [bool(uv), bool(uw)]
            res = [False, False]
            for y in subsets(range(n)):
                P, Cq = [paths[i] for i in y], [capb[i] for i in y]
                if not local_viol(P, Cq, 2 * n, k, "R2"):
                    res[0] = True
                    if not local_viol(P, Cq, 2 * n, k, "R1"):
                        res[1] = True
            feas[k, uv, uw] = res
    for nv in (2, 3, 4):
        allE = list(combinations(range(nv), 2))
        for A in subsets(allE):
            for kap in range(nv + 1):
                cover = any(all(a in c or b in c for a, b in A) for r in range(kap + 1) for c in combinations(range(nv), r))
                for k in (0, 1, 2):
                    plan = any(all(feas[k, int(a in c), int(b in c)][1] and feas[k, 0, 0][0] and feas[k, 1, 1][1]
                                   for a, b in A) for r in range(kap + 1) for c in combinations(range(nv), r))
                    cnt("G: vertex cover instances reduced to DRMS")
                    if plan != cover:
                        bad("reduction of Theorem 2", (nv, A, kap, k))
    for _ in range(400):
        net = rand_net(rng, maxE=3, k=0)
        paths = rand_flow(rng, net)[:1]
        fe = FlowEval(net, Scen(net), paths)
        U = rand_U(rng, net, 0.85)
        rk = net.capmask(U)
        ck = capvec(paths, rk, net.delivered(rk))
        rel = list(bits(rk & net.Xp & net.E & paths[0].dep))
        some = any(fe.r1((0,), msk(c), ck) and fe.r2((0,), msk(c)) for c in subsets(rel))
        full = fe.r1((0,), rk & net.Xp, ck) and fe.r2((0,), rk & net.Xp)
        cnt("G: single-path states checked (k = 0)")
        if some != ((paths[0].depX & ~rk) == 0) or full != some:
            bad("one candidate path", net.show())
    for _ in range(1500):
        tau, nd = rng.randint(1, 4), rng.randint(1, 5)
        B = [0] + [rng.randint(0, 2) for _ in range(tau)]
        jobs = []
        for _d in range(nd):
            r = rng.randint(1, tau)
            jobs.append((r, rng.choice([None] + list(range(0, tau + 1)))))
        J = [j for j in jobs if j[1] is not None]
        ex = False
        for a in product(range(1, tau + 1), repeat=len(J)):
            if all(r <= t <= dd for (r, dd), t in zip(J, a)) and all(a.count(t) <= B[t] for t in range(1, tau + 1)):
                ex = True
                break
        left, okk = list(J), all(dd >= 1 for r, dd in J)
        for t in range(1, tau + 1):
            av = sorted((j for j in left if j[0] <= t), key=lambda j: j[1])[:B[t]]
            for j in av:
                if j[1] < t:
                    okk = False
                left.remove(j)
        okk = okk and not left
        cnt("G: earliest-deadline schedules compared with enumeration")
        if okk != ex:
            bad("earliest deadline first", (B, jobs))

def check_H(rng, cpu):
    t0 = time.process_time()
    while time.process_time() - t0 < cpu:
        nS = rng.choice([3, 4])
        tau = 2 if nS == 3 else 1
        allp = [(a, b) for a in range(nS) for b in range(a + 1, nS)]
        links = rng.sample(allp, 3 if nS == 3 else rng.choice([4, 4, 5]))
        mode = [int(rng.random() < 0.5) for _ in links]
        nX = len(links) + nS
        net = Net(nS, 1, [0] * nS, links, mode, msk(rng.sample(range(nX), rng.randint(0, 2))),
                  msk(x for x in range(nX) if rng.random() < 0.5), rng.choice([0, 1, 1]))
        sc = Scen(net)
        flows = []
        for _ in range(rng.choice([1, 2])):
            a, b = rng.sample(range(nS), 2)
            ps = simple_paths(net, a, b)
            if ps:
                rng.shuffle(ps)
                paths = [Path(net, q) for q in ps[:4]]
                sens = rng.random() < 0.75
                flows.append((paths, FlowEval(net, sc, paths), sens, rng.randint(0, tau), {}))
        if not flows:
            continue
        m = rng.choice([1, 2, 3])
        U0, rel, leg = 0, {}, 0
        for d in range(net.nD):
            r = rng.random()
            if r < 0.45:
                U0 |= 1 << d
            elif r > 0.92:
                leg |= 1 << d
            else:
                rel[d] = rng.randint(1, tau)
        B = [0] + [rng.randint(0, 3) for _ in range(tau)]
        completion = rng.random() < 0.5
        keep = rand_sub(rng, net.capmask(U0) & net.Xp, rng.choice([0.0, 0.0, 0.5]))
        sw, xs = set(), 0
        for paths, fe, sens, dl_, _ in flows:
            if sens:
                for p in paths:
                    xs |= p.depX
                    for l in p.links:
                        sw |= set(net.links[l])
        dstar = sw | {net.nS + net.ctl[v] for v in sw}
        free = (xs & (net.E if MUT == "prune-fragile" else net.E | net.W)) | keep
        if MUT == "exchange-relevant-devices":
            dstar = set()

        def value(fl, z, ck):
            paths, fe, sens, _, memo = fl
            dep = 0
            for p in paths:
                dep |= p.depX
            key = (z & dep, ck)
            v = memo.get(key)
            if v is None:
                n = len(paths)
                if not sens:
                    v = 2 if fe.r2(tuple(range(n)), z) else 0
                else:
                    v = 0
                    for y in subsets(range(n)):
                        if y and len(y) <= m and fe.r2(y, z):
                            v = max(v, 2 if fe.r1(y, z, ck) else 1)
                memo[key] = v
            return v
        best = {"all": -1, "pruned": -1}
        never = tau + 1
        for ph in product(*[list(range(rel[d], tau + 1)) + [never] for d in rel]):
            g = dict(zip(rel, ph))
            if completion and never in ph:
                continue
            if any(sum(1 for t in ph if t == a) > B[a] for a in range(1, tau + 1)):
                continue
            Us = [U0 | msk(d for d in g if g[d] <= t) for t in range(tau + 1)]
            caps = [net.capmask(u) & net.Xp for u in Us]
            fullc = [net.capmask(u) for u in Us]
            cks = [[capvec(fl[0], fullc[t], net.delivered(fullc[t])) for t in range(tau + 1)] for fl in flows]
            irr = [d for d in g if d not in dstar]
            ordered = all(g[a] <= g[b] for a in irr for b in irr if a < b and rel[a] == rel[b])
            opts = []
            for x in bits(caps[tau]):
                if keep >> x & 1:
                    opts.append([0])
                    continue
                first = next(t for t in range(tau + 1) if caps[t] >> x & 1)
                opts.append(list(range(first, tau + 1)) + [never])
            chans = list(bits(caps[tau]))
            for pp in product(*opts):
                zs = [msk(x for x, h in zip(chans, pp) if h <= t) for t in range(tau + 1)]
                obj = 0
                for fl, ck in zip(flows, cks):
                    vs = [value(fl, zs[t], ck[t]) for t in range(tau + 1)]
                    if 0 in vs:
                        obj = -1
                        break
                    if fl[2]:
                        c = 0
                        while c <= tau and vs[tau - c] == 2:
                            c += 1
                        if c < tau + 1 - fl[3]:
                            obj = -1
                            break
                        obj += c
                cnt("H: plans enumerated")
                if obj > best["all"]:
                    best["all"] = obj
                if obj > best["pruned"] and ordered and not zs[tau] & ~free:
                    best["pruned"] = obj
            if time.process_time() - t0 > cpu + 5:
                return
        cnt("H: tiny instances, optimum over all plans = optimum over pruned plans: checked")
        if best["all"] >= 0:
            cnt("H:   of these feasible")
        if keep:
            cnt("H:   of these with retained pins")
        if best["all"] != best["pruned"]:
            bad("pruning of Lemma 2 / Theorem 3 / Theorem 5", (net.show(), best))

def r2_window_example():
    links = [(0, 2), (1, 2), (0, 3), (2, 3), (2, 4), (1, 4), (0, 1)]
    mode = [0, 1, 0, 1, 0, 0, 0]
    net = Net(5, 1, [0] * 5, links, mode, 0, 1 << (7 + 2), 1)
    sc = Scen(net)
    paths = [Path(net, [0, 1]), Path(net, [2, 3, 4, 5]), Path(net, [6])]
    fe = FlowEval(net, sc, paths)
    U = (1 << 6) - 1
    rk = net.capmask(U)
    ck = capvec(paths, rk, net.delivered(rk))
    pin = 1 << (7 + 2)
    old, new = (0, 1), (0, 2)
    r = {
        "old paths, no pin:  R2": fe.r2(old, 0), "old paths, pin chi_c: R2": fe.r2(old, pin),
        "new paths, pin chi_c: R2": fe.r2(new, pin),
        "old paths, no pin:  R1": fe.r1(old, 0, ck), "old paths, pin chi_c: R1": fe.r1(old, pin, ck),
        "new paths, pin chi_c: R1": fe.r1(new, pin, ck)}
    NOTE.append(("Hand-made window (k=1, W={chi_c}, E={}; paths s-c-d, s-e-c-g-d, new s-d; flow committed from phase t on)",
                 "; ".join("%s=%s" % (a, "holds" if b else "VIOLATED") for a, b in r.items())))

def main():
    scale = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t0 = time.process_time()
    rng = random.Random(20261222)
    parts = [("A", lambda: (check_A(rng, 50 * scale, max(4, int(100 * scale))), tightness())),
             ("B", lambda: check_B(rng, 25 * scale)),
             ("C", lambda: check_C(rng, 55 * scale)),
             ("D", lambda: check_D(rng, 45 * scale)),
             ("E", lambda: check_E(rng, 15 * scale)),
             ("F", lambda: check_F(rng, 15 * scale)),
             ("G", lambda: check_G(rng, 20)),
             ("H", lambda: check_H(rng, 25 * scale)),
             ("example", r2_window_example)]
    for key in ("B: R1 broken by a critical pin (allowed by Lemma 4)", "C:   unsafe windows because of R1",
                "D:   transitions that open a gap for R1", "A: empty kill sets seen (distinct simple paths)"):
        cnt(key, 0)
    for name, f in parts:
        a = time.process_time()
        f()
        print("part %-8s %6.1f s CPU" % (name, time.process_time() - a), flush=True)
    print("\nCounts")
    for key in sorted(CNT):
        print("  %-92s %d" % (key, CNT[key]))
    print("\nExamples")
    for a, b in NOTE:
        print("  %s:\n    %s" % (a, b))
    print("\nCounterexamples: %d" % len(BAD))
    for a, b in BAD:
        print("  %s: %s" % (a, b))
    print("\nTotal CPU time %.1f s" % (time.process_time() - t0))

def power_test():
    global MUT
    t0 = time.process_time()
    todo = [("canon-pinned", check_A, (0.4, 0)), ("canon-blackhole-all", check_A, (0.4, 0)),
            ("canon-no-blackhole", check_A, (0.4, 0)), ("exposed-ctrl-link-costs-zero", check_A, (0.4, 0)),
            ("kill-set-unpinned", check_A, (0.4, 0)), ("kill-set-shared", check_A, (0.6, 0)),
            ("drop-control-handshakes", check_A, (0.6, 0)),
            ("window-paths-before-pins", check_C, (0.6,)), ("window-ignore-critical", check_C, (1.2,)),
            ("transition-withdraw-first", check_D, (0.6,)),
            ("prune-fragile", check_F, (0.5,)), ("exchange-relevant-devices", check_F, (0.5,)),
            ("prune-fragile", check_H, (0.8,)), ("exchange-relevant-devices", check_H, (0.8,))]
    for name, f, a in todo:
        MUT = name
        CNT.clear()
        del BAD[:]
        f(random.Random(7), *a)
        n = sum(v for k, v in CNT.items() if k.startswith("COUNTEREXAMPLE"))
        print("  wrong variant %-32s in %-8s %s (%d reports: %s)" % (
            name, f.__name__, "DETECTED" if n else "NOT DETECTED", n,
            ", ".join(sorted(k[15:] for k in CNT if k.startswith("COUNTEREXAMPLE")))[:150]))
    MUT = None
    print("  CPU time of the power test %.1f s" % (time.process_time() - t0))

if __name__ == "__main__":
    power_test() if len(sys.argv) > 1 and sys.argv[1] == "power" else main()
