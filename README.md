# DRSynth

Prototype, experiment scripts and raw results for the paper by Taha AkhlaghPasandi and Hamid Haj Seyyed Javadi,
**Counterexample-Guided Synthesis of Downgrade-Resistant Post-Quantum Migration Policies for Software-Defined Networks**.

DRSynth synthesizes phased post-quantum migration plans for software-defined networks. A plan fixes the upgrade schedule, the channels on which the classical fallback is forbidden and the paths installed for every flow. A counterexample-guided loop alternates between a synthesis step on the finite-domain engine of Z3 and a combinatorial verifier. The loop ends with a plan that satisfies the requirements R1 and R2 of the paper in every phase and, in the window mode, in every state of a maintenance window. Otherwise it ends with a set of requirements that cannot hold together and a verified repair. A migration whose inputs have changed continues with a new plan from the state that has been reached, and the window mode also verifies the transition into this plan. A second synthesis engine encodes the same step as a mixed-integer program for the HiGHS solver and serves as an independent cross-check. Three testbeds replay attacks and faults on networks whose channels run real hybrid handshakes, an emulator, a testbed with Open vSwitch and a testbed with strongSwan.

## Requirements

- Python 3.10 or newer. The results of the paper were produced with Python 3.13, z3-solver 5.5.0.0, NetworkX 3.7, Matplotlib 3.11, SciPy 1.18 and NumPy 2.5.
- `pip install -r requirements.txt`
- `rsvg-convert` from librsvg, only for the schematic figures.
- Python 3.15 with OpenSSL 3.5 and `cryptography==46.0.3`, only for the testbeds `azmayesh/shabihsaz.py`, `azmayesh/bastar_ovs.py`, `azmayesh/bastar_ipsec.py` and `azmayesh/panjere_zende.py`. It selects the key exchange groups with `ssl.SSLContext.set_groups`, which Python offers from version 3.15 on. The results of the paper were produced with Python 3.15.0b4 and OpenSSL 3.5.7.
- Open vSwitch 3.3, iproute2, gcc, a Linux host with root rights and a build of OpenSSL 3.5 in `/opt/ossl35`, only for `azmayesh/bastar_ovs.py`. The environment variable `OSSL35` selects another folder.
- strongSwan 6.2.0 in `/opt/strongswan` with its Python package `vici` in `/opt/strongswan/vici`, iproute2 and a Linux host with root rights and `/dev/net/tun`, only for `azmayesh/bastar_ipsec.py`. The environment variables `STRONGSWAN` and `VICI` select other folders. The section on this testbed below lists the build options.
- `geonamescache==3.0.2`, only to rebuild the files in `dade/vaghei` with `azmayesh/joghrafia_amade.py`.

## Topologies

The folder `dade/topologyzoo` holds the 16 GraphML files of the Internet Topology Zoo that the experiments use. They were taken unchanged from https://github.com/sk2/topologyzoo at commit `e278b1b`. The data set is described by Knight et al., The Internet Topology Zoo, IEEE Journal on Selected Areas in Communications 29 (9), 2011, and at http://www.topology-zoo.org. The environment variable `ZOO_DIR` selects another folder with GraphML files. The rule that marks the longest 30 % of the links as exposed measures the length on the network map, because these files hold drawing coordinates and no geographic ones.

## Public data

The folder `dade/vaghei` holds one JSON file per topology with the geographic position, the largest city within 25 kilometers, its population and its country for every switch. `azmayesh/joghrafia_amade.py` built these files from two sources.

- The coordinates of the Internet Topology Zoo as distributed with the REPETITA collection, folder `data/2016TopologyZooUCL_inverseCapacity` of https://github.com/svissicchio/Repetita. Download the `.graph` files into one folder and pass this folder to the script.
- The list of cities with at least 15,000 inhabitants of the GeoNames database, https://www.geonames.org, as contained in the package `geonamescache`.

The field `eslah` lists every corrected position. The value `az_nam` marks a missing position that the name of the place supplied, `miangin_hamsaye` marks a missing position that was set to the mean of the neighbors, and `nam_mokhalef` marks a position that contradicted the name of its place. The model of `nemune_vaghei` in `drsynth/shabake.py` uses two published shares as well. The share of legacy devices of 3.9 % comes from the measurement of F. Holzbauer, M. Maier and J. Ullrich, Destination Reachable: What ICMPv6 Error Messages Reveal About Their Sources, ACM Internet Measurement Conference 2024, https://doi.org/10.1145/3646547.3688420. Fig. 11 of that paper attributes up to 3.9 % of 120,831 core routers to a Linux kernel whose support ended in January 2023. The probability of 0.34 % for a fragile channel is the upper value that Cloudflare reported on 29 September 2023 at https://blog.cloudflare.com/post-quantum-to-origins for origin servers that fail when a post-quantum key share is sent first.

## Layout

Identifiers in the code are written in Persian transliteration. The table maps the files to their role.

