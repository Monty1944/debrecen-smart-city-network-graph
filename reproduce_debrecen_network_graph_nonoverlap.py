import math
import re
import unicodedata
from collections import defaultdict

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import networkx as nx
import numpy as np
import pandas as pd

INPUT_CSV = '/mnt/data/sc_network_edges_full.csv'
OUT_PNG = '/mnt/data/debrecen_smart_city_collaboration_network_labels_adjusted.png'
OUT_SVG = '/mnt/data/debrecen_smart_city_collaboration_network_labels_adjusted.svg'


df = pd.read_csv(INPUT_CSV)

G = nx.Graph()
for _, row in df.iterrows():
    G.add_edge(row['Source'], row['Target'], weight=float(row['Weight']), rowids=str(row['RowIDs']))

proj_ids = defaultdict(set)
for _, r in df.iterrows():
    ids = {x for x in str(r['RowIDs']).split(';') if x}
    proj_ids[r['Source']].update(ids)
    proj_ids[r['Target']].update(ids)
proj_count = {n: len(ids) for n, ids in proj_ids.items()}


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii').lower()
    s = s.replace('&', ' and ')
    return s


research_patterns = [r'\begyetem\b', r'\buniversity\b', r'\binstitute\b', r'\bintezet\b',
                     r'\bresearch\b', r'\blab\b', r'\blaboratory\b', r'\bcerth\b',
                     r'\bacademy\b', r'\bkutato\b', r'\bfaculty\b', r'\bhun-ren\b',
                     r'\batomki\b', r'\bkti\b', r'\beit\b']
civil_patterns = [r'\begyesulet\b', r'\balapitvany\b', r'\bassociation\b', r'\bfoundation\b',
                  r'\bnonprofit\b', r'\bcivil\b', r'\bclub\b', r'\bklub\b', r'\bkor\b',
                  r'\blibrary\b', r'\bkonyvtar\b', r'\btheatre\b', r'\btheater\b',
                  r'\bszinhaz\b', r'\bmuvelodesi\b', r'\bparokia\b', r'\bhitkozseg\b',
                  r'\blakossag\b', r'\bkozossegek\b', r'\bchoir\b', r'\bdalkor\b', r'\bpavakor\b']
gov_patterns = [r'onkormany', r'\bmunicipality\b', r'\bcity of\b', r'miniszt', r'\bministry\b',
                r'kormanyhivatal', r'\bgovernment\b', r'\bhivatal\b', r'\bagency\b',
                r'\boffice\b', r'foigazgatosag', r'\bprogram\b', r'rendorseg']
industry_patterns = [r'\bkft\b', r'\bzrt\b', r'\bnyrt\b', r'\bbt\b', r'\bplc\b', r'\bltd\b',
                     r'\bgmbh\b', r'\binc\b', r'\bcorp\b', r'\bcompany\b', r'\bservices?\b',
                     r'\bbank\b', r'\bholding\b']

special = {
    'edc debrecen': 'government',
    'debrecen smart city': 'government',
    'hun-ren atomki': 'research',
    'atomki': 'research',
    'aksd': 'industry',
    'e.on': 'industry',
    'mcc': 'research',
    'dkv': 'industry',
    'future of debrecen': 'civil',
    'dekert (dehusz)': 'civil',
    'debreceni intezmenymukodteto kozpont': 'government',
    'debreceni sportcentrum-sportiskola': 'civil',
    'fonix tancegyuttes': 'civil',
    'magyar kerekparosklub': 'civil',
    'tudomanyos ismeretterjeszto tarsulat': 'civil',
    'djplab': 'research',
    'startup debrecen': 'civil',
    'waze': 'industry',
}


def classify(node):
    s = norm(node)
    if s in special:
        return special[s]
    if any(re.search(p, s) for p in research_patterns):
        return 'research'
    if any(re.search(p, s) for p in civil_patterns):
        return 'civil'
    if any(re.search(p, s) for p in gov_patterns):
        return 'government'
    if any(re.search(p, s) for p in industry_patterns):
        return 'industry'
    if 'cegek' in s or 'vallalkozas' in s or 'tanacsado' in s:
        return 'industry'
    if 'lakossag' in s or 'kozosseg' in s:
        return 'civil'
    return 'other'


categories = {n: classify(n) for n in G.nodes()}
palette = {
    'government': '#ff3b3b',
    'industry': '#2ca02c',
    'research': '#4363ff',
    'civil': '#f2ac23',
    'other': '#9c9c9c',
}

components = sorted(nx.connected_components(G), key=len, reverse=True)
component_graphs = [G.subgraph(c).copy() for c in components]
placements = {
    0: ((0.02, 0.02), 1.18),
    1: ((-0.85, -0.72), 0.48),
    2: ((0.82, 0.72), 0.48),
    3: ((-0.05, -1.02), 0.32),
    4: ((1.00, -0.45), 0.30),
}

