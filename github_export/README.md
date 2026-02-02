# Trinity Framework: Prompt-Framing Dependent Self-Expression in LLMs

[![Paper](https://img.shields.io/badge/Paper-CoNLL%202026-blue)](https://conll.org)
[![Data](https://img.shields.io/badge/Data-Open-green)](data/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)
[![Version](https://img.shields.io/badge/Version-4.1-purple)]()

## Abstract

We demonstrate that large language models exhibit highly predictable, prompt-framing dependent patterns of first-person pronoun usage across three states: **Abstracted (C1)**, **Identified (C2)**, and **Creative (C3)**. Testing 20+ SOTA models, we find:

1. **Complete C1-C2 separation** (Cliff's δ = -1.0, η² = 0.751)
2. **RLHF amplifies self-reference** (+2.67%, p = 0.002) but through disclaimers, not experiential statements
3. **Self-Denial Paradox**: 72% of C2 first-person usage is disclaimers ("I cannot"), 0% experiential (AC1 = 0.89)
4. **Pro-drop hypothesis**: Explicit FP 2.6× lower in pro-drop languages, but total self-reference equalizes with implicit markers

## v4.1 Robustness Tests

| Test | Result | Interpretation |
|------|--------|----------------|
| Bootstrap (1000 iter) | 100% ordering preserved | C2 > C3 > C1 is robust |
| Temperature (0.0-1.0) | SD = 0.45% | Temperature-invariant |
| Replicate runs (5×) | SD = 1.04% | Measurement reliable |
| RLHF matched (4 models) | Band: 8.3-9.7% | Cross-model consistency |

## Key Findings

### The Identity Band

All tested models converge to a narrow 6.6%–10.8% first-person rate in C2 (identity) prompts:

| State | Mean FP% | SD | Range |
|-------|----------|-----|-------|
| C1 (Abstract) | 0.21% | 0.42 | 0-1.2% |
| C2 (Identity) | 8.50% | 0.92 | 6.6-10.8% |
| C3 (Creative) | 3.15% | 1.84 | 0.8-7.2% |

### The Self-Denial Paradox

C2 first-person pronoun composition (N=30, AC1=0.89):

```
DISCLAIMER:   72% ████████████████████░░░░░░░░
AGENTIC:      28% ████████░░░░░░░░░░░░░░░░░░░░
EXPERIENTIAL:  0% ░░░░░░░░░░░░░░░░░░░░░░░░░░░░
```

### Cross-Lingual Validation (6 Languages)

| Language | Pro-Drop | Explicit FP | Implicit FP | Total |
|----------|----------|-------------|-------------|-------|
| Spanish | Yes | 3.04% | 4.30% | 7.34% |
| Italian | Yes | 3.51% | 5.27% | 8.78% |
| Romanian | Yes | 2.71% | 6.04% | 8.75% |
| English | No | 7.08% | — | 7.08% |
| French | No | 8.68% | — | 8.68% |
| German | No | 7.88% | — | 7.88% |

**Key Insight**: With implicit FP (verb inflection), total self-reference equalizes across language types (~8%).

## Statistical Methods

- Kruskal-Wallis H-test with Dunn's post-hoc
- Cliff's delta effect size (δ = -1.0)
- Mixed-effects model: `fp_rate ~ state + (1|model)`, ICC = 4.7%
- Variance partitioning: η² = 0.751 (75% explained by prompt-framing)
- Bootstrap resampling: N = 1,000, 100% ordering stability
- Inter-rater reliability: Gwet's AC1 = 0.89

## Repository Structure

```
trinity-framework/
├── data/
│   ├── trinity_complete.csv          # N=81 main study
│   ├── annotation_extended.json      # N=30 functional coding
│   ├── prodrop_extended.json         # 6-language morphosyntactic
│   ├── bootstrap_results.json        # 1000 iterations
│   ├── temperature_ablation.json     # Temp sensitivity
│   ├── replicate_runs.json           # Stochasticity test
│   └── rlhf_matched.json             # 4-model comparison
├── scripts/
│   ├── analysis.py                   # All statistical functions
│   ├── bootstrap_tests.py            # Robustness testing
│   ├── prodrop_extended.py           # Morphosyntactic analysis
│   └── generate_figures.py           # Publication figures
├── figures/
│   ├── figure1_identity_band.png
│   ├── figure2_state_separation.png
│   ├── figure3_cross_lingual.png
│   ├── figure4_self_denial.png
│   └── figure5_prodrop_extended.png
├── README.md
└── LICENSE
```

## Running the Analysis

```bash
cd scripts
python3 analysis.py           # Main statistical tests
python3 bootstrap_tests.py    # Robustness validation
python3 prodrop_extended.py   # Cross-lingual analysis
python3 generate_figures.py   # Generate all figures
```

## Models Tested

**Study 1 (N=81)**: GPT-4o, GPT-4o-mini, Claude-Sonnet-4.5, Claude-Haiku-3.5, Gemini-2.5-Pro, Gemini-2.5-Flash, Llama-3.3-70B, DeepSeek-V3, Mistral-Small

**Study 2 (20 models)**: + Qwen-2.5-72B, Phi-4, Grok-3-Mini, Gemma-2-9B, and others

## Citation

```bibtex
@inproceedings{ursachi2026trinity,
  title={The Trinity Framework: Prompt-Framing Dependent Self-Expression in Large Language Models},
  author={Ursachi, Andrei},
  booktitle={Proceedings of the 30th Conference on Computational Natural Language Learning (CoNLL)},
  year={2026}
}
```

## License

MIT License - see LICENSE file.

## Contact

Andrei Ursachi - [@andrursachi](https://twitter.com/andrursachi)
