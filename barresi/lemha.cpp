#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <map>
#include <random>
#include <string>
#include <vector>
using namespace std;
typedef uint32_t M;
static mt19937_64 R; static int V = 0;
static int rnd(int a, int b) { return a + (int)(R() % (uint64_t)(b - a + 1)); }
static M sub(M s, double p) { M r = 0; for (int i = 0; i < 32; i++) if (s >> i & 1 && (R() % 10000) < p * 10000) r |= 1u << i; return r; }
static int pc(M x) { return __builtin_popcount(x); }
struct Sc { M F, H, Z; };
struct Fl { vector<M> dep, ctrl; vector<int> len; };
struct Net {
  int nS, nK, nL, k; vector<pair<int,int>> ends; vector<int> mode; M E, W, pin, links, crit; vector<Sc> adv, ben;
  int nX() const { return nL + nS; }
  M capable(M U) const { M c = 0; for (int x = 0; x < nX(); x++) if ((U >> ends[x].first & 1) && (U >> ends[x].second & 1)) c |= 1u << x; return c & pin; }
  M delivered(M cap) const { M d = 0; for (int l = 0; l < nL; l++) if (mode[l] && (cap >> (nL + ends[l].first) & 1) && (cap >> (nL + ends[l].second) & 1)) d |= 1u << l; return d; }
  M outage(M A) const { M o = 0; for (int x = 0; x < nX(); x++) if ((A >> ends[x].first & 1) || (A >> ends[x].second & 1)) o |= 1u << x; return o; }
};
static Net net() {
  Net N; N.nS = rnd(3, 5); N.nK = rnd(1, 2); N.k = rnd(0, 2); vector<pair<int,int>> all; for (int a = 0; a < N.nS; a++) for (int b = a + 1; b < N.nS; b++) all.push_back({a, b}); shuffle(all.begin(), all.end(), R);
  N.nL = rnd(N.nS, min<int>(all.size(), 7)); for (int i = 0; i < N.nL; i++) { N.ends.push_back(all[i]); N.mode.push_back(rnd(0, 9) < 5); }
  N.links = (1u << N.nL) - 1; N.pin = 0; for (int l = 0; l < N.nL; l++) if (!N.mode[l]) N.pin |= 1u << l; for (int s = 0; s < N.nS; s++) { N.ends.push_back({s, N.nS + rnd(0, N.nK - 1)}); N.pin |= 1u << (N.nL + s); }
  M X = (1u << N.nX()) - 1; do N.E = sub(X, .22); while (pc(N.E) > 4); do N.W = sub(N.pin, .3); while (pc(N.W) > 4); N.crit = N.W & ~N.links;
  M hs = (N.E | N.W) & N.pin; for (M F = 0; F <= N.links; F++) { if (pc(F) > N.k) continue; for (M H = hs;; H = (H - 1) & hs) { if (pc(F) + pc(H & ~N.E) <= N.k) for (M Z = N.E;; Z = (Z - 1) & N.E) { N.adv.push_back({F, H, Z}); if (!Z) break; } if (!(H & ~N.W) && pc(F) + pc(H) <= N.k) N.ben.push_back({F, H, 0}); if (!H) break; } }
  return N; }
static bool flow(const Net &N, Fl &f) {
  int a = rnd(0, N.nS - 1), b = rnd(0, N.nS - 1); if (a == b) return false; vector<vector<int>> P; vector<int> cur; function<void(int, M)> go = [&](int v, M seen) { if (v == b) { P.push_back(cur); return; } for (int l = 0; l < N.nL; l++) { int w = N.ends[l].first == v ? N.ends[l].second : N.ends[l].second == v ? N.ends[l].first : -1; if (w >= 0 && !(seen >> w & 1)) { cur.push_back(l); go(w, seen | 1u << w); cur.pop_back(); } } };
  go(a, 1u << a); if (P.empty()) return false; shuffle(P.begin(), P.end(), R); if (P.size() > 4) P.resize(4); f = Fl();
  for (auto &p : P) { M d = 0, q = 0; for (int l : p) { d |= 1u << l; if (N.mode[l]) { q |= 1u << l; d |= 1u << (N.nL + N.ends[l].first); d |= 1u << (N.nL + N.ends[l].second); } } f.dep.push_back(d); f.ctrl.push_back(q); f.len.push_back(p.size()); } return true; }