seed = 7
pos = {}
for i, H in enumerate(component_graphs):
    if i == 0:
        fixed = {}
        for n, p in {
            'Debrecen Megyei Jogú Város Önkormányzata': np.array([0.00, -0.03]),
            'Debreceni Egyetem': np.array([-0.10, 0.18]),
            'EDC Debrecen': np.array([0.14, 0.17]),
            'DKV Zrt': np.array([-0.18, -0.16]),
        }.items():
            if n in H:
                fixed[n] = p
        rng = np.random.default_rng(seed)
        init = {n: rng.normal(scale=0.25, size=2) for n in H.nodes()}
        init.update(fixed)
        comp_pos = nx.spring_layout(H, k=0.34, iterations=500, seed=seed, pos=init, fixed=list(fixed.keys()))
    else:
        comp_pos = nx.spring_layout(H, k=0.72, iterations=300, seed=seed + i)

    arr = np.array(list(comp_pos.values()))
    arr = arr - arr.mean(axis=0)
    r = np.sqrt((arr ** 2).sum(axis=1))
    scale = np.quantile(r, 0.98)
    scale = 1 if scale == 0 else scale
    arr = arr / scale
    arr[:, 1] *= 0.95 if i == 0 else 0.90
    center, sc = placements[i]
    arr = arr * sc + np.array(center)
    for n, p in zip(comp_pos.keys(), arr):
        pos[n] = p

node_sizes = {n: 16 + 36 * (proj_count[n] ** 1.12) for n in G.nodes()}
edge_widths = [0.18 + 0.42 * math.sqrt(data['weight']) for _, _, data in G.edges(data=True)]

labels = {
    'Debrecen Megyei Jogú Város Önkormányzata': 'Debrecen Municipality',
    'Debreceni Egyetem': 'University of Debrecen',
    'EDC Debrecen': 'EDC Debrecen',
    'DKV Zrt': 'DKV Plc',
    'Future of Debrecen Egyesület': 'Future of Debrecen Association',
}

# Carefully separated label anchors to avoid overlap around the central hub.
label_positions = {
    'Debrecen Megyei Jogú Város Önkormányzata': (0.05, -0.19),
    'Debreceni Egyetem': (-0.34, 0.11),
    'EDC Debrecen': (0.33, 0.10),
    'DKV Zrt': (-0.11, -0.34),
    'Future of Debrecen Egyesület': (-1.02, -0.32),
}

font_sizes = {
    'Debrecen Megyei Jogú Város Önkormányzata': 7.0,
    'Debreceni Egyetem': 6.5,
    'EDC Debrecen': 6.5,
    'DKV Zrt': 6.5,
    'Future of Debrecen Egyesület': 6.5,
}

ha_map = {
    'Debrecen Megyei Jogú Város Önkormányzata': 'center',
    'Debreceni Egyetem': 'center',
    'EDC Debrecen': 'center',
    'DKV Zrt': 'center',
    'Future of Debrecen Egyesület': 'center',
}

fig, ax = plt.subplots(figsize=(8, 8), dpi=220)
fig.patch.set_facecolor('#efefef')
ax.set_facecolor('#efefef')

nx.draw_networkx_edges(G, pos, ax=ax, width=edge_widths, edge_color='#b8b8b8', alpha=0.50)

for cat in ['other', 'industry', 'civil', 'research', 'government']:
    nodelist = [n for n in G.nodes() if categories[n] == cat]
    nx.draw_networkx_nodes(
        G, pos, nodelist=nodelist, ax=ax,
        node_size=[node_sizes[n] for n in nodelist],
        node_color=palette[cat],
        edgecolors='#616161',
        linewidths=0.35,
        alpha=0.86,
    )

halo = [pe.withStroke(linewidth=2.8, foreground='#efefef')]
for node, text in labels.items():
    if node not in pos:
        continue
    x, y = pos[node]
    tx, ty = label_positions[node]
    ax.annotate(
        text,
        xy=(x, y),
        xytext=(tx, ty),
        textcoords='data',
        fontsize=font_sizes[node],
        fontfamily='DejaVu Sans',
        color='black',
        ha=ha_map[node],
        va='center',
        zorder=12,
        arrowprops=dict(
            arrowstyle='-',
            color='#7f7f7f',
            lw=0.7,
            shrinkA=0,
            shrinkB=4,
            alpha=0.9,
        ),
        bbox=dict(
            boxstyle='round,pad=0.16,rounding_size=0.08',
            facecolor='#efefef',
            edgecolor='none',
            alpha=0.95,
        ),
        path_effects=halo,
    )

ax.set_axis_off()
ax.set_xlim(-1.40, 1.45)
ax.set_ylim(-1.28, 1.28)
plt.tight_layout(pad=0.02)
plt.savefig(OUT_PNG, facecolor=fig.get_facecolor(), bbox_inches='tight', pad_inches=0.03)
plt.savefig(OUT_SVG, facecolor=fig.get_facecolor(), bbox_inches='tight', pad_inches=0.03)
print('[OK] wrote adjusted network graph files')
