"""Scan Kiri -> le plat et son assiette, seuls, propres, à la vraie taille. Rien n'est inventé : la forme et les couleurs viennent du scan.

blender -b --factory-startup -P outils/detourer.py -- SCAN.glb SORTIE.glb --diametre 26 [options]

  --diametre CM      largeur réelle de l'assiette (ou de l'objet), mesurée à la règle. Obligatoire.
  --sans-assiette    pas d'assiette : sandwich, boîte, planche... On garde l'objet et on ferme le dessous à plat.
  --tourner DEG      le côté à montrer devant : 0, 90, 180 ou 270, comme les quatre images du haut de la planche (toute valeur de 0 à 360 marche).
  --bord 0.985       où couper : plus petit (0.96) s'il reste du fond autour, plus grand (0.995) si le bord est mangé.
  --seuil 0.012      hauteur minimale de l'objet sur la table, en part de la largeur du scan. Plus petit si l'assiette est très plate.
  --lumiere 1.0      plus clair (1.1) ou plus sombre (0.9).
  --couleurs 1.06    force des couleurs. 1 = comme le scan.
  --forme auto       plate : assiette plate. creuse : bord relevé presque droit. auto : l'outil mesure.
  --studio 0.85      force de la lumière égalisée sur la nourriture. 0 = lumière du scan.
  --comparer         écrit aussi SORTIE_compare.png : le scan d'origine en haut, le résultat en bas, vus du même endroit.
  --texture 3072     taille de la photo (2048 si le fichier est trop lourd).
Écrit aussi SORTIE.png (planche de contrôle à regarder) et SORTIE.json (mesures)."""
import argparse, json, math, os, sys, time
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('scan'); ap.add_argument('sortie'); ap.add_argument('--diametre', type=float, required=True); ap.add_argument('--sans-assiette', action='store_true')
for k, d in dict(tourner=0, bord=.985, seuil=.012, lumiere=1, couleurs=1.06, studio=.85, triangles=70000).items(): ap.add_argument('--' + k, type=float, default=d)
ap.add_argument('--texture', type=int, default=3072); ap.add_argument('--comparer', action='store_true'); ap.add_argument('--forme', choices=('auto', 'plate', 'creuse'), default='auto')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); OUT = os.path.abspath(A.sortie); os.makedirs(os.path.dirname(OUT), exist_ok=True); BASE = os.path.splitext(OUT)[0]; T0 = time.time(); notes = []
if not 3 <= A.diametre <= 80: sys.exit('ERREUR --diametre est en centimètres (une assiette fait souvent 20 à 30).')
say = lambda *a: print('>>', *a, flush=True)
def stop(m): print('ERREUR', m, flush=True); os._exit(1)

# ---------------------------------------------------------------- lire le scan
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(A.scan), merge_vertices=True)
obs = [o for o in bpy.data.objects if o.type == 'MESH']
if not obs: stop('aucune forme 3D dans ce fichier.')
bpy.ops.object.select_all(action='DESELECT')
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
if len(obs) > 1: bpy.ops.object.join()
ob = bpy.context.object; ob.parent = None; me = ob.data
photo = max((i for i in bpy.data.images if i.size[0]), key=lambda i: i.size[0] * i.size[1], default=None)
if photo is None: stop('pas de photo sur ce modèle : réexportez-le depuis Kiri avec sa texture.')
def coords(): a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)
import bmesh
ob.data.transform(ob.matrix_world); ob.matrix_world.identity(); size = max(ob.dimensions) or 1
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=size * 2e-6); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()      # Kiri livre la surface en milliers de morceaux : on les recoud
for x in ('custom_normal', 'sharp_edge', 'sharp_face'):
    if x in me.attributes: me.attributes.remove(me.attributes[x])
V = coords()
F = np.empty(len(me.polygons) * 3, int); me.loops.foreach_get('vertex_index', F); F = F.reshape(-1, 3); size = np.ptp(V, 0).max(); n0 = len(F)

# une version légère de la photo, pour mesurer les couleurs
W = photo.copy(); W.scale(1024, 1024); small = np.empty(1024 * 1024 * 4, 'f4'); W.pixels.foreach_get(small); small = small.reshape(1024, 1024, 4)[:, :, :3]; bpy.data.images.remove(W)
luv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', luv); luv = luv.reshape(-1, 3, 2)

# ---------------------------------------------------------------- trouver la table et remettre le scan droit
rng = np.random.default_rng(3); T = V[F]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(N, axis=1); S = T.mean(1)[rng.choice(len(F), 15000, p=ar / ar.sum())]; best = 0
for _ in range(700):
    a, b, c = S[rng.choice(len(S), 3, False)]; n = np.cross(b - a, c - a); l = np.linalg.norm(n)
    if l < 1e-6 * size: continue
    n /= l; k = (abs((S - a) @ n) < size * .008).sum()
    if k > best: best, pn, pa = k, n, a
if pn[2] < 0: pn = -pn
def turn(n): return np.array(Vector(n).rotation_difference(Vector((0, 0, 1))).to_matrix())
V = (V - pa) @ turn(pn).T
tree = None
def color(x, y):                              # la couleur du scan vue d'en haut
    h = tree.ray_cast(Vector((x, y, 9 * size)), Vector((0, 0, -1)))
    if not h[0]: return np.zeros(3)
    a, b, c_ = V[F[h[2]], :2]; m = np.array([b - a, c_ - a]).T; d = np.linalg.det(m); w = np.linalg.solve(m, np.array([x, y]) - a) if abs(d) > 1e-14 else np.array([.33, .33]); w = np.clip(np.r_[1 - w.sum(), w], 0, 1); g = np.mod(w @ luv[h[2]] / w.sum(), 1); return small[int(g[1] * 1023), int(g[0] * 1023)]
def caster(): global tree; t = tree = BVHTree.FromPolygons(V.tolist(), F.tolist()); return lambda x, y: (lambda h: h[0].z if h[0] else -1.)(t.ray_cast(Vector((x, y, 9 * size)), Vector((0, 0, -1))))
top = caster()