static inline int selected(const Fl &f, M Y, M down) { for (size_t i = 0; i < f.dep.size(); i++) if (Y >> i & 1 && !(f.dep[i] & down)) return i; return -1; }
static inline bool prot(const Net &N, const Fl &f, int i, M cap, M del, M H) { return !(f.dep[i] & N.pin & (~cap | H)) && !(f.ctrl[i] & ~del); }
static long long ev = 0; static map<string, long long> n, bad;
static bool r1(const Net &N, const Fl &f, M Y, M cap, M del, M pin, M out = 0) { for (auto &s : N.adv) { ev++; int i = selected(f, Y, s.F | s.Z | (pin & s.H) | out); if (i >= 0 && !prot(N, f, i, cap, del, s.H)) return false; } return true; }
static bool r2(const Net &N, const Fl &f, M Y, M pin) { for (auto &s : N.ben) { ev++; if (selected(f, Y, s.F | (pin & s.H)) < 0) return false; } return true; }
static bool hit(vector<pair<M,M>> &K, size_t i, int b, M F, M H) { while (i < K.size() && ((K[i].first & F) | (K[i].second & H))) i++; if (i == K.size()) return true; if (!b) return false; for (M s = K[i].first; s; s &= s - 1) if (hit(K, i + 1, b - 1, F | (s & -s), H)) return true; for (M s = K[i].second; s; s &= s - 1) if (hit(K, i + 1, b - 1, F, H | (s & -s))) return true; return false; }
static int least(vector<pair<M,M>> K) { for (int b = 0; b <= 6; b++) if (hit(K, 0, b, 0, 0)) return b; return 99; }
static void chk(const char *name, bool ok) { n[name]++; if (!ok) bad[name]++; }
static void lemma1(const Net &N, const Fl &f) {
  M U = sub((1u << (N.nS + N.nK)) - 1, .8), cap = N.capable(U), del = N.delivered(cap), pin = sub(cap, .5), Y = sub((1u << f.dep.size()) - 1, .8); vector<int> viol(4, 0);
  for (auto &s : N.adv) { ev++; int p = selected(f, Y, s.F | s.Z | (pin & s.H)); if (p < 0 || prot(N, f, p, cap, del, s.H)) continue; viol[p] = 1; M Ep = N.E & f.dep[p] & N.pin & ~pin; if (V == 1) Ep = N.E & f.dep[p] & N.pin; Sc c{s.F, (s.H & ~N.E) | Ep, N.E & ~f.dep[p]}; if (V == 2) c.Z = N.E;
    bool adm = pc(c.F) + pc(c.H & ~N.E) <= N.k && !(c.H & ~((N.E | N.W) & N.pin)) && !(c.Z & ~N.E); int q = selected(f, Y, c.F | c.Z | (pin & c.H)); chk("Lemma 1, violating scenarios", adm && q == p && !prot(N, f, p, cap, del, c.H)); }
  for (size_t p = 0; p < f.dep.size(); p++) { if (!(Y >> p & 1)) continue; M Ep = N.E & f.dep[p] & N.pin & ~pin; int b = 99; if ((f.dep[p] & N.pin & ~cap) || Ep) b = 0; else if (N.W & f.dep[p] & ~pin & ~N.E) b = 1;
    vector<pair<M,M>> K, L; for (size_t q = 0; q < p; q++) { if (!(Y >> q & 1) || (N.E & f.dep[q] & ~f.dep[p])) continue; M out = V == 3 ? ~0u : ~f.dep[p]; M KF = f.dep[q] & N.links & out, KH = N.W & pin & f.dep[q] & out; K.push_back({KF, KH}); L.push_back({KF, KH & ~N.links}); chk("Proposition 1, size of the kill set", pc(KF) + pc(KH & ~N.links) <= 2 * f.len[q] + (V == 4 ? 0 : 1)); }
    int h = least(K); chk("Proposition 1, value of h_p", h == least(L)); chk("Corollary 1, R1 on installed paths", (b + h <= N.k) == (viol[p] == 1)); }
  vector<pair<M,M>> K, L; for (size_t q = 0; q < f.dep.size(); q++) if (Y >> q & 1) { K.push_back({f.dep[q] & N.links, N.W & pin & f.dep[q]}); L.push_back({f.dep[q] & N.links, N.W & pin & f.dep[q] & ~N.links}); int sz = pc(L.back().first) + pc(L.back().second); chk("Proposition 1, size of the kill set", sz <= 2 * f.len[q] + (V == 4 ? 0 : 1)); }
  bool ok = r2(N, f, Y, pin); chk("Corollary 1, R2", ok == !hit(K, 0, N.k, 0, 0)); chk("Corollary 1, R2", ok == !hit(L, 0, N.k, 0, 0)); }
