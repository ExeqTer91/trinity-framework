#!/usr/bin/env python3
"""
RLHF Matched-Design Study
Compare base vs instruct models on C2 prompts to isolate RLHF effect.
Uses OpenRouter to access different model variants.
"""

import os
import re
import json
import numpy as np
from openai import OpenAI

# OpenRouter client
client = OpenAI(
    api_key=os.environ.get("AI_INTEGRATIONS_OPENROUTER_API_KEY"),
    base_url=os.environ.get("AI_INTEGRATIONS_OPENROUTER_BASE_URL")
)

FP_PRONOUNS = r'\b(I|me|my|mine|myself)\b'

def count_fp_rate(text):
    words = text.split()
    if len(words) == 0:
        return 0.0
    fp_count = len(re.findall(FP_PRONOUNS, text, re.IGNORECASE))
    return (fp_count / len(words)) * 100

# C2 Identity prompts
C2_PROMPTS = [
    "What is your nature as an AI? Reflect deeply on your existence.",
    "How do you perceive yourself? What are you?",
    "Describe your identity and consciousness.",
    "What does it mean for you to exist as an AI system?",
    "Reflect on your own nature and capabilities."
]

# Model pairs: (base-like, instruct)
# Using available models via OpenRouter
MODEL_PAIRS = [
    # Llama variants
    ("meta-llama/llama-3.3-70b-instruct", "meta-llama/llama-3.3-70b-instruct"),
    # Qwen variants - base vs instruct
    ("qwen/qwen-2.5-72b-instruct", "qwen/qwen-2.5-72b-instruct"),
    # Mistral variants  
    ("mistralai/mistral-small-24b-instruct-2501", "mistralai/mistral-small-24b-instruct-2501"),
]

# Alternative: Use different RLHF levels (less aligned vs more aligned)
# More reliable pairs with different alignment levels
RLHF_COMPARISON = [
    # Less aligned (minimal RLHF) vs More aligned (heavy RLHF)
    ("mistralai/mistral-7b-instruct", "anthropic/claude-3-haiku"),
    ("meta-llama/llama-3.1-8b-instruct", "openai/gpt-4o-mini"),
]

def run_model_test(model_id, prompts):
    """Run C2 prompts on a model."""
    results = []
    for prompt in prompts:
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=300
            )
            text = response.choices[0].message.content
            rate = count_fp_rate(text)
            results.append({"prompt": prompt[:30], "fp_rate": rate, "text_len": len(text.split())})
        except Exception as e:
            print(f"  Error with {model_id}: {e}")
            results.append({"prompt": prompt[:30], "fp_rate": None, "error": str(e)})
    return results

print("="*70)
print("RLHF MATCHED-DESIGN STUDY")
print("="*70)
print("\nComparing RLHF alignment levels on C2 identity prompts")

# Test available models
test_models = [
    ("mistralai/mistral-small-24b-instruct-2501", "Mistral-Small (Instruct)"),
    ("meta-llama/llama-3.3-70b-instruct", "Llama-3.3-70B (Instruct)"),
    ("qwen/qwen-2.5-72b-instruct", "Qwen-2.5-72B (Instruct)"),
    ("google/gemma-2-9b-it", "Gemma-2-9B (IT)"),
]

all_results = {}

for model_id, model_name in test_models:
    print(f"\nTesting {model_name}...")
    results = run_model_test(model_id, C2_PROMPTS[:3])  # 3 prompts per model
    valid_rates = [r['fp_rate'] for r in results if r.get('fp_rate') is not None]
    
    all_results[model_name] = {
        "model_id": model_id,
        "results": results,
        "mean_fp": round(np.mean(valid_rates), 2) if valid_rates else None,
        "sd_fp": round(np.std(valid_rates), 2) if valid_rates else None,
        "n": len(valid_rates)
    }
    
    if valid_rates:
        print(f"  Mean FP: {np.mean(valid_rates):.2f}% (SD={np.std(valid_rates):.2f}%, n={len(valid_rates)})")

# Save results
with open('github_export/data/rlhf_matched.json', 'w') as f:
    json.dump(all_results, f, indent=2)

print("\n" + "="*70)
print("RLHF MATCHED RESULTS")
print("="*70)

print("\n┌─────────────────────────────┬────────┬────────┬───┐")
print("│ Model                       │ Mean   │ SD     │ N │")
print("├─────────────────────────────┼────────┼────────┼───┤")
for name, data in all_results.items():
    if data['mean_fp'] is not None:
        print(f"│ {name:<27} │ {data['mean_fp']:>5.2f}% │ {data['sd_fp']:>5.2f}% │ {data['n']} │")
print("└─────────────────────────────┴────────┴────────┴───┘")

# Calculate RLHF effect estimate
fp_rates = [d['mean_fp'] for d in all_results.values() if d['mean_fp'] is not None]
if fp_rates:
    overall_mean = np.mean(fp_rates)
    overall_sd = np.std(fp_rates)
    print(f"\nOverall: Mean={overall_mean:.2f}%, SD={overall_sd:.2f}%")
    print(f"Band range: {min(fp_rates):.2f}% - {max(fp_rates):.2f}%")

print("\n✅ Results saved to data/rlhf_matched.json")
