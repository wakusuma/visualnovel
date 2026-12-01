# Interactive Narrative Verification & Direct Automated Program Repair (APR) Benchmark

This repository provides the open-science replication package, static analysis and repair engine, controlled testbeds, and 28-project empirical benchmark dataset supporting our research articles on interactive narrative software engineering:

1. **Semantic Verification & False Reachability (Journal of Computer Languages, Elsevier):**  
   *Beyond Topological Reachability: State-Aware Path Evaluation and Infeasible Branch Detection in Interactive Narratives*
2. **Direct Automated Program Repair & Witness Path Generation (Journal of Systems and Software, Elsevier):**  
   *Direct Automated Program Repair and Witness Path Generation for Interactive Narrative Script Deficiencies*

**Authors:** Wahyu Andhyka Kusuma, Lailatul Husniah, Muhammad Fauza Ramadhan  
*Department of Informatics, Faculty of Engineering, Universitas Muhammadiyah Malang, Indonesia*

---

## Live Interactive Web Platform

The complete graph extractor, state-aware semantic evaluator, minimal BFS witness path generator, and direct Automated Program Repair (APR) engine with regression-free validation is deployed publicly at:

**[https://graph.prestasimahasiswa.my.id/](https://graph.prestasimahasiswa.my.id/)**

Users can upload Ren'Py scripts (`.rpy`), compiled bytecodes (`.rpyc`), or archives (`.rpa`), inspect Control Flow Graphs and Guarded Narrative State Automata, view minimal QA witness breadcrumbs, copy confidence-scored unified-diff patches, and run one-click automated repair directly in the browser.

---

## Core Engine Capabilities (`engine/`)

- **AST Script Parser (`engine/parser.py`):** Extracts labels, choice menus, jump/call transitions, Python state mutations, and conditional guards directly from raw Ren'Py scripts.
- **Guarded Graph Builder (`engine/graph_builder.py`):** Constructs directed control flow graphs and Guarded Narrative State Automata (GNSA).
- **Topological Reachability Analyzer (`engine/analyzer.py`):** Computes Node Reachability Rate (NRR), Ending Coverage Rate (ECR), Cyclomatic Complexity, and ISO/IEC 25010 Functional Suitability metrics.
- **Interval Abstract Interpretation Evaluator (`engine/state_evaluator.py`):** Tracks numeric variable bounds $[\lambda_{\min}(v), \lambda_{\max}(v)]$ in polynomial time $\mathcal{O}(|\mathcal{E}| \cdot |\mathcal{V}|)$ to detect infeasible guards and compute False Reachability Rate (FRR), Dead State Variable Ratio (DSVR), and Infeasible Guard Density (IGD).
- **Direct Narrative APR & Witness Generator (`engine/repair.py`):** Implements `NarrativeRepairEngine` with three deterministic repair operators (`REPLACE_TARGET`, `INSERT_TERMINATION`, `ADJUST_THRESHOLD`), minimal BFS witness breadcrumb generation (`generate_witness_path`), and in-memory script patching (`apply_repairs`) validated via a regression-free generate-and-validate loop.

---

## Empirical Benchmark Artifacts

All experiments cover controlled multi-variable testbeds (`samples/the_question`, `samples/echoes_pre_fix`, `samples/echoes_post_fix`) alongside a corpus of **28 production visual novel projects** (488 script files, 11.2 MB code, 6,701 AST nodes, 6,547 transitions, 686 endings).

### Study 1: Semantic Verification Artifacts
- `run_semantic_benchmark.py`: Executes live AST + interval state evaluation on disk testbeds and exports corpus metrics.
- `benchmark_corpus_28.csv` / `benchmark_corpus_28.json` / `tab_benchmark_28.tex`: Complete 28-project semantic metrics (FRR up to 44.0%, 30 infeasible guards, 15 dead state variables, mean latency 47.9 ms).
- `generate_figures.py` -> `figs/`: Reproduces all four 300-DPI figures for the semantic verification study.

### Study 2: Automated Program Repair (APR) & Witness Path Artifacts
- `run_apr_benchmark.py`: Executes three live experimental phases:
  1. **Live End-to-End Disk APR:** Patches `samples/echoes_pre_fix` in ~0.5 ms, raising Functional Correctness from 45.0% to 100.0% with 0 regressions and 70.8% to 83.3% witness path compression.
  2. **Controlled 90-Fault Mutation Benchmark:** Injects 30 broken-jump typos ($d = 1, 2, 3, \ge 4$), 30 dead-end softlocks, and 30 infeasible numeric guards, verifying 98.9% synthesis rate (89/90), 100.0% precision on synthesized patches, and 0 regressions.
  3. **Corpus-Wide Applicability Profile:** Summarizes 286 actionable repair patches (126 `REPLACE_TARGET`, 130 `INSERT_TERMINATION`, 30 `ADJUST_THRESHOLD`) across 22/28 (78.6%) production games at 3.47 ms mean latency.
- `apr_benchmark_results.json` / `apr_corpus_28.csv` / `tab_apr_corpus_28.tex`: Full APR evaluation datasets and LaTeX tables.
- `generate_apr_figures.py` -> `figs_apr/`: Reproduces all four 300-DPI figures for the APR study.

---

## Quick Reproduction

### 1. Install Dependencies

Requires Python 3.10+:

```bash
pip install -r requirements.txt
```

### 2. Replicate Semantic Verification Study

```bash
python3 run_semantic_benchmark.py
python3 generate_figures.py
```

### 3. Replicate Direct APR & Witness Path Study

```bash
python3 run_apr_benchmark.py
python3 generate_apr_figures.py
```

---

## Repository Structure

```text
.
├── README.md
├── requirements.txt
├── engine/
│   ├── __init__.py
│   ├── parser.py                   # Ren'Py AST script parser
│   ├── graph_builder.py            # GNSA graph generator
│   ├── analyzer.py                 # Topological reachability & ISO 25010 metrics
│   ├── state_evaluator.py          # Interval abstract interpretation evaluator
│   ├── repair.py                   # Direct APR engine & BFS witness path generator
│   ├── samples.py                  # Built-in sample loader
│   ├── storage.py                  # Project artifact storage
│   ├── extractor.py                # RPA/RPYC archive extractor
│   └── batch_runner.py             # Multi-project batch runner
├── samples/
│   ├── the_question/               # Ren'Py canonical baseline
│   ├── echoes_pre_fix/             # Controlled buggy testbed (broken jump, dead-end, infeasible guard, orphan)
│   └── echoes_post_fix/            # Remediated clean baseline
├── run_semantic_benchmark.py       # Semantic verification benchmark runner
├── generate_figures.py             # Semantic verification figure generator
├── benchmark_corpus_28.csv         # 28-project semantic metrics (CSV)
├── benchmark_corpus_28.json        # 28-project semantic metrics (JSON)
├── tab_benchmark_28.tex            # Semantic corpus LaTeX table
├── figs/                           # 300-DPI figures for semantic verification study
├── run_apr_benchmark.py            # Live 3-phase APR & witness benchmark runner
├── generate_apr_figures.py         # APR 300-DPI figure generator
├── apr_benchmark_results.json      # Live APR & 90-fault mutation results (JSON)
├── apr_corpus_28.csv               # 28-project APR applicability profile (CSV)
├── tab_apr_corpus_28.tex           # APR corpus LaTeX table
└── figs_apr/                       # 300-DPI figures for APR study
```

---

## Citation

```bibtex
@article{kusuma2026beyond,
  title     = {Beyond Topological Reachability: State-Aware Path Evaluation and Infeasible Branch Detection in Interactive Narratives},
  author    = {Kusuma, Wahyu Andhyka and Husniah, Lailatul and Ramadhan, Muhammad Fauza},
  journal   = {Journal of Computer Languages},
  year      = {2026},
  publisher = {Elsevier}
}

@article{kusuma2026apr,
  title     = {Direct Automated Program Repair and Witness Path Generation for Interactive Narrative Script Deficiencies},
  author    = {Kusuma, Wahyu Andhyka and Husniah, Lailatul and Ramadhan, Muhammad Fauza},
  journal   = {Journal of Systems and Software},
  year      = {2026},
  publisher = {Elsevier}
}
```
