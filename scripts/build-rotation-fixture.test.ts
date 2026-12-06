import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, relative, sep } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { MAX_ENVELOPE_BYTES, digest, positive, shape } from './catalog-bundle.ts';
import { decodeEnvelope, KEY_SET_TYPE, MANIFEST_TYPE } from './catalog-signatures.ts';
import { verifyOffline } from './verify-offline.ts';
import { parseWireJson } from './wire-json.ts';

const v1 = 'v1/staging';
const keyPointer = v1 + '/keys/latest.json';
const manifestPointer = v1 + '/manifest.json';

async function servedJson(site: string, asset: string): Promise<unknown> {
  return JSON.parse(await readFile(join(site, asset), 'utf8'));
}

async function pins(fixture: string): Promise<string[]> {
  const roots = shape(JSON.parse(await readFile(new URL(fixture + '/roots.json', import.meta.url), 'utf8')),
    ['channel', 'publicRoots']).publicRoots;
  assert.ok(Array.isArray(roots) && roots.every((root: unknown): root is string => typeof root === 'string'));
  return roots;
}

async function assets(site: string, keySite = site): Promise<{ exchange: Buffer; objectPath: string }> {
  const manifest = await servedJson(site, manifestPointer);
  const body = decodeEnvelope(manifest, MANIFEST_TYPE).bytes;
  const description = shape(shape(parseWireJson(body, MAX_ENVELOPE_BYTES), [
    'schemaVersion', 'channel', 'epoch', 'sequence', 'keySetVersion', 'issuedAt',
    'expiresAt', 'minClientVersion', 'bundle', 'revocations',
  ]).bundle, ['sha256', 'bytes', 'expandedBytes', 'compression', 'payloadSchemaVersion']);
  const objectPath = 'v1/objects/' + digest(description.sha256) + '.json' +
    (description.compression === 'gzip' ? '.gz' : '');
  const object = await readFile(join(site, objectPath));

  const latest = await servedJson(keySite, keyPointer);
  const keyBody = decodeEnvelope(latest, KEY_SET_TYPE).bytes;
  const keyVersion = positive(shape(parseWireJson(keyBody, MAX_ENVELOPE_BYTES), [
    'schemaVersion', 'channel', 'keySetVersion', 'previousKeySetSha256', 'epoch', 'minSequence',
    'maxSequenceJump', 'issuedAt', 'expiresAt', 'publishers',
  ]).keySetVersion, 2);
  const keySets = await Promise.all(Array.from({ length: keyVersion }, (_, index) =>
    servedJson(keySite, v1 + '/keys/' + (index + 1) + '.json')));
  assert.deepEqual(keySets.at(-1), latest);
  return { exchange: Buffer.from(JSON.stringify({
    schemaVersion: 1, manifest, keySets, bundle: object.toString('base64'),
  })), objectPath };
}

test('retains both immutable generations through rotation, recovery and rollback refusal', async (t) => {
  const scratch = await mkdtemp(join(tmpdir(), 'catalog-rotation-test-'));
  t.after(() => rm(scratch, { recursive: true, force: true }));
  const script = fileURLToPath(new URL('./build-rotation-fixture.ts', import.meta.url));
  function build(phase: string): string {
    const output = execFileSync(process.execPath, ['--experimental-strip-types', script, scratch, phase], {
      encoding: 'utf8',
    });
    const entry = shape(JSON.parse(output), ['site', 'phase', 'manifest', 'keys']);
    assert.equal(entry.phase, phase);
    assert.ok(typeof entry.site === 'string');
    return entry.site;
  }

  const first = build('baseline');
  const immutable = build('immutable');
  const keys = build('keys-pointer');
  const latest = build('manifest-pointer');
  const roots = await pins('../test/fixtures/signed-rotation-v1');
  const policy = { channel: 'staging' as const, publicRoots: roots, clientVersion: '0.2.0',
    now: Date.parse('2026-12-06T12:00:00Z') };
  const before = await assets(first);
  const initial = verifyOffline(before.exchange, policy);
  assert.equal(initial.sequence, 1);
  assert.equal(initial.keySetVersion, 1);
  assert.deepEqual(verifyOffline((await assets(immutable)).exchange, policy), initial);

  const mixed = await assets(keys);
  const advancedKeys = verifyOffline(mixed.exchange, { ...policy, known: initial });
  assert.equal(advancedKeys.sequence, 1);
  assert.equal(advancedKeys.keySetVersion, 2);

  const after = await assets(latest);
  const advanced = verifyOffline(after.exchange, { ...policy, known: advancedKeys });
  assert.equal(advanced.sequence, 2);
  assert.equal(advanced.keySetVersion, 2);
  assert.match(after.objectPath, /\.json\.gz$/u);

  const originalFiles = [before.objectPath, 'v1/snapshots/staging/1/1/manifest.json', v1 + '/keys/1.json'];
  const newFiles = [after.objectPath, 'v1/snapshots/staging/1/2/manifest.json', v1 + '/keys/2.json'];
  for (const [site, manifest, keyVersion] of [[first, 1, 1], [immutable, 1, 1], [keys, 1, 2], [latest, 2, 2]] as const) {
    const entries = await readdir(site, { recursive: true, withFileTypes: true });
    assert.ok(entries.every((entry) => entry.isDirectory() || entry.isFile()));
    const files = entries.filter((entry) => entry.isFile())
      .map((entry) => relative(site, join(entry.parentPath, entry.name)).split(sep).join('/'));
    const published = site === first ? originalFiles : [...originalFiles, ...newFiles];
    assert.deepEqual(files.sort(), ['index.html', keyPointer, manifestPointer, ...published].sort());
    for (const file of published) {
      const baseline = originalFiles.includes(file) ? first : immutable;
      assert.deepEqual(await readFile(join(site, file)), await readFile(join(baseline, file)));
    }
    assert.deepEqual(await readFile(join(site, keyPointer)), await readFile(join(site, v1, 'keys', keyVersion + '.json')));
    assert.deepEqual(await readFile(join(site, manifestPointer)),
      await readFile(join(site, 'v1/snapshots/staging/1', String(manifest), 'manifest.json')));
  }

  const priorFixture = '../test/fixtures/signed-v1';
  const unrelatedRoots = await pins(priorFixture);
  const unrelatedExchange = await readFile(new URL(priorFixture + '/offline.json', import.meta.url));
  assert.throws(() => verifyOffline(unrelatedExchange, policy), /Signature threshold not met/u);
  assert.throws(() => verifyOffline(after.exchange, { ...policy, publicRoots: unrelatedRoots }), /Signature threshold not met/u);

  const staleKeys = await assets(latest, first);
  assert.throws(() => verifyOffline(staleKeys.exchange, policy), /Signature threshold not met|Unknown manifest key set/u);
  assert.throws(() => verifyOffline(staleKeys.exchange, { ...policy, known: advancedKeys }), /Key set rollback or conflict/u);
  assert.throws(() => verifyOffline(mixed.exchange, { ...policy, known: advanced }), /Sequence rollback/u);

  await rm(join(latest, after.objectPath));
  await assert.rejects(assets(latest), { code: 'ENOENT' });
  assert.deepEqual(verifyOffline((await assets(first)).exchange, policy), initial);
  await writeFile(join(latest, after.objectPath), await readFile(join(immutable, after.objectPath)), { flag: 'wx' });
  assert.deepEqual(verifyOffline((await assets(latest)).exchange, { ...policy, known: advancedKeys }), advanced);
});