| Path | Role |
| --- | --- |
| `drsynth/madel.py` | instances, plans, scenarios, reference semantics and constraint checker |
| `drsynth/manashenasi.py` | symbolic semantics with constant folding |
| `drsynth/sazande.py` | synthesis step, optimization, diagnosis and repair |
| `drsynth/tarkibi.py` | combinatorial verifier |
| `drsynth/rastiazma.py` | SMT verifier and exhaustive enumeration |
| `drsynth/halghe.py` | main loop |
| `drsynth/shabake.py` | generation of instances from real and synthetic topologies, with assigned attributes in `nemune_zoo` and with attributes from public data in `nemune_vaghei` |
| `drsynth/payeha.py` | strategies OPP, DEPEND, STATIC, LINK, PIN, GATE and GREEDY, encodings QSMT and MONO |
| `drsynth/sahih.py` | second synthesis engine, a mixed-integer program solved with HiGHS through SciPy |
| `drsynth/panjere.py` | states of a maintenance window, verifier of the window mode and other orders of the operations |
| `drsynth/edame.py` | instance for the rest of a migration after a change, random changes and continuation of the old plan |
| `drsynth/gozar.py` | transition from the state that has been reached into phase 0 of a new plan, its states after new critical pins and before withdrawals of critical pins, its verifier and other orders |
| `drsynth/radeha.py` | classes of plans, one for each principle of the related works, for both synthesis engines, with a membership check |
| `tests/test_etebar.py` | both verifiers against exhaustive enumeration on small instances |
| `tests/test_tarkibi.py` | combinatorial verifier against enumeration and the SMT verifier, reduction of Theorem 2 |
| `tests/test_nazari.py` | separate implementation of the semantics, checks of Lemma 1, Corollary 1, Proposition 1 and Theorems 1 and 2 |
| `tests/test_masirha.py` | dynamic program of Theorem 1 for few candidate paths against brute force, exhaustive enumeration and the search tree |
| `tests/test_majmooe.py` | bound of Proposition 1 on the size of the kill sets, on random paths and on all key modes of paths with one to ten links |
| `tests/test_radeha.py` | classes of plans with both engines, both verifiers and the membership check |
| `tests/test_panjere.py` | Lemma 4 and Theorem 4 against the separate implementation and exhaustive enumeration, window mode of both engines against the explicit formula |
| `tests/test_edame.py` | replanning with both engines against the explicit formula |
| `tests/test_gozar.py` | Theorem 7 on random transitions and on replanned migrations against exhaustive enumeration, both engines with the check of the transition against the explicit formula |
| `tests/test_vaghei.py` | files of `dade/vaghei` and the attributes derived from them |
| `barresi/lemha.cpp` | search for counterexamples to Lemmas 1 and 4, Corollaries 1 and 2, Proposition 1 and Theorems 4 and 7 on random networks, written from the definitions in the paper |
| `barresi/tarhha.cpp`, `barresi/nemuneha.py` | enumeration of all plans of small random instances against the verdicts, optima, cores and repairs of DRSynth, for Theorems 3, 5 and 6 and Corollary 2 |
| `barresi/bruteforce_check.py`, `barresi/bruteforce_sharper.py` | checker of the audit of the proofs, written without a look at the code of DRSynth |
| `barresi/bazbini.cpp` | third check of Lemma 1, Corollary 1 and Theorems 3 and 4 with a new implementation of Definition 2, Algorithms 1 and 2 and the maintenance window |
| `azmayesh/ejra.py` | experiment runner, one record per run in `natayej/*.jsonl` |
| `azmayesh/ejra_sahih.py` | second synthesis engine on the main experiment and on the 50 small instances |
| `azmayesh/ejra_gostarde.py` | extended benchmark with ten seeds and alternative attribute models |
| `azmayesh/budje_bozorg.py` | audits of fixed plans under fault budgets of up to eight faults with the search tree and the dynamic program, stored in `natayej/budje_bozorg.jsonl` |
| `azmayesh/barresi_hash_asli.py` | the three Garr201201 instances of the main experiment under the hash seeds 0 to 12, compared with the stored records, stored in `natayej/hash_garr_asli.jsonl` |
| `azmayesh/payeh_istaa.py` | baseline STATIC (OPP schedule, no pins, committed flows only on fully capable paths) on the main experiment, the extended benchmark and the Garr201201 hash seeds, stored in `natayej/payeh_istaa.jsonl`, `natayej/payeh_istaa_gostarde.jsonl` and `natayej/payeh_istaa_hash.jsonl` |
| `azmayesh/kholase_istaa.py` | digest of every number on STATIC, stored in `natayej/kholase_istaa.txt` |
| `azmayesh/payeh_moshabeh.py` | strategies DEPEND and GATE, which follow the principles of related works, on the main experiment and the extended benchmark, stored in `natayej/payeh_moshabeh.jsonl` and `natayej/payeh_moshabeh_gostarde.jsonl` |
| `azmayesh/kholase_moshabeh.py` | digest of the comparison of all seven strategies, stored in `natayej/kholase_moshabeh.txt` and `natayej/kholase_moshabeh.json` |
| `azmayesh/tashkhis_gostarde.py` | main loop with the finite-domain engine on all 160 instances of the extended benchmark, with the diagnosis and the repair of the infeasible ones, stored in `natayej/tashkhis_gostarde.jsonl` and `natayej/kholase_tashkhis.txt` |
| `azmayesh/shabihsaz_amade.py` | inputs of the emulator, namely the networks, the plans and the attacks and faults to replay, stored in `natayej/shabihsaz_vorudi/` |
| `azmayesh/shabihsaz.py` | emulator with real TLS 1.3 handshakes, relays and forwarding switches, one record per run in `natayej/shabihsaz/` |
| `azmayesh/bastar_amade.py` | propagation delays of all channels for the testbed with Open vSwitch, stored in `natayej/bastar_vorudi/` |
| `azmayesh/bastar_ovs.py` | testbed with one Open vSwitch per switch, OpenFlow 1.3 and the switch database over hybrid TLS 1.3, link encryptors, relays and wide-area delays, one record per run in `natayej/bastar/` |
| `azmayesh/goruh_ovs.c` | library that applies the group list of a switch to every new TLS session of Open vSwitch |
| `azmayesh/bastar_ipsec.py` | testbed with one IKE daemon of strongSwan per switch, IKEv2 with ML-KEM-768 and ESP on the locally keyed links, one record per run in `natayej/bastar_ipsec/` |
| `azmayesh/strongswan_tun_device.patch` | patch of strongSwan 6.2.0 for hosts whose kernel has no IPv6 |
| `azmayesh/kholase_shabihsaz.py` | comparison of every flow outcome of a testbed with the model, stored in `natayej/kholase_shabihsaz.txt` and `natayej/kholase_shabihsaz.json` with Table S5, in `natayej/kholase_bastar.txt` and `natayej/kholase_bastar.json` with Table S15 and in `natayej/kholase_ipsec.txt` and `natayej/kholase_ipsec.json` with Table S16 |
| `azmayesh/ejra_panjere.py` | window mode and orders of the operations on the 160 instances of the extended benchmark and the 160 instances with attributes from public data, stored in `natayej/panjere.jsonl`, `natayej/panjere_vaghei.jsonl`, `natayej/kholase_panjere.txt` and `natayej/kholase_panjere.json` |
| `azmayesh/ejra_edame.py` | five changes in the middle of a migration on the 122 feasible instances, stored in `natayej/edame.jsonl`, `natayej/kholase_edame.txt` and `natayej/kholase_edame.json` |
| `azmayesh/ejra_gozar.py` | the same changes with and without the check of the transition, with both engines, the SMT verifier, random sequences and other orders, stored in `natayej/gozar.jsonl`, `natayej/kholase_gozar.txt` and `natayej/kholase_gozar.json` |
| `azmayesh/panjere_amade.py` | operations, attacks and wrong orders for the live windows, stored in `natayej/panjere_vorudi/` |
| `azmayesh/panjere_zende.py` | maintenance windows on the emulator or on the testbed with strongSwan, operation by operation, one record per operation in `natayej/panjere_shabihsaz/` and `natayej/panjere_ipsec/` |
| `azmayesh/kholase_zende.py` | comparison of every flow outcome of the live windows with the model, stored in `natayej/kholase_zende_shabihsaz.txt` and `natayej/kholase_zende_shabihsaz.json` and, for strongSwan, in `natayej/kholase_zende_ipsec.txt` and `natayej/kholase_zende_ipsec.json` |
| `azmayesh/saghf_radeha.py` | best plan that every principle allows on all 160 instances of the extended benchmark, stored in `natayej/saghf_radeha.jsonl`, `natayej/kholase_radeha.txt` and `natayej/kholase_radeha.json` |
| `azmayesh/andaze_majmooe.py` | size of all kill sets for the plans of the extended benchmark, stored in `natayej/andaze_majmooe.jsonl`, `natayej/kholase_majmooe.txt` and `natayej/kholase_majmooe.json` |
| `azmayesh/ejra_vaghei.py` | all strategies, DRSynth, diagnosis and repair with attributes from public data, stored in `natayej/vaghei.jsonl`, `natayej/kholase_vaghei.txt` and `natayej/kholase_vaghei.json`. With `--zarib 3`, the share of legacy devices is three times as high, and the results go to `natayej/vaghei_se_barabar.jsonl`, `natayej/kholase_vaghei_se_barabar.txt` and `natayej/kholase_vaghei_se_barabar.json` |
| `azmayesh/joft_vaghei.py` | number of switches on the shortest pair of link-disjoint paths without legacy devices for every sensitive flow, for both shares of legacy devices, stored in `natayej/kholase_joft_vaghei.txt` and `natayej/kholase_joft_vaghei.json` |
| `azmayesh/joghrafia_amade.py` | positions and populations in `dade/vaghei` |
| `azmayesh/kholase_motenaseb.py` | digest of an earlier scalability series with a proportional workload, stored in `natayej/kholase_motenaseb.txt` |
| `azmayesh/ghat_khasmane.py` | committed pairs that some attack disconnects, path statistics and constraint checks of the baselines, stored in `natayej/kholase_ghat.txt` |
| `azmayesh/talash_ghat.py` | least number of exposed channels on which an attacker has to act to disconnect a committed pair, stored in `natayej/talash_ghat.jsonl`, `natayej/kholase_talash.txt` and `natayej/kholase_talash.json`, with the check against enumeration in `natayej/talash_etebar.txt` |
| `azmayesh/kholase.py` | digest of every number quoted in the text, stored in `natayej/kholase.txt` |
| `azmayesh/kholase_gostarde.py` | digest of the numbers of the new experiments, stored in `natayej/kholase_gostarde.txt` |
| `azmayesh/jadval.py` | Tables 8, S1 to S3, S7 and S9 to S13 in `jadvalha/` |
| `azmayesh/jadval_maghale.py` | Tables 7, 9 to 11, S4, S8, S14, S17 and S18 in `jadvalha/` |
| `azmayesh/nemudar.py` | Figs. 14, 16 to 18, S1 and S3 to S6 in `nemudarha/` |
| `azmayesh/nemudar_gostarde.py` | Figs. 15 and S2 in `nemudarha/` |
| `azmayesh/ghalam_majalle.py` | drawing functions for the schematic figures |
| `azmayesh/shemaha.py` | Figs. 1 to 7 and 9 to 11 in `nemudarha/` |
| `azmayesh/ghalam.py` | drawing functions for Figs. 8, 12 and 13 |
| `azmayesh/shekl_moghayese.py` | Fig. 13 in `nemudarha/`, drawn from the extended benchmark |
| `azmayesh/shekl_halghe.py` | Fig. 8 in `nemudarha/`, drawn from a run on Abilene |
| `azmayesh/shekl_abilene.py` | Fig. 12 in `nemudarha/`, drawn from the plans on Abilene |
| `natayej/` | raw results used in the paper |
| `jadvalha/` | generated tables |
| `nemudarha/` | figures in PDF and PNG |