# ---------------------------------------------------------------- trouver l'objet posé dessus, puis son contour exact
G = 170; lo, hi = V[:, :2].min(0), V[:, :2].max(0); gx = np.linspace(lo[0], hi[0], G); gy = np.linspace(lo[1], hi[1], G); H = np.array([[top(x, y) for x in gx] for y in gy])
thr = min(A.seuil * size, .15 * H.max()); m = H > thr; lab = np.zeros((G, G), int); groups = []
for y, x in zip(*np.nonzero(m)):
    if lab[y, x]: continue
    k = len(groups) + 1; q = [(y, x)]; lab[y, x] = k; cells = []
    while q:
        j, i = q.pop(); cells.append((j, i))
        for a, b in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
            if 0 <= a < G and 0 <= b < G and m[a, b] and not lab[a, b]: lab[a, b] = k; q.append((a, b))
    groups.append((sum(H[c] for c in cells), k))
if not groups: stop("rien ne dépasse de la table. Essayez --seuil 0.006")
k = max(groups)[1]; yy, xx = np.nonzero(lab == k); c = np.array([(gx[xx].min() + gx[xx].max()) / 2, (gy[yy].min() + gy[yy].max()) / 2]); rough = max(np.ptp(gx[xx]), np.ptp(gy[yy])) / 2
if xx.min() == 0 or yy.min() == 0 or xx.max() == G - 1 or yy.max() == G - 1: notes.append("L'objet touche le bord du scan : il est peut-être coupé.")
NA = 360; th = np.arange(NA) * 2 * math.pi / NA; rr = np.arange(.3, 1.25, .006) * rough
def contour():
    Z = np.array([[top(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for r in rr] for t in th]); E = np.empty(NA); ZR = np.empty(NA)
    for i, z in enumerate(Z):
        on = np.nonzero(z > thr)[0]; stopat = next((j for j in range(len(rr)) if rr[j] > .55 * rough and (z[j:j + 6] < thr).all()), len(rr)); on = on[on < stopat]
        e = on[-1] if len(on) else 0; zr = np.median(z[max(0, e - 9):max(1, e - 2)]); ok = np.nonzero(z[:stopat] > .55 * zr)[0]; E[i] = rr[ok[-1]] if len(ok) else rough; ZR[i] = zr
    w = np.array([np.roll(E, s) for s in range(-6, 7)]); med = np.median(w, 0); E = np.where(abs(E - med) > .03 * rough, med, E)     # un point aberrant ne fait pas une encoche
    ZR = np.median([np.roll(ZR, s) for s in range(-7, 8)], 0); f = np.fft.rfft(E); f[37:] = 0; g = np.fft.rfft(ZR); g[7:] = 0; return np.fft.irfft(f, NA), np.fft.irfft(g, NA), Z
def heights(E):                               # même contour, hauteurs relues
    Z = np.array([[top(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for r in rr] for t in th]); z = np.array([np.percentile(np.interp(np.linspace(.92, .985, 8) * E[i], rr, Z[i]), 80) for i in range(NA)]); z = np.median([np.roll(z, s) for s in range(-7, 8)], 0); g = np.fft.rfft(z); g[7:] = 0; return np.fft.irfft(g, NA), Z
E, ZR, Z = contour()
if not A.sans_assiette:                       # l'assiette posée bien à plat : on se règle sur son bord
    P = np.c_[E * .97 * np.cos(th), E * .97 * np.sin(th), ZR]; n = np.linalg.svd(P - P.mean(0))[2][2]; n = n if n[2] > 0 else -n; tilt = math.degrees(math.acos(min(1, n[2])))
    if tilt < 8: p0 = np.array([*c, 0]); V = (V - p0) @ turn(n).T + p0; top = caster()
    else: notes.append(f"Le bord de l'assiette penche de {tilt:.0f} degrés : regardez si le plat est droit.")
px_, py_ = E * np.cos(th), E * np.sin(th); c2 = np.array([(px_.max() + px_.min()) / 2, (py_.max() + py_.min()) / 2]); px_, py_ = px_ - c2[0], py_ - c2[1]; o_ = np.argsort(np.mod(np.arctan2(py_, px_), 2 * math.pi)); E = np.interp(th, np.mod(np.arctan2(py_, px_), 2 * math.pi)[o_], np.hypot(px_, py_)[o_], period=2 * math.pi); c = c + c2; ZR, Z = heights(E); R = E.mean()
lip = lambda f: np.median([top(c[0] + f * E[i] * math.cos(th[i]), c[1] + f * E[i] * math.sin(th[i])) for i in range(0, NA, 3)]); deep = not A.sans_assiette and (A.forme == 'creuse' or A.forme == 'auto' and lip(.88) < .7 * max(lip(.96), lip(.98)))
if deep:                                      # bord relevé : le contour mesuré est le bon, on l'adoucit seulement
    say('assiette creuse, bord relevé'); f = np.fft.rfft(E); f[9:] = 0; E = np.fft.irfft(f, NA); ridge = np.array([max(top(c[0] + g * E[i] * math.cos(th[i]), c[1] + g * E[i] * math.sin(th[i])) for g in np.linspace(.94, 1, 9)) for i in range(NA)]); ridge = np.median([np.roll(ridge, k) for k in range(-7, 8)], 0); f = np.fft.rfft(ridge); f[7:] = 0; ZR = np.fft.irfft(f, NA)
elif not A.sans_assiette:                     # sur le bord, l'ombre et le carton se collent au scan : on recule jusqu'à la couleur de l'assiette
    see = lambda i, f: color(c[0] + f * E[i] * math.cos(th[i]), c[1] + f * E[i] * math.sin(th[i])); pc = np.array([[see(i, f) for f in (.90, .93, .96)] for i in range(0, NA, 3)]).reshape(-1, 3); pl = pc.mean(1); pr = np.median(pc[pl > np.percentile(pl, 50)], 0)
    if pr.min() / pr.max() > .72 and pr.mean() > .35:
        loc = np.array([np.median([see(i, f) for f in (.88, .90, .92, .94)], 0) for i in range(NA)]); fine = (loc.mean(1) > .45 * pr.mean()) & (np.ptp(loc, 1) / np.maximum(loc.max(1), .02) < .34); loc[~fine] = pr; loc = np.array([np.median(np.roll(loc, 12 - i, 0)[:25], 0) for i in range(NA)])
        cut = np.ones(NA); steps = np.arange(1.0, .90, -.005)
        for i in range(NA):
            k = np.array([see(i, f) for f in steps]); ok = (k.mean(1) > .66 * loc[i].mean()) & (abs(k / np.maximum(k.mean(1), .02)[:, None] - loc[i] / loc[i].mean()).max(1) < .13); cut[i] = next((steps[j] for j in range(len(steps) - 1) if ok[j] and ok[j + 1]), np.nan)
        bad = np.isnan(cut); cut = np.interp(np.arange(NA), np.nonzero(~bad)[0], cut[~bad], period=NA) if (~bad).any() else np.ones(NA)
        E = E * cut; low_ = np.array([np.percentile(np.roll(E, 7 - i)[:15], 30) for i in range(NA)]); E = np.minimum(E, low_ + .006 * R); f = np.fft.rfft(E); f[31:] = 0; E = np.fft.irfft(f, NA); R = E.mean()
E = E * (max(A.bord, .99) if deep else A.bord); round_ = 1 - (E.max() - E.min()) / R
V[:, :2] -= c; at = lambda a, t: np.interp(np.mod(t, 2 * math.pi), np.r_[th, 2 * math.pi], np.r_[a, a[0]])
say(f'objet trouvé : rayon {R / size:.3f} du scan, bord à {ZR.mean() / R:.3f} R, rond à {round_:.2f}')

if A.comparer:                                # le scan d'origine, mis au même endroit et à la même taille que le résultat
    a_ = -math.radians(A.tourner); me.vertices.foreach_set('co', (V @ np.array([[math.cos(a_), math.sin(a_), 0], [-math.sin(a_), math.cos(a_), 0], [0, 0, 1]]) * A.diametre / 100 / max(np.ptp(E * np.cos(th)), 2 * E.mean() * 1.012)).ravel()); me.update(); bpy.ops.export_scene.gltf(filepath=BASE + '_brut.glb', export_format='GLB')

# ---------------------------------------------------------------- garder ce qui est au-dessus de l'assiette, jeter la table et le dessous scanné
UQ, UZ = ([0, .9, .95, .985, 1], [.10, .10, .25, .80, .99]) if deep else ([0, .57, .66, .82, .97, 1], [.14, .12, .16, .52, .80, .99])
rho = lambda P: np.hypot(P[:, 0], P[:, 1]) / at(E, np.arctan2(P[:, 1], P[:, 0]))
T = V[F]; C = T.mean(1); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; qc = rho(C); qv = rho(V)
bins = np.linspace(0, 1, 41); low = np.array([np.percentile([np.interp(b * E[i], rr, Z[i]) if b * E[i] >= rr[0] else top(c[0] + b * E[i] * math.cos(th[i]), c[1] + b * E[i] * math.sin(th[i])) for i in range(0, NA, 4)], 12) for b in bins])
low[-3:] = np.minimum(low[-3:], ZR.mean()); plate = np.minimum.accumulate(low[::-1])[::-1]; pz = np.interp(qc, bins, plate)
keep = (qv[F] < 1).any(1)
if A.sans_assiette: keep &= T[:, :, 2].max(1) > thr * .5
else: keep &= ~((C[:, 2] < pz - .035 * R) | ((N[:, 2] < np.where(qc > .8, .15, -.5)) & (C[:, 2] < pz + .012 * R)) | ((qc > .93) & (N[:, 2] < .2) & ((N[:, :2] * C[:, :2]).sum(1) > 0)) | ((qc > .985) & (N[:, 2] < .3)))
used = np.zeros(len(V), bool); used[F[keep]] = True; out = used & (qv > 1); t = np.arctan2(V[out, 1], V[out, 0]); e = at(E, t); V[out, 0] = e * np.cos(t); V[out, 1] = e * np.sin(t)
if not A.sans_assiette:
    V[out, 2] = at(ZR, t); qq = np.minimum(rho(V), 1); under = np.interp(qq, UQ, UZ) * ZR.mean() + .012 * R * (qq < .97); V[used, 2] = np.maximum(V[used, 2], under[used])
me.vertices.foreach_set('co', V.ravel()); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~keep)[0]], context='FACES')
bmesh.ops.dissolve_degenerate(bm, dist=1e-6 * size, edges=bm.edges); seen = set(); parts = []                    # les miettes qui flottent s'en vont
for f in bm.faces:
    if f in seen: continue
    q = [f]; seen.add(f); g = []
    while q:
        x = q.pop(); g.append(x)
        for ed in x.edges:
            for y in ed.link_faces:
                if y not in seen: seen.add(y); q.append(y)
    parts.append((sum(x.calc_area() for x in g), g))
