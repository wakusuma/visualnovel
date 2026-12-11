# Interactive Narrative Verification, Semantic Analysis & Direct APR Benchmark Suite

Open-science replication package, static AST/CFG parser, interval abstract interpretation engine, minimal BFS witness generator, direct Automated Program Repair (APR) synthesizer, and empirical datasets supporting three companion studies in interactive narrative software engineering:

1. **Topological Reachability & ISO/IEC 25010 Quality Verification** (*International Journal of Serious Games*, Serious Games Society):  
   *Automated Reachability Testing and Topological Verification of Branching Narratives in Visual Novel Scripts*
2. **State-Aware Semantic Path Evaluation** (*Journal of Computer Languages*, Elsevier):  
   *Beyond Topological Reachability: State-Aware Path Evaluation and Infeasible Branch Detection in Interactive Narratives*
3. **Direct Automated Program Repair & Witness Path Generation** (*Journal of Systems and Software*, Elsevier):  
   *Direct Automated Program Repair and Witness Path Generation for Interactive Narrative Script Deficiencies*

**Authors:** Wahyu Andhyka Kusuma (`wahyukusuma@umm.ac.id`), Lailatul Husniah, Muhammad Fauza Ramadhan  
*Department of Informatics, Faculty of Engineering, Universitas Muhammadiyah Malang, Indonesia*

---

## Interactive Web Platform

The complete verification and APR engine is deployed online at:

**[https://graph.prestasimahasiswa.my.id/](https://graph.prestasimahasiswa.my.id/)**

Upload `.rpy`, `.rpyc`, or `.rpa` script archives to inspect Control-Flow Graphs, Guarded Narrative State Automata (GNSA), False Reachability anomalies, minimal BFS QA witness traces, unified-diff patches, and one-click regression-checked repair.

---

## Copyright Notice & Dataset Redistribution Policy

All **28 production visual novel metrics** (`replication_data/corpus_28_verified.json` & `.csv`), statistical tests, baseline outputs, and figures in this repository are **100% live-reconciled** with [graph.prestasimahasiswa.my.id](https://graph.prestasimahasiswa.my.id/). Third-party commercial or community `.rpy` source scripts from itch.io titles are excluded from raw source redistribution to respect upstream software copyrights; instead, raw runnable source scripts are bundled for the three open-source / controlled baselines (`samples/the_question`, `samples/echoes_pre_fix`, `samples/echoes_post_fix`) alongside full non-copyrighted JSON/CSV structural records for all 28 corpus games and all external baseline logs (Puchalski and Woźna-Szcześniak, *Symmetry* 2026).

---

## Key Verified Empirical Outcomes

| Study | Ground Truth / Corpus | Baselines Compared | Key Verified Results |
| :--- | :--- | :--- | :--- |
| **Paper 1 (Topological)** | GT-40 + 28 production games ($V=6,701$, $E=6,547$) | `B1` Syntactic Lint, `B2` Explore ($K=100$), Puchalski (2026) | **100.0% F1** on GT-40 (McNemar $p=1.91\times 10^{-6}$ vs B1, $0.00195$ vs B2); **256 defects** (+103.2% over lint, Wilcoxon $p=0.00038$); **Kruskal-Wallis $p=0.0026$** across size tiers; **20.04 ms** mean runtime |
| **Paper 2 (Semantic)** | GT-40 Semantic + 28 production games (1,667 state vars, 79 guards) | `B1` Pure Topological, `B2` Stateful Explore ($K=200$) | **100.0% F1** on GT-40 Semantic (McNemar $p=1.86\times 10^{-9}$ vs B1, $0.00195$ vs B2 with 0 vs 10 FPs); **43 live semantic anomalies** across **21.4%** of games; **25.0% FRR** on Echoes Pre-Fix; **0.27 ms** mean latency |
| **Paper 3 (Direct APR)** | Live disk testbed + 90 seeded faults + 10-case phantom probe + 28 games | `APR-1` Structural-Cut, `APR-2` Greedy ($\theta=0.0$), Puchalski (2026) | **98.9% exact-match** on 90 faults (vs 33.3% APR-1, McNemar $p=3.47\times 10^{-18}$); **0/10 phantom misroutes** (vs 10/10 greedy); **261 localized defects**, **105 applied single-pass patches** (**92.9%** regression-free + G&V rollback protection) |

---

## Quick Reproduction

Install dependencies (Python 3.10+):

```bash
pip install -r requirements.txt
```

### 1. Run Unit Tests (`engine/`)

```bash
python3 -m pytest tests/ -q
```

### 2. Reproduce Paper 1 (Topological Reachability & Statistics)

```bash
python3 run_paper1_benchmark.py
python3 generate_paper1_figures.py
```

Outputs `paper1_results.json`, `tab_p1_corpus_28.tex`, and 300-DPI figures in `figs_p1/`.

### 3. Reproduce Paper 2 (Semantic Verification, FRR/DSVR/IGD)

```bash
python3 run_semantic_benchmark.py
python3 generate_figures.py
```

Outputs `paper2_results.json`, `tab_benchmark_28.tex`, and 300-DPI figures in `figs/`.

### 4. Reproduce Paper 3 (Automated Program Repair & Witness Paths)

```bash
python3 run_apr_benchmark.py
python3 generate_apr_figures.py
```

Outputs `apr_benchmark_results.json`, `apr_corpus_28.csv`, `tab_apr_corpus_28.tex`, and 300-DPI figures in `figs_apr/`.