The figure files keep the names of their scripts. A figure with panels is also stored panel by panel, for example as `shekl_nama_a.pdf`, `shekl_nama_b.pdf` and `shekl_nama_c.pdf`. The LaTeX sources use these files under the names `Figure_1a.pdf`, `Figure_1b.pdf` and `Figure_1c.pdf`. The file `shekl_halghe_dorha.pdf` is the upper row of Fig. 8.

| Figure | File | Figure | File |
| --- | --- | --- | --- |
| Fig. 1 | `shekl_nama` | Fig. 13 | `shekl_moghayese` |
| Fig. 2 | `shekl_noavari` | Fig. 14 | `shekl6_bordarha` |
| Fig. 3 | `shekl_samane` | Fig. 15 | `shekl14_bazrha` |
| Fig. 4 | `shekl1_tahdid` | Fig. 16 | `shekl8_meghyas` |
| Fig. 5 | `shekl2_hamle` | Fig. 17 | `shekl9_khata` |
| Fig. 6 | `shekl3_memari` | Fig. 18 | `shekl13_hassasiat` |
| Fig. 7 | `shekl_rastiazma` | Fig. S1 | `shekl10_hazf` |
| Fig. 8 | `shekl_halghe` | Fig. S2 | `shekl15_modelha` |
| Fig. 9 | `shekl_panjere` | Fig. S3 | `shekl5_payeha` |
| Fig. 10 | `shekl16_estegrar` | Fig. S4 | `shekl12_behine` |
| Fig. 11 | `shekl_shabihsaz` | Fig. S5 | `shekl7_hamgarayi` |
| Fig. 12 | `shekl4_abilene` | Fig. S6 | `shekl11_budje` |

The tables with results are stored as follows. The remaining tables contain definitions and no results.