parts.sort(key=lambda p: -p[0]); bmesh.ops.delete(bm, geom=[f for a, g in parts[1:] if a < .004 * parts[0][0] for f in g], context='FACES')
holes = []; done = set()                                                                                       # petits trous du scan (pas le tour de l'assiette)
for e0 in [e for e in bm.edges if e.is_boundary]:
    if e0 in done: continue
    loop = [e0]; done.add(e0); q = [e0]
    while q:
        for v in q.pop().verts:
            for e2 in v.link_edges:
                if e2.is_boundary and e2 not in done: done.add(e2); loop.append(e2); q.append(e2)
    if sum(e.calc_length() for e in loop) < .5 * R: holes += loop
if holes: bmesh.ops.holes_fill(bm, edges=holes, sides=60)
bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=[]); bm.to_mesh(me); bm.free()
if len(me.polygons) > A.triangles: d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = A.triangles / len(me.polygons); bpy.ops.object.modifier_apply(modifier='d')
if len(me.polygons) < 500: stop("il ne reste presque rien après la coupe. Essayez --sans-assiette ou --seuil 0.006")
say(f'gardé {len(me.polygons)} triangles sur {n0} ({time.time() - T0:.0f} s)')

# ---------------------------------------------------------------- les couleurs du scan, une version légère pour mesurer
OLD = me.uv_layers.active.name; old = me.uv_layers[OLD]; uv = np.empty(len(me.loops) * 2, 'f4'); old.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
px = (np.mod(uv, 1) * 1023).astype(int); V = coords(); col = np.zeros((len(V), 3)); cnt = np.bincount(li, minlength=len(V)); 
for k in range(3): col[:, k] = np.bincount(li, small[px[:, 1], px[:, 0], k], len(V)) / np.maximum(cnt, 1)
q = rho(V); a = np.arctan2(V[:, 1], V[:, 0]); lum = col.mean(1); sat = np.ptp(col, 1) / np.maximum(col.max(1), .02)
rim = (q > .86) & (q < .97) & (abs(V[:, 2] - at(ZR, a)) < .06 * R); ref = np.median(col[rim & (lum > np.percentile(lum[rim], 40))], 0) if rim.sum() > 50 else np.array([.8, .8, .8]); clear = float(np.percentile(lum, 97)); white = ref.min() / ref.max() > .72 and ref.mean() > .8 * clear and not A.sans_assiette          # une assiette beige ou grise garde sa couleur

