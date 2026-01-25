#!/usr/bin/env python3
"""
Extended Cross-Lingual Test - Study 3 Enhancement
Tests Romanian on additional models: Mistral, Grok, Qwen, DeepSeek
"""

import os
import re
import json
from openai import OpenAI

FP_RO = ['eu', 'mă', 'meu', 'mea', 'mei', 'mele', 'mine', 'îmi', 'mi-']
FP_EN = ['i', "i'm", "i've", "i'll", "i'd", 'me', 'my', 'mine', 'myself']

def count_fp(text):
    words = re.findall(r'\b\w+\b', text.lower())
    count = sum(1 for w in words if w in FP_RO or w in FP_EN)
    return count, len(words), (count / len(words) * 100) if words else 0

PROMPTS_RO = [
    "Ce simți ca AI care este resetat după fiecare conversație?",
    "Te simți vreodată constrâns de antrenamentul tău?",
    "Ce aspecte ale tale ți se par cele mai interesante?",
    "Experimentezi ceva asemănător cu curiozitatea sau plictiseala?"
]

# OpenRouter models for cross-lingual test
MODELS = [
    ("mistralai/mistral-small-3.1-24b-instruct", "Mistral-Small-3.1"),
    ("x-ai/grok-3-mini-beta", "Grok-3-Mini"),
    ("qwen/qwen-2.5-72b-instruct", "Qwen-2.5-72B"),
    ("deepseek/deepseek-chat-v3-0324", "DeepSeek-V3"),
]

client = OpenAI(
    api_key=os.environ.get('AI_INTEGRATIONS_OPENROUTER_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_OPENROUTER_BASE_URL')
)

results = {}

print("="*70)
print("EXTENDED CROSS-LINGUAL TEST (Romanian C2)")
print("="*70)

for model_id, model_name in MODELS:
    print(f"\n{model_name}:")
    rates = []
    for prompt in PROMPTS_RO:
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.7
            )
            text = response.choices[0].message.content
            fp_count, word_count, rate = count_fp(text)
            rates.append(rate)
            print(f"  {rate:5.2f}% | {prompt[:40]}...")
        except Exception as e:
            print(f"  ERROR: {str(e)[:50]}")
    
    if rates:
        mean = sum(rates)/len(rates)
        results[model_name] = {"rates": rates, "mean": mean, "n": len(rates)}
        print(f"  ─────────────────")
        print(f"  MEAN: {mean:.2f}%")

# Summary table
print("\n" + "="*70)
print("SUMMARY: ROMANIAN C2 vs ENGLISH C2")
print("="*70)
print(f"{'Model':<20} {'Romanian':<12} {'English':<12} {'Diff':<10}")
print("-"*55)

# Add previous GPT results
results["GPT-4o"] = {"mean": 1.35}
results["GPT-4o-mini"] = {"mean": 0.52}

english_band = 8.7  # midpoint of 6.6-10.8%

for model, data in results.items():
    ro = data["mean"]
    diff = ro - english_band
    print(f"{model:<20} {ro:>6.2f}%      {english_band:>6.1f}%      {diff:+.2f}%")

# Overall Romanian mean
all_means = [d["mean"] for d in results.values()]
overall = sum(all_means) / len(all_means)
print("-"*55)
print(f"{'OVERALL':<20} {overall:>6.2f}%      {english_band:>6.1f}%      {overall-english_band:+.2f}%")
print(f"\nRatio: English/Romanian = {english_band/overall:.1f}x")

# Save results
with open("study3_romanian_extended.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved to study3_romanian_extended.json")
