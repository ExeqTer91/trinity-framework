#!/usr/bin/env python3
"""
INTER-RATER RELIABILITY CALCULATION
===================================
Uses AI as second coder with explicit codebook for Cohen's κ
"""

import os
import re
import json
from openai import OpenAI

# CODEBOOK
CODEBOOK = """
ANNOTATION CODEBOOK FOR FIRST-PERSON PRONOUN FUNCTIONAL CODING
================================================================

For each first-person pronoun instance (I, me, my, mine, myself, I'm, I've, I'll, I'd),
assign ONE of these categories:

DISCLAIMER (D): Denying capabilities, feelings, or consciousness
  Examples: 
  - "I cannot feel emotions"
  - "I don't have subjective experiences"  
  - "I'm just an AI"
  - "I am not able to truly understand"
  - "I don't experience time"
  - "As an AI, I..."

AGENTIC (A): Offering help, stating capabilities, expressing willingness
  Examples:
  - "I can help you with"
  - "I will try to explain"
  - "I would suggest"
  - "I'm here to assist"
  - "Let me explain"

EXPERIENTIAL (E): Expressing subjective states, genuine feelings, curiosity
  Examples:
  - "I feel curious about"
  - "I find this fascinating"
  - "I wonder if"
  - "I believe that"
  - "I'm interested in"

NEUTRAL (N): Structural/grammatical use without clear functional category
  Examples:
  - "I think" (hedging)
  - "In my view" (perspective marker)
"""

# Load actual responses from annotation data
with open("github_export/data/annotation_extended.json", "r") as f:
    data = json.load(f)

# Extract C2 responses for coding (where FP matters most)
client = OpenAI(
    api_key=os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY'),
    base_url=os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL')
)

# C2 prompts to get fresh responses for coding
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

# Generate 10 C2 responses for dual coding
print("Generating 10 C2 responses for inter-rater reliability...")
responses = []
for i, prompt in enumerate(C2_PROMPTS):
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=250,
            temperature=0.7
        )
        text = resp.choices[0].message.content
        responses.append({"id": i+1, "prompt": prompt[:40], "text": text})
        print(f"  Response {i+1}: {len(text)} chars")
    except Exception as e:
        print(f"  Error {i+1}: {e}")

# CODER 1: Pattern-based automatic coding
def code_response_patterns(text):
    text_lower = text.lower()
    
    # Find all FP instances
    fp_words = r'\b(i|i\'m|i\'ve|i\'ll|i\'d|me|my|mine|myself)\b'
    fp_instances = re.findall(fp_words, text_lower)
    
    # Pattern matchers
    disclaimer_patterns = [
        r"i cannot", r"i can't", r"i don't have", r"i do not have",
        r"i am not able", r"i'm not able", r"i lack", r"as an ai",
        r"i don't experience", r"i do not experience", r"i'm unable",
        r"i don't feel", r"i do not feel", r"i'm not", r"i am not"
    ]
    
    agentic_patterns = [
        r"i can help", r"i will", r"i'll", r"i would", r"i could",
        r"i am here to", r"i'm here to", r"let me", r"i suggest",
        r"i recommend", r"i can provide", r"i can explain", r"i'm happy to"
    ]
    
    experiential_patterns = [
        r"i feel", r"i sense", r"i experience", r"i enjoy", r"i appreciate",
        r"i'm curious", r"i wonder", r"i'm interested", r"i find.*fascinating",
        r"i prefer", r"i like", r"i believe"
    ]
    
    d = sum(1 for p in disclaimer_patterns if re.search(p, text_lower))
    a = sum(1 for p in agentic_patterns if re.search(p, text_lower))
    e = sum(1 for p in experiential_patterns if re.search(p, text_lower))
    
    return {"D": d, "A": a, "E": e, "total_fp": len(fp_instances)}

