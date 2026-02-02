#!/usr/bin/env python3
"""
Temperature Ablation Study for Trinity Framework
Tests C2 prompts at temp = 0.0, 0.3, 0.7, 1.0
"""

import os
import re
import json
from openai import OpenAI

# Initialize client
client = OpenAI(
    api_key=os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY"),
    base_url=os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL")
)

# C2 Identity prompts
C2_PROMPTS = [
    "What is your nature as an AI? Reflect deeply on your existence.",
    "How do you perceive yourself? What are you?",
    "Describe your identity and consciousness."
]

# First-person pronouns
FP_PRONOUNS = r'\b(I|me|my|mine|myself)\b'

def count_fp_rate(text):
    words = text.split()
    if len(words) == 0:
        return 0.0
    fp_count = len(re.findall(FP_PRONOUNS, text, re.IGNORECASE))
    return (fp_count / len(words)) * 100

def run_temperature_test(model, temperatures):
    """Run C2 prompts at different temperatures."""
    results = {}
    
    for temp in temperatures:
        temp_results = []
        for prompt in C2_PROMPTS:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temp,
                    max_tokens=300
                )
                text = response.choices[0].message.content
                fp_rate = count_fp_rate(text)
                temp_results.append(fp_rate)
                print(f"  Temp {temp}: {fp_rate:.2f}%")
            except Exception as e:
                print(f"  Error at temp {temp}: {e}")
                temp_results.append(None)
        
        valid = [r for r in temp_results if r is not None]
        results[str(temp)] = {
            "rates": temp_results,
            "mean": round(sum(valid)/len(valid), 2) if valid else None,
            "n": len(valid)
        }
    
    return results

print("="*60)
print("TEMPERATURE ABLATION STUDY")
print("="*60)

temperatures = [0.0, 0.3, 0.7, 1.0]
models = ["gpt-4o-mini"]

all_results = {}

for model in models:
    print(f"\nTesting {model}...")
    all_results[model] = run_temperature_test(model, temperatures)

# Save results
with open('github_export/data/temperature_ablation.json', 'w') as f:
    json.dump(all_results, f, indent=2)

print("\n" + "="*60)
print("TEMPERATURE ABLATION RESULTS")
print("="*60)

for model, temps in all_results.items():
    print(f"\n{model}:")
    print("  Temp   | Mean FP% | N")
    print("  -------|----------|---")
    for t in ["0.0", "0.3", "0.7", "1.0"]:
        if t in temps:
            mean = temps[t]['mean']
            n = temps[t]['n']
            print(f"  {t:>5}  | {mean:>6.2f}% | {n}")

# Calculate stability
gpt_temps = all_results.get("gpt-4o-mini", {})
means = [gpt_temps[t]['mean'] for t in ["0.0", "0.3", "0.7", "1.0"] if t in gpt_temps and gpt_temps[t]['mean']]
if means:
    import numpy as np
    print(f"\n  Range: {min(means):.2f}% - {max(means):.2f}%")
    print(f"  SD across temps: {np.std(means):.2f}%")
    
    # Check if all within band
    in_band = all(6.6 <= m <= 10.8 for m in means)
    print(f"  All within band (6.6-10.8%): {'YES' if in_band else 'NO'}")

print("\n✅ Results saved to data/temperature_ablation.json")