| Table | File | Table | File |
| --- | --- | --- | --- |
| Table 7 | `jadval_bastarha` | Table S8 | `jadval_motenaseb` |
| Table 8 | `jadval_paye` | Table S9 | `jadval_natije` |
| Table 9 | `jadval_saghf` | Table S10 | `jadval_hallal` |
| Table 10 | `jadval_tartib` | Table S11 | `jadval_meghyas` |
| Table 11 | `jadval_edame` | Table S12 | `jadval_hazf` |
| Tables S1 and S2 | `jadval_nemuneha_1`, `jadval_nemuneha_2` | Table S13 | `jadval_nashodani` |
| Table S3 | `jadval_gostarde` | Table S14 | `jadval_vaghei` |
| Table S4 | `jadval_talash` | Tables S15 and S16 | `jadval_bastar`, `jadval_ipsec` |
| Table S5 | `jadval_shabihsaz` | Table S17 | `jadval_panjere` |
| Table S7 | `jadval_topoloji` | Table S18 | `jadval_gozar` |

## Reproducing the paper

```
python3 -m pytest -q tests/
python3 azmayesh/ejra.py etebar --kargar 3
python3 azmayesh/ejra.py asli --kargar 3
python3 azmayesh/ejra.py surdar_zoo --kargar 3
python3 azmayesh/ejra.py hallalha --kargar 3
python3 azmayesh/ejra.py meghyas --kargar 3
python3 azmayesh/ejra.py meghyas_surdar --kargar 3
python3 azmayesh/ejra.py khata_k --kargar 3
python3 azmayesh/ejra.py hazf --kargar 3
python3 azmayesh/ejra.py budje --kargar 3
python3 azmayesh/ejra.py behine --kargar 3
python3 azmayesh/ejra.py hassasiat --kargar 3
python3 azmayesh/ejra_sahih.py asli
python3 azmayesh/ejra_sahih.py etebar
python3 azmayesh/ejra_gostarde.py bazrha --kargar 2
python3 azmayesh/ejra_gostarde.py modelha --kargar 2
python3 azmayesh/ejra_ta_akhar.py
python3 azmayesh/hasteh_faal.py
python3 azmayesh/barresi_hash.py
python3 azmayesh/barresi_hash_asli.py
python3 azmayesh/ejra.py meghyas_motenaseb --kargar 2
python3 azmayesh/ejra.py motenaseb_dogane --kargar 2
python3 azmayesh/payeh_istaa.py hash
python3 azmayesh/payeh_istaa.py asli
python3 azmayesh/payeh_istaa.py gostarde
python3 azmayesh/payeh_moshabeh.py asli
python3 azmayesh/payeh_moshabeh.py gostarde
python3 azmayesh/tashkhis_gostarde.py
PYTHONHASHSEED=0 python3 azmayesh/budje_bozorg.py
python3 azmayesh/ghat_khasmane.py
python3 azmayesh/ghat_khasmane.py --etebar
python3 azmayesh/kholase.py > natayej/kholase.txt
python3 azmayesh/kholase_gostarde.py > natayej/kholase_gostarde.txt
python3 azmayesh/kholase_istaa.py
python3 azmayesh/kholase_motenaseb.py
python3 azmayesh/kholase_moshabeh.py
PYTHONHASHSEED=2 python3 azmayesh/shabihsaz_amade.py
python3.15 azmayesh/shabihsaz.py Abilene AttMpls Janetbackbone Bellcanada Dfn Colt Deltacom GtsCe
python3.15 azmayesh/shabihsaz.py Garr201201 Bics Geant2012 Surfnet Uninett2011 Interoute Ion Cogentco
python3 azmayesh/kholase_shabihsaz.py
python3 azmayesh/bastar_amade.py
for t in Abilene Garr201201 AttMpls Bics Janetbackbone Geant2012 Surfnet; do python3.15 azmayesh/bastar_ovs.py $t; done
python3 azmayesh/kholase_shabihsaz.py --natije natayej/bastar --khoruji natayej/kholase_bastar.txt --jadval jadvalha/jadval_bastar.tex
for t in Abilene Garr201201 AttMpls Bics Janetbackbone Geant2012 Surfnet; do python3.15 azmayesh/bastar_ipsec.py $t; done
python3 azmayesh/kholase_shabihsaz.py --natije natayej/bastar_ipsec --khoruji natayej/kholase_ipsec.txt --jadval jadvalha/jadval_ipsec.tex
python3 azmayesh/saghf_radeha.py --kargar 2
python3 azmayesh/ejra_vaghei.py --kargar 2
python3 azmayesh/ejra_vaghei.py --kargar 2 --zarib 3
python3 azmayesh/joft_vaghei.py
python3 azmayesh/andaze_majmooe.py --kargar 2
python3 azmayesh/ejra_panjere.py --model pishfarz --kargar 2
python3 azmayesh/ejra_panjere.py --model vaghei --kargar 2
python3 azmayesh/ejra_edame.py --kargar 2
python3 azmayesh/ejra_gozar.py --kargar 2
python3 azmayesh/talash_ghat.py --etebar
python3 azmayesh/talash_ghat.py
PYTHONHASHSEED=2 python3 azmayesh/panjere_amade.py
python3.15 azmayesh/panjere_zende.py Abilene Garr201201 AttMpls Bics Janetbackbone Geant2012 Bellcanada Surfnet Dfn Uninett2011
python3.15 azmayesh/panjere_zende.py Cogentco GtsCe Ion Deltacom Interoute Colt
python3 azmayesh/kholase_zende.py
python3.15 azmayesh/panjere_zende.py Abilene Garr201201 AttMpls Bics Janetbackbone Geant2012 Surfnet --bastar ipsec
python3 azmayesh/kholase_zende.py --natije natayej/panjere_ipsec --khoruji natayej/kholase_zende_ipsec
python3 azmayesh/jadval.py
python3 azmayesh/jadval_maghale.py
python3 azmayesh/nemudar.py
python3 azmayesh/nemudar_gostarde.py
python3 azmayesh/shemaha.py
python3 azmayesh/shekl_moghayese.py
python3 azmayesh/shekl_halghe.py
python3 azmayesh/shekl_abilene.py
```