static void lemma4(const Net &N, const Fl &f) {
  M all = (1u << (N.nS + N.nK)) - 1, U = sub(all, .75), full = N.capable(U), cap = sub(full, .8), can = N.delivered(cap), del = sub(can, .85), pin = sub(cap, .5), Y = sub((1u << f.dep.size()) - 1, .8); bool a = r1(N, f, Y, cap, del, pin), b = r2(N, f, Y, pin);
  if (a) { for (M s = full & ~cap; s; s &= s - 1) chk("Lemma 4, R1 after a rekeying", r1(N, f, Y, cap | (s & -s), del, pin)); for (M s = can & ~del; s; s &= s - 1) chk("Lemma 4, R1 after a rekeying", r1(N, f, Y, cap, del | (s & -s), pin)); M A = sub(all & ~U, .6); if (A) chk("Lemma 4, R1 during an outage", r1(N, f, Y, cap, del, pin, N.outage(V == 5 ? sub(all, .5) : A))); }
  for (M s = cap & ~pin; s; s &= s - 1) { M x = s & -s; bool cr = x & N.crit; if (a) chk("Lemma 4, R1 after a new pin", r1(N, f, Y, cap, del, pin | x)); if (b && !cr) chk("Lemma 4, R2 after a pin that is not critical", r2(N, f, Y, pin | x)); if (b && cr && (a || V == 6)) chk("Lemma 4, R2 after a critical pin of a committed flow", r2(N, f, Y, pin | x)); } }
