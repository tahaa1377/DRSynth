import os, sys, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bruteforce_check as B
from bruteforce_check import (cnt, bad, bits, rand_net, Scen, FlowEval, rand_flow, rand_U, rand_sub, rand_inst,
                              capvec, draw_window, pin_subsets, window_ok, msk)

def nets(rng, cpu):
    t0 = time.process_time()
    while time.process_time() - t0 < cpu:
        net = rand_net(rng, maxE=rng.choice([1, 2, 3, 4]), k=rng.choice([0, 1, 1, 1, 2, 2]),
                       pc=rng.choice([0.3, 0.6, 0.8, 1.0]), pw=rng.choice([0.4, 0.7, 0.9]))
        yield net, Scen(net)

def part_I1(rng, cpu):
    for net, sc in nets(rng, cpu):
        for _ in range(2):
            paths = rand_flow(rng, net, 2)
            fe = FlowEval(net, sc, paths)
            for _ in range(6):
                U = rand_U(rng, net, rng.choice([0.7, 0.9, 1.0]))
                capm = net.capmask(U)
                rk = rand_sub(rng, capm, rng.choice([0.9, 1.0]))
                dl = net.delivered(rk)
                z = rand_sub(rng, rk & net.Xp, rng.choice([0.3, 0.6, 0.9]))
                inst = rand_inst(rng, len(paths))
                ck = capvec(paths, rk, dl)
                r1, r2 = fe.r1(inst, z, ck), fe.r2(inst, z)
                for x in bits(rk & net.Xp & ~z):
                    crit = bool((net.W & net.C) >> x & 1)
                    z2 = z | 1 << x
                    if r1:
                        cnt("I1: R1 alone, any new pin: checked")
                        if not fe.r1(inst, z2, ck):
                            bad("R1 broken by a pin", net.show())
                    if r1 and r2:
                        cnt("I1: R1 and R2, any new pin: checked")
                        if crit:
                            cnt("I1:   of these critical pins")
                        if not (fe.r1(inst, z2, ck) and fe.r2(inst, z2)):
                            bad("R1 and R2 broken by a pin", net.show())
                    if r2 and not r1 and crit:
                        cnt("I1: R2 without R1, critical pin: checked")
                        if not fe.r2(inst, z2):
                            cnt("I1: R2 without R1, critical pin: R2 lost (this is the only harmful case)")

def part_I23(rng, cpu):
    for net, sc in nets(rng, cpu):
        for _ in range(3):
            paths = rand_flow(rng, net, 2)
            fe = FlowEval(net, sc, paths)
            n = len(paths)
            for _ in range(6):
                U0, U1, r0, r1, d0, d1, z0, z1 = draw_window(rng, net)
                k0, k1 = capvec(paths, r0, d0), capvec(paths, r1, d1)
                y0, y1 = rand_inst(rng, n), rand_inst(rng, n)
                if not (fe.r2(y0, z0) and fe.r2(y1, z1)):
                    continue
                newp = z1 & ~z0
                com = fe.r1(y0, z0, k0) and fe.r1(y1, z1, k1)
                order = list(bits(newp))
                rng.shuffle(order)
                if com:
                    cnt("I2: windows of flows with R1 and R2 in phases t-1 and t")
                    z, ok = z0, True
                    for x in order:
                        z |= 1 << x
                        ok &= fe.r1(y0, z, k1) and fe.r2(y0, z)
                    if newp & net.W & net.C:
                        cnt("I2:   of these with a critical pin")
                    if not ok:
                        bad("window unsafe for a committed flow", net.show())
                else:
                    cnt("I3: windows of flows that are not committed in phase t-1")
                    paper = fe.r2(y0, z1)
                    if not paper:
                        cnt("I3:   of these unsafe in the order of the paper (R2)")
                    z, ok = z0, fe.r2(y1, z0)
                    for x in order:
                        z |= 1 << x
                        ok &= fe.r2(y1, z)
                    if not ok:
                        bad("paths of uncommitted flows before the pins", net.show())

