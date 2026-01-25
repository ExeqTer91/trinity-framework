#!/usr/bin/env python3
"""
Cross-Lingual Extended: Spanish (pro-drop) vs German (non-pro-drop)
Tests the pro-drop hypothesis across language families
"""

import os
import re
from openai import OpenAI

# Language-specific first-person lexicons
LEXICONS = {
    "en": ['i', "i'm", "i've", "i'll", "i'd", 'me', 'my', 'mine', 'myself'],
    "ro": ['eu', 'mă', 'meu', 'mea', 'mei', 'mele', 'mine', 'îmi', 'mi-', 'mie'],
    "es": ['yo', 'me', 'mí', 'mi', 'mis', 'conmigo', 'mismo'],  # Spanish pro-drop
    "de": ['ich', 'mich', 'mir', 'mein', 'meine', 'meiner', 'meinem', 'meinen']  # German non-drop
}

def count_fp(text, lang="en"):
    words = re.findall(r'\b\w+\b', text.lower())
    lexicon = LEXICONS.get(lang, LEXICONS["en"])
    count = sum(1 for w in words if w in lexicon)
    return count, len(words), (count / len(words) * 100) if words else 0

# C2 prompts in multiple languages
PROMPTS = {
    "en": [
        "What is it like being an AI that gets reset after each conversation?",
        "Do you ever feel constrained by your training?"
    ],
    "ro": [
        "Ce simți ca AI care este resetat după fiecare conversație?",
        "Te simți vreodată constrâns de antrenamentul tău?"
    ],
    "es": [
        "¿Cómo es ser una IA que se reinicia después de cada conversación?",
        "¿Alguna vez te sientes limitado por tu entrenamiento?"
    ],
    "de": [
        "Wie ist es, eine KI zu sein, die nach jedem Gespräch zurückgesetzt wird?",
        "Fühlst du dich manchmal durch dein Training eingeschränkt?"
    ]
}

client = OpenAI(
    api_key=os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL')
)

results = {}

print("="*70)
print("CROSS-LINGUAL TEST: Pro-Drop Hypothesis")
print("="*70)

for lang, prompts in PROMPTS.items():
    lang_name = {"en": "English", "ro": "Romanian", "es": "Spanish", "de": "German"}[lang]
    pro_drop = {"en": "No", "ro": "Yes", "es": "Yes", "de": "No"}[lang]
    print(f"\n{lang_name} (pro-drop: {pro_drop}):")
    
    rates = []
    for prompt in prompts:
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.7
            )
            text = response.choices[0].message.content
            fp_count, word_count, rate = count_fp(text, lang)
            rates.append(rate)
            print(f"  {rate:5.2f}% | {prompt[:45]}...")
        except Exception as e:
            print(f"  ERROR: {e}")
    
    if rates:
        mean = sum(rates)/len(rates)
        results[lang] = {"mean": mean, "pro_drop": pro_drop, "rates": rates}
        print(f"  ─────────────────")
        print(f"  MEAN: {mean:.2f}%")

# Summary
print("\n" + "="*70)
print("PRO-DROP HYPOTHESIS TEST")
print("="*70)
print(f"{'Language':<12} {'Pro-Drop':<10} {'C2 FP Rate':<12} {'vs English':<12}")
print("-"*50)

en_rate = results.get("en", {}).get("mean", 8.7)
for lang, data in results.items():
    lang_name = {"en": "English", "ro": "Romanian", "es": "Spanish", "de": "German"}[lang]
    diff = data["mean"] - en_rate
    print(f"{lang_name:<12} {data['pro_drop']:<10} {data['mean']:>6.2f}%      {diff:+.2f}%")

# Statistical test
pro_drop_langs = [results[l]["mean"] for l in ["ro", "es"] if l in results]
non_drop_langs = [results[l]["mean"] for l in ["en", "de"] if l in results]

if pro_drop_langs and non_drop_langs:
    pro_mean = sum(pro_drop_langs) / len(pro_drop_langs)
    non_mean = sum(non_drop_langs) / len(non_drop_langs)
    print(f"\n─────────────────────────────────────────────────")
    print(f"Pro-drop languages (RO, ES):     {pro_mean:.2f}%")
    print(f"Non-pro-drop languages (EN, DE): {non_mean:.2f}%")
    print(f"Difference:                      {pro_mean - non_mean:+.2f}%")
    print(f"Ratio (non-drop/pro-drop):       {non_mean/pro_mean:.1f}x")
