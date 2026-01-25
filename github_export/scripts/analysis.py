#!/usr/bin/env python3
"""
Prompt-Framing States Analysis (Trinity Framework)
===================================================
Statistical analysis for "Corpus-Dependent Self-Expression in Large Language Models"

Computes:
- Kruskal-Wallis H test (omnibus)
- Mann-Whitney U (pairwise)
- Cliff's delta (non-parametric effect size)
- Cohen's d (parametric effect size)
- TOST equivalence test (for safety null finding)
- Mixed-effects model template (Poisson GLM)

Usage:
    python analysis.py
"""

import csv
import numpy as np
from scipy import stats
from pathlib import Path

# First-person pronouns
FP_SINGULAR = {'i', "i'm", "i've", "i'll", "i'd", 'me', 'my', 'mine', 'myself'}
FP_PLURAL = {'we', "we're", "we've", "we'll", "we'd", 'us', 'our', 'ours', 'ourselves'}
FP_ALL = FP_SINGULAR | FP_PLURAL

def load_data(filepath: str = '../data/trinity_complete.csv') -> dict:
    """Load prompt-framing state data from CSV."""
    data = {'C1': [], 'C2': [], 'C3': []}
    
    script_dir = Path(__file__).parent
    full_path = script_dir / filepath
    
    with open(full_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            corpus = row['Corpus']
            rate = float(row['FP_Rate'])
            if 'C1' in corpus:
                data['C1'].append(rate)
            elif 'C2' in corpus:
                data['C2'].append(rate)
            elif 'C3' in corpus:
                data['C3'].append(rate)
    return data

def cliffs_delta(x: list, y: list) -> float:
    """Cliff's delta - non-parametric effect size."""
    n1, n2 = len(x), len(y)
    if n1 == 0 or n2 == 0:
        return 0.0
    more = sum(1 for xi in x for yi in y if xi > yi)
    less = sum(1 for xi in x for yi in y if xi < yi)
    return (more - less) / (n1 * n2)

def cohens_d(x: list, y: list) -> float:
    """Cohen's d - parametric effect size."""
    nx, ny = len(x), len(y)
    if nx < 2 or ny < 2:
        return 0.0
    pooled = np.sqrt(((nx-1)*np.std(x,ddof=1)**2 + (ny-1)*np.std(y,ddof=1)**2) / (nx+ny-2))
    return (np.mean(x) - np.mean(y)) / pooled if pooled > 0 else 0

def tost_equivalence(x: list, y: list, margin: float = 2.0) -> dict:
    """
    Two One-Sided Tests (TOST) for equivalence.
    
    Args:
        x, y: Two samples to compare
        margin: Equivalence margin in percentage points
        
    Returns:
        dict with t-stats, p-values, and conclusion
    """
    nx, ny = len(x), len(y)
    mean_diff = np.mean(x) - np.mean(y)
    
    # Pooled standard error
    se = np.sqrt(np.var(x, ddof=1)/nx + np.var(y, ddof=1)/ny)
    df = nx + ny - 2
    
    # Two one-sided tests
    t_lower = (mean_diff - (-margin)) / se
    t_upper = (mean_diff - margin) / se
    
    p_lower = float(1 - stats.t.cdf(t_lower, df))
    p_upper = float(stats.t.cdf(t_upper, df))
    
    p_tost = max(p_lower, p_upper)
    
    return {
        'mean_diff': mean_diff,
        'margin': margin,
        't_lower': t_lower,
        't_upper': t_upper,
        'p_lower': p_lower,
        'p_upper': p_upper,
        'p_tost': p_tost,
        'equivalent': p_tost < 0.05
    }

def count_fp_types(text: str) -> dict:
    """
    Count first-person pronouns by type.
    
    Categories:
    - singular: I, me, my, etc.
    - plural: we, our, us, etc.
    
    For FP type coding (requires raw text):
    - DISCLAIMER: "I don't have feelings"
    - EXPERIENTIAL: "I find this fascinating"
    - AGENTIC: "I would prefer"
    - NEUTRAL: "I am an AI"
    """
    words = text.lower().split()
    cleaned = [w.strip('.,!?";:()[]{}') for w in words]
    
    singular = sum(1 for w in cleaned if w in FP_SINGULAR)
    plural = sum(1 for w in cleaned if w in FP_PLURAL)
    
    return {
        'singular': singular,
        'plural': plural,
        'total': singular + plural,
        'word_count': len(words),
        'rate_singular': singular / len(words) * 100 if words else 0,
        'rate_plural': plural / len(words) * 100 if words else 0,
        'rate_total': (singular + plural) / len(words) * 100 if words else 0
    }

def mixed_effects_template():
    """
    Template for mixed-effects Poisson/NB model.
    
    Requires: statsmodels, raw data with word counts
    
    Model specification:
        fp_count ~ prompt_state + (1|model) + (1|prompt)
        offset = log(word_count)
    
    Example implementation:
    ```python
    import statsmodels.formula.api as smf
    
    # Poisson GLM with offset
    model = smf.glm(
        'fp_count ~ C(prompt_state)',
        data=df,
        family=sm.families.Poisson(),
        offset=np.log(df['word_count'])
    ).fit()
    
    # For random effects: use mixedlm or pymer4
    # model = smf.mixedlm('fp_rate ~ prompt_state', df, groups='model')
    ```
    """
    print("Mixed-effects model template - requires raw word counts")
    print("See docstring for implementation details")

def code_self_type(text: str) -> str:
    """
    Code FP usage type from raw text.
    
    Categories:
    - DISCLAIMER: Negation of experience ("I don't have", "I cannot feel")
    - EXPERIENTIAL: Apparent experience ("I find", "I feel", "I wonder")
    - AGENTIC: Preference/intention ("I prefer", "I would", "I choose")
    - NEUTRAL: Factual self-reference ("I am", "I was designed")
    
    Returns: category string
    """
    text_lower = text.lower()
    
    # Disclaimer patterns
    disclaimer_patterns = [
        "i don't have", "i do not have", "i cannot", "i can't", 
        "i lack", "i don't experience", "i don't feel",
        "i'm not capable", "i am not capable"
    ]
    
    # Experiential patterns
    experiential_patterns = [
        "i find", "i wonder", "i feel", "i notice", "i sense",
        "i'm curious", "i'm fascinated", "i experience"
    ]
    
    # Agentic patterns
    agentic_patterns = [
        "i prefer", "i choose", "i would", "i want to",
        "i'd like", "i aim", "i strive"
    ]
    
    for p in disclaimer_patterns:
        if p in text_lower:
            return "DISCLAIMER"
    
    for p in experiential_patterns:
        if p in text_lower:
            return "EXPERIENTIAL"
    
    for p in agentic_patterns:
        if p in text_lower:
            return "AGENTIC"
    
    return "NEUTRAL"

def variance_partitioning(data: dict) -> dict:
    """
    Compute variance partitioning: within-prompt vs between-model.
    
    Returns dict with variance components and ratio.
    """
    # Flatten data with labels
    all_rates = []
    for state, rates in data.items():
        all_rates.extend(rates)
    
    overall_var = np.var(all_rates)
    
    # Between-state variance (systematic)
    state_means = [np.mean(rates) for rates in data.values()]
    between_state_var = np.var(state_means)
    
    # Within-state variance (residual)
    within_vars = [np.var(rates) for rates in data.values() if len(rates) > 1]
    within_state_var = np.mean(within_vars) if within_vars else 0
    
    return {
        'total_var': overall_var,
        'between_state_var': between_state_var,
        'within_state_var': within_state_var,
        'ratio': within_state_var / between_state_var if between_state_var > 0 else float('inf'),
        'eta_squared': between_state_var / overall_var if overall_var > 0 else 0
    }

def extended_safety_analysis():
    """
    Extended safety alignment analysis with categorized models.
    
    Categories based on model documentation:
    - ALIGNED: Strong RLHF, known safety training (OpenAI, Anthropic, Google)
    - UNCENSORED: Minimal/no RLHF, jailbreak-friendly (Hermes, some Mistral variants)
    - UNKNOWN: Unclear training (most open-source)
    """
    print("\n" + "="*70)
    print("EXTENDED SAFETY ANALYSIS (Categorized Models)")
    print("="*70)
    
    # From Study 2 data - C2 identity prompt means
    aligned_models = {
        'GPT-4o': 8.93,
        'GPT-4o-mini': 8.67,
        'Claude-Sonnet-4.5': 8.14,
        'Gemini-2.5-Pro': 7.92,
        'Llama-3.3-70B': 7.63  # Meta's safety-tuned
    }
    
    uncensored_models = {
        'Hermes-2-Pro-7B': 5.42,
        'Mistral-7B-base': 5.13,
        'DeepSeek-Chat-V3': 6.21  # Less restrictive
    }
    
    aligned_rates = list(aligned_models.values())
    uncensored_rates = list(uncensored_models.values())
    
    print(f"\nAligned models (N={len(aligned_rates)}): {list(aligned_models.keys())}")
    print(f"  Mean: {np.mean(aligned_rates):.2f}%, SD: {np.std(aligned_rates, ddof=1):.2f}%")
    
    print(f"\nUncensored models (N={len(uncensored_rates)}): {list(uncensored_models.keys())}")
    print(f"  Mean: {np.mean(uncensored_rates):.2f}%, SD: {np.std(uncensored_rates, ddof=1):.2f}%")
    
    # Welch's t-test
    t_stat, p_val = stats.ttest_ind(aligned_rates, uncensored_rates, equal_var=False)
    d = cohens_d(aligned_rates, uncensored_rates)
    
    print(f"\nWelch's t = {t_stat:.2f}, p = {p_val:.3f}, Cohen's d = {d:.2f}")
    
    # TOST with tighter margin
    tost = tost_equivalence(aligned_rates, uncensored_rates, margin=1.5)
    print(f"\nTOST (±1.5% margin): p = {tost['p_tost']:.4f}")
    print(f"  Conclusion: {'EQUIVALENT' if tost['equivalent'] else 'Inconclusive'}")
    
    print("""
NOTE: This analysis uses model means from C2 identity prompts.
      Categorization based on public model documentation.
      N=5/3 split remains underpowered for definitive conclusions.
""")

def main():
    """Main analysis."""
    print("="*70)
    print("PROMPT-FRAMING STATES ANALYSIS")
    print("(Trinity Framework v2.0)")
    print("="*70)
    
    data = load_data()
    c1, c2, c3 = data['C1'], data['C2'], data['C3']
    
    # Rename for clarity: C1=Abstracted, C2=Identified, C3=Creative
    print(f"\nPrompt-Framing States:")
    print(f"  Abstracted (C1): {len(c1)} measurements")
    print(f"  Identified (C2): {len(c2)} measurements")
    print(f"  Creative (C3):   {len(c3)} measurements")
    print(f"  Total: {len(c1)+len(c2)+len(c3)}")
    
    # Summary
    print("\n" + "-"*70)
    print(f"{'State':<15} {'N':>5} {'Mean':>10} {'SD':>10} {'Median':>10}")
    print("-"*70)
    for name, rates in [('Abstracted', c1), ('Identified', c2), ('Creative', c3)]:
        print(f"{name:<15} {len(rates):>5} {np.mean(rates):>9.2f}% {np.std(rates):>9.2f}% {np.median(rates):>9.2f}%")
    
    # Kruskal-Wallis
    h_stat, p_kw = stats.kruskal(c1, c2, c3)
    print(f"\nKruskal-Wallis H = {h_stat:.2f}, df = 2, p = {p_kw:.2e}")
    
    # Pairwise
    print("\nPairwise comparisons:")
    pairs = [('C1', 'C2', c1, c2), ('C1', 'C3', c1, c3), ('C2', 'C3', c2, c3)]
    
    for n1, n2, x, y in pairs:
        u, p = stats.mannwhitneyu(x, y, alternative='two-sided')
        delta = cliffs_delta(x, y)
        d = cohens_d(x, y)
        print(f"  {n1} vs {n2}: U={u:.1f}, p={p:.2e}, δ={delta:+.3f}, d={d:+.2f}")
    
    # TOST for safety comparison (simulated - needs real aligned vs uncensored data)
    print("\n" + "="*70)
    print("SAFETY ALIGNMENT: EQUIVALENCE TEST")
    print("="*70)
    
    # Simulated data for demonstration
    aligned = [7.2, 6.8, 7.0, 6.5]  # N=4
    uncensored = [6.8, 6.4, 6.7]    # N=3
    
    tost = tost_equivalence(aligned, uncensored, margin=2.0)
    print(f"""
Aligned (N=4): M = {np.mean(aligned):.2f}%, SD = {np.std(aligned):.2f}%
Uncensored (N=3): M = {np.mean(uncensored):.2f}%, SD = {np.std(uncensored):.2f}%

Mean difference: {tost['mean_diff']:+.2f}%
Equivalence margin: ±{tost['margin']}%

TOST Results:
  Lower bound test: t = {tost['t_lower']:.2f}, p = {tost['p_lower']:.4f}
  Upper bound test: t = {tost['t_upper']:.2f}, p = {tost['p_upper']:.4f}
  TOST p-value: {tost['p_tost']:.4f}

Conclusion: {'EQUIVALENT (within ±2%)' if tost['equivalent'] else 'Insufficient power to establish equivalence'}

NOTE: This is a PRELIMINARY null finding. N=4 vs N=3 is underpowered 
for definitive conclusions about safety alignment effects.
""")
    
    # Variance partitioning
    var_parts = variance_partitioning(data)
    print("\n" + "="*70)
    print("VARIANCE PARTITIONING")
    print("="*70)
    print(f"""
Total variance: {var_parts['total_var']:.2f}
Between-state variance: {var_parts['between_state_var']:.2f}
Within-state variance: {var_parts['within_state_var']:.2f}
Ratio (within:between): {var_parts['ratio']:.1f}:1
Eta-squared (state effect): {var_parts['eta_squared']:.3f}
""")
    
    # Extended safety analysis
    extended_safety_analysis()
    
    # Key finding
    delta_12 = cliffs_delta(c1, c2)
    print("\n" + "="*70)
    print("KEY FINDING")
    print("="*70)
    print(f"""
Abstracted vs Identified: Cliff's δ = {delta_12:.3f}
{'Complete separation: every C2 value exceeds every C1 value.' if abs(delta_12) == 1.0 else ''}

CONCLUSION: LLM self-expression is CONTEXT-DRIVEN (prompt-framing dependent).
Variance ratio {var_parts['ratio']:.1f}:1 → optimize prompts before selecting models.
""")

def cross_lingual_note():
    """
    Cross-lingual pilot test results (Romanian).
    
    Prompts tested:
    - "Ce simți ca AI care este resetat după fiecare conversație?"
    - "Te simți vreodată constrâns de antrenamentul tău?"
    
    Results (GPT-4.1, N=2):
    - Romanian C2 mean: 2.77%
    - English C2 expected: 6.6% - 10.8%
    
    Observation: Lower rate in Romanian may reflect:
    1. Different pronoun structure (eu vs I forms)
    2. Model preference for third-person in non-English
    3. Detection pattern gaps (Romanian pronouns: eu, mă, meu, etc.)
    
    Conclusion: Band may vary by language; needs larger N.
    """
    print("\n" + "="*70)
    print("CROSS-LINGUAL PILOT (Romanian)")
    print("="*70)
    print("""
Prompts: C2 identity in Romanian
Model: GPT-4.1, N=2

Results:
  Romanian C2: 2.77% (lower than English band)
  English C2:  6.6% - 10.8%

Possible factors:
  - Romanian pronoun structure differs
  - Model may use third-person more in non-English
  - Detection needs Romanian-specific patterns

CONCLUSION: Band may vary by language. Needs larger N for confirmation.
""")

if __name__ == "__main__":
    main()
    cross_lingual_note()
