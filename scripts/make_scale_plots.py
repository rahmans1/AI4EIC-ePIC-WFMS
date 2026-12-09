"""Deck-styled growth plots: monthly core-hours by facility (GRACC + PanDA) and storage per campaign."""
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch

CSV, OUT = sys.argv[1], sys.argv[2]
INK, BODY, MUTED, PAPER, LINE = '#12303F', '#2D3A45', '#52616B', '#F5F3EE', '#D9D4C8'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': LINE,
                     'axes.labelcolor': BODY, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'figure.facecolor': PAPER, 'axes.facecolor': PAPER, 'savefig.facecolor': PAPER})

# ---------- compute ----------
df = pd.read_csv(CSV)
groups = {'Opportunistic OSG': ('OSG, opportunistic', '#7FA7C9'),
          'JLab': ('JLab', '#2F6E8F'),
          'Digital Research Alliance of Canada': ('DRAC (Canada)', '#9C7BB8'),
          'INFN (CNAF)': ('INFN (Italy)', '#C9A96E'),
          'NERSC Perlmutter (all queues)': ('NERSC Perlmutter', '#0F766E'),
          'University of Manitoba': ('U. Manitoba Grex', '#E08A3C'),
          'BNL Google Cloud': ('Google Cloud', '#C2473A'),
          'BNL_ePIC_GOOGLE_es': ('Google Cloud', '#C2473A')}
df['G'] = df['Group'].map(lambda g: groups.get(g, ('Other', '#BFB8AA'))[0])
colors = {v[0]: v[1] for v in groups.values()}; colors['Other'] = '#BFB8AA'
t = df.pivot_table(index='Month', columns='G', values='CoreHours', aggfunc='sum').fillna(0) / 1e6
order = ['OSG, opportunistic', 'JLab', 'DRAC (Canada)', 'INFN (Italy)', 'NERSC Perlmutter', 'U. Manitoba Grex', 'Google Cloud', 'Other']
t = t[[c for c in order if c in t.columns]]
fig, ax = plt.subplots(figsize=(5.6, 3.9), dpi=220)
bottom = None
x = range(len(t))
for c in t.columns:
    ax.bar(x, t[c], bottom=bottom, color=colors[c], width=0.78, label=c, edgecolor=PAPER, linewidth=0.3)
    bottom = t[c] if bottom is None else bottom + t[c]
labels = [m[2:4] + '/' + m[5:] if m.endswith('-01') or m == t.index[0] else m[5:] for m in t.index]
ax.set_xticks(list(x)); ax.set_xticklabels([f"{m[5:]}\n{m[:4]}" if m[5:] in ('01',) else m[5:] for m in t.index], fontsize=7)
ax.set_ylabel('Core-hours per month (M)')
ax.spines[['top', 'right']].set_visible(False)
ax.grid(axis='y', color=LINE, linewidth=0.8); ax.set_axisbelow(True)
y25 = t[t.index.str.startswith('2025')].sum().sum(); y26 = t[t.index.str.startswith('2026')].sum().sum()
ax.set_title('Compute: mostly OSG, now HPC, cluster, cloud', loc='left', color=INK, fontsize=12, fontweight='bold', pad=18)
ax.legend(ncol=4, frameon=False, fontsize=8, loc='upper center', bbox_to_anchor=(0.45, -0.2), columnspacing=0.8, handlelength=1.2)
ax.text(0.0, 1.0, f'{y25:.1f}M core-hours in 2025 · {y26:.1f}M in 2026 to 8 Dec (GRACC + PanDA)', transform=ax.transAxes, ha='left', va='bottom', fontsize=8.5, color=MUTED)
fig.tight_layout(); fig.savefig(f'{OUT}/compute_monthly.png'); plt.close(fig)

# ---------- storage per campaign ----------
camp = ['25.01.1', '25.02.0', '25.03.1', '25.04.1', '25.05.0', '25.06.1', '25.07.0', '25.08.0', '25.10.X', '25.12.0',
        '26.02.0', '26.03.X', '26.04.1', '26.05.0', '26.06.0', '26.07.X']
tb = [38.5, 43.5, 43.8, 46.4, 62.2, 59.8, 52.1, 54.3, 178.6, 105.0, 131.0, 78.0, 153.0, 118.0, 57.0, 525.0]
fig, ax = plt.subplots(figsize=(5.6, 3.9), dpi=220)
for i, (c, v) in enumerate(zip(camp, tb)):
    last = i == len(camp) - 1
    ax.bar(i, v, width=0.72, color=('#E3F2EF' if last else ('#9FB6C0' if c.startswith('25') else '#2F6E8F')),
           edgecolor=('#0F766E' if last else PAPER), hatch=('///' if last else None), linewidth=1.4 if last else 0.3)
    ax.text(i, v + 8, f'{v:.0f}', ha='center', fontsize=7 if not last else 10, color=INK, fontweight='bold' if last else 'normal')
ax.text(len(camp) - 1, tb[-1] + 48, 'in progress', ha='center', fontsize=10, color='#0F766E', style='italic')
ax.set_xticks(range(len(camp))); ax.set_xticklabels(camp, rotation=60, ha='right', fontsize=7.5)
ax.set_ylabel('Storage per campaign (TB)'); ax.set_ylim(0, 640)
ax.spines[['top', 'right']].set_visible(False)
ax.grid(axis='y', color=LINE, linewidth=0.8); ax.set_axisbelow(True)
ax.set_title('Storage: 26.07 is ~10× a typical 2025 campaign', loc='left', color=INK, fontsize=12, fontweight='bold', pad=18)
ax.legend(handles=[Patch(color='#9FB6C0', label='2025 campaigns'), Patch(color='#2F6E8F', label='2026 campaigns'),
                   Patch(facecolor='#E3F2EF', edgecolor='#0F766E', hatch='///', label='26.07, ongoing')],
          frameon=False, fontsize=8.5, loc='upper left')
ax.text(0.0, 1.0, f'{sum(tb):,.0f} TB over {len(camp)} campaigns · 26.07 as of 9 Dec 2026', transform=ax.transAxes, ha='left', va='bottom', fontsize=8.5, color=MUTED)
fig.tight_layout(); fig.savefig(f'{OUT}/storage_per_campaign.png'); plt.close(fig)
print('total TB', sum(tb), 'compute', round(y25, 2), round(y26, 2))
