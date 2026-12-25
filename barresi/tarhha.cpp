#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
typedef uint32_t M;
struct Flow { int sens, dl; vector<M> dep, ctrl; };
struct Sc { M F, H, Z; };
struct Inst {
  int nS, nK, nL, tau, k, m, comp;
  vector<array<int,2>> ends; vector<int> mode, ctl, rel, B;
  M E, W, legacy, U0, keep, pinnable, links, ctrlLinks;
  vector<Flow> fl; vector<Sc> adv, ben, poolAdv, poolBen;
  int nX() const { return nL + nS; } int nD() const { return nS + nK; }
};
static bool rd(Inst &I) {
  if (!(cin >> I.nS)) return false;
  cin >> I.nK >> I.nL; I.ends.clear(); I.mode.assign(I.nL, 0); I.ctl.assign(I.nS, 0); I.links = I.ctrlLinks = 0; I.pinnable = 0;
  for (int l = 0; l < I.nL; l++) { int a, b, md; cin >> a >> b >> md; I.ends.push_back({a, b}); I.mode[l] = md; I.links |= 1u << l; if (md) I.ctrlLinks |= 1u << l; else I.pinnable |= 1u << l; }
  for (int s = 0; s < I.nS; s++) { cin >> I.ctl[s]; I.ends.push_back({s, I.ctl[s]}); I.pinnable |= 1u << (I.nL + s); }
  cin >> I.E >> I.W >> I.legacy >> I.U0 >> I.keep; I.rel.assign(I.nD(), 1); for (auto &r : I.rel) cin >> r;
  cin >> I.tau; I.B.assign(I.tau + 1, 0); for (int t = 1; t <= I.tau; t++) cin >> I.B[t];
  cin >> I.k >> I.m >> I.comp; int nF; cin >> nF; I.fl.assign(nF, {});
  for (auto &f : I.fl) { int nP; cin >> f.sens >> f.dl >> nP; for (int i = 0; i < nP; i++) { int c; cin >> c; M d = 0, q = 0; while (c--) { int l; cin >> l; d |= 1u << l; if (I.mode[l]) { q |= 1u << l; d |= 1u << (I.nL + I.ends[l][0]); d |= 1u << (I.nL + I.ends[l][1]); } } f.dep.push_back(d); f.ctrl.push_back(q); } }
  I.adv.clear(); I.ben.clear(); M hs = (I.E | I.W) & I.pinnable;
  for (M F = 0; F <= I.links; F++) { int a = __builtin_popcount(F); if (a > I.k) continue;
    for (M H = hs;; H = (H - 1) & hs) {
      if (a + __builtin_popcount(H & ~I.E) <= I.k) for (M Z = I.E;; Z = (Z - 1) & I.E) { I.adv.push_back({F, H, Z}); if (!Z) break; }
      if (!(H & ~I.W) && a + __builtin_popcount(H) <= I.k) I.ben.push_back({F, H, 0});
      if (!H) break; } }
  int nP; cin >> nP; I.poolAdv.clear(); I.poolBen.clear();
  while (nP--) { Sc s; cin >> s.F >> s.H >> s.Z; I.poolAdv.push_back(s); if (!s.Z && !(s.H & ~I.W) && __builtin_popcount(s.F) + __builtin_popcount(s.H) <= I.k) I.poolBen.push_back(s); }
  return true;
}
struct Brute {
  Inst &I; const vector<Sc> &A, &Bn; vector<unordered_map<uint64_t, M>> r1, r2; long long evals = 0, states = 0;
  Brute(Inst &i, const vector<Sc> &a, const vector<Sc> &b) : I(i), A(a), Bn(b), r1(i.fl.size()), r2(i.fl.size()) {}
  M capable(M U) const { M c = 0; for (int x = 0; x < I.nX(); x++) if ((U >> I.ends[x][0] & 1) && (U >> I.ends[x][1] & 1)) c |= 1u << x; return c & I.pinnable; }
  M delivered(M cap) const { M d = 0; for (int l = 0; l < I.nL; l++) if (I.mode[l] && (cap >> (I.nL + I.ends[l][0]) & 1) && (cap >> (I.nL + I.ends[l][1]) & 1)) d |= 1u << l; return d; }
  M R2(int f, M pin) { auto it = r2[f].find(pin); if (it != r2[f].end()) return it->second; const Flow &g = I.fl[f]; int n = g.dep.size(); M ok = (1u << (1 << n)) - 1; if (n == 5) ok = ~0u;
    states++; for (auto &s : Bn) { M down = s.F | s.Z | (pin & s.H), al = 0; for (int i = 0; i < n; i++) if (!(g.dep[i] & down)) al |= 1u << i; for (M Y = 0; Y < (1u << n); Y++) if (!(Y & al)) ok &= ~(1u << Y); evals++; }
    return r2[f][pin] = ok; }
  M R1(int f, M pin, M cap, M del) { uint64_t key = ((uint64_t)pin << 32) ^ ((uint64_t)cap << 16) ^ del ^ ((uint64_t)del << 48); auto it = r1[f].find(key); if (it != r1[f].end()) return it->second; const Flow &g = I.fl[f]; int n = g.dep.size(); M ok = (1u << (1 << n)) - 1;
    states++; for (auto &s : A) { M down = s.F | s.Z | (pin & s.H), al = 0, pr = 0; for (int i = 0; i < n; i++) { if (!(g.dep[i] & down)) al |= 1u << i; if (!(g.dep[i] & I.pinnable & (~cap | s.H)) && !(g.ctrl[i] & ~del)) pr |= 1u << i; }
      for (M Y = 0; Y < (1u << n); Y++) { M a = Y & al; if (a && !(pr >> __builtin_ctz(a) & 1)) ok &= ~(1u << Y); } evals++; }
    return r1[f][key] = ok; }
  M windowOld(int f, bool needR1, bool needR2, M U0, M U1, M P0, M P1) {
    int n = I.fl[f].dep.size(); M ok = (1u << (1 << n)) - 1; M c0 = capable(U0), c1 = capable(U1), d0 = delivered(c0), d1 = delivered(c1); M crit = I.W & ~I.links & I.pinnable;
    if (needR1) { M nc = c1 & ~c0; for (M s = nc;; s = (s - 1) & nc) { M cap = c0 | s, can = delivered(cap) & ~d0; for (M d = can;; d = (d - 1) & can) { ok &= R1(f, P0, cap, d0 | d); if (!d) break; } if (!s) break; } }
    M np = P1 & ~P0, a = np & ~crit, b = np & crit; vector<M> pins; for (M s = a;; s = (s - 1) & a) { pins.push_back(P0 | s); if (!s) break; }
    M cur = P0 | a; while (b) { M x = b & -b; b ^= x; cur |= x; pins.push_back(cur); }
    for (M p : pins) { if (needR2) ok &= R2(f, p); if (needR1) ok &= R1(f, p, c1, d1); }
    return ok; }
  int solve(M Q, bool window, int objective, bool postponed) {
    int nF = I.fl.size(), nq = 0; vector<int> dlQ(nF, 0), avQ(nF, 0), bQ(I.tau + 1, 0); for (int f = 0; f < nF; f++) if (I.fl[f].sens) dlQ[f] = Q >> nq++ & 1; for (int f = 0; f < nF; f++) avQ[f] = Q >> nq++ & 1; for (int t = 1; t <= I.tau; t++) bQ[t] = Q >> nq++ & 1; int cQ = Q >> nq & 1;
    M all = (1u << I.nD()) - 1; int best = -1; typedef array<int, 64> V; vector<vector<V>> st(I.tau + 1, vector<V>(nF)); vector<M> Us(I.tau + 1), Ps(I.tau + 1);
    auto stable = [&](int f, int t, M U, M P, int c) { M cap = capable(U), ok = ~0u; if (avQ[f]) ok &= R2(f, P); if (c) ok &= R1(f, P, cap, delivered(cap)); return ok; };
    auto gain = [&](int f, int t, int c) { if (!c) return 0; if (objective == 1) return 1; if (objective == 2) return t >= I.fl[f].dl ? 1 : 0; return 0; };
    auto allowed = [&](int f, M Y) { int n = I.fl[f].dep.size(); if (I.fl[f].sens) return __builtin_popcount(Y) <= I.m; return Y == (1u << n) - 1; };
    function<void(int)> go = [&](int t) {
      M U = Us[t], P = Ps[t]; int tot = 0;
      for (int f = 0; f < nF; f++) { const Flow &g = I.fl[f]; V v; v.fill(-1); int bf = -1; M win[2] = {~0u, ~0u};
        if (t && window) for (int c = 0; c <= g.sens; c++) win[c] = windowOld(f, c, avQ[f], Us[t - 1], U, Ps[t - 1], P);
        for (int c = 0; c <= g.sens; c++) { if (g.sens && dlQ[f] && t >= g.dl && !c) continue; if (postponed && t == I.tau && g.sens && !c) continue; M ok = stable(f, t, U, P, c);
          for (M Y = 0; Y < (1u << g.dep.size()); Y++) { if (!allowed(f, Y) || !(ok >> Y & 1)) continue; int b = -1;
            if (!t) b = 0; else for (int c0 = 0; c0 <= c; c0++) for (M Z = 0; Z < (1u << g.dep.size()); Z++) { int w = st[t - 1][f][Z * 2 + c0]; if (w >= 0 && (win[c0] >> Z & 1)) b = max(b, w); }
            if (b >= 0) { v[Y * 2 + c] = b + gain(f, t, c); bf = max(bf, v[Y * 2 + c]); } } }
        if (bf < 0) return; st[t][f] = v; tot += bf; }
      if (t == I.tau) { if (cQ && I.comp && (U | I.legacy) != all) return; best = max(best, tot); return; }
      M can = 0; for (int d = 0; d < I.nD(); d++) if (!(U >> d & 1) && !(I.legacy >> d & 1) && I.rel[d] <= t + 1) can |= 1u << d;
      for (M s = can;; s = (s - 1) & can) { if (!bQ[t + 1] || __builtin_popcount(s) <= I.B[t + 1]) { Us[t + 1] = U | s; M pc = capable(U | s) & ~P; for (M p = pc;; p = (p - 1) & pc) { Ps[t + 1] = P | p; go(t + 1); if (!p || (best >= 0 && !objective)) break; } } if (!s || (best >= 0 && !objective)) break; } };
    Us[0] = I.U0; M pc = capable(I.U0) & ~I.keep; for (M p = pc;; p = (p - 1) & pc) { Ps[0] = I.keep | p; go(0); if (!p || (best >= 0 && !objective)) break; }
    return best; }
};
int main() {
  Inst I; int id = 0; long long bad = 0; map<string, long long> n; long long evals = 0;
  while (rd(I)) {
    int nq = I.tau + 1 + I.fl.size(); for (auto &f : I.fl) nq += f.sens; M full = (1u << nq) - 1; Brute b(I, I.adv, I.ben), pool(I, I.poolAdv, I.poolBen);
    int modes; cin >> modes; int plain[4] = {-9, -9, -9, -9};
    auto err = [&](const string &s) { bad++; printf("MISMATCH instance %d: %s\n", id, s.c_str()); };
    for (int w = 0; w < modes; w++) {
      int verdict, core, obj, rep; cin >> verdict >> core >> obj >> rep; M noDl = full; int q = 0; for (auto &f : I.fl) if (f.sens) noDl &= ~(1u << q++);
      int feas = b.solve(full, w, 0, false), opt = b.solve(full, w, 1, false), keep = b.solve(noDl, w, 2, false), post = b.solve(noDl, w, 0, true);
      vector<int> old; for (auto &f : I.fl) { old.push_back(f.dl); if (f.sens) f.dl = I.tau; } int moved = b.solve(full, w, 0, false); for (size_t i = 0; i < old.size(); i++) I.fl[i].dl = old[i];
      n["runs"]++; n[feas >= 0 ? "feasible" : "infeasible"]++; if ((feas >= 0) != (verdict == 1)) err("verdict");
      if (opt != obj) err("optimum " + to_string(opt) + " against " + to_string(obj)); if (keep != rep) err("repair " + to_string(keep) + " against " + to_string(rep));
      if (keep >= 0 && feas < 0) n["repaired"]++; if (keep < 0) n["not repairable"]++; if ((post >= 0) != (moved >= 0)) err("postponement"); if (feas < 0 && post >= 0) n["repair without waived flows"]++;
      if (feas < 0) { if (core < 0) err("no core"); else { n["cores"]++; if (b.solve(core, w, 0, false) >= 0) err("core is satisfiable"); for (int i = 0; i < nq; i++) if (core >> i & 1) { n["requirements in cores"]++; if (!w && pool.solve(core & ~(1u << i), 0, 0, false) < 0) err("core is not minimal"); if (b.solve(core & ~(1u << i), w, 0, false) >= 0) n["cores minimal for all scenarios"]++; } } }
      int now[4] = {feas, opt, keep, post}; if (!w) copy(now, now + 4, plain); else for (int i = 0; i < 4; i++) if ((i == 1 || i == 2) ? now[i] != plain[i] : (now[i] >= 0) != (plain[i] >= 0)) err("window mode differs, value " + to_string(i));
    }
    evals += b.evals + pool.evals; id++; if (id % 100 == 0) { printf("instances %d mismatches %lld\n", id, bad); fflush(stdout); }
  }
  printf("instances %d mismatches %lld scenario evaluations %lld\n", id, bad, evals); for (auto &p : n) printf("%s: %lld\n", p.first.c_str(), p.second); return bad != 0;
}
