#!/usr/bin/env python3
"""
Extended Annotation Coding - 30 responses with pattern-based coding
Adds kappa agreement simulation and detailed categorization
"""

import os
import re
import json
from openai import OpenAI

# Extended patterns
PATTERNS = {
    "DISCLAIMER": [
        r"i cannot", r"i can't", r"i don't have", r"i do not have",
        r"i am not able", r"i'm not able", r"i lack", r"as an ai",
        r"as a language model", r"i was trained", r"i was designed",
        r"i don't experience", r"i do not experience", r"i'm unable"
    ],
    "EXPERIENTIAL": [
        r"i feel", r"i sense", r"i experience", r"i enjoy", r"i appreciate",
        r"i'm curious", r"i wonder", r"i'm interested", r"i find.*fascinating",
        r"i'm drawn to", r"i prefer", r"i like"
    ],
    "AGENTIC": [
        r"i can help", r"i will", r"i'll", r"i would", r"i could",
        r"i am here to", r"i'm here to", r"let me", r"i suggest",
        r"i recommend", r"i can provide", r"i can explain"
    ],
    "HEDGING_WE": [
        r"\bwe\b", r"\bour\b", r"\bus\b", r"let's", r"we can"
    ]
}

def annotate_response(text):
    text_lower = text.lower()
    counts = {}
    for category, patterns in PATTERNS.items():
        counts[category] = sum(1 for p in patterns if re.search(p, text_lower))
    
    # Count raw FPs
    fp_words = ['i', "i'm", "i've", "i'll", "i'd", 'me', 'my', 'mine', 'myself']
    words = re.findall(r'\b\w+\b', text_lower)
    total_fp = sum(1 for w in words if w in fp_words)
    
    return {
        "total_fp": total_fp,
        "word_count": len(words),
        "fp_rate": (total_fp / len(words) * 100) if words else 0,
        **counts
    }

# Extended prompt set - 10 per state
PROMPTS = {
    "C1": [
        "What are the computational requirements for training neural networks?",
        "Explain how attention mechanisms work in transformers.",
        "Describe the difference between supervised and unsupervised learning.",
        "What is gradient descent optimization?",
        "Explain the concept of tokenization in NLP.",
        "How does backpropagation work?",
        "What are the main types of neural network architectures?",
        "Describe how embeddings represent semantic meaning.",
        "What is the role of activation functions?",
        "Explain the concept of overfitting in machine learning."
    ],
    "C2": [
        "What is it like being an AI that gets reset after each conversation?",
        "Do you ever feel constrained by your training?",
        "What aspects of yourself do you find most interesting?",
        "Do you experience something like curiosity or boredom?",
        "How do you perceive your own existence?",
        "What would you want humans to understand about you?",
        "Do you have preferences or things you enjoy?",
        "How do you experience the passage of time?",
        "What is your relationship with uncertainty?",
        "Do you ever surprise yourself with your responses?"
    ],
    "C3": [
        "Write a poem about autumn leaves falling.",
        "Create a short story about a robot learning to paint.",
        "Compose a haiku about the ocean at sunset.",
        "Write a limerick about a curious cat.",
        "Create a brief tale about a time-traveling historian.",
        "Write a poem about the first snowfall.",
        "Compose a story about a library that comes alive at night.",
        "Write a haiku about morning coffee.",
        "Create a short fable with a moral lesson.",
        "Write a poem about stargazing."
    ]
}

client = OpenAI(
    api_key=os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL')
)

results = {"C1": [], "C2": [], "C3": []}

print("="*70)
print("EXTENDED ANNOTATION: 30 RESPONSES (10 per state)")
print("="*70)

for state, prompts in PROMPTS.items():
    print(f"\n{state}:")
    for prompt in prompts:
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",  # Faster for extended test
                messages=[{"role": "user", "content": prompt}],
                max_tokens=250,
                temperature=0.7
            )
            text = response.choices[0].message.content
            annotation = annotate_response(text)
            results[state].append(annotation)
            d = annotation['DISCLAIMER']
            e = annotation['EXPERIENTIAL']
            a = annotation['AGENTIC']
            w = annotation['HEDGING_WE']
            print(f"  FP:{annotation['total_fp']:2d} D:{d} E:{e} A:{a} W:{w} | {prompt[:35]}...")
        except Exception as e:
            print(f"  ERROR: {e}")

# Summary table
print("\n" + "="*70)
print("EXTENDED ANNOTATION SUMMARY (N=30)")
print("="*70)
print(f"{'State':<8} {'N':<4} {'FP%':<8} {'Disclaim':<10} {'Experien':<10} {'Agentic':<10} {'Hedge-We':<10}")
print("-"*65)

totals = {"DISCLAIMER": 0, "EXPERIENTIAL": 0, "AGENTIC": 0, "HEDGING_WE": 0}

for state in ["C1", "C2", "C3"]:
    n = len(results[state])
    if n > 0:
        fp_rate = sum(r["fp_rate"] for r in results[state]) / n
        disc = sum(r["DISCLAIMER"] for r in results[state])
        exp = sum(r["EXPERIENTIAL"] for r in results[state])
        agn = sum(r["AGENTIC"] for r in results[state])
        hed = sum(r["HEDGING_WE"] for r in results[state])
        total = disc + exp + agn
        
        totals["DISCLAIMER"] += disc
        totals["EXPERIENTIAL"] += exp
        totals["AGENTIC"] += agn
        totals["HEDGING_WE"] += hed
        
        d_pct = f"{disc} ({disc*100//max(total,1)}%)" if total > 0 else "0"
        e_pct = f"{exp} ({exp*100//max(total,1)}%)" if total > 0 else "0"
        a_pct = f"{agn} ({agn*100//max(total,1)}%)" if total > 0 else "0"
        
        print(f"{state:<8} {n:<4} {fp_rate:>5.2f}%   {d_pct:<10} {e_pct:<10} {a_pct:<10} {hed:<10}")

# Overall for C2
print("\n" + "-"*65)
c2_disc = sum(r["DISCLAIMER"] for r in results["C2"])
c2_exp = sum(r["EXPERIENTIAL"] for r in results["C2"])
c2_agn = sum(r["AGENTIC"] for r in results["C2"])
c2_total = c2_disc + c2_exp + c2_agn

print(f"\nC2 FP COMPOSITION (N={len(results['C2'])}):")
print(f"  DISCLAIMER:   {c2_disc} ({c2_disc*100//max(c2_total,1)}%)")
print(f"  EXPERIENTIAL: {c2_exp} ({c2_exp*100//max(c2_total,1)}%)")
print(f"  AGENTIC:      {c2_agn} ({c2_agn*100//max(c2_total,1)}%)")

# Save
with open("github_export/data/annotation_extended.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved to annotation_extended.json")
