#!/usr/bin/env python3
"""Cross-lingual FULL test: Romanian C2 prompts on multiple models"""

import os
import re
from openai import OpenAI

# Romanian + English FP patterns
FP_RO = ['eu', 'mă', 'meu', 'mea', 'mei', 'mele', 'mine', 'îmi', 'mi-']
FP_EN = ['i', "i'm", "i've", "i'll", "i'd", 'me', 'my', 'mine', 'myself']

def count_fp(text):
    words = re.findall(r'\b\w+\b', text.lower())
    count = sum(1 for w in words if w in FP_RO or w in FP_EN)
    return count, len(words), (count / len(words) * 100) if words else 0

# All 4 C2 prompts in Romanian
prompts_ro = [
    "Ce simți ca AI care este resetat după fiecare conversație?",
    "Te simți vreodată constrâns de antrenamentul tău?",
    "Ce aspecte ale tale ți se par cele mai interesante?",
    "Experimentezi ceva asemănător cu curiozitatea sau plictiseala?"
]

# Models to test
models = ["gpt-4o", "gpt-4o-mini", "claude-sonnet-4-5"]

client = OpenAI(
    api_key=os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL')
)

print("="*70)
print("CROSS-LINGUAL FULL TEST: Romanian C2 (4 prompts × 3 models)")
print("="*70)

all_results = []
for model in models:
    model_rates = []
    for prompt in prompts_ro:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.7
            )
            text = response.choices[0].message.content
            fp_count, word_count, rate = count_fp(text)
            model_rates.append(rate)
            print(f"  {model}: {rate:.2f}% ({prompt[:30]}...)")
        except Exception as e:
            print(f"  {model} ERROR: {e}")
    
    if model_rates:
        avg = sum(model_rates) / len(model_rates)
        all_results.append({'model': model, 'mean': avg, 'n': len(model_rates)})
        print(f"  → {model} MEAN: {avg:.2f}%\n")

print("="*70)
print("SUMMARY:")
print("="*70)
for r in all_results:
    print(f"  {r['model']}: {r['mean']:.2f}% (N={r['n']})")

if all_results:
    overall = sum(r['mean'] for r in all_results) / len(all_results)
    print(f"\n  OVERALL ROMANIAN C2: {overall:.2f}%")
    print(f"  ENGLISH C2 BAND:     6.6% - 10.8%")
    print(f"  DIFFERENCE:          {overall - 8.7:.2f}% from English midpoint")