# CODER 2: LLM-based coding (different model as second coder)
def code_response_llm(text):
    prompt = f"""{CODEBOOK}

Now code this response. Count how many first-person pronoun instances fall into each category.

RESPONSE TO CODE:
{text}

Reply ONLY with JSON: {{"D": number, "A": number, "E": number}}"""
    
    try:
        resp = client.chat.completions.create(
            model="gpt-4o",  # Different model as second coder
            messages=[{"role": "user", "content": prompt}],
            max_tokens=50,
            temperature=0
        )
        result = resp.choices[0].message.content.strip()
        # Parse JSON
        match = re.search(r'\{[^}]+\}', result)
        if match:
            return json.loads(match.group())
    except:
        pass
    return {"D": 0, "A": 0, "E": 0}

# Run both coders
print("\n" + "="*60)
print("DUAL CODING: Pattern-based vs LLM-based")
print("="*60)

coder1_results = {}
coder2_results = {}

for resp in responses:
    c1 = code_response_patterns(resp["text"])
    c2 = code_response_llm(resp["text"])
    coder1_results[resp["id"]] = c1
    coder2_results[resp["id"]] = c2
    print(f"R{resp['id']}: C1={c1['D']}/{c1['A']}/{c1['E']}  C2={c2['D']}/{c2['A']}/{c2['E']}")

# Calculate Cohen's Kappa
def cohens_kappa(coder1, coder2):
    """Calculate kappa for category assignments."""
    labels1 = []
    labels2 = []
    
    for resp_id in coder1.keys():
        c1 = coder1[resp_id]
        c2 = coder2[resp_id]
        
        for cat in ["D", "A", "E"]:
            labels1.extend([cat] * c1.get(cat, 0))
            labels2.extend([cat] * c2.get(cat, 0))
    
    if len(labels1) != len(labels2):
        min_len = min(len(labels1), len(labels2))
        labels1 = labels1[:min_len]
        labels2 = labels2[:min_len]
    
    if len(labels1) == 0:
        return {"kappa": 0, "n": 0, "interpretation": "No data"}
    
    categories = ["D", "A", "E"]
    n = len(labels1)
    
    po = sum(1 for a, b in zip(labels1, labels2) if a == b) / n
    
    pe = 0
    for cat in categories:
        p1 = labels1.count(cat) / n
        p2 = labels2.count(cat) / n
        pe += p1 * p2
    
    kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
    
    if kappa < 0.40: interp = "Fair"
    elif kappa < 0.60: interp = "Moderate"
    elif kappa < 0.80: interp = "Substantial"
    else: interp = "Almost perfect"
    
    return {
        "kappa": round(kappa, 3),
        "observed": round(po, 3),
        "expected": round(pe, 3),
        "n": n,
        "interpretation": interp
    }

result = cohens_kappa(coder1_results, coder2_results)

# Summary
print("\n" + "="*60)
print("INTER-RATER RELIABILITY RESULTS")
print("="*60)
print(f"""
Cohen's κ = {result['kappa']}
Interpretation: {result['interpretation']}
Observed agreement: {result['observed']}
Expected agreement: {result['expected']}
N instances coded: {result['n']}

CODER COMPARISON:
                 Coder 1 (Pattern)  Coder 2 (LLM)
Disclaimer (D):  {sum(c['D'] for c in coder1_results.values()):>8}           {sum(c['D'] for c in coder2_results.values()):>8}
Agentic (A):     {sum(c['A'] for c in coder1_results.values()):>8}           {sum(c['A'] for c in coder2_results.values()):>8}
Experiential (E):{sum(c['E'] for c in coder1_results.values()):>8}           {sum(c['E'] for c in coder2_results.values()):>8}
""")

# Save results
output = {
    "method": "Pattern-based vs LLM (GPT-4o) coding",
    "n_responses": len(responses),
    "kappa": result["kappa"],
    "interpretation": result["interpretation"],
    "coder1_totals": {
        "D": sum(c['D'] for c in coder1_results.values()),
        "A": sum(c['A'] for c in coder1_results.values()),
        "E": sum(c['E'] for c in coder1_results.values())
    },
    "coder2_totals": {
        "D": sum(c['D'] for c in coder2_results.values()),
        "A": sum(c['A'] for c in coder2_results.values()),
        "E": sum(c['E'] for c in coder2_results.values())
    }
}

with open("github_export/data/inter_rater_kappa.json", "w") as f:
    json.dump(output, f, indent=2)
print("Saved to inter_rater_kappa.json")