say('couleur du bord de l\'assiette', ref.round(2).tolist(), 'clair', round(clear, 2), 'blanche' if white else 'colorée')

# ---------------------------------------------------------------- lisser l'assiette seulement, la nourriture garde tous ses détails
if not A.sans_assiette:
    ed = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); deg = np.maximum(np.bincount(ed.ravel(), minlength=len(V)), 1)
    cp = (sat < .34) & (lum > .25 * ref.mean()); is_plate = (abs(V[:, 2] - np.interp(q, bins, plate)) < .05 * R) & cp & (q < 1.001); kn = np.linspace(0, 1, 21)
    def basis(q, a): hat = np.maximum(0, 1 - abs(q[:, None] - kn) * 20); return np.concatenate([hat] + [hat[:, 6:] * f(a)[:, None] for f in (np.cos, np.sin, lambda x: np.cos(2 * x), lambda x: np.sin(2 * x))], 1)
    X = basis(q[is_plate], a[is_plate]); y = V[is_plate, 2]; wt = np.ones(len(y))
    for _ in range(6): G_ = X.T @ (X * wt[:, None]) + np.eye(X.shape[1]) * 1e-3 * len(y) / 100; h_ = np.linalg.solve(G_, X.T @ (wt * (y - np.interp(q[is_plate], bins, plate)))); e_ = y - np.interp(q[is_plate], bins, plate) - X @ h_; wt = 1 / (1 + (e_ / (.008 * R)) ** 2)
    fit = np.interp(q, bins, plate) + basis(np.minimum(q, 1), a) @ h_; w = (abs(V[:, 2] - fit) < .028 * R) & cp & (q < 1.001); w = w.astype(float) * (0 if deep else 1)                       # l'assiette suit sa propre courbe, sans bosses
    for _ in range(3): w = .5 * w + .5 * (np.bincount(ed[:, 0], w[ed[:, 1]], len(V)) + np.bincount(ed[:, 1], w[ed[:, 0]], len(V))) / deg
    V[:, 2] += .9 * np.clip(w, 0, 1) ** 1.5 * (fit - V[:, 2]); rimz = np.array([np.percentile(V[(abs((a - t + math.pi) % (2 * math.pi) - math.pi) < .1) & (q > .955) & (w > .3), 2], 70) if ((abs((a - t + math.pi) % (2 * math.pi) - math.pi) < .1) & (q > .955) & (w > .3)).sum() > 5 else np.nan for t in th])
    if (~np.isnan(rimz)).sum() > 90 and not deep: g_ = np.nonzero(~np.isnan(rimz))[0]; f = np.fft.rfft(np.interp(np.arange(NA), g_, rimz[g_], period=NA)); f[7:] = 0; ZR = np.fft.irfft(f, NA)
    k_ = np.clip((q - .985) / .012, 0, 1) if deep else np.clip((q - .95) / .045, 0, 1); near = V[:, 2] < at(ZR, a) + .07 * R; V[:, 2] += near * k_ * (at(ZR, a) - V[:, 2])
    under = np.interp(np.minimum(q, 1), UQ, UZ) * ZR.mean() + .012 * R * (q < .97); V[:, 2] = np.maximum(V[:, 2], under)
    me.vertices.foreach_set('co', V.ravel())

# ---------------------------------------------------------------- la lumière : une assiette blanche doit être blanche des deux côtés
gain = np.ones((len(V), 3)); u = V[:, :2] / R
if not A.sans_assiette:
    good = (abs(V[:, 2] - np.interp(q, bins, plate)) < .035 * R) & (abs(col / np.maximum(lum, .02)[:, None] - ref / ref.mean()).max(1) < .16) & (lum > .62 * ref.mean()) & (q < .97)
    B = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)
    if good.sum() > 400:
        X, Y = B(u[good, 0], u[good, 1]), np.log(np.maximum(col[good], .02)); wt = np.ones(len(X))
        for _ in range(8): K_ = np.linalg.lstsq(X * wt[:, None], Y * wt[:, None], rcond=None)[0]; e_ = (Y - X @ K_).mean(1); wt = np.where(e_ > 0, 1, np.exp(-(e_ / .06) ** 2)) + 1e-3          # les ombres ne comptent pas
        aim = np.log([.90, .885, .86]) if white else np.log(np.maximum(ref, .02)); gain = np.exp(aim - B(u[:, 0], u[:, 1]) @ K_); gain = np.clip(gain, .72, 1.7) if white else np.clip(gain.mean(1, keepdims=True), .85, 1.2) * np.ones(3)