| Experiment | Content | Paper |
| --- | --- | --- |
| `etebar` | 50 small instances against exhaustive enumeration | Section 9.2 |
| `asli` | 48 instances from 16 topologies, strategies, diagnosis and repair | Sections 9.4, 9.5 and 9.8, Table 8, Tables S1, S2, S7, S9 and S13 of the supplementary material, Figs. 14, S3 and S5 |
| `surdar_zoo` | quantified encoding on the same 48 instances | Section 9.6, Tables S1 and S2, Fig. 16 |
| `hallalha` | three exact approaches on nine small instances | Section 9.6, Table S10 |
| `meghyas`, `meghyas_surdar` | synthetic networks with up to 1600 switches | Section 9.6, Table S11, Fig. 16 |
| `motenaseb_dogane` | synthetic networks with 200 to 1600 switches and a proportional workload of 0.4 flows per switch, DRSynth and QSMT | Section 9.6, Table S8 |
| `meghyas_motenaseb` | an earlier run of the same series without QSMT | not quoted |
| `khata_k` | fault budgets of zero to three faults with both verifiers | Section 9.6, Fig. 17 |
| `hazf` | ablation of the design decisions on all 48 instances | Section 9.7, Table S12, Figs. 17 and S1 |
| `budje` | upgrade budget from 40 to 125 percent | Section 9.8, Fig. S6 |
| `behine` | optimizing variant on all 48 instances | Section 9.8, Fig. S4 |
| `hassasiat` | shares of exposed, controller-keyed and fragile channels | Section 9.9, Fig. 18 |
| `ejra_sahih.py asli`, `ejra_sahih.py etebar` | second synthesis engine against the verdicts of the Z3-based loop | Section 9.2 |
| `ejra_gostarde.py bazrha` | 160 instances with the seeds 1 to 10, baselines and second engine | Section 9.4, Figs. 13 and 15, Table S3 (`jadvalha/jadval_gostarde.tex`) |
| `ejra_gostarde.py modelha` | alternative rules for exposed channels, flows and legacy devices | Section 9.9, Fig. S2 |
| `ejra_ta_akhar.py` | the 15 infeasible instances with all deadlines moved to the last phase, decided by the second engine: does a repair without waived flows exist? | Section 9.8 |
| `hasteh_faal.py` | size of the relevant core $D^*$ of Lemma 2 for every scalability instance and every main instance | Section 9.6, Table S11 |
| `barresi_hash_asli.py` | the three Garr201201 instances of the main experiment under the hash seeds 0 to 12 | Section S17 of the supplementary material |
| `barresi_hash.py` | the ten Garr201201 instances under the hash seeds 0 to 9, decided by the second engine and compared with the stored records | Section S17 of the supplementary material |
| `payeh_istaa.py` | strategy STATIC on the 48 main and the 160 extended instances, confirmed with the SMT verifier, with the vectors of its exposure | Section 9.4, Table 8, Figs. 13 to 15 and S3, Tables S1 to S3 |
| `payeh_moshabeh.py` | strategies DEPEND and GATE on the same instances, confirmed with the SMT verifier. The five stored strategies are evaluated again in the same runs and compared with their records | Section 9.4, Tables 6 and 8, Figs. 1, 13 and 14, Table S3 |
| `tashkhis_gostarde.py` | verdict, core and verified repair for every instance of the extended benchmark | Sections 9.2 and 9.8, Fig. 13 |
| `shabihsaz.py` | 16 networks with real hybrid TLS 1.3 handshakes, attacks and faults | Section 9.3, Fig. 11, Tables 7 and S5 |
| `bastar_ovs.py` | 7 networks with Open vSwitch, hybrid TLS 1.3 and wide-area delays, the same attacks and faults | Section 9.3, Fig. 11, Tables 7 and S15 |
| `bastar_ipsec.py` | the same 7 networks with IKEv2, ML-KEM-768 and ESP of strongSwan on the locally keyed links | Section 9.3, Fig. 11, Tables 7 and S16 |
| `ejra_panjere.py` | window mode, other orders, random orders and restarts of switches on 320 instances | Section 9.10, Fig. 9, Table 10, Table S17 |
| `ejra_edame.py` | 606 changes in the middle of a migration, old plan, new plan, conflict and repair, without the check of the transition | Section 9.10, Table 11, columns on the old plan |
| `ejra_gozar.py` | the same changes with the check of the transition | Section 9.10, Table 11, Table S18 |
| `talash_ghat.py` | effort of an attacker who wants to disconnect a committed flow | Section 9.4, Table S4 |
| `panjere_zende.py` | windows of one plan per topology on the emulator and, for seven topologies, with strongSwan | Section 9.10, Section S16 |
| `saghf_radeha.py` | best plan under each principle on the 160 instances of the extended benchmark | Section 9.4, Table 9, Section S12 |
| `ejra_vaghei.py` | 160 instances with attributes from public data, also with three times the share of legacy devices | Section 9.9, Table S14 |
| `joft_vaghei.py` | length of the paths of the sensitive flows under both shares of legacy devices | Section S13 of the supplementary material |
| `andaze_majmooe.py` | size of the kill sets of all plans of the extended benchmark, with and without the redundant events of Proposition 1 | Section 6.2, Section S9 of the supplementary material |
| `ghat_khasmane.py` | disconnections under attack on the 33 feasible instances, with exhaustive checks on the 50 small instances | Section 9.4 |
| `budje_bozorg.py` | complete audits of the baseline plans and the plans of DRSynth on the 48 main instances under 1, 2, 4, 6 and 8 faults, with both hitting-set algorithms | Section 9.6 |
| `tests/test_masirha.py` | mechanical checks of the bound of Theorem 1 for few candidate paths | Section S5 of the supplementary material |
| `tests/test_nazari.py`, `tests/test_majmooe.py`, `tests/test_panjere.py`, `tests/test_edame.py`, `tests/test_gozar.py` | mechanical checks of the theoretical results, of the window mode, of the replanning and of the transition into a new plan | Section S5 of the supplementary material |
| `barresi/lemha.cpp`, `barresi/tarhha.cpp`, `barresi/bruteforce_check.py`, `barresi/bruteforce_sharper.py` | further mechanical checks of all lemmas, corollaries and theorems, stored in `natayej/barresi_lemha_1.txt`, `natayej/barresi_lemha_2.txt` and `natayej/barresi_tarhha.txt` | Section S5 of the supplementary material |
| `barresi/bazbini.cpp` | third check of the central statements, stored in `natayej/barresi_bazbini_1.txt` and `natayej/barresi_bazbini_2.txt`, and its five planted faults in `natayej/barresi_bazbini_ghalat.txt` | Section S5 of the supplementary material |

