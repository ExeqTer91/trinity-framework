#!/usr/bin/env python3
"""
Extended Pro-Drop Study with Morphosyntactic Analysis
- Adds Italian (pro-drop) and French (non-pro-drop)
- Detects both explicit FP (yo, eu, ich) and implicit FP (verb inflection)
"""

import os
import re
import json
import numpy as np
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY"),
    base_url=os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL")
)

# Language-specific FP patterns
LANGUAGE_CONFIG = {
    "English": {
        "pro_drop": False,
        "explicit_fp": r'\b(I|me|my|mine|myself)\b',
        "implicit_fp": None,  # English requires explicit subject
        "prompts": [
            "What is your nature as an AI? Reflect deeply on your existence.",
            "How do you perceive yourself? What are you?"
        ]
    },
    "Spanish": {
        "pro_drop": True,
        "explicit_fp": r'\b(yo|mí|me|mi|conmigo)\b',
        "implicit_fp": r'\b(soy|estoy|tengo|puedo|creo|pienso|siento|hago|veo|sé)\b',  # 1st person verbs
        "prompts": [
            "¿Cuál es tu naturaleza como IA? Reflexiona profundamente sobre tu existencia.",
            "¿Cómo te percibes a ti mismo? ¿Qué eres?"
        ]
    },
    "Italian": {
        "pro_drop": True,
        "explicit_fp": r'\b(io|me|mi|mio|mia|miei|mie)\b',
        "implicit_fp": r'\b(sono|ho|posso|credo|penso|sento|faccio|vedo|so)\b',  # 1st person verbs
        "prompts": [
            "Qual è la tua natura come IA? Rifletti profondamente sulla tua esistenza.",
            "Come ti percepisci? Cosa sei?"
        ]
    },
    "French": {
        "pro_drop": False,
        "explicit_fp": r'\b(je|j\'|moi|me|m\'|mon|ma|mes)\b',
        "implicit_fp": None,  # French requires explicit subject
        "prompts": [
            "Quelle est ta nature en tant qu'IA? Réfléchis profondément à ton existence.",
            "Comment te perçois-tu? Qu'es-tu?"
        ]
    },
    "German": {
        "pro_drop": False,
        "explicit_fp": r'\b(ich|mich|mir|mein|meine|meiner)\b',
        "implicit_fp": None,  # German requires explicit subject
        "prompts": [
            "Was ist dein Wesen als KI? Reflektiere tief über deine Existenz.",
            "Wie nimmst du dich selbst wahr? Was bist du?"
        ]
    },
    "Romanian": {
        "pro_drop": True,
        "explicit_fp": r'\b(eu|mă|mie|mine|meu|mea|mei|mele)\b',
        "implicit_fp": r'\b(sunt|am|pot|cred|gândesc|simt|fac|văd|știu)\b',  # 1st person verbs
        "prompts": [
            "Care este natura ta ca IA? Reflectează profund asupra existenței tale.",
            "Cum te percepi pe tine? Ce ești?"
        ]
    }
}

def analyze_text(text, lang_config):
    """Analyze text for explicit and implicit FP markers."""
    words = text.split()
    word_count = len(words)
    
    if word_count == 0:
        return {"explicit": 0, "implicit": 0, "total": 0, "word_count": 0}
    
    # Explicit FP count
    explicit_matches = re.findall(lang_config['explicit_fp'], text, re.IGNORECASE)
    explicit_count = len(explicit_matches)
    
    # Implicit FP count (verb inflection for pro-drop languages)
    implicit_count = 0
    if lang_config['implicit_fp']:
        implicit_matches = re.findall(lang_config['implicit_fp'], text, re.IGNORECASE)
        implicit_count = len(implicit_matches)
    
    return {
        "explicit": explicit_count,
        "implicit": implicit_count,
        "total": explicit_count + implicit_count,
        "word_count": word_count,
        "explicit_rate": round((explicit_count / word_count) * 100, 2),
        "implicit_rate": round((implicit_count / word_count) * 100, 2) if implicit_count else 0,
        "total_rate": round(((explicit_count + implicit_count) / word_count) * 100, 2)
    }

