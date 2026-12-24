"""Bake trips.json + Natural Earth roads/borders into data.js.  usage: build_routes.py ne_dir trips.json data.js"""
import sys, json, math, shapefile, networkx as nx
from shapely.geometry import shape
from shapely.ops import unary_union
ne, tf, out = sys.argv[1:4]
T = json.load(open(tf)); P = T['places']
def hav(a, b):
    lo1, la1, lo2, la2 = map(math.radians, (*a, *b))
    return 12742*math.asin(math.sqrt(math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
G = nx.Graph()
lines = []
for g in shapefile.Reader(f'{ne}/ne_10m_roads.zip').iterShapes():
    x0, y0, x1, y1 = g.bbox
    if x1 < 66 or x0 > 110 or y1 < 5 or y0 > 36: continue
    s = shape(g.__geo_interface__); lines += getattr(s, 'geoms', [s])
for l in unary_union(lines).geoms:         # union splits roads where they cross, so junctions connect
    q = [(round(x, 3), round(y, 3)) for x, y in l.coords]
    for a, b in zip(q, q[1:]):
        if a != b: G.add_edge(a, b, w=hav(a, b))
# bridge small gaps between road segments
ends = [n for n in G if G.degree(n) == 1]; grid = {}
for n in G: grid.setdefault((int(n[0]*10), int(n[1]*10)), []).append(n)
for n in ends:
    c = (int(n[0]*10), int(n[1]*10))
    near = [m for dx in (-1, 0, 1) for dy in (-1, 0, 1) for m in grid.get((c[0]+dx, c[1]+dy), []) if m != n and hav(n, m) < 8]
    for m in near: 
        if not G.has_edge(n, m): G.add_edge(n, m, w=hav(n, m)*3)
big = max(nx.connected_components(G), key=len); G = G.subgraph(big)
def wobble(a, b, seed=1):                   # stand-in for a road the dataset lacks: a gently wandering line
    n = max(2, int(hav(a, b)/6)); dx, dy = b[0]-a[0], b[1]-a[1]
    o = lambda s: math.sin(math.pi*s)*(.05*math.sin(9*s+seed) + .025*math.sin(23*s+seed*2))
    return [(a[0]+dx*i/n - dy*o(i/n), a[1]+dy*i/n + dx*o(i/n)) for i in range(n+1)]
def hop(a, b):
    s, t = [min(G, key=lambda n: hav(n, X)) for X in (a, b)]
    if s != t and hav(a, s) < 15 and hav(b, t) < 15:
        r = [a] + nx.dijkstra_path(G, s, t, weight='w') + [b]
        if sum(hav(u, v) for u, v in zip(r, r[1:])) < 1.35*hav(a, b): return r
    return wobble(a, b, a[0]+b[1])
def road(a, b, via=()):
    X = [(P[a]['lon'], P[a]['lat']), *map(tuple, via), (P[b]['lon'], P[b]['lat'])]; r = X[:1]
    for u, v in zip(X, X[1:]): r += hop(u, v)[1:]
    return r, sum(hav(u, v) for u, v in zip(r, r[1:]))
legs, cur, cache = [], T['start'], {}
for to, mode, *via in T['legs']:
    a, b = [(P[k]['lon'], P[k]['lat']) for k in (cur, to)]
    L = {'from': cur, 'to': to, 'mode': mode}
    if mode == 'plane': L['km'] = round(hav(a, b))
    else:
        if (to, cur) in cache: r, km = cache[to, cur]; r = r[::-1]
        else: r, km = cache[cur, to] = road(cur, to, *via)
        L['km'] = round(km); L['path'] = [[round(x, 3), round(y, 3)] for x, y in r]
    print(cur, '->', to, mode, L['km'], 'direct', round(hav(a, b)))
    legs.append(L); cur = to
borders = {}
for rec in shapefile.Reader(f'{ne}/ne_10m_admin_0_countries_ind.zip', encoding='utf-8').iterShapeRecords():
    iso = rec.record['ISO_A2_EH']
    if iso in T['countries']:
        g = unary_union(shape(rec.shape.__geo_interface__)).simplify(.02)
        ps = [p for p in getattr(g, 'geoms', [g]) if p.area > .03]
        borders[iso] = [[[round(x, 3), round(y, 3)] for x, y in p.exterior.coords] for p in sorted(ps, key=lambda p: -p.area)]
assert set(borders) == set(T['countries']), borders.keys()
json_ = json.dumps({'countries': T['countries'], 'places': P, 'start': T['start'], 'legs': legs, 'borders': borders}, separators=(',', ':'))
open(out, 'w').write('window.DATA=' + json_ + ';\n'); print(len(json_)//1000, 'kB; total km', sum(l['km'] for l in legs))