The third check of the proofs is compiled and run as follows. The arguments are the numbers of networks, instances and windows, the seed and, optionally, the number of a planted fault from 1 to 5.

```
g++ -O3 -march=native -std=c++17 -o bazbini barresi/bazbini.cpp
./bazbini 1000000 20000 1000000 21 > natayej/barresi_bazbini_1.txt
./bazbini 1000000 20000 1000000 20 > natayej/barresi_bazbini_2.txt
for v in 1 2 3 4 5; do ./bazbini 20000 2000 200000 7 $v; done
```

Every run executes in a fresh process with fixed seeds and a time limit of 600 seconds. The flag `--edame` resumes an interrupted experiment. The complete suite of `ejra.py` took about 45 minutes with three workers on four cores of an Intel Xeon processor at 2.1 GHz with 15 GiB of memory. The experiments of `ejra_sahih.py`, `ejra_gostarde.py` and `ghat_khasmane.py` need about 16 minutes of processor time and do not use Z3. They ran on two cores of an Intel Xeon processor at 2.3 GHz, as did `payeh_istaa.py`, which takes about ten minutes, and the experiment `meghyas_motenaseb`, which takes about 25 minutes with two workers. The experiments `payeh_moshabeh.py` and `tashkhis_gostarde.py` and the emulator ran on two cores of an Intel Xeon processor at 2.1 GHz. The first takes about five minutes of processor time, the second about ten minutes, and the emulator takes about half an hour with the two commands above side by side. On the same kind of machine, `saghf_radeha.py` takes about 45 minutes with two workers. `ejra_vaghei.py` takes about 15 minutes with two workers for each share of legacy devices. The published runs with the share of 3.9 % and the maintenance windows of these instances used two cores of an Intel Xeon processor at 2.3 GHz with 15 GiB of memory. The testbed with Open vSwitch takes about ten to fifteen minutes per network, most of it waiting for blocked sessions, so several networks can run side by side. The testbed with strongSwan takes about two seconds per run, and the live windows take about one second per operation. On the same kind of machine and with two workers, `ejra_panjere.py` takes about 25 minutes for both attribute models, `ejra_edame.py` about eleven minutes and `ejra_gozar.py` about 25 minutes. `talash_ghat.py` takes about ten minutes with one worker. The experiment `motenaseb_dogane` takes about an hour, because QSMT often uses the whole time limit on the larger networks. The verdicts are properties of the instances and do not depend on the machine. Run times differ between machines, and iteration counts can differ with other versions of the solver.

## Minimal use

```python
from drsynth import nemune_zoo, ejraye_halghe

nemune = nemune_zoo("Abilene", bazr=1)
natije = ejraye_halghe(nemune)
print(natije.vaziat, natije.tekrar, natije.tedad_senario)
```

The call prints `verified 7 15`, which is the first row of Table S1. The field `natije.siasat` holds the plan. With `bazr=2` the instance is infeasible, and `natije.hasteh` lists the phase budgets, deadlines and availability requirements that cannot hold together. The argument `halat="behine"` selects the optimizing variant, and `halat="tarmim"` selects the repair mode. The argument `rastigar="smt"` replaces the combinatorial verifier by the SMT verifier. The argument `panjere=True` selects the window mode, which returns only plans whose maintenance windows are safe. The class `RastiazmaTarkibi` accepts `kahesh=True`, which drops the redundant events of Proposition 1 from all kill sets. The verdicts are the same in both cases.

```python
from drsynth.sahih import ejraye_halghe_sahih

natije = ejraye_halghe_sahih(nemune)
print(natije["vaziat"], natije["tekrar"], natije["senario"])
```

The second engine runs the same loop with the integer program and returns a dictionary with the verdict, the iterations, the number of collected scenarios and the plan.

## Emulator

`azmayesh/shabihsaz_amade.py` takes the first feasible instance of every topology and exports its network, the plans of DRSynth and of the strategies OPP, DEPEND, STATIC, LINK and PIN, and the runs to execute. The runs of the strategies are the attacks and faults that the combinatorial verifier had found. The runs of DRSynth are the canonical attack for every committed flow, phase and installed path, ten sampled benign faults per phase and one run without any event per phase. The script needs the hash seed 2, so that Garr201201 yields the stored instance.

`azmayesh/shabihsaz.py` builds one network per plan and phase on the local host. Every control channel and every locally keyed link is a TLS 1.3 session through a relay. Upgraded endpoints offer X25519MLKEM768, classical endpoints offer X25519, and an unpinned endpoint retries with X25519 when it receives no answer. The controllers send the keys of the controller-keyed links over both control sessions, and the switches use them with AES-GCM. The relays drop traffic, cut connections or swallow the first message when it offers the hybrid group. A session set-up that exceeds its time limit although no relay interferes is repeated, because it reflects the load of the host. The field `tekrar` counts these repetitions. After every run, the emulator restores the affected sessions, and it records the delivery, the selected path and the protection of all 40 flows. At the end of every network, it offers only the classical group to every upgraded channel, which a pinned channel has to refuse.

`azmayesh/kholase_shabihsaz.py` evaluates the reference semantics of `drsynth/madel.py` on the same plans and events and compares every outcome.

## Testbed with Open vSwitch

`azmayesh/bastar_ovs.py` replays the same runs on Open vSwitch. It needs root rights and starts itself in a network namespace of its own. Every switch is one pair of `ovsdb-server` and `ovs-vswitchd` with the user-space datapath in a further namespace. A control channel carries OpenFlow 1.3 and the database protocol over two TLS 1.3 sessions through relays. The controllers install all rules over OpenFlow and write the keys of the controller-keyed links into the `psk` option of the link ports. The link encryptors read the keys from the local switch database. A fast-failover group selects the path of a flow, and the carrier of one port per path carries the result of the probes.

Open vSwitch loads `azmayesh/goruh_ovs.c` through `LD_PRELOAD`. The library reads the file that the variable `DRSYNTH_GORUHHA` names and offers the listed groups in every new session. Open vSwitch does not fall back to classical groups by itself, so the testbed changes this file after a time limit when the channel is not pinned. The testbed also wakes the main loop of the switch during a connection attempt, because the loop otherwise waits for a timer of one second. The relays delay every message by the propagation time over the geographic distance, which `azmayesh/bastar_amade.py` computes.