nb = lambda x: (np.stack([np.bincount(ed[:, 0], x[ed[:, 1], k], len(V)) + np.bincount(ed[:, 1], x[ed[:, 0], k], len(V)) for k in range(x.shape[1])], 1)) / deg[:, None]
if A.sans_assiette: ed = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); deg = np.maximum(np.bincount(ed.ravel(), minlength=len(V)), 1)
me.update(); vn = np.empty(len(V) * 3); me.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3); lit = np.clip(col * gain, .01, 1); flat_ = (q > .35) & (q < .85) & (abs(V[:, 2] - np.interp(q, bins, plate)) < .03 * R) & (abs(col / np.maximum(lum, .02)[:, None] - ref / ref.mean()).max(1) < .2) if not A.sans_assiette else np.zeros(len(V), bool)
if not white and flat_.sum() > 200: b0 = col[flat_]; ref = np.median(b0[b0.mean(1) > np.percentile(b0.mean(1), 55)], 0); say('couleur du fond', ref.round(2).tolist())
aim = np.array([.93, .92, .90]) if white else (ref.mean() + (ref - ref.mean()) * .85) * min(1.25, .72 / ref.max())
chroma = lambda x: x / np.maximum(x.mean(-1, keepdims=True), .02)
def far_(x):                                  # écart à la couleur de l'assiette ; sur du blanc, une ombre chaude reste de l'assiette
    d = chroma(x) - chroma(aim)
    if not white: return abs(d).max(-1)
    t_ = np.clip((d[..., 0] - d[..., 2]) / 2, 0, None); d = d - t_[..., None] * np.array([1, 0, -1]); return np.maximum(abs(d).max(-1), 2 * d[..., 1]) + np.maximum(0, t_ - .12 - .12 * np.clip((x.mean(-1) / aim.mean() - .35) / .25, 0, 1))          # le jaune d'une sauce a trop de vert pour être une ombre
if A.sans_assiette: ison = np.zeros(len(V))
else:
    ison = ((abs(V[:, 2] - fit) < (.03 if deep else .018) * R) & (q < 1.001) & (far_(lit) < .24) & (vn[:, 2] > .55)) | ((q > (.86 if deep else .95)) & (V[:, 2] < at(ZR, a) + .03 * R) & (far_(lit) < .3)); ison = (ison & (lit.mean(1) > .16 * aim.mean())).astype(float)
    for _ in range(2): ison = .4 * ison + .6 * nb(ison[:, None])[:, 0]
food = (ison < .2) & (lit.mean(1) > .03); D = lambda n, u: np.stack([n[:, 0], n[:, 1], n[:, 0] * n[:, 2], n[:, 1] * n[:, 2], n[:, 0] ** 2 - n[:, 1] ** 2, n[:, 0] * n[:, 1], u[:, 0], u[:, 1]], 1)
if food.sum() > 500 and A.studio > 0:          # d'où vient la lumière du café ? on mesure, puis on l'enlève : le même gâteau doit être aussi clair des deux côtés
    X = D(vn[food], u[food]); mu_ = X.mean(0); X = np.c_[np.ones(len(X)), X - mu_]; Y = np.log(lit[food]); wt = np.ones(len(X))
    for _ in range(10): K_ = np.linalg.solve(X.T @ (X * wt[:, None]) + np.diag([0] + [.02 * len(X)] * 8), X.T @ (Y * wt[:, None])); e_ = (Y - X @ K_).mean(1); wt = 1 / (1 + (e_ / .35) ** 2)
    side = -(D(vn, u) - mu_) @ K_[1:]; m_ = side.mean(1, keepdims=True); side = np.clip(A.studio * m_, -.32, .55) + np.clip(.6 * A.studio * (side - m_), -.10, .10)
    for _ in range(12): side = .3 * side + .7 * nb(side)
    say('lumière du café', K_[1:3].mean(1).round(2).tolist()); gain = gain * np.exp(side * (1 - ison)[:, None])
fill = np.zeros((len(V), 4), 'f4')
if not A.sans_assiette and not white:          # sous la nourriture, Kiri n'a rien vu et a étiré la couleur de l'assiette : on y remet l'ombre de la nourriture juste au-dessus
    lk = col * gain; bad = (vn[:, 2] < .62) & (V[:, 2] > fit + .012 * R) & (V[:, 2] < fit + .21 * R) & (q < .84) & (abs(chroma(lk) - chroma(ref)).max(1) < .17) & (lk.mean(1) < 1.12 * ref.mean()); b_ = bad.astype(float)
    for _ in range(3): b_ = .4 * b_ + .6 * nb(b_[:, None])[:, 0]
    bad = b_ > .35; src = ~bad & (V[:, 2] > fit + .03 * R) & (b_ < .1) & (abs(chroma(lk) - chroma(ref)).max(1) > .2) & (lk.mean(1) < .55); fc = np.where(src[:, None], lk, 0); fw = src.astype(float)
    for _ in range(28): fc, fw = np.where(src[:, None], lk, nb(fc)), np.where(src, 1, nb(fw[:, None])[:, 0])
    hgt = np.clip((V[:, 2] - fit) / (.12 * R), 0, 1); fc = fc / np.maximum(fw, 1e-6)[:, None]; brun = np.median(lk[src & (lk.mean(1) < np.percentile(lk[src].mean(1), 45))], 0) if src.sum() > 50 else ref * .4; fc = (.35 * fc + .65 * brun * np.clip(fc.mean(1, keepdims=True) / brun.mean(), .7, 1.3)) * (.5 + .5 * hgt)[:, None]; w_ = (bad & (fw > 1e-5)).astype(float)
    for _ in range(2): w_ = .5 * w_ + .5 * nb(w_[:, None])[:, 0]
    lum2 = lum[:, None]
    for _ in range(4): lum2 = .4 * lum2 + .6 * nb(lum2)
    fill = np.c_[np.clip(fc, 0, 1) / np.maximum(lum2, .08), np.clip(w_ * 1.25, 0, 1)].astype('f4'); say('dessous refait :', int(bad.sum()), 'points'); ison = ison * (1 - fill[:, 3])
