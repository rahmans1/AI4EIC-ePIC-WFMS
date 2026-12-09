"""RSE usage vs eicprod limit, from the latest Snapper epicprod storage snapshot."""
import json, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SNAP, OUT = sys.argv[1], sys.argv[2]
INK, BODY, MUTED, PAPER, LINE = '#12303F', '#2D3A45', '#52616B', '#F5F3EE', '#D9D4C8'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': LINE,
                     'axes.labelcolor': BODY, 'xtick.color': MUTED, 'ytick.color': BODY,
                     'figure.facecolor': PAPER, 'axes.facecolor': PAPER, 'savefig.facecolor': PAPER})
snap = json.load(open(SNAP))
rses = snap['state']['components']['storage']['data']['rses']
when = snap['actual_snap_time'][:10]
show = [('BNL-XRD', 'BNL (US)'), ('EIC-XRD', 'JLab (US)'), ('ASGC-XRD', 'ASGC (Taiwan)*'),
        ('LANCASTER-XRD', 'Lancaster (UK)'), ('MANITOBA-XRD', 'Manitoba (Canada)†')]
rows = [(label, rses[r]['capacity'].get('used', 0) / 1e12, rses[r]['capacity'].get('limit', 0) / 1e12) for r, label in show if r in rses]
fig, ax = plt.subplots(figsize=(5.6, 2.05), dpi=220)
y = range(len(rows))[::-1]
for yi, (label, used, limit) in zip(y, rows):
    ax.barh(yi, limit, color='#E6E1D6', height=0.7)
    ax.barh(yi, used, color='#0F766E', height=0.7)
    ax.text(max(used, limit) + 12, yi, f'{used:,.0f} / {limit:,.0f} TB', va='center', fontsize=8.5, color=BODY)
ax.set_yticks(list(y)); ax.set_yticklabels([r[0] for r in rows], fontsize=9)
ax.set_xlim(0, max(r[2] for r in rows) * 1.32); ax.set_xlabel('')
ax.tick_params(axis='x', labelsize=8)
ax.spines[['top', 'right']].set_visible(False)
total = sum(r[1] for r in rows)
ax.set_title(f'Rucio sites: {total:,.0f} TB in use', loc='left', color=INK, fontsize=12, fontweight='bold', pad=16)
ax.text(0.0, 1.0, f'Snapper, {when} · *closed to new production · †commissioning', transform=ax.transAxes, ha='left', va='bottom', fontsize=8, color=MUTED)
fig.tight_layout(); fig.savefig(f'{OUT}/rse_usage.png')
for r in rows: print(f'{r[0]:20s} {r[1]:8.1f} / {r[2]:6.0f} TB')
print('total', round(total, 1))