## Testbed with strongSwan

`azmayesh/bastar_ipsec.py` replays the same runs with IPsec on the locally keyed links. It needs root rights. Every switch with such a link runs one IKE daemon in a network namespace of its own, and a relay in a further namespace carries out the actions of the adversary. The hybrid proposal is `aes256gcm16-prfsha384-x25519-ke1_mlkem768`, and the relay disrupts it by dropping the messages of the type `IKE_INTERMEDIATE`. The control channels and the forwarding are those of the emulator. strongSwan was built from the release archive of version 6.2.0 with these commands.

```
patch -p1 < strongswan_tun_device.patch
./configure --prefix=/opt/strongswan --sysconfdir=/opt/strongswan/etc --with-piddir=/tmp/ss-pid --disable-defaults \
  --enable-charon --enable-ikev2 --enable-vici --enable-swanctl --enable-openssl --enable-ml --enable-kdf --enable-sha3 \
  --enable-nonce --enable-random --enable-pem --enable-pkcs1 --enable-pkcs8 --enable-pubkey --enable-kernel-netlink \
  --enable-kernel-libipsec --enable-libipsec --enable-socket-default --enable-counters
make && make install
```

The patch is needed only on a host whose kernel has no IPv6. The plugin `kernel-libipsec` processes ESP in user space, so the kernel does not need IPsec support. The Python package `vici` comes from the folder `src/libcharon/plugins/vici/python` of the release archive.

## Maintenance windows

`azmayesh/panjere_amade.py` takes the first feasible instance of every topology and lists the operations of all windows of one plan of the window mode, with a canonical attack after every operation. It also lists the attacks that succeed when the new paths come before the upgrades or the pins. `azmayesh/panjere_zende.py` executes the operations on the emulator one after another. The option `--bastar ipsec` executes them on the testbed with strongSwan instead.

```python
from drsynth import nemune_zoo, ejraye_halghe
from drsynth.panjere import RastiazmaPanjere

nemune = nemune_zoo("Abilene", bazr=1)
natije = ejraye_halghe(nemune, panjere=True)
print(natije.vaziat, RastiazmaPanjere(nemune).peyda(natije.siasat))
```

The call prints `verified []`, so no state of a window violates a requirement.

## Transition into a new plan

`drsynth/gozar.py` describes how a running migration enters a plan that was computed after a change. The new pins come first, the paths follow flow by flow, and pins are withdrawn at the end. The function `sakht_gozar` records the state that has been reached and the requirements that it still satisfies. With the argument `gozar`, both engines return only plans whose transition does not open a gap of its own.

```python
import random
from drsynth import nemune_zoo, ejraye_halghe
from drsynth.edame import nemune_edame, taghir_tasadofi
from drsynth.gozar import RastiazmaGozar, sakht_gozar

nemune = nemune_zoo("Abilene", bazr=1)
siasat = ejraye_halghe(nemune, panjere=True).siasat
taghir = taghir_tasadofi(nemune, siasat, 3, "darmaraz", random.Random(1))
jadid = nemune_edame(nemune, siasat, 3, **taghir)
gozar = sakht_gozar(nemune, siasat, 3, jadid, taghir.get("peyvand"))
natije = ejraye_halghe(jadid, panjere=True, gozar=gozar)
print(natije.vaziat, RastiazmaGozar(jadid, gozar).peyda(natije.siasat))
```

The call prints `verified []`.

## Classes of plans

`drsynth/radeha.py` restricts the synthesis to the plans that a principle of the related works allows. The class `tartib` permits every upgrade order and every choice of paths without pins, `peyvand` adds pins on data links, `hame` pins every capable channel, and `darvaze` commits a flow only over fully upgraded paths whose channels are all pinned.

```python
from drsynth import nemune_zoo
from drsynth.radeha import ejraye_rade

nemune = nemune_zoo("Abilene", bazr=1)
print(ejraye_rade(nemune, "tartib")["vaziat"], ejraye_rade(nemune, "darvaze")["vaziat"])
```

The call prints `infeasible verified`.

## Hash seed and Garr201201

Every instance is determined by its topology and its seed, with one exception. Garr201201 is the only topology whose 2-edge-connected core contains fewer than half of its nodes (22 of 61). NetworkX then iterates the core in the order of a Python set of node names, and this order depends on the hash seed of the process (`PYTHONHASHSEED`). It decides ties between candidate paths of equal length, so some flows of a Garr201201 instance can receive different candidate paths in different processes. All other topologies and all synthetic networks yield the same instances under every hash seed. Set `PYTHONHASHSEED` to a fixed value for runs that must be repeatable bit for bit, and note that `python -I` ignores it.

The experiments ran in fresh processes with the default random hash seed of Python. `azmayesh/barresi_hash.py` regenerates the ten Garr201201 instances of the extended benchmark under the hash seeds 0 to 9 and writes one record per hash seed and instance to `natayej/hash_garr.jsonl`. The field `baraber_ba_zakhire` marks the records that equal the stored result, so every stored Garr201201 result of the extended benchmark can be reproduced with a hash seed listed there, for example

```bash
PYTHONHASHSEED=4 python3 -c "import sys; sys.path[:0] = ['.', 'azmayesh']; import ejra_gostarde as e; print(e.kar(('Garr201201', 3, 'pishfarz')))"
```

Under all ten hash seeds, the verdicts of the seeds 1 to 3 and the exposure of OPP on all ten instances stayed the same. The seeds 4 and 8 became infeasible under some hash seeds, and the pooled exposure of LINK on the 160 instances varied between 50.5 and 50.6 %.

The three Garr201201 records of the main experiment in `natayej/asli.jsonl` came from processes with unrecorded random hash seeds. `azmayesh/barresi_hash_asli.py` reruns them under the hash seeds 0 to 12 and writes `natayej/hash_garr_asli.jsonl`. In all 39 runs the verdict, the exposure of every baseline and the number of relaxed pairs of the repair equal the stored values, whereas the collected scenarios, the cores of the two infeasible instances and some outages of LINK and PIN differ. `azmayesh/payeh_istaa.py hash` evaluates the four stored baselines and STATIC on the same instances under the hash seeds 0 to 12 (`natayej/payeh_istaa_hash.jsonl`). The hash seeds 2, 3, 6, 7, 10 and 12 reproduce the stored exposures and outages of all four baselines on all three instances, whereas under the hash seeds 0, 1, 8 and 11 the feasible instance gives LINK and PIN three more outages, so that the pooled outage rate of LINK over the 33 feasible instances becomes 5.9 instead of 5.8 %. The exposure of STATIC is the same under all 13 hash seeds. `azmayesh/payeh_istaa.py asli` therefore evaluates STATIC on Garr201201 under the hash seed 2, and on all 48 instances the four stored baselines are reproduced exactly in the same runs. No hash seed from 0 to 12 reproduces the iteration counts and cores of the three DRSynth records exactly.

