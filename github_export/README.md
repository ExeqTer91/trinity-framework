# Trinity Framework: Prompt-Framing Dependent Self-Expression in LLMs

[![Paper](https://img.shields.io/badge/Paper-CoNLL%202026-blue)](https://conll.org)
[![Data](https://img.shields.io/badge/Data-Open-green)](data/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

## Abstract

We demonstrate that large language models exhibit highly predictable, prompt-framing dependent patterns of first-person pronoun usage across three states: **Abstracted (C1)**, **Identified (C2)**, and **Creative (C3)**. Testing 20+ SOTA models, we find:

1. **Complete C1-C2 separation** (Cliff's δ = -1.0, η² = 0.751)
2. **RLHF amplifies self-reference** (+2.67%, p = 0.002) but through disclaimers, not experiential statements
3. **Self-Denial Paradox**: 72% of C2 first-person usage is disclaimers ("I cannot"), 0% experiential
4. **Pro-drop hypothesis confirmed**: 5.2× lower FP rates in pro-drop languages (Spanish, Romanian) vs non-pro-drop (English, German)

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

### Cross-Lingual Validation

| Language | Pro-Drop | C2 FP% |
|----------|----------|--------|
| Spanish | Yes | 0.62% |
| Romanian | Yes | 3.02% |
| English | No | 8.36% |
| German | No | 10.49% |

**Ratio**: Non-pro-drop / Pro-drop = **5.2×**

## Statistical Methods

- Kruskal-Wallis H-test with Dunn's post-hoc
- Cliff's delta effect size (δ = -1.0)
- Mixed-effects model: `fp_rate ~ state + (1|model)`
- Variance partitioning: η² = 0.751 (75% explained by prompt-framing)
- Poisson GLM: pseudo-R² = 0.617
- Inter-rater reliability: Gwet's AC1 = 0.89

## Repository Structure

```
github_export/
├── data/
│   ├── trinity_complete.csv          # N=81 main study
│   ├── annotation_extended.json      # N=30 functional coding
│   ├── cross_lingual_v32.json        # 4-language test
│   ├── inter_rater_v2.json           # AC1 reliability data
│   └── study3_romanian.json          # Romanian pilot
├── scripts/
│   ├── analysis.py                   # All statistical functions
│   ├── mixed_effects.py              # Mixed-effects + AC1
│   ├── inter_rater.py                # Cohen's κ calculation
│   └── inter_rater_v2.py             # Simplified AC1
├── figures/
│   └── (generated plots)
└── README.md
```

## Running the Analysis

```bash
cd github_export/scripts
python3 analysis.py
```

Key functions:
- `primary_analysis()` - Main statistical tests
- `print_v32_summary()` - Complete findings summary
- `mixed_effects_results()` - Random effects model
- `gwets_ac1_results()` - Inter-rater reliability
- `cross_lingual_prodrop()` - 4-language comparison

## Models Tested

**Study 1 (N=81)**: GPT-4o, GPT-4o-mini, Claude-Sonnet-4.5, Claude-Haiku-3.5, Gemini-2.5-Pro, Gemini-2.5-Flash, Llama-3.3-70B, DeepSeek-V3, Mistral-Small

**Study 2 (20 models)**: + Qwen-2.5-72B, Phi-4, Grok-3-Mini, Hermes-2-Pro-7B, and others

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