def part_I4(rng, cpu):
    tau = 3
    for net, sc in nets(rng, cpu):
        pool = [(p, FlowEval(net, sc, p), rng.random() < 0.8) for p in (rand_flow(rng, net, 2) for _ in range(3))]
        for _ in range(4):
            g = {}
            for d in range(net.nD):
                r = rng.random()
                g[d] = 0 if r < (0.45 if d < net.nS else 0.75) else (99 if r > 0.95 else rng.randint(1, tau))
            U = [msk(d for d in g if g[d] <= t) for t in range(tau + 1)]
            caps = [net.capmask(u) for u in U]
            z = [rand_sub(rng, caps[0] & net.Xp, 0.4)]
            for t in range(1, tau + 1):
                z.append(z[-1] | rand_sub(rng, caps[t] & net.Xp, 0.4))
            flows, ys, first = [], [], []
            for paths, fe, sens in pool:
                n = len(paths)
                y = []
                for t in range(tau + 1):
                    for _try in range(4):
                        c = rand_inst(rng, n, 0.7) if sens else tuple(range(n))
                        if fe.r2(c, z[t]):
                            y.append(c)
                            break
                if len(y) <= tau:
                    continue
                s = None
                if sens:
                    s = tau + 1
                    while s > 0 and fe.r1(y[s - 1], z[s - 1], capvec(paths, caps[s - 1], net.delivered(caps[s - 1]))):
                        s -= 1
                flows.append((paths, fe, sens))
                ys.append(y)
                first.append(s)
            if not flows:
                continue
            y2 = []
            for y, s in zip(ys, first):
                if s is None:
                    y2.append(y)
                else:
                    ref = y[min(s, tau)]
                    y2.append([ref if t < s else y[t] for t in range(tau + 1)])
            cnt("I4: valid plans over 4 phases with fixed paths before the first commitment")
            for (paths, fe, sens), y in zip(flows, y2):
                for t in range(tau + 1):
                    if not fe.r2(y[t], z[t]):
                        bad("I4 validity", net.show())
            for t in range(1, tau + 1):
                com = [s is not None and t - 1 >= s for s in first]
                a = window_ok(net, flows, U[t - 1], U[t], z[t - 1], z[t], [y[t - 1] for y in ys], [y[t] for y in ys], com)
                b = window_ok(net, flows, U[t - 1], U[t], z[t - 1], z[t], [y[t - 1] for y in y2], [y[t] for y in y2], com)
                cnt("I4: windows checked")
                if not a:
                    cnt("I4:   unsafe before the change of the plan")
                if not b:
                    bad("I4 window", net.show())

def part_I5(rng, cpu):
    for net, sc in nets(rng, cpu):
        for _ in range(3):
            paths = rand_flow(rng, net, 2)
            fe = FlowEval(net, sc, paths)
            n = len(paths)
            for _ in range(6):
                U = rand_U(rng, net, rng.choice([0.8, 0.95, 1.0]))
                rk = net.capmask(U)
                ck = capvec(paths, rk, net.delivered(rk))
                zo = rand_sub(rng, rk & net.Xp, rng.choice([0.5, 0.8, 1.0]))
                zn = (zo & ~rand_sub(rng, zo, rng.choice([0.2, 0.5]))) | rand_sub(rng, rk & net.Xp & ~zo, 0.5)
                yo, yn = rand_inst(rng, n), rand_inst(rng, n)
                if not (fe.r1(yo, zo, ck) and fe.r2(yo, zo) and fe.r1(yn, zn, ck) and fe.r2(yn, zn)):
                    continue
                cnt("I5: transitions of flows with R1 and R2 at the start and at the end")
                ok = True
                a = list(bits(zn & ~zo))
                b = list(bits(zo & ~zn))
                rng.shuffle(a)
                rng.shuffle(b)
                z = zo
                for x in a:
                    z |= 1 << x
                    ok &= fe.r1(yo, z, ck) and fe.r2(yo, z)
                ok &= fe.r1(yn, z, ck) and fe.r2(yn, z)
                for x in b:
                    z &= ~(1 << x)
                    ok &= fe.r1(yn, z, ck) and fe.r2(yn, z)
                if not ok:
                    bad("I5 transition", net.show())

def main():
    s = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    t0 = time.process_time()
    rng = random.Random(4711)
    for name, f, c in (("I1", part_I1, 14), ("I2/I3", part_I23, 16), ("I4", part_I4, 14), ("I5", part_I5, 12)):
        a = time.process_time()
        f(rng, c * s)
        print("part %-6s %6.1f s CPU" % (name, time.process_time() - a), flush=True)
    print("\nCounts")
    for key in sorted(B.CNT):
        print("  %-92s %d" % (key, B.CNT[key]))
    print("\nCounterexamples: %d" % len(B.BAD))
    for a, b in B.BAD:
        print("  %s: %s" % (a, b))
    print("\nTotal CPU time %.1f s" % (time.process_time() - t0))

if __name__ == "__main__":
    main()
