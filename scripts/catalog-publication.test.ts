import assert from 'node:assert/strict';
import { mkdtemp, readFile, readdir, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test, type TestContext } from 'node:test';
import { shape, sha256 } from './catalog-bundle.ts';
import { checkPublication, preparePublication } from './catalog-publication.ts';
import { parseWireJson } from './wire-json.ts';

async function setup(context: TestContext) {
  const root = await mkdtemp(join(tmpdir(), 'relavium-publication-'));
  context.after(() => rm(root, { recursive: true, force: true }));
  const fixture = new URL('../test/fixtures/signed-v1/', import.meta.url);
  const exchange = await readFile(new URL('offline.json', fixture));
  const pins = shape(parseWireJson(await readFile(new URL('roots.json', fixture)), 65_536), ['channel', 'publicRoots']);
  const publicRoots: unknown = pins.publicRoots;
  assert.ok(Array.isArray(publicRoots) && publicRoots.every((item: unknown): item is string => typeof item === 'string'));
  const policy = { channel: 'staging' as const, publicRoots, clientVersion: '1.0.0', now: Date.parse('2026-12-06T12:00:00Z') };
  return { exchange, policy, root };
}

test('stages immutable artifacts before separate keys and manifest pointers', async (context) => {
  const { exchange, policy, root } = await setup(context);
  const first = await preparePublication(exchange, policy, root);
  const second = await preparePublication(exchange, policy, root);
  assert.notEqual(first.directory, second.directory);
  assert.deepEqual(first.receipt, second.receipt);
  assert.deepEqual(first.receipt.steps.map((step) => [step.directory, step.cachePolicy]), [
    ['immutable', 'immutable'], ['keys-pointer', 'revalidate'], ['manifest-pointer', 'revalidate'],
  ]);
  const files = first.receipt.steps.flatMap((step) => step.assets.map((asset) => asset.path));
  assert.match(files[0] ?? '', /^v1\/objects\/[a-f0-9]{64}\.json$/u);
  assert.deepEqual(files.slice(1), [
    'v1/staging/keys/1.json',
    'v1/snapshots/staging/1/1/manifest.json',
    'v1/staging/keys/latest.json',
    'v1/staging/manifest.json',
  ]);
  for (const step of first.receipt.steps) {
    for (const asset of step.assets) {
      const bytes = await readFile(join(first.directory, step.directory, asset.path));
      assert.equal(bytes.length, asset.bytes);
      assert.equal(sha256(bytes), asset.sha256);
    }
  }
  const digestFor = (path: string) => {
    const asset = first.receipt.steps.flatMap((step) => step.assets).find((entry) => entry.path === path);
    assert.ok(asset);
    return asset.sha256;
  };
  assert.equal(digestFor('v1/staging/keys/1.json'), digestFor('v1/staging/keys/latest.json'));
  assert.equal(digestFor('v1/snapshots/staging/1/1/manifest.json'), digestFor('v1/staging/manifest.json'));
  assert.deepEqual(await checkPublication(exchange, policy, first.directory), first.receipt);
});

test('refuses unverified exchanges before allocating a candidate directory', async (context) => {
  const { exchange, policy, root } = await setup(context);
  await assert.rejects(preparePublication(exchange, { ...policy, channel: 'stable' }, root), /channel mismatch/u);
  await assert.rejects(preparePublication(exchange, { ...policy, clientVersion: '0.0.1' }, root), /Client upgrade required/u);
  assert.deepEqual(await readdir(root), []);
});

test('detects divergent pointers and a changed receipt before publication', async (context) => {
  const { exchange, policy, root } = await setup(context);
  const { directory } = await preparePublication(exchange, policy, root);
  const pointer = join(directory, 'manifest-pointer/v1/staging/manifest.json');
  const original = await readFile(pointer);
  const different = Buffer.from(original);
  different[0] = 10;
  await writeFile(pointer, different);
  await assert.rejects(checkPublication(exchange, policy, directory), /manifest-pointer\/v1\/staging\/manifest\.json/u);
  await writeFile(pointer, original);
  await writeFile(join(directory, 'release.json'), '{}');
  await assert.rejects(checkPublication(exchange, policy, directory), /release\.json/u);
});

test('rejects a linked candidate asset', { skip: process.platform === 'win32' }, async (context) => {
  const { exchange, policy, root } = await setup(context);
  const { directory } = await preparePublication(exchange, policy, root);
  const pointer = join(directory, 'keys-pointer/v1/staging/keys/latest.json');
  await rm(pointer);
  await symlink(join(directory, 'immutable/v1/staging/keys/1.json'), pointer);
  await assert.rejects(checkPublication(exchange, policy, directory), /keys-pointer\/v1\/staging\/keys\/latest\.json/u);
});