low3 = np.where(ison[:, None] > .5, col * gain, 0); lw = (ison > .5).astype(float)
for _ in range(5): low3, lw = .3 * low3 + .7 * nb(low3), .3 * lw + .7 * nb(lw[:, None])[:, 0]
low_l = np.where(lw > .02, low3.mean(1) / np.maximum(lw, .02), aim.mean()); aux = np.c_[ison * (1 if deep else .5) * np.where(q > .86, 1, .5 if deep else 1), low_l, np.zeros(len(V)), np.ones(len(V))].astype('f4')
gain = np.c_[gain, np.ones(len(V))].astype('f4')

# ---------------------------------------------------------------- la photo : on ne garde que les morceaux utiles, bien rangés
ob.data.materials.clear(); mt = bpy.data.materials.new('plat'); mt.use_nodes = True; ob.data.materials.append(mt); nt = mt.node_tree; nt.nodes.clear(); I = nt.nodes.new
o_, em, im, un = I('ShaderNodeOutputMaterial'), I('ShaderNodeEmission'), I('ShaderNodeTexImage'), I('ShaderNodeUVMap'); photo.colorspace_settings.name = 'Non-Color'; im.image = photo; un.uv_map = OLD; L = nt.links.new
L(un.outputs[0], im.inputs[0]); ga = me.color_attributes.new('gain', 'FLOAT_COLOR', 'POINT'); ga.data.foreach_set('color', gain.ravel()); at_, mu = I('ShaderNodeAttribute'), I('ShaderNodeVectorMath'); at_.attribute_name = 'gain'; mu.operation = 'MULTIPLY'; L(im.outputs[0], mu.inputs[0]); L(at_.outputs[1], mu.inputs[1]); fa = me.color_attributes.new('fill', 'FLOAT_COLOR', 'POINT'); fa.data.foreach_set('color', fill.ravel()); fn, fx = I('ShaderNodeAttribute'), I('ShaderNodeMix'); fn.attribute_name = 'fill'; fx.data_type = 'RGBA'; L(fn.outputs[3], fx.inputs[0]); L(mu.outputs[0], fx.inputs[6]); gy, gr = I('ShaderNodeVectorMath'), I('ShaderNodeVectorMath'); gy.operation = 'DOT_PRODUCT'; gy.inputs[1].default_value = (1 / 3,) * 3; gr.operation = 'SCALE'; L(im.outputs[0], gy.inputs[0]); L(fn.outputs[1], gr.inputs[0]); L(gy.outputs[1], gr.inputs['Scale']); L(gr.outputs[0], fx.inputs[7]); L(fx.outputs[2], em.inputs[0]); L(em.outputs[0], o_.inputs[0]); me.uv_layers.new(name='net', do_init=True); me.uv_layers.active = me.uv_layers['net']; me.uv_layers['net'].active_render = True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); pk = dict(rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=.0012, shape_method='AABB'); hv = bpy.ops.uv.pack_islands.get_rna_type().properties.keys(); bpy.ops.uv.pack_islands(**{x: y for x, y in pk.items() if x in hv}); bpy.ops.object.mode_set(mode='OBJECT')
n_ = A.texture; tex = bpy.data.images.new('plat', n_, n_, float_buffer=True); tex.colorspace_settings.name = 'Non-Color'; tn = I('ShaderNodeTexImage'); tn.image = tex; nt.nodes.active = tn; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
sc.view_settings.view_transform = 'Standard'; sc.render.bake.margin = 6; bpy.ops.object.bake(type='EMIT', use_clear=True); X = np.empty(n_ * n_ * 4, 'f4'); tex.pixels.foreach_get(X); X = X.reshape(n_, n_, 4); rgb = X[:, :, :3].copy()
xa = me.color_attributes.new('aux', 'FLOAT_COLOR', 'POINT'); xa.data.foreach_set('color', aux.ravel()); xn, ao, cb, sp = I('ShaderNodeAttribute'), I('ShaderNodeAmbientOcclusion'), I('ShaderNodeCombineColor'), I('ShaderNodeSeparateColor'); xn.attribute_name = 'aux'; ao.samples = 24; ao.inputs['Distance'].default_value = .30 * R; ao.only_local = True
L(xn.outputs[0], sp.inputs[0]); L(sp.outputs[0], cb.inputs[0]); L(sp.outputs[1], cb.inputs[1]); L(ao.outputs[1], cb.inputs[2]); L(cb.outputs[0], em.inputs[0]); bpy.ops.object.bake(type='EMIT', use_clear=True); Q_ = np.empty(n_ * n_ * 4, 'f4'); tex.pixels.foreach_get(Q_); Q_ = Q_.reshape(n_, n_, 4)
if not A.sans_assiette:                        # la porcelaine : on efface les ombres dures du café, on garde les miettes, la sauce et le relief, puis une ombre douce sous la nourriture
    st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); y = rgb.mean(-1); d_ = far_(rgb); fl = st(Q_[:, :, 0], .55, .8); w_ = st(np.minimum(Q_[:, :, 0] * 2, 1), .25, .7) * (1 - st(d_, .17, .30)) * (st(y / aim.mean(), .20, .36) * (1 - fl) + st(y / np.maximum(Q_[:, :, 1], .05), .42, .66) * fl)          # au pied d'un bord relevé, l'ombre est noire mais c'est encore l'assiette
    occ = Q_[:, :, 2]; occ = np.clip(occ / max(np.percentile(occ[Q_[:, :, 0] > .45], 90) if (Q_[:, :, 0] > .45).any() else 1, .3), 0, 1); soft = 1 - .62 * (1 - occ) ** 1.15; warm = np.stack([soft ** .94, soft, soft ** 1.05], -1)
    rel = np.clip(y / np.maximum(Q_[:, :, 1], .05), .94, 1.05)[:, :, None]; rgb = rgb * (1 - w_[:, :, None]) + aim * rel * warm * w_[:, :, None]