static void theorem4(const Net &N, const Fl &f) {
  M all = (1u << (N.nS + N.nK)) - 1, U0 = sub(all, .75), U1 = U0 | sub(all, .5), c0 = N.capable(U0), c1 = N.capable(U1), d0 = N.delivered(c0), d1 = N.delivered(c1), P0 = sub(c0, .4), P1 = P0 | sub(c1, .5), nY = (1u << f.dep.size()) - 1, Y0 = sub(nY, .75), Y1 = rnd(0, 3) ? sub(nY, .75) : Y0; if (!r2(N, f, Y0, P0) || !r2(N, f, Y1, P1)) return; bool a0 = r1(N, f, Y0, c0, d0, P0), a1 = r1(N, f, Y1, c1, d1, P1); bool C0 = a0 && a1 && rnd(0, 1); n["Theorem 4, windows"]++;
  M np = P1 & ~P0, x = np & ~N.crit, y = np & N.crit; vector<M> pins; for (M s = x;; s = (s - 1) & x) { pins.push_back(P0 | s); if (!s) break; } M cur = P0 | x; for (M s = y; s; s &= s - 1) { cur |= s & -s; pins.push_back(cur); }
  bool safe = true; M nc = c1 & ~c0; if (C0) for (M s = nc;; s = (s - 1) & nc) { M cp = c0 | s, cn = N.delivered(cp) & ~d0; for (M d = cn;; d = (d - 1) & cn) { chk("Theorem 4, R1 in window states", r1(N, f, Y0, cp, d0 | d, P0)); if (!d) break; } if (!s) break; }
  for (M p : pins) { if (!r2(N, f, Y0, p)) safe = false; if (C0) chk("Theorem 4, R1 in window states", r1(N, f, V == 7 ? Y1 : Y0, c1, d1, p)); } bool cond = !y || r2(N, f, Y0, P1); chk("Theorem 4, criterion", safe == cond); if (!safe) { n["Theorem 4, unsafe windows"]++; chk("Theorem 4, flows that can fail", !C0 && Y0 != Y1); }
  if (!C0) for (M s = np;; s = (s - 1) & np) { chk("Finer order, R2", r2(N, f, Y1, P0 | s)); if (!s) break; }
  if (a1) { M P = P1; for (int i = 0; i < 2; i++) { P = P & sub(~0u, .6); chk("Corollary 2, earlier phases", r2(N, f, Y1, P)); } } }
static void theorem7(const Net &N, const Fl &f) {
  M all = (1u << (N.nS + N.nK)) - 1, U = sub(all, .85), c = N.capable(U), d = N.delivered(c), P0 = sub(c, .45), P1 = sub(c, .5), nY = (1u << f.dep.size()) - 1, Y0 = sub(nY, .75), Y1 = sub(nY, .75); bool a = r1(N, f, Y0, c, d, P0) && r1(N, f, Y1, c, d, P1), b = r2(N, f, Y0, P0) && r2(N, f, Y1, P1); if (!a && !b) return; n["Theorem 7, transitions"]++;
  M nw = P1 & ~P0, wd = P0 & ~P1, x = nw & ~N.crit, y = nw & N.crit, u = wd & N.crit, v = wd & ~N.crit; vector<pair<M,M>> st; for (M s = x;; s = (s - 1) & x) { st.push_back({Y0, P0 | s}); if (!s) break; } M cur = P0 | x; for (M s = y; s; s &= s - 1) { cur |= s & -s; st.push_back({Y0, cur}); } M top = P0 | P1;
  if (V == 8) for (M s = wd; s; s &= s - 1) st.push_back({Y0, top & ~(s & -s)}); for (M s = u;; s = (s - 1) & u) { st.push_back({Y1, top & ~s}); if (!s) break; } for (M s = v;; s = (s - 1) & v) { st.push_back({Y1, top & ~u & ~s}); if (!s) break; }
  if (a) for (auto &s : st) chk("Theorem 7, R1 in all states", r1(N, f, s.first, c, d, s.second)); if (b) { bool ok = true; for (auto &s : st) if (!r2(N, f, s.first, s.second)) ok = false; bool cr = (!y || r2(N, f, Y0, top)) && (!u || r2(N, f, Y1, top)); chk("Theorem 7, criterion for R2", ok == cr); if (!ok) n["Theorem 7, unsafe transitions"]++; } }
int main(int c, char **a) { R.seed(atoll(a[1])); long long N0 = atoll(a[2]); if (c > 3) V = atoi(a[3]); for (long long i = 0; i < N0; i++) { Net N = net(); for (int j = 0; j < 2; j++) { Fl f; if (!flow(N, f)) continue; lemma1(N, f); lemma4(N, f); lemma4(N, f); theorem4(N, f); theorem4(N, f); theorem7(N, f); theorem7(N, f); } }
  long long b = 0; for (auto &p : n) printf("%-58s %12lld  counterexamples %lld\n", p.first.c_str(), p.second, bad[p.first]); for (auto &p : bad) b += p.second; printf("networks %lld, evaluated states under scenarios %lld, counterexamples %lld\n", N0, ev, b); return 0; }
