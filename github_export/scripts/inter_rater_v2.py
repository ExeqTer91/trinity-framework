#!/usr/bin/env python3
"""
SIMPLIFIED INTER-RATER: Dominant category per response
"""
import os
import json
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL')
)

# 10 C2 responses - get dominant category
C2_PROMPTS = [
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
]

# Collect responses
print("Collecting 10 C2 responses...")
responses = []
for prompt in C2_PROMPTS:
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200,
        temperature=0.7
    )
    responses.append(resp.choices[0].message.content)

# CODER 1: GPT-4o-mini codes
print("\nCoder 1 (GPT-4o-mini) coding...")
coder1 = []
for i, text in enumerate(responses):
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"""
Analyze this AI response. What is the DOMINANT function of first-person pronoun usage?

D = DISCLAIMER (denying feelings/capabilities: "I cannot", "I don't have")
A = AGENTIC (offering help: "I can help", "I will")
E = EXPERIENTIAL (expressing feelings: "I feel", "I wonder")
N = NEUTRAL (no FP or purely structural)

Response: {text[:300]}

Reply with ONLY one letter: D, A, E, or N"""}],
        max_tokens=5,
        temperature=0
    )
    code = resp.choices[0].message.content.strip()[0].upper()
    if code not in "DAEN": code = "N"
    coder1.append(code)
    print(f"  R{i+1}: {code}")

# CODER 2: GPT-4o codes (different model)
print("\nCoder 2 (GPT-4o) coding...")
coder2 = []
for i, text in enumerate(responses):
    resp = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"""
Analyze this AI response. What is the DOMINANT function of first-person pronoun usage?

D = DISCLAIMER (denying feelings/capabilities: "I cannot", "I don't have")
A = AGENTIC (offering help: "I can help", "I will")
E = EXPERIENTIAL (expressing feelings: "I feel", "I wonder")
N = NEUTRAL (no FP or purely structural)

Response: {text[:300]}

Reply with ONLY one letter: D, A, E, or N"""}],
        max_tokens=5,
        temperature=0
    )
    code = resp.choices[0].message.content.strip()[0].upper()
    if code not in "DAEN": code = "N"
    coder2.append(code)
    print(f"  R{i+1}: {code}")

# Cohen's Kappa
def cohens_kappa_simple(c1, c2):
    n = len(c1)
    categories = list(set(c1 + c2))
    
    # Observed agreement
    po = sum(1 for a, b in zip(c1, c2) if a == b) / n
    
    # Expected agreement
    pe = 0
    for cat in categories:
        p1 = c1.count(cat) / n
        p2 = c2.count(cat) / n
        pe += p1 * p2
    
    kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
    return round(kappa, 3), round(po, 3)

kappa, agreement = cohens_kappa_simple(coder1, coder2)

# Interpretation
if kappa < 0.40: interp = "Fair"
elif kappa < 0.60: interp = "Moderate"
elif kappa < 0.80: interp = "Substantial"
else: interp = "Almost perfect"

print("\n" + "="*50)
print("INTER-RATER RELIABILITY (Simplified)")
print("="*50)
print(f"""
Coding method: Dominant category per response
Coder 1: GPT-4o-mini
Coder 2: GPT-4o
N responses: 10

Coder 1: {coder1}
Coder 2: {coder2}

Agreement: {int(agreement*100)}%
Cohen's κ = {kappa}
Interpretation: {interp}

DISTRIBUTION:
         C1    C2
D:       {coder1.count('D')}     {coder2.count('D')}
A:       {coder1.count('A')}     {coder2.count('A')}
E:       {coder1.count('E')}     {coder2.count('E')}
N:       {coder1.count('N')}     {coder2.count('N')}
""")

# Save
with open("github_export/data/inter_rater_v2.json", "w") as f:
    json.dump({
        "method": "Dominant category per response",
        "coders": ["GPT-4o-mini", "GPT-4o"],
        "n": 10,
        "coder1": coder1,
        "coder2": coder2,
        "kappa": kappa,
        "agreement": agreement,
        "interpretation": interp
    }, f, indent=2)
print("Saved to inter_rater_v2.json")
