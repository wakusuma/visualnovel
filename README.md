# Beyond Topological Reachability: State-Aware Path Evaluation and Infeasible Branch Detection in Interactive Narratives

This repository contains the replication package, empirical benchmark dataset, and semantic verification engine for the research paper:

> **Beyond Topological Reachability: State-Aware Path Evaluation and Infeasible Branch Detection in Interactive Narratives**  
> *Target: Journal of Computer Languages (Elsevier)*  
> Authors: Wahyu Andhyka Kusuma, Lailatul Husniah, Muhammad Fauza Ramadhan  
> *Department of Informatics, Faculty of Engineering, Universitas Muhammadiyah Malang, Indonesia*

---

## 🌐 Live Interactive Software Platform

The automated graph parsing and semantic verification engine is deployed and publicly accessible online at:

🔗 **[https://graph.prestasimahasiswa.my.id/](https://graph.prestasimahasiswa.my.id/)**

Users can interactively upload Ren'Py script files (`.rpy`), generate Control Flow Graphs (CFG), execute semantic interval evaluation, detect infeasible guards, and inspect reachability metrics directly from the web browser.

---

## 🔬 Overview & Key Contributions

Static analysis tools for interactive narratives often model story scripts as Control Flow Graphs (CFGs) and traverse them using topological algorithms (e.g., BFS/DFS). However, pure topological reachability suffers from the **False Reachability Problem**:
- A story ending or choice branch appears reachable in the graph because a directed edge exists.
- In reality, the path is protected by state variable guards (e.g., condition checks on points, items, or morality flags) that can never be satisfied under any valid path history.

### Core Framework Features
1. **Guarded Narrative State Automata (GNSA):** A formal operational semantic model $\mathcal{M} = \langle Q, q_0, \mathcal{V}, \mathcal{E}, \mathcal{G}, \mathcal{U}, \mathcal{T} \rangle$ capturing narrative scenes, state variables, transition guards, and mutations.
2. **Interval Abstract Interpretation:** A polynomial-time evaluation engine operating over an interval lattice $\mathcal{I}(v) = [\lambda_{\min}(v), \lambda_{\max}(v)]$, computing sound variable bounds without exponential state-space explosion.
3. **Novel Semantic Metrics:**
   - **False Reachability Rate (FRR):** Percentage of topologically reachable endings that are semantically infeasible.
   - **Dead State Variable Ratio (DSVR):** Proportion of declared variables never mutated across reachable paths.
   - **Infeasible Guard Density (IGD):** Percentage of conditional choice guards that cannot be satisfied.

---

## 📊 Empirical Benchmark Dataset

The repository provides the complete evaluation data across **28 visual novel codebases** (spanning small game-jam projects, medium narrative titles, and large commercial visual novels):
- **488 script files**
- **11.2 MB total script code**
- **6,701 AST nodes**
- **6,547 transitions**
- **686 story endings**

Dataset artifacts:
- `benchmark_corpus_28.csv`: Tabular evaluation metrics across all 28 projects.
- `benchmark_corpus_28.json`: Structured JSON representation of the corpus.
- `tab_benchmark_28.tex`: LaTeX table summarizing corpus metrics and verification findings.
- `samples/`: Controlled experimental testbeds (`the_question`, `echoes_pre_fix`, and `echoes_post_fix`).

---

## 🚀 Reproduction Instructions

### 1. Requirements & Setup

Ensure Python 3.10+ is installed, then install required dependencies:

```bash
pip install -r requirements.txt
```

### 2. Run the Benchmark

Execute the empirical evaluation script to process the testbed projects and regenerate the corpus metrics:

```bash
python run_semantic_benchmark.py
```

### 3. Regenerate Publication Figures

Generate high-resolution (300 DPI) academic figures:

```bash
python generate_figures.py
```

Output figures will be saved in the `figs/` directory:
- `fig1_false_reachability_concept.png`: Comparison of topological vs. semantic reachability.
- `fig2_abstract_interpretation_lattice.png`: Interval lattice and state transfer operators.
- `fig3_frr_dsvr_distribution.png`: Metric distributions and variable complexity scatter plots.
- `fig4_computation_time_scaling.png`: Execution latency scaling showing linear time complexity.

---

## 📁 Repository Structure

```
.
├── README.md                      # Replication documentation
├── requirements.txt               # Python package dependencies
├── .gitignore                     # Git ignore rules
├── benchmark_corpus_28.csv        # Empirical metrics for all 28 visual novel projects
├── benchmark_corpus_28.json       # JSON format of benchmark results
├── tab_benchmark_28.tex           # LaTeX formatted benchmark summary table
├── run_semantic_benchmark.py      # Automated benchmark replication runner
├── generate_figures.py            # High-resolution figure generation script
├── engine/                        # Static analysis & semantic evaluation engine
│   ├── parser.py                  # Ren'Py AST script parser
│   ├── graph_builder.py           # GNSA graph automata generator
│   ├── analyzer.py                # Topological reachability analyzer
│   ├── state_evaluator.py         # Interval abstract interpretation evaluator
│   ├── repair.py                  # Automated program repair recommendations
│   └── samples.py                 # Sample testbed loader
├── samples/                       # Controlled benchmark scenarios
│   ├── the_question/              # Ren'Py canonical reference scenario
│   ├── echoes_pre_fix/            # Controlled buggy scenario with infeasible guard
│   └── echoes_post_fix/           # Remediated scenario with feasible guards
└── figs/                          # Publication-ready evaluation charts
```

---

## 📖 Citation

If you use this benchmark dataset or verification tool in your research, please cite:

```bibtex
@article{kusuma2026beyond,
  title     = {Beyond Topological Reachability: State-Aware Path Evaluation and Infeasible Branch Detection in Interactive Narratives},
  author    = {Kusuma, Wahyu Andhyka and Husniah, Lailatul and Ramadhan, Muhammad Fauza},
  journal   = {Journal of Computer Languages},
  year      = {2026},
  publisher = {Elsevier}
}
```