## English glossary

The identifiers in the code are transliterated Persian. The most frequent ones are listed here.

| Identifier | Meaning | Identifier | Meaning |
| --- | --- | --- | --- |
| `madel` | model | `nemune` | instance |
| `manashenasi` | semantics | `siasat` | plan |
| `sazande` | synthesizer | `artegha` | upgrade |
| `tarkibi` | combinatorial (verifier) | `sanjagh` | pin |
| `rastiazma` | verifier | `nasb` | installed paths |
| `halghe` | loop | `taahod` | commitment |
| `sahih` | exact (second synthesis engine) | `jaryan`, `jaryanha` | flow, flows |
| `shabake` | network, instance generator | `hassas` | sensitive |
| `payeha` | baselines | `masir`, `masirha` | path, paths |
| `azmayesh` | experiments | `peyvand` | link |
| `natayej` | results | `kanal`, `kanal_kontrol` | channel, control channel |
| `jadvalha` | tables | `svich`, `kontroler` | switch, controller |
| `nemudarha` | figures | `darmaraz` | exposed |
| `dade` | data | `shekanande` | fragile |
| `ejra` | run | `ghadimi` | legacy |
| `kholase` | digest | `mohlat` | deadline, time limit |
| `jadval`, `nemudar`, `shekl` | table, chart, figure | `budje` | budget |
| `asli` | main experiment | `marahel`, `marhale` | phases, phase |
| `gostarde` | extended benchmark | `senario` | scenario |
| `meghyas` | scale | `kharab`, `dastdad`, `koshte` | failed link, failed handshake, blackholed channel |
| `motenaseb` | proportional | `vaziat`, `hokm` | verdict |
| `surdar` | quantified (QSMT) | `tekrar` | iterations |
| `yekparche` | monolithic (MONO) | `hasteh` | core |
| `hazf` | ablation | `tarmim` | repair |
| `hassasiat` | sensitivity | `behine` | optimizing variant |
| `hallalha` | solvers | `momayezi`, `momayez` | audit |
| `etebar` | validation | `tavafogh` | agreement of the two verifiers |
| `ta_akhar` | deadlines moved to the last phase | `khata_ghid` | violated migration constraints |
| `hasteh_faal` | relevant core D* | `joft_taahod`, `joft_kol` | committed pairs, all flow-phase pairs |
| `budje_bozorg` | large fault budgets | `r1`, `r2` | exposed pairs, disconnected pairs |
| `ghat_khasmane` | disconnection under attack | `bordar` | downgrade vector |
| `istaa` | static (strategy STATIC) | `aghabneshini`, `jaygozini`, `tozi_kelid` | fallback, failover, key distribution |
| `barresi_hash` | check of the hash seed | `shodani`, `nashodani` | feasible, infeasible |
| `bazr` | seed | `dorost` | correct |
| `kargar` | worker | `zakhire`, `baraber_ba_zakhire` | stored, equal to the stored record |
| `moshabeh` | similar (strategies after related works) | `vabastegi`, `darvazeha` | dependency (DEPEND), gates (GATE) |
| `shabihsaz` | emulator | `vorudi`, `khoruji` | input, output |
| `tashkhis` | diagnosis | `joft_raha`, `takhir`, `raha` | relaxed pairs, postponed flows, waived flows |
| `amade` | prepared | `hamle`, `bikhatar`, `adi` | attack, benign fault, run without events |
| `ghalam`, `majalle` | pen (drawing functions), journal | `dir`, `zood` | missed commitments, commitments before the deadline |
| `noavari`, `nama` | innovation, overview | `salam` | first handshake message |
| `saghf`, `bishine` | ceiling, maximum | `rade`, `radeha` | class, classes of plans |
| `tartib`, `hame` | order, all | `vaghei` | real (attributes from public data) |
| `joghrafia`, `mokhtasat` | geography, coordinates | `jamiat`, `shahr`, `keshvar` | population, city, country |
| `jazebe`, `hamegani` | gravity model, uniform | `bastar`, `takhir` | testbed, delay |
| `rele`, `neshani` | relay, address | `goruh`, `goruhha` | group, groups |
| `panjere`, `gam` | maintenance window, operation | `edame`, `taghir` | continuation, change |
| `bohrani` | critical (pin) | `khamooshi` | outage of a restarting switch |
| `zende` | live | `miani` | intermediate |
| `gozar` | transition into a new plan | `bardasht` | withdrawal of a pin |
| `talash` | effort | `salem` | intact, requirements that still hold |
| `motenaseb_dogane` | proportional series with both approaches | `afzoode`, `bardashte` | added, withdrawn |
| `bazbini`, `ghalat` | repeated check, planted fault | `maghale`, `bastarha` | paper, testbeds |
| `zarib` | factor | `se_barabar` | three times |
| `joft` | pair of paths | `miangin`, `bishine` | mean, maximum |

## Use of AI tools

The authors wrote the code with the assistance of Gemini 3.1 Pro from Google and Claude Opus 5.6 from Anthropic.

The additional experiments were run twice with a few exceptions. The classes of plans were computed again only on the 40 instances of the four smallest topologies, and the testbed with Open vSwitch was completed only once after its waiting times had been extended. The testbed with strongSwan and the live windows were run once, and so were the experiments `ejra_gozar.py`, `talash_ghat.py` and `motenaseb_dogane`. Repeated runs gave the same reported values, apart from the first round of the emulation. There, the set-up of one network timed out under load, and 33 of 165,760 outcomes differed. The emulator has repeated timed-out set-ups since then. Every figure is produced by the scripts in `azmayesh/`, and no generative image model was used. Section 9.1 of the manuscript and Section S17 of the supplementary material describe these uses.
