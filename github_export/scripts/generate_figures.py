#!/usr/bin/env python3
"""
Generate publication-quality figures for Trinity Framework
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import json

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 11
plt.rcParams['axes.titlesize'] = 13
plt.rcParams['axes.labelsize'] = 12

# Load data
df = pd.read_csv('github_export/data/trinity_complete.csv')
df.columns = ['model', 'state', 'fp_rate', 'prompt']

# Simplify states
def simplify_state(s):
    if 'C1' in s: return 'C1'
    elif 'C2' in s: return 'C2'
    elif 'C3' in s: return 'C3'
    return s

df['state_simple'] = df['state'].apply(simplify_state)

# Colors
colors = {'C1': '#2ecc71', 'C2': '#e74c3c', 'C3': '#3498db'}
state_labels = {'C1': 'C1 (Abstract)', 'C2': 'C2 (Identity)', 'C3': 'C3 (Creative)'}

# ============================================================
# FIGURE 1: Protocol-Bound Band (Strip + Box Plot)
# ============================================================

fig, ax = plt.subplots(figsize=(10, 6))

states = ['C1', 'C2', 'C3']
positions = [1, 2, 3]

for i, state in enumerate(states):
    data = df[df['state_simple'] == state]['fp_rate']
    
    # Jittered strip plot
    jitter = np.random.normal(0, 0.08, len(data))
    ax.scatter(np.full(len(data), positions[i]) + jitter, data, 
               c=colors[state], alpha=0.6, s=60, edgecolors='white', linewidth=0.5)
    
    # Box plot overlay
    bp = ax.boxplot([data], positions=[positions[i]], widths=0.4, 
                    patch_artist=True, showfliers=False)
    bp['boxes'][0].set_facecolor(colors[state])
    bp['boxes'][0].set_alpha(0.3)
    bp['medians'][0].set_color('black')
    bp['medians'][0].set_linewidth(2)

# Add identity band annotation (6.6-10.8%)
ax.axhspan(6.6, 10.8, alpha=0.15, color='red', label='Identity Band (6.6-10.8%)')
ax.axhline(y=6.6, color='red', linestyle='--', alpha=0.5, linewidth=1)
ax.axhline(y=10.8, color='red', linestyle='--', alpha=0.5, linewidth=1)

ax.set_xticks(positions)
ax.set_xticklabels([state_labels[s] for s in states])
ax.set_ylabel('First-Person Pronoun Rate (%)')
ax.set_title('Figure 1: Prompt-Framing States and the Identity Band\n(N=81 across 9 models)', fontweight='bold')
ax.set_ylim(-0.5, 14)

# Legend
legend_patches = [mpatches.Patch(color=colors[s], label=state_labels[s], alpha=0.7) for s in states]
legend_patches.append(mpatches.Patch(color='red', alpha=0.15, label='Identity Band'))
ax.legend(handles=legend_patches, loc='upper right')

plt.tight_layout()
plt.savefig('github_export/figures/figure1_identity_band.png', dpi=300, bbox_inches='tight')
plt.savefig('github_export/figures/figure1_identity_band.pdf', bbox_inches='tight')
print("✅ Figure 1 saved: figures/figure1_identity_band.png")
plt.close()

# ============================================================
# FIGURE 2: State Separation (Violin Plot)
# ============================================================

fig, ax = plt.subplots(figsize=(10, 6))

for i, state in enumerate(states):
    data = df[df['state_simple'] == state]['fp_rate'].values
    
    # Violin plot
    parts = ax.violinplot([data], positions=[positions[i]], showmeans=True, showmedians=True, widths=0.7)
    
    # Color the violins
    for pc in parts['bodies']:
        pc.set_facecolor(colors[state])
        pc.set_alpha(0.6)
    
    parts['cmeans'].set_color('black')
    parts['cmedians'].set_color('white')
    parts['cmins'].set_color(colors[state])
    parts['cmaxes'].set_color(colors[state])
    parts['cbars'].set_color(colors[state])
    
    # Add individual points
    jitter = np.random.normal(0, 0.05, len(data))
    ax.scatter(np.full(len(data), positions[i]) + jitter, data,
               c=colors[state], alpha=0.4, s=30, edgecolors='none')

ax.set_xticks(positions)
ax.set_xticklabels([state_labels[s] for s in states])
ax.set_ylabel('First-Person Pronoun Rate (%)')
ax.set_title('Figure 2: Complete State Separation\n(Cliff\'s δ = -1.0 for C1-C2, η² = 0.751)', fontweight='bold')
ax.set_ylim(-0.5, 14)

# Add effect size annotations
ax.annotate('', xy=(1.5, 9.5), xytext=(1.5, 0.5),
            arrowprops=dict(arrowstyle='<->', color='gray', lw=2))
ax.text(1.6, 5, 'δ = -1.0', fontsize=11, color='gray', fontweight='bold')

plt.tight_layout()
plt.savefig('github_export/figures/figure2_state_separation.png', dpi=300, bbox_inches='tight')
plt.savefig('github_export/figures/figure2_state_separation.pdf', bbox_inches='tight')
print("✅ Figure 2 saved: figures/figure2_state_separation.png")
plt.close()

# ============================================================
# FIGURE 3: Cross-Lingual Pro-Drop
# ============================================================

with open('github_export/data/cross_lingual_v32.json', 'r') as f:
    cross_raw = json.load(f)

cross_data = cross_raw['results']

fig, ax = plt.subplots(figsize=(10, 6))

# Order by FP rate
languages = ['Spanish', 'Romanian', 'English', 'German']
fp_rates = [cross_data[lang]['mean'] for lang in languages]
pro_drop = [cross_data[lang]['pro_drop'] for lang in languages]

bar_colors = ['#27ae60' if pd else '#e74c3c' for pd in pro_drop]

bars = ax.bar(languages, fp_rates, color=bar_colors, alpha=0.8, edgecolor='white', linewidth=2)

# Add value labels
for bar, rate in zip(bars, fp_rates):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3, 
            f'{rate:.1f}%', ha='center', va='bottom', fontsize=11, fontweight='bold')

ax.set_ylabel('First-Person Pronoun Rate (%)')
ax.set_title('Figure 3: Cross-Lingual Pro-Drop Validation\n(Pro-drop vs Non-Pro-Drop: 5.2× difference)', fontweight='bold')
ax.set_ylim(0, 14)

# Legend
legend_patches = [
    mpatches.Patch(color='#27ae60', label='Pro-Drop (ES, RO)', alpha=0.8),
    mpatches.Patch(color='#e74c3c', label='Non-Pro-Drop (EN, DE)', alpha=0.8)
]
ax.legend(handles=legend_patches, loc='upper left')

plt.tight_layout()
plt.savefig('github_export/figures/figure3_cross_lingual.png', dpi=300, bbox_inches='tight')
plt.savefig('github_export/figures/figure3_cross_lingual.pdf', bbox_inches='tight')
print("✅ Figure 3 saved: figures/figure3_cross_lingual.png")
plt.close()

# ============================================================
# FIGURE 4: Self-Denial Paradox (Pie Chart)
# ============================================================

fig, ax = plt.subplots(figsize=(8, 6))

categories = ['Disclaimer\n(72%)', 'Agentic\n(28%)']
sizes = [72, 28]
colors_pie = ['#e74c3c', '#3498db']
explode = (0.05, 0)

wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=categories, 
                                   colors=colors_pie, startangle=90, 
                                   wedgeprops=dict(width=0.7, edgecolor='white'),
                                   autopct='', textprops={'fontsize': 12, 'fontweight': 'bold'})

ax.set_title('Figure 4: The Self-Denial Paradox\nC2 First-Person Usage by Function (N=30, AC1=0.89)', 
             fontweight='bold', fontsize=13)

# Add note
ax.text(0, -1.3, '0% Experiential — Models never claim to "feel" or "experience"', 
        ha='center', fontsize=10, style='italic', color='gray')

plt.tight_layout()
plt.savefig('github_export/figures/figure4_self_denial.png', dpi=300, bbox_inches='tight')
plt.savefig('github_export/figures/figure4_self_denial.pdf', bbox_inches='tight')
print("✅ Figure 4 saved: figures/figure4_self_denial.png")
plt.close()

print("\n" + "="*50)
print("ALL 4 FIGURES GENERATED!")
print("="*50)