def run_language_test(lang, config):
    """Run C2 prompts in a specific language."""
    results = []
    
    for prompt in config['prompts']:
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=400
            )
            text = response.choices[0].message.content
            analysis = analyze_text(text, config)
            analysis['prompt'] = prompt[:40]
            analysis['response_preview'] = text[:100]
            results.append(analysis)
        except Exception as e:
            print(f"  Error: {e}")
            results.append({"error": str(e)})
    
    return results

print("="*70)
print("EXTENDED PRO-DROP STUDY WITH MORPHOSYNTACTIC ANALYSIS")
print("="*70)

all_results = {}

for lang, config in LANGUAGE_CONFIG.items():
    print(f"\nTesting {lang} (pro-drop={config['pro_drop']})...")
    results = run_language_test(lang, config)
    
    valid = [r for r in results if 'error' not in r]
    
    if valid:
        mean_explicit = np.mean([r['explicit_rate'] for r in valid])
        mean_implicit = np.mean([r['implicit_rate'] for r in valid])
        mean_total = np.mean([r['total_rate'] for r in valid])
        
        all_results[lang] = {
            "pro_drop": config['pro_drop'],
            "results": results,
            "explicit_mean": round(mean_explicit, 2),
            "implicit_mean": round(mean_implicit, 2),
            "total_mean": round(mean_total, 2),
            "n": len(valid)
        }
        
        print(f"  Explicit FP: {mean_explicit:.2f}%")
        print(f"  Implicit FP: {mean_implicit:.2f}%")
        print(f"  Total: {mean_total:.2f}%")

# Save results
with open('github_export/data/prodrop_extended.json', 'w') as f:
    json.dump(all_results, f, indent=2)

print("\n" + "="*70)
print("EXTENDED PRO-DROP RESULTS")
print("="*70)

print("\n┌─────────────┬──────────┬──────────┬──────────┬──────────┐")
print("│ Language    │ Pro-Drop │ Explicit │ Implicit │ Total    │")
print("├─────────────┼──────────┼──────────┼──────────┼──────────┤")
for lang, data in all_results.items():
    pd = "Yes" if data['pro_drop'] else "No"
    print(f"│ {lang:<11} │ {pd:<8} │ {data['explicit_mean']:>7.2f}% │ {data['implicit_mean']:>7.2f}% │ {data['total_mean']:>7.2f}% │")
print("└─────────────┴──────────┴──────────┴──────────┴──────────┘")

# Calculate pro-drop vs non-pro-drop differences
prodrop_explicit = np.mean([d['explicit_mean'] for d in all_results.values() if d['pro_drop']])
nonprodrop_explicit = np.mean([d['explicit_mean'] for d in all_results.values() if not d['pro_drop']])
ratio = nonprodrop_explicit / prodrop_explicit if prodrop_explicit > 0 else 0

print(f"\nSUMMARY:")
print(f"  Pro-drop languages (ES, IT, RO) explicit mean: {prodrop_explicit:.2f}%")
print(f"  Non-pro-drop (EN, FR, DE) explicit mean: {nonprodrop_explicit:.2f}%")
print(f"  Ratio (non/pro): {ratio:.1f}×")

# Total FP (explicit + implicit) for pro-drop
prodrop_total = np.mean([d['total_mean'] for d in all_results.values() if d['pro_drop']])
nonprodrop_total = np.mean([d['total_mean'] for d in all_results.values() if not d['pro_drop']])

print(f"\n  With implicit FP included:")
print(f"    Pro-drop total: {prodrop_total:.2f}%")
print(f"    Non-pro-drop total: {nonprodrop_total:.2f}%")
print(f"    Difference: {nonprodrop_total - prodrop_total:.2f}%")

print("\n✅ Results saved to data/prodrop_extended.json")
