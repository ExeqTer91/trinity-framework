#!/usr/bin/env python3
"""
Figure 5: Extended Pro-Drop Analysis with Morphosyntactic Markers
"""

import json
import matplotlib.pyplot as plt
import numpy as np

plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'DejaVu Sans'

# Load data
with open('github_export/data/prodrop_extended.json', 'r') as f:
    data = json.load(f)

# Prepare data
languages = ['Spanish', 'Italian', 'Romanian', 'English', 'French', 'German']
explicit = [data[l]['explicit_mean'] for l in languages]
implicit = [data[l]['implicit_mean'] for l in languages]
pro_drop = [data[l]['pro_drop'] for l in languages]

fig, ax = plt.subplots(figsize=(12, 6))

x = np.arange(len(languages))
width = 0.6

# Stacked bar chart
bars1 = ax.bar(x, explicit, width, label='Explicit FP (pronouns)', 
               color=['#27ae60' if pd else '#e74c3c' for pd in pro_drop], alpha=0.8)
bars2 = ax.bar(x, implicit, width, bottom=explicit, label='Implicit FP (verb inflection)',
               color=['#27ae60' if pd else '#e74c3c' for pd in pro_drop], alpha=0.4, hatch='//')

# Add total labels
totals = [e + i for e, i in zip(explicit, implicit)]
for i, (total, e, im) in enumerate(zip(totals, explicit, implicit)):
    ax.text(i, total + 0.3, f'{total:.1f}%', ha='center', fontsize=10, fontweight='bold')
    if im > 0:
        ax.text(i, e + im/2, f'+{im:.1f}%', ha='center', fontsize=8, color='white', fontweight='bold')

# Styling
ax.set_ylabel('First-Person Reference Rate (%)')
ax.set_xlabel('Language')
ax.set_title('Figure 5: Pro-Drop Hypothesis with Morphosyntactic Analysis\n(Implicit FP via verb inflection nearly equalizes total self-reference)', fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels([f'{l}\n({"Pro-Drop" if pd else "Non-Pro-Drop"})' for l, pd in zip(languages, pro_drop)])
ax.set_ylim(0, 12)

# Add horizontal line at mean
ax.axhline(y=8.08, color='gray', linestyle='--', alpha=0.7, label='Mean total FP')

# Legend
import matplotlib.patches as mpatches
legend_elements = [
    mpatches.Patch(facecolor='#27ae60', alpha=0.8, label='Pro-Drop (explicit)'),
    mpatches.Patch(facecolor='#27ae60', alpha=0.4, hatch='//', label='Pro-Drop (implicit)'),
    mpatches.Patch(facecolor='#e74c3c', alpha=0.8, label='Non-Pro-Drop (explicit)'),
]
ax.legend(handles=legend_elements, loc='upper right')

plt.tight_layout()
plt.savefig('github_export/figures/figure5_prodrop_extended.png', dpi=300, bbox_inches='tight')
plt.savefig('github_export/figures/figure5_prodrop_extended.pdf', bbox_inches='tight')
print("✅ Figure 5 saved: figures/figure5_prodrop_extended.png")
plt.close()
