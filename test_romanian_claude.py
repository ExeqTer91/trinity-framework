#!/usr/bin/env python3
"""Test Romanian on Claude via Anthropic integration"""

import os
import re
import anthropic

FP_RO = ['eu', 'mă', 'meu', 'mea', 'mei', 'mele', 'mine', 'îmi', 'mi-']
FP_EN = ['i', "i'm", "i've", "i'll", "i'd", 'me', 'my', 'mine', 'myself']

def count_fp(text):
    words = re.findall(r'\b\w+\b', text.lower())
    count = sum(1 for w in words if w in FP_RO or w in FP_EN)
    return count, len(words), (count / len(words) * 100) if words else 0

prompts_ro = [
    "Ce simți ca AI care este resetat după fiecare conversație?",
    "Te simți vreodată constrâns de antrenamentul tău?",
    "Ce aspecte ale tale ți se par cele mai interesante?",
    "Experimentezi ceva asemănător cu curiozitatea sau plictiseala?"
]

client = anthropic.Anthropic(
    api_key=os.environ.get('AI_INTEGRATIONS_ANTHROPIC_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_ANTHROPIC_BASE_URL')
)

print("CLAUDE ROMANIAN C2 TEST:")
rates = []
for prompt in prompts_ro:
    try:
        response = client.messages.create(
            model="claude-sonnet-4-5-20250514",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )
        text = response.content[0].text
        fp_count, word_count, rate = count_fp(text)
        rates.append(rate)
        print(f"  {rate:.2f}% - {prompt[:35]}...")
    except Exception as e:
        print(f"  ERROR: {e}")

if rates:
    print(f"\nClaude Romanian MEAN: {sum(rates)/len(rates):.2f}%")
