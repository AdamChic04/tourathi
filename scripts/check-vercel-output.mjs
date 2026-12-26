// Validate the actual Flutter artifact Vercel will serve. No network or secrets.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(process.argv[2] ?? 'build/web');
const config = JSON.parse(fs.readFileSync('vercel.json', 'utf8'));
assert.equal(config.outputDirectory, 'build/web');
assert.equal(config.routes[0]?.handle, 'filesystem', 'static files must take precedence');

function read(relative) {
  const file = path.join(root, relative);
  assert.ok(fs.existsSync(file) && fs.statSync(file).isFile(), `Missing ${relative}`);
  const bytes = fs.readFileSync(file);
  assert.ok(bytes.length > 0, `Empty ${relative}`);
  return bytes;
}

const index = read('index.html').toString('utf8');
assert.match(index, /<base href="\/"\s*>/);
assert.match(index, /flutter_bootstrap\.js/);
for (const file of [
  'flutter_bootstrap.js', 'main.dart.js', 'manifest.json',
  'assets/AssetManifest.bin', 'assets/FontManifest.json',
  'assets/assets/ar_demo/page.html',
]) read(file);

const bundled = read('assets/assets/ar_demo/sites.json');
assert.ok(bundled.equals(fs.readFileSync('assets/ar_demo/sites.json')),
  'The deployed simulation catalog is stale');
const sites = JSON.parse(bundled.toString('utf8'));
assert.ok(Array.isArray(sites) && sites.length > 0, 'No simulations bundled');
const ids = new Set();
for (const site of sites) {
  assert.match(site.id, /^[a-z0-9-]+$/);
  assert.ok(!ids.has(site.id), `Duplicate simulation ${site.id}`);
  ids.add(site.id);
  read(`assets/assets/ar_demo/${site.id}.webp`);
  read(`assets/assets/ar_demo/${site.id}-card.webp`);
  read(`assets/assets/ar/${site.id}/model.glb`);
}

// Exercise the intended Vercel routing order locally. Existing files are
// served by the filesystem phase before these fallback rules are considered.
function route(urlPath) {
  const file = urlPath === '/' ? 'index.html' : urlPath.slice(1);
  const candidate = path.join(root, file);
  if (fs.existsSync(candidate) && fs.statSync(candidate).isFile()) return 'file';
  for (const rule of config.routes.slice(1)) {
    if (rule.src && new RegExp(`^(?:${rule.src})$`, 'i').test(urlPath)) {
      return rule.status ?? rule.dest;
    }
  }
  return 404;
}
assert.equal(route('/'), 'file');
assert.equal(route('/main.dart.js'), 'file');
assert.equal(route('/assets/assets/ar_demo/sites.json'), 'file');
assert.equal(route('/place/petra-treasury'), '/index.html');
assert.equal(route('/ar-simulation/petra-treasury'), '/index.html');
assert.equal(route('/assets/missing.webp'), 404);
assert.equal(route('/canvaskit/missing.wasm'), 404);
assert.equal(route('/missing.js'), 404);
console.log(`Vercel artifact verified: ${ids.size} simulations, static files and SPA fallbacks.`);
