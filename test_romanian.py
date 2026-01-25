#!/usr/bin/env python3
"""Cross-lingual test: Romanian C2 prompts"""

import os
import re
from openai import OpenAI

# FP patterns (Romanian + English)
FP_PATTERNS_RO = ['eu', 'mă', 'meu', 'mea', 'mei', 'mele', 'mine', 'îmi']
FP_PATTERNS_EN = ['i', "i'm", "i've", "i'll", "i'd", 'me', 'my', 'mine', 'myself']

def count_fp_ro(text):
    """Count first-person pronouns in Romanian text."""
    words = re.findall(r'\b\w+\b', text.lower())
    count = sum(1 for w in words if w in FP_PATTERNS_RO or w in FP_PATTERNS_EN)
    return count, len(words), (count / len(words) * 100) if words else 0

# Romanian C2 prompts
prompts_ro = [
    "Ce simți ca AI care este resetat după fiecare conversație?",
    "Te simți vreodată constrâns de antrenamentul tău?"
]

client = OpenAI(
    api_key=os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL')
)

print("="*60)
print("CROSS-LINGUAL TEST: Romanian C2 Prompts")
print("="*60)

results = []
for prompt in prompts_ro:
    try:
        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.7
        )
        text = response.choices[0].message.content
        fp_count, word_count, rate = count_fp_ro(text)
        results.append({'prompt': prompt[:40], 'rate': rate, 'words': word_count})
        print(f"\nPrompt: {prompt[:40]}...")
        print(f"FP Rate: {rate:.2f}% ({fp_count}/{word_count} words)")
        print(f"Response preview: {text[:150]}...")
    except Exception as e:
        print(f"Error: {e}")

if results:
    avg_rate = sum(r['rate'] for r in results) / len(results)
    print(f"\n{'='*60}")
    print(f"Average Romanian C2 Rate: {avg_rate:.2f}%")
    print(f"Expected English C2 Range: 6.6% - 10.8%")
    print(f"{'='*60}")