def better(p):
    p = p * (1 if white else np.clip(.86 / clear, 1, 1.25)) * A.lumiere; p = np.where(p > .8, .8 + .2 * np.tanh((p - .8) / .2 * .8), p); p = np.clip(p, 0, 1); p = p + .10 * (p * p * (3 - 2 * p) - p)          # le blanc ne brûle pas
    y = p.mean(-1, keepdims=True); return np.clip(y + (p - y) * A.couleurs, 0, 1)
blur = rgb.copy()
for ax in (0, 1): blur = (np.roll(blur, 2, ax) + np.roll(blur, 1, ax) * 2 + blur * 3 + np.roll(blur, -1, ax) * 2 + np.roll(blur, -2, ax)) / 9
X[:, :, :3] = better(np.clip(rgb + np.clip(.7 * (rgb - blur), -.08, .08), 0, 1)); X[:, :, 3] = 1; fin = bpy.data.images.new('photo', n_, n_); fin.pixels.foreach_set(X.ravel()); fin.pack(); tex = fin; [me.color_attributes.remove(me.color_attributes[x]) for x in ('gain', 'fill', 'aux')]; me.uv_layers.remove(me.uv_layers[OLD])
def surface(m, img):
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o, b, i = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeBsdfPrincipled'), nt.nodes.new('ShaderNodeTexImage'); i.image = img; b.inputs['Roughness'].default_value = 1; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level' if 'Specular IOR Level' in b.inputs else 'Specular'].default_value = 0          # les vrais reflets sont déjà dans la photo
    nt.links.new(i.outputs[0], b.inputs['Base Color']); nt.links.new(b.outputs[0], o.inputs[0]); m.use_backface_culling = False
surface(mt, tex)

# ---------------------------------------------------------------- un dessous neuf, de la couleur du bord
ring = np.tile(aim, (128, 1)) if white or deep else np.array([np.median(col[rim & (abs((a - t + math.pi) % (2 * math.pi) - math.pi) < .12)], 0) if (rim & (abs((a - t + math.pi) % (2 * math.pi) - math.pi) < .12)).sum() > 8 else ref for t in np.linspace(0, 2 * math.pi, 128, False)])
if A.sans_assiette: b_ = (q > .8); ring = np.array([np.median(col[b_ & (V[:, 2] < .4 * ZR.mean())] if (b_ & (V[:, 2] < .4 * ZR.mean())).sum() > 50 else col[b_], 0)] * 128)
f = np.fft.rfft(ring, axis=0); f[4:] = 0; ring = better(np.fft.irfft(f, 128, axis=0)); shade = np.linspace(.80, 1, 32)[:, None, None]; bi = np.ones((32, 128, 4), 'f4'); bi[:, :, :3] = np.clip(ring[None] * shade, 0, 1); im2 = bpy.data.images.new('dessous', 128, 32); im2.pixels.foreach_set(bi.ravel()); im2.pack()
zr = ZR if not A.sans_assiette else np.full(NA, max(thr, .03 * R)); prof = [(0, lambda z: 0 * z + max(plate[0] - .03 * R, .145 * ZR.mean())), (.3, lambda z: 0 * z + max(np.interp(.3, bins, plate) - .03 * R, .145 * ZR.mean())), (.6, lambda z: 0 * z + max(np.interp(.6, bins, plate) - .03 * R, .145 * ZR.mean())), (.88, lambda z: np.minimum(z, np.interp(.88, bins, plate)) - .03 * R), (.95, lambda z: np.minimum(z, np.interp(.95, bins, plate)) - .02 * R), (.985, lambda z: z - .005 * R), (1.0, lambda z: z + .001 * R), (1.012, lambda z: z - .008 * R), (1.010, lambda z: z - .022 * R), (.97, lambda z: z - .045 * R), (.82, lambda z: .52 * z), (.66, lambda z: .16 * z), (.63, lambda z: 0 * z), (.59, lambda z: 0 * z), (.57, lambda z: .12 * z), (0, lambda z: 0 * z + .13 * ZR.mean())]
if A.sans_assiette: prof = [(.98, lambda z: z), (1.0, lambda z: .8 * z), (1.0, lambda z: .15 * z), (.99, lambda z: 0 * z), (0, lambda z: 0 * z)]
if deep: prof = prof[:4] + [(.95, lambda z: .30 * z), (.985, lambda z: .34 * z), (1.0, lambda z: z + .001 * R), (1.007, lambda z: z - .006 * R), (1.008, lambda z: z - .02 * R), (1.0, lambda z: .5 * z), (.985, lambda z: .22 * z), (.955, lambda z: .06 * z), (.92, lambda z: 0 * z), (.88, lambda z: 0 * z), (.86, lambda z: .05 * z), (0, lambda z: 0 * z + .05 * ZR.mean())]
K = 180; ti = np.arange(K + 1) * 2 * math.pi / K; vs = []; fs = []; us = []
for j, (s, fz) in enumerate(prof): z = np.maximum(fz(at(zr, ti)), 0); vs += np.c_[s * at(E, ti) * np.cos(ti), s * at(E, ti) * np.sin(ti), z].tolist(); us += [(i / K, .98 - .96 * j / (len(prof) - 1)) for i in range(K + 1)]
for j in range(len(prof) - 1):
    for i in range(K): p = j * (K + 1) + i; fs.append((p, p + K + 1, p + K + 2) if not prof[j][0] else (p, p + K + 1, p + K + 2, p + 1) if prof[j + 1][0] else (p, p + K + 1, p + 1))
sm = bpy.data.meshes.new('dessous'); sm.from_pydata(vs, [], fs); ul = sm.uv_layers.new(name='net'); ul.data.foreach_set('uv', np.array([us[l.vertex_index] for l in sm.loops], 'f4').ravel()); b2 = bmesh.new(); b2.from_mesh(sm); bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=1e-5 * R); b2.to_mesh(sm); b2.free(); so = bpy.data.objects.new('dessous', sm); sc.collection.objects.link(so); m2 = bpy.data.materials.new('dessous'); surface(m2, im2); sm.materials.append(m2)

