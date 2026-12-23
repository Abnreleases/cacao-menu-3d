/* Runs at every publication: takes the models in produits-3d, checks them, numbers them and hands them to the team page (site/equipe).
   A bad file never stops the site: it is listed on the team page with the reason. */
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, copyFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = process.argv[2] || join(dirname(fileURLToPath(import.meta.url)), '..'), DIR = 'produits-3d', OUT = join(ROOT, 'site/equipe'), MB = 1048576, HEAVY = 10;
const OTHER = /\.(gltf|obj|fbx|stl|ply|usdz|usd|zip|rar|7z)$/i;
const git = (cwd, ...a) => execFileSync('git', ['-c', 'core.quotepath=off', ...a], { cwd, encoding: 'utf8', maxBuffer: 64 * MB, stdio: ['ignore', 'pipe', 'pipe'] });

/* who added what, and when. The publishing machine only has the last few commits, so it fetches the history (without the files). */
function history() {
  const { VERCEL_GIT_REPO_OWNER: o, VERCEL_GIT_REPO_SLUG: r, VERCEL_GIT_COMMIT_SHA: sha, VERCEL } = process.env;
  let cwd = ROOT, at = 'HEAD';
  if (VERCEL) { cwd = join(mkdtempSync(join(tmpdir(), 'h-')), 'h.git'); git(ROOT, 'clone', '-q', '--bare', '--filter=blob:none', `https://github.com/${o || 'Abnreleases'}/${r || 'cacao-menu-3d'}.git`, cwd); at = sha || 'HEAD'; }
  const seen = new Map(); let who, when;
  for (const l of git(cwd, 'log', '--reverse', '--no-renames', '--name-status', '--format=>%an%x09%aI', at, '--', DIR).split('\n')) {
    if (l[0] === '>') { [who, when] = l.slice(1).split('\t'); continue; }
    const [s, f] = l.split('\t'); if (!f || !(/\.glb$/i.test(f) || OTHER.test(f))) continue;
    const e = seen.get(f) || { n: seen.size + 1 }; seen.set(f, s === 'D' ? e : { ...e, who, when });   /* a number is kept for good, even when the file is removed */
  }
  return seen;
}

function check(file) {
  const b = readFileSync(file), r = {};
  if (b.subarray(0, 40).toString().startsWith('version https://git-lfs')) return { bad: 'Fichier vide : il a été envoyé avec Git LFS. Renvoyez-le sans LFS.' };
  if (b.length < 20 || b.toString('latin1', 0, 4) !== 'glTF') return { bad: "Ce fichier n'est pas un vrai GLB. Exportez-le à nouveau." };
  if (b.readUInt32LE(4) !== 2 || b.readUInt32LE(8) > b.length) return { bad: 'Fichier incomplet. Exportez-le et envoyez-le à nouveau.' };
  try {
    const g = JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12)));
    r.tris = Math.round((g.meshes || []).flatMap(m => m.primitives).reduce((s, p) => s + (g.accessors[p.indices ?? p.attributes.POSITION]?.count || 0) / 3, 0));
    if (!r.tris) return { bad: 'Aucune forme 3D dans ce fichier.' };
    if (!(g.images || []).length) r.warn = 'Pas de photo sur le modèle : les couleurs manquent peut-être.';
  } catch { return { bad: 'Fichier abîmé. Exportez-le à nouveau.' }; }
  if (b.length > HEAVY * MB) r.warn = `Fichier lourd : essayez de rester sous ${HEAVY} Mo.`;
  r.id = createHash('sha256').update(b).digest('hex').slice(0, 10); return r;
}

let H = new Map(); try { H = history(); } catch (e) { console.warn('No history, numbering by name:', String(e.stderr || e.message).trim()); }
const files = existsSync(join(ROOT, DIR)) ? readdirSync(join(ROOT, DIR), { recursive: true, withFileTypes: true }).filter(d => d.isFile()).map(d => join(d.parentPath, d.name)).sort() : [];
rmSync(join(OUT, 'm'), { recursive: true, force: true }); mkdirSync(join(OUT, 'm'), { recursive: true });
let next = Math.max(0, ...[...H.values()].map(e => e.n)); const list = [];
for (const p of files) {
  const f = p.slice(join(ROOT, DIR).length + 1).replaceAll('\\', '/'), glb = /\.glb$/i.test(f); if (!glb && !OTHER.test(f)) continue;
  const h = H.get(`${DIR}/${f}`) || { n: ++next }, c = glb ? check(p) : { bad: `Il faut un fichier .glb, pas .${f.split('.').pop().toLowerCase()}.` };
  if (c.id) copyFileSync(p, join(OUT, 'm', c.id + '.glb'));
  list.push({ n: h.n, file: f, who: h.who || '', when: h.when || '', size: statSync(p).size, ...c });
}
list.sort((a, b) => a.n - b.n);
writeFileSync(join(OUT, 'list.json'), JSON.stringify(list));
console.log(`Team page: ${list.length} model(s), ${list.filter(x => x.bad).length} with a problem.`); for (const x of list) console.log(` ${x.n}. ${x.file} ${(x.size / MB).toFixed(1)} MB ${x.bad || x.warn || 'ok'}`);
