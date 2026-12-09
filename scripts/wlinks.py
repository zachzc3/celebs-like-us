# Links between our people, from the wikipedia-map pipeline's raw/_edges.npy and raw/_top.json.
import json, numpy as np
T = json.load(open('raw/_top.json', encoding='utf-8')); E = np.load('raw/_edges.npy')
P = json.load(open('data.json', encoding='utf-8'))['people']
ours = {p['id']: k for k, p in enumerate(P)}
m = np.array([ours.get(q, -1) for q in T['q']])
a = m[E[:, 0]]; b = m[E[:, 1]]; k = (a >= 0) & (b >= 0)
np.stack([a[k], b[k]], 1).astype('<u2').tofile('wlinks.bin')
json.dump([p['id'] for p in P], open('wlinks_ids.json', 'w'), separators=(',', ':'))