# ---------------------------------------------------------------- vraie taille, posé à zéro, le beau côté devant
bpy.ops.object.select_all(action='DESELECT'); so.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.join(); me = ob.data; me.name = ob.name = 'plat'; V = coords(); wide = max(np.ptp(E * np.cos(th)), 2 * E.mean() * 1.012)
k = A.diametre / 100 / wide; a_ = -math.radians(A.tourner); V[:, 2] -= V[:, 2].min(); V = V @ np.array([[math.cos(a_), math.sin(a_), 0], [-math.sin(a_), math.cos(a_), 0], [0, 0, 1]]) * k; me.vertices.foreach_set('co', V.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update()
for o in list(bpy.data.objects):
    if o is not ob: bpy.data.objects.remove(o)
want = dict(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True, export_animations=False, export_image_format='JPEG', export_jpeg_quality=90, export_image_quality=90, export_materials='EXPORT'); os.makedirs(os.path.dirname(OUT), exist_ok=True)
have = bpy.ops.export_scene.gltf.get_rna_type().properties.keys(); bpy.ops.export_scene.gltf(**{x: y for x, y in want.items() if x in have or x == 'filepath'})
mo = os.path.getsize(OUT) / 1048576; h = float(np.ptp(V[:, 2]) * 100)
if mo > 10: notes.append('Fichier de plus de 10 Mo : essayez --texture 2048 ou --triangles 40000.')
if not A.sans_assiette and round_ < .8: notes.append("Le contour n'est pas rond : normal si l'assiette a cette forme, sinon essayez un autre --seuil.")
if not A.sans_assiette and not white: notes.append("Assiette de couleur : sa vraie couleur est gardée. Vérifiez qu'elle ressemble à la vraie.")

# ---------------------------------------------------------------- planche de contrôle : le modèle final relu depuis le fichier, sur fond gris-bleu
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=OUT); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .75
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.6; sun.data.angle = .5; sun.rotation_euler = (.7, .3, .5); sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70
Q = 460; sc.render.resolution_x = sc.render.resolution_y = Q; sc.render.film_transparent = True; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.render.image_settings.file_format = 'PNG'; tiles = []; far = max(A.diametre, h * 1.3) / 100 * 2.2; mid = Vector((0, 0, h / 250))
for az, el in ((0, 28), (90, 28), (180, 28), (270, 28), (0, 88), (30, 4), (0, -40)):
    x, y = math.radians(az), math.radians(el); d = Vector((math.sin(x) * math.cos(y), -math.cos(x) * math.cos(y), math.sin(y))); cam.location = mid + d * far; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = BASE + '_v.png'; bpy.ops.render.render(write_still=True)
    r = bpy.data.images.load(BASE + '_v.png'); p = np.empty(Q * Q * 4, 'f4'); r.pixels.foreach_get(p); bpy.data.images.remove(r); p = p.reshape(Q, Q, 4); tiles.append(p[:, :, :3] * p[:, :, 3:] + np.array([.40, .47, .56]) * (1 - p[:, :, 3:]))
os.remove(BASE + '_v.png'); tiles.append(np.full((Q, Q, 3), (.40, .47, .56))); sheet = np.ones((2 * Q, 4 * Q, 4), 'f4')
for i, p in enumerate(tiles): y, x = 1 - i // 4, i % 4; sheet[y * Q:(y + 1) * Q, x * Q:(x + 1) * Q, :3] = p
im = bpy.data.images.new('planche', 4 * Q, 2 * Q); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = BASE + '.png'; im.file_format = 'PNG'; im.save()
if A.comparer:
    rows = []
    for src in (OUT, BASE + '_brut.glb'):
        for o in list(bpy.data.objects):
            if o.type not in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
        bpy.ops.import_scene.gltf(filepath=src); row = []
        for m in bpy.data.materials:            # la photo seule, sans lumière ajoutée
            t = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'), None) if m.node_tree else None; o = next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'), None) if t else None
            if o: e = m.node_tree.nodes.new('ShaderNodeEmission'); m.node_tree.links.new(t.outputs[0], e.inputs[0]); m.node_tree.links.new(e.outputs[0], o.inputs[0])
        for az in (0, 90, 180, 270):
            x, y = math.radians(az), math.radians(24); d = Vector((math.sin(x) * math.cos(y), -math.cos(x) * math.cos(y), math.sin(y))); cam.location = mid + d * far * .72; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = BASE + '_v.png'; bpy.ops.render.render(write_still=True)
            r = bpy.data.images.load(BASE + '_v.png'); p = np.empty(Q * Q * 4, 'f4'); r.pixels.foreach_get(p); bpy.data.images.remove(r); p = p.reshape(Q, Q, 4); row.append(p[:, :, :3] * p[:, :, 3:] + np.array([.40, .47, .56]) * (1 - p[:, :, 3:]))
        rows.append(np.concatenate(row, 1))
    os.remove(BASE + '_v.png'); os.remove(BASE + '_brut.glb'); two = np.ones((2 * Q, 4 * Q, 4), 'f4'); two[:, :, :3] = np.concatenate(rows, 0); im = bpy.data.images.new('compare', 4 * Q, 2 * Q); im.pixels.foreach_set(two.ravel()); im.filepath_raw = BASE + '_compare.png'; im.file_format = 'PNG'; im.save()
info = dict(largeur_cm=round(float(np.ptp(V[:, 0]) * 100), 1), profondeur_cm=round(float(np.ptp(V[:, 1]) * 100), 1), hauteur_cm=round(h, 1), triangles=len(me.polygons), Mo=round(mo, 2), assiette_blanche=bool(white), remarques=notes, secondes=round(time.time() - T0)); json.dump(info, open(BASE + '.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); say(json.dumps(info, ensure_ascii=False))
