import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, readdir, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, relative, sep } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { gunzipSync } from 'node:zlib';
import { sha256, shape } from './catalog-bundle.ts';

test('builds only the fixture site and preserves immutable bytes across pointer deployments', async (t) => {
  const root = await mkdtemp(join(tmpdir(), 'relavium-pages-test-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const script = fileURLToPath(new URL('./build-pages-fixture.ts', import.meta.url));
  function build(phase: string): string {
    const stdout = execFileSync(process.execPath, ['--experimental-strip-types', script, root, phase], { encoding: 'utf8' });
    const result = shape(JSON.parse(stdout), ['site', 'phase']);
    assert.equal(result.phase, phase);
    assert.ok(typeof result.site === 'string');
    return result.site;
  }
  const immutable = build('immutable');
  const keys = build('keys-pointer');
  const manifest = build('manifest-pointer');
  const paths = async (site: string) => {
    const entries = await readdir(site, { recursive: true, withFileTypes: true });
    assert.ok(entries.every((entry) => entry.isFile() || entry.isDirectory()));
    return entries.filter((entry) => entry.isFile())
      .map((entry) => relative(site, join(entry.parentPath, entry.name)).split(sep).join('/')).sort();
  };
  const files = await paths(immutable);
  const prefix = 'fixture/v1/';
  const bundle = files.find((path) => path.startsWith(prefix + 'objects/'));
  assert.ok(bundle);
  assert.equal(bundle, prefix + 'objects/' + sha256(await readFile(join(immutable, bundle))) + '.json');
  const snapshot = prefix + 'snapshots/staging/1/1/manifest.json';
  const keySet = prefix + 'staging/keys/1.json';
  const keysPointer = prefix + 'staging/keys/latest.json';
  const manifestPointer = prefix + 'staging/manifest.json';
  assert.deepEqual(files, [
    '.nojekyll', 'fixture/probe.json.gz', bundle, snapshot, keySet, 'index.html',
  ].sort());
  assert.deepEqual(await paths(keys), [...files, keysPointer].sort());
  assert.deepEqual(await paths(manifest), [...files, keysPointer, manifestPointer].sort());
  for (const path of files.filter((name) => name !== 'index.html')) {
    const before = await readFile(join(immutable, path));
    assert.deepEqual(await readFile(join(keys, path)), before);
    assert.deepEqual(await readFile(join(manifest, path)), before);
  }
  assert.deepEqual(await readFile(join(keys, keysPointer)), await readFile(join(keys, keySet)));
  assert.deepEqual(await readFile(join(manifest, manifestPointer)), await readFile(join(manifest, snapshot)));
  assert.equal(gunzipSync(await readFile(join(manifest, 'fixture/probe.json.gz'))).toString(),
    '{"fixture":"relavium-catalog-pages"}\n');
  assert.match(await readFile(join(manifest, 'index.html'), 'utf8'), /synthetic model data/u);
});
