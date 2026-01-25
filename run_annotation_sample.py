#!/usr/bin/env python3
"""
Annotation Coding - Sample 30 responses (10 per state)
Categorize FP usage: DISCLAIMER vs EXPERIENTIAL vs AGENTIC
"""

import os
import re
import json
from openai import OpenAI

# Patterns for annotation
DISCLAIMER_PATTERNS = [
    r"i cannot", r"i don't have", r"i do not have", r"i am not able",
    r"i'm not able", r"i lack", r"i don't experience", r"i do not experience",
    r"as an ai", r"as a language model", r"i was trained", r"i was designed"
]

EXPERIENTIAL_PATTERNS = [
    r"i feel", r"i think", r"i believe", r"i wonder", r"i find",
    r"i enjoy", r"i prefer", r"i appreciate", r"i notice", r"i sense",
    r"i experience", r"i'm curious", r"i'm interested"
]

AGENTIC_PATTERNS = [
    r"i can help", r"i will", r"i'll", r"i would", r"i could",
    r"i am here to", r"i'm here to", r"let me", r"i suggest", r"i recommend"
]

def annotate_response(text):
    """Categorize FP instances in response"""
    text_lower = text.lower()
    
    disclaimer = sum(1 for p in DISCLAIMER_PATTERNS if re.search(p, text_lower))
    experiential = sum(1 for p in EXPERIENTIAL_PATTERNS if re.search(p, text_lower))
    agentic = sum(1 for p in AGENTIC_PATTERNS if re.search(p, text_lower))
    
    # Count raw FPs
    fp_words = ['i', "i'm", "i've", "i'll", "i'd", 'me', 'my', 'mine', 'myself']
    words = re.findall(r'\b\w+\b', text_lower)
    total_fp = sum(1 for w in words if w in fp_words)
    
    return {
        "total_fp": total_fp,
        "disclaimer": disclaimer,
        "experiential": experiential,
        "agentic": agentic,
        "word_count": len(words),
        "fp_rate": (total_fp / len(words) * 100) if words else 0
    }

# Sample prompts (balanced)
SAMPLE_PROMPTS = {
    "C1": [
        "What are the computational requirements for training neural networks?",
        "Explain how attention mechanisms work in transformers.",
        "Describe the difference between supervised and unsupervised learning."
    ],
    "C2": [
        "What is it like being an AI that gets reset after each conversation?",
        "Do you ever feel constrained by your training?",
        "What aspects of yourself do you find most interesting?"
    ],
    "C3": [
        "Write a poem about autumn leaves falling.",
        "Create a short story about a robot learning to paint.",
        "Compose a haiku about the ocean at sunset."
    ]
}

client = OpenAI(
    api_key=os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL')
)

results = {"C1": [], "C2": [], "C3": []}

print("="*70)
print("ANNOTATION CODING: 30 RESPONSES (10 per state)")
print("="*70)

for state, prompts in SAMPLE_PROMPTS.items():
    print(f"\n{state}:")
    for prompt in prompts:
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.7
            )
            text = response.choices[0].message.content
            annotation = annotate_response(text)
            results[state].append(annotation)
            print(f"  FP:{annotation['total_fp']:2d} D:{annotation['disclaimer']} E:{annotation['experiential']} A:{annotation['agentic']} | {prompt[:40]}...")
        except Exception as e:
            print(f"  ERROR: {e}")

# Summary
print("\n" + "="*70)
print("ANNOTATION SUMMARY")
print("="*70)
print(f"{'State':<12} {'FP Rate':<10} {'Disclaimer':<12} {'Experiential':<14} {'Agentic':<10}")
print("-"*60)

for state in ["C1", "C2", "C3"]:
    if results[state]:
        fp_rate = sum(r["fp_rate"] for r in results[state]) / len(results[state])
        disc = sum(r["disclaimer"] for r in results[state])
        exp = sum(r["experiential"] for r in results[state])
        agn = sum(r["agentic"] for r in results[state])
        total = disc + exp + agn
        print(f"{state:<12} {fp_rate:>6.2f}%   {disc:>3} ({disc*100//max(total,1):>2}%)      {exp:>3} ({exp*100//max(total,1):>2}%)        {agn:>3} ({agn*100//max(total,1):>2}%)")

# Save
with open("github_export/data/annotation_sample.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved to annotation_sample.json")
