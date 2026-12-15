import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { createHash, generateKeyPairSync, sign, type KeyObject } from 'node:crypto';
import { mkdtemp, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { gunzipSync } from 'node:zlib';
import { MAX_ENVELOPE_BYTES, buildBundle, shape, type BundleDescriptor, type Channel } from './catalog-bundle.ts';
import { checkPublication, preparePublication } from './catalog-publication.ts';
import { fixtureContract } from './catalog-contract-test-fixture.ts';
import { loadRuntimeContract } from './runtime-contract.ts';
import { verifyOffline, type VerificationPolicy } from './verify-offline.ts';
import { CatalogWireError, parseWireJson } from './wire-json.ts';

const NOW = Date.parse('2026-12-06T12:00:00Z');
const KEY_TYPE = 'application/vnd.relavium.catalog.keys.v1+json';
const MANIFEST_TYPE = 'application/vnd.relavium.catalog.manifest.v1+json';
const roots = Array.from({ length: 3 }, () => generateKeyPairSync('ed25519'));
const publisher = generateKeyPairSync('ed25519');
const replacement = generateKeyPairSync('ed25519');

function hash(bytes: Uint8Array): string {
  return createHash('sha256').update(bytes).digest('hex');
}

function encodedKey(key: KeyObject): string {
  const encoded = key.export({ format: 'jwk' }).x;
  assert.ok(encoded);
  return encoded;
}

function envelope(type: string, contents: string, keys: readonly KeyObject[]) {
  const payload = Buffer.from(contents);
  const signingBytes = Buffer.concat([
    Buffer.from(['DSSEv1', String(Buffer.byteLength(type)), type, String(payload.byteLength), ''].join(' ')),
    payload,
  ]);
  return {
    payloadType: type,
    payload: payload.toString('base64url'),
    signatures: keys.map((key) => ({ sig: sign(null, signingBytes, key).toString('base64url') })),
  };
}

const rootPrivateKeys = roots.slice(0, 2).map((root) => root.privateKey);
const policy: VerificationPolicy = {
  channel: 'staging',
  publicRoots: roots.map((root) => encodedKey(root.publicKey)),
  clientVersion: '0.2.0',
  now: NOW,
};

function keySet(
  options: {
    keySetVersion?: number;
    previousKeySetSha256?: string;
    channel?: Channel;
    epoch?: number;
    minSequence?: number;
    keys?: readonly KeyObject[];
    publishers?: ReturnType<typeof publisherRecord>[];
  } = {},
) {
  return envelope(KEY_TYPE, JSON.stringify({
    schemaVersion: 1,
    channel: options.channel ?? 'staging',
    keySetVersion: options.keySetVersion ?? 1,
    previousKeySetSha256: options.previousKeySetSha256 ?? null,
    epoch: options.epoch ?? 1,
    minSequence: options.minSequence ?? 1,
    maxSequenceJump: 4096,
    issuedAt: '2026-12-05T00:00:00Z',
    expiresAt: '2027-02-01T00:00:00Z',
    publishers: options.publishers ?? [publisherRecord(publisher.publicKey, 'active')],
  }), options.keys ?? rootPrivateKeys);
}

function publisherRecord(publicKey: KeyObject, status: 'active' | 'revoked') {
  const encoded = encodedKey(publicKey);
  return {
    id: hash(Buffer.from(encoded, 'base64url')),
    publicKey: encoded,
    validFrom: '2026-12-05T00:00:00Z',
    validUntil: '2027-02-01T00:00:00Z',
    status,
  };
}

function fixture(
  options: {
    sequence?: number;
    epoch?: number;
    keySetVersion?: number;
    manifestSequence?: number;
    minClientVersion?: string;
    manifestExpires?: string;
    keys?: readonly ReturnType<typeof keySet>[];
    signer?: KeyObject;
    modify?: (descriptor: BundleDescriptor) => BundleDescriptor;
    compression?: 'none' | 'gzip';
    providerDefinition?: object;
    revocations?: readonly object[];
  } = {},
) {
  const sequence = options.sequence ?? 1;
  const epoch = options.epoch ?? 1;
  const payload = {
    schemaVersion: 1,
    channel: 'staging',
    epoch,
    sequence,
    providers: [options.providerDefinition ?? { id: 'example-ai', name: 'Örnek AI' }],
    prices: [],
    evidence: [],
    changes: [],
  };
  const result = buildBundle(Buffer.from(JSON.stringify(payload)), options.compression ?? 'gzip');
  const manifest = envelope(MANIFEST_TYPE, JSON.stringify({
    schemaVersion: 1,
    channel: result.identity.channel,
    epoch,
    sequence: options.manifestSequence ?? sequence,
    keySetVersion: options.keySetVersion ?? 1,
    issuedAt: '2026-12-06T00:00:00Z',
    expiresAt: options.manifestExpires ?? '2027-01-01T00:00:00Z',
    minClientVersion: options.minClientVersion ?? '0.2.0',
    bundle: options.modify?.(result.descriptor) ?? result.descriptor,
    revocations: options.revocations ?? [],
  }), [options.signer ?? publisher.privateKey]);

  return {
    schemaVersion: 1,
    manifest,
    keySets: options.keys ?? [keySet()],
    bundle: result.bytes.toString('base64'),
  };
}

function bytes(data: unknown): Buffer {
  return Buffer.from(JSON.stringify(data));
}

function refusal(action: () => unknown, reason: string): void {
  assert.throws(action, (error: unknown) => error instanceof CatalogWireError && error.message === reason);
}

test('authenticates DSSE bytes and verifies gzip and identity exchange bundles', () => {
  for (const compression of ['gzip', 'none'] as const) {
    const data = fixture({ compression });
    const result = verifyOffline(bytes(data), policy);
    assert.equal(result.channel, 'staging');
    assert.equal(result.sequence, 1);
    assert.equal(result.manifestSha256, hash(Buffer.from(data.manifest.payload, 'base64url')));
  }
});

const contractDirectory = process.env.CATALOG_RUNTIME_CONTRACT_DIR;
const contractDigest = process.env.CATALOG_RUNTIME_CONTRACT_SHA256;

test('signed publisher exchange agrees with the independently pinned runtime contract', {
  skip: contractDirectory === undefined && contractDigest === undefined ? 'Runtime contract artifact was not supplied.' : false,
}, async () => {
  assert.ok(contractDirectory && contractDigest, 'Supply both the artifact directory and its approved digest.');
  const contract = await loadRuntimeContract(contractDirectory, contractDigest);
  const approved = { ...policy, contract };
  const fixtureDirectory = new URL('../test/fixtures/signed-runtime-v1/', import.meta.url);
  const pinnedRoots = JSON.parse(await readFile(new URL('roots.json', fixtureDirectory), 'utf8')).publicRoots;
  const signedFixture = await readFile(new URL('offline.json', fixtureDirectory));
  assert.equal(verifyOffline(signedFixture, { ...approved, publicRoots: pinnedRoots }).manifestSha256,
    '3ed719646e8bb5fdc9d5a7b9d1735af12ea966be64a4763fa6329d9006ebcd4a');
  const providerDefinition = {
    schema_version: 1,
    id: 'example-ai',
    name: 'Example AI',
    protocol: 'openai-chat',
    base_url: 'https://inference.example.test/v1',
    auth: { mode: 'bearer' },
    models: [{ id: 'demo-v1', limits: { context_tokens: 8192, max_output_tokens: 1024 } }],
  };
  const withdrawal = { kind: 'model', id: 'example-ai/default/demo-v1', reason: 'security' };
  assert.equal(verifyOffline(bytes(fixture({ providerDefinition, revocations: [withdrawal] })), approved).sequence, 1);
  refusal(
    () => verifyOffline(bytes(fixture({ providerDefinition, revocations: [withdrawal, withdrawal] })), approved),
    'Invalid or duplicate catalog revocation',
  );
  refusal(
    () => verifyOffline(bytes(fixture({ providerDefinition, revocations: [{ ...withdrawal, id: 'example-ai/default' }] })), approved),
    'Invalid or duplicate catalog revocation',
  );
  refusal(() => verifyOffline(bytes(fixture()), approved), 'Catalog records failed runtime contract validation');
});

test('source key order and whitespace do not change the bundle bytes', () => {
  const forward = '{"schemaVersion":1,"channel":"stable","epoch":1,"sequence":1,"providers":[{"id":"p","name":"P"}],"prices":[],"evidence":[],"changes":[]}';
  const reverse = '{\n"changes":[],"evidence":[],"prices":[],"providers":[{"name":"P","id":"p"}],"sequence":1,"epoch":1,"channel":"stable","schemaVersion":1}';
  assert.deepEqual(buildBundle(Buffer.from(forward), 'gzip'), buildBundle(Buffer.from(reverse), 'gzip'));
});

test('gzip transfers carry the canonical JSON and publish the digest of the compressed bytes', async () => {
  const source = await readFile(new URL('../test/fixtures/signed-v1/source.json', import.meta.url));
  const gzip = buildBundle(source, 'gzip');
  const header = gzip.bytes.subarray(0, 10);
  assert.equal(header.subarray(0, 8).toString('hex'), '1f8b080000000000');
  assert.equal(header[9], 255);
  const json = buildBundle(source, 'none').bytes;
  assert.deepEqual(gunzipSync(gzip.bytes), json);
  assert.equal(gzip.descriptor.expandedBytes, json.length);
  assert.equal(gzip.descriptor.sha256, hash(gzip.bytes));
});

test('the pinned Linux gzip producer matches the transfer golden', {
  skip: process.env.CATALOG_CHECK_GZIP_REFERENCE !== '1',
}, async () => {
  assert.equal(process.platform, 'linux');
  assert.equal(process.arch, 'x64');
  assert.equal(process.version, 'v22.23.5');
  const source = await readFile(new URL('../test/fixtures/signed-v1/source.json', import.meta.url));
  const gzip = buildBundle(source, 'gzip');
  assert.equal(gzip.descriptor.sha256, '8c7b3240ecdfe31a4f1793efc4240cdc88b463665d9c903e6afd7675042a7e91');
});

test('build and signed verification require exact integer counter tokens', () => {
  const numericText = '{"schemaVersion":1,"channel":"staging","epoch":1,"sequence":1.0000000000000001,"providers":[],"prices":[],"evidence":[],"changes":[]}';
  refusal(() => buildBundle(Buffer.from(numericText), 'none'), 'Invalid wire integer');
  const data = fixture();
  const manifestText = Buffer.from(data.manifest.payload, 'base64url').toString('utf8');
  const manifest = envelope(MANIFEST_TYPE, manifestText.replace('"sequence":1', '"sequence":1.0000000000000001'), [publisher.privateKey]);
  refusal(() => verifyOffline(bytes({ ...data, manifest }), policy), 'Invalid wire integer');
});

test('offline constituent ceilings use the exact envelope byte spans', () => {
  const data = fixture();
  const exchange = bytes(data).toString('utf8');
  const manifest = JSON.stringify(data.manifest);
  const firstKeySet = JSON.stringify(data.keySets[0]);
  for (const constituent of [manifest, firstKeySet]) {
    const padding = ' '.repeat(MAX_ENVELOPE_BYTES - Buffer.byteLength(constituent));
    const atLimit = constituent.replace('{', '{' + padding);
    assert.equal(verifyOffline(Buffer.from(exchange.replace(constituent, atLimit)), policy).sequence, 1);
    const aboveLimit = atLimit.replace('{', '{ ');
    refusal(() => verifyOffline(Buffer.from(exchange.replace(constituent, aboveLimit)), policy), 'Embedded JSON value too large');
  }
});

test('offline scanning rejects overlong lists and unexpected fields before decoding', () => {
  const data = fixture();
  const firstKeySet = data.keySets[0];
  assert.ok(firstKeySet);
  const keySets = [...Array<typeof firstKeySet>(32).fill(firstKeySet), null];
  refusal(() => verifyOffline(bytes({ ...data, keySets }), policy), 'Invalid JSON record list length');
  const signature = data.manifest.signatures[0];
  assert.ok(signature);
  const signatures = [...Array<typeof signature>(8).fill(signature), null];
  refusal(() => verifyOffline(bytes({ ...data, manifest: { ...data.manifest, signatures } }), policy), 'Invalid JSON record list length');
  refusal(() => verifyOffline(Buffer.from('{"bundle":['), policy), 'Unexpected JSON value type');
  refusal(() => verifyOffline(Buffer.from('{"extra":['), policy), 'Unexpected JSON object fields');
});

test('bundle scanning enforces combined model and evidence budgets', () => {
  const empty = { schemaVersion: 1, channel: 'staging', epoch: 1, sequence: 1,
    providers: [], prices: [], evidence: [], changes: [] };
  const fullModels = Array<object>(25_000).fill({});
  const fullFacts = Array<object>(100_000).fill({});
  refusal(() => buildBundle(bytes({ ...empty, providers: [{ models: fullModels }, { models: [{}] }] }), 'none'),
    'Combined JSON record list limit exceeded');
  refusal(() => buildBundle(bytes({ ...empty, prices: fullFacts, evidence: [{}] }), 'none'),
    'Combined JSON record list limit exceeded');
});

test('rejects aliased object keys, excessive depth and invalid UTF-8', () => {
  refusal(() => parseWireJson(Buffer.from('{"name":1,"\\u006eame":2}'), 1000), 'Duplicate JSON key');
  refusal(() => parseWireJson(Buffer.from('['.repeat(33) + ']'.repeat(33)), 1000), 'JSON nested too deeply');
  refusal(() => parseWireJson(Uint8Array.of(0xc3, 0x28), 1000), 'Invalid JSON encoding');
});

test('rejects duplicated roots and signatures that count as only one signer', () => {
  const signer = roots[0];
  assert.ok(signer);
  const repeated = fixture({ keys: [keySet({ keys: [signer.privateKey, signer.privateKey] })] });
  refusal(() => verifyOffline(bytes(repeated), policy), 'Signature threshold not met');
  refusal(() => verifyOffline(bytes(fixture()), { ...policy, publicRoots: Array<string>(3).fill(encodedKey(signer.publicKey)) }), 'Root pins must be distinct');
});

test('rejects a catalog feed signer reusing a pinned offline root', () => {
  const root = roots[0];
  assert.ok(root);
  const data = fixture({
    signer: root.privateKey,
    keys: [keySet({ publishers: [publisherRecord(root.publicKey, 'active')] })],
  });
  refusal(() => verifyOffline(bytes(data), policy), 'Publisher must differ from pinned roots');
});

test('rejects wrong channels, payload types and tampered data', () => {
  const data = fixture();
  refusal(() => verifyOffline(bytes(data), { ...policy, channel: 'stable' }), 'Key set schema or channel mismatch');
  refusal(() => verifyOffline(bytes({ ...data, manifest: { ...data.manifest, payloadType: KEY_TYPE } }), policy), 'Unexpected signed payload type');
  const transfer = Buffer.from(data.bundle, 'base64');
  assert.ok(transfer.length > 0);
  transfer.writeUInt8(transfer.readUInt8(0) ^ 1, 0);
  refusal(() => verifyOffline(bytes({ ...data, bundle: transfer.toString('base64') }), policy), 'Bundle transfer integrity failure');
  const changed = Buffer.from(data.manifest.payload, 'base64url');
  changed.writeUInt8(changed.readUInt8(0) ^ 1, 0);
  refusal(() => verifyOffline(bytes({ ...data, manifest: { ...data.manifest, payload: changed.toString('base64') } }), policy), 'Signature threshold not met');
});

test('rejects incompatible clients, expiry and mismatching signed identities', () => {
  refusal(() => verifyOffline(bytes(fixture()), { ...policy, clientVersion: '0.2.0-rc.1' }), 'Client upgrade required');
  refusal(() => verifyOffline(bytes(fixture({ manifestExpires: '2026-12-06T12:00:00Z' })), policy), 'Manifest outside its validity interval');
  refusal(() => verifyOffline(bytes(fixture({ manifestSequence: 2 })), policy), 'Bundle generation mismatch');
  refusal(() => verifyOffline(bytes(fixture({ modify: (value) => ({ ...value, expandedBytes: 3 }) })), policy), 'Bundle decompression failed');
});

test('enforces sequence rollback, equivocation and jump limits against an admitted watermark', () => {
  const admitted = bytes(fixture({ sequence: 2 }));
  const known = verifyOffline(admitted, policy);
  const guarded = { ...policy, known };
  assert.deepEqual(verifyOffline(admitted, guarded), known);
  refusal(() => verifyOffline(bytes(fixture()), guarded), 'Sequence rollback');
  refusal(() => verifyOffline(bytes(fixture({ sequence: 2, compression: 'none' })), guarded), 'Manifest conflict');
  refusal(() => verifyOffline(bytes(fixture({ sequence: 4100 })), guarded), 'Sequence jump exceeds its limit');
});

test('root-authorized rotation retains an earlier watermark and blocks a revoked signer', () => {
  const first = keySet();
  const initial = fixture({ sequence: 10, keys: [first] });
  const known = verifyOffline(bytes(initial), policy);
  const rotated = keySet({
    keySetVersion: 2,
    previousKeySetSha256: known.keySetSha256,
    epoch: 2,
    publishers: [publisherRecord(publisher.publicKey, 'revoked'), publisherRecord(replacement.publicKey, 'active')],
  });
  const updated = fixture({ epoch: 2, keySetVersion: 2, keys: [first, rotated], signer: replacement.privateKey });
  const guarded = { ...policy, known };
  assert.equal(verifyOffline(bytes(updated), guarded).epoch, 2);
  refusal(() => verifyOffline(bytes(fixture({ keys: [first, rotated] })), guarded), 'Signature threshold not met');
  const newer = verifyOffline(bytes(updated), guarded);
  refusal(() => verifyOffline(bytes(initial), { ...policy, known: newer }), 'Key set rollback or conflict');
});

test('prepares exact gzip bytes and every immutable key set after rotation', async (context) => {
  const root = await mkdtemp(join(tmpdir(), 'catalog-rotation-test-'));
  context.after(() => rm(root, { recursive: true, force: true }));
  const first = keySet();
  const known = verifyOffline(bytes(fixture({ keys: [first] })), policy);
  const rotated = keySet({
    keySetVersion: 2,
    previousKeySetSha256: known.keySetSha256,
    epoch: 2,
    publishers: [publisherRecord(publisher.publicKey, 'revoked'), publisherRecord(replacement.publicKey, 'active')],
  });
  const next = fixture({ epoch: 2, keySetVersion: 2, keys: [first, rotated], signer: replacement.privateKey, compression: 'gzip' });
  const guarded = { ...policy, known };
  const input = bytes(next);
  const { directory, receipt } = await preparePublication(input, guarded, root);
  const immutable = receipt.steps[0]?.assets;
  assert.ok(immutable);
  const bundle = immutable[0];
  assert.ok(bundle);
  assert.equal(bundle.contentType, 'application/gzip');
  assert.equal(bundle.path, 'v1/objects/' + hash(Buffer.from(next.bundle, 'base64')) + '.json.gz');
  assert.deepEqual(await readFile(join(directory, 'immutable', bundle.path)), Buffer.from(next.bundle, 'base64'));
  assert.deepEqual(immutable.slice(1).map((asset) => asset.path), [
    'v1/staging/keys/1.json', 'v1/staging/keys/2.json', 'v1/snapshots/staging/2/1/manifest.json',
  ]);
  assert.deepEqual(await readFile(join(directory, 'keys-pointer/v1/staging/keys/latest.json')),
    await readFile(join(directory, 'immutable/v1/staging/keys/2.json')));
  assert.equal((await checkPublication(input, guarded, directory)).generation.keySetVersion, 2);
});

test('a rotation preserves previously published immutable envelope bytes', async (context) => {
  const root = await mkdtemp(join(tmpdir(), 'catalog-key-history-'));
  context.after(() => rm(root, { recursive: true, force: true }));
  const first = keySet();
  const baseline = await preparePublication(bytes(fixture({ keys: [first] })), policy, root);
  const rotated = keySet({ keySetVersion: 2, previousKeySetSha256: baseline.receipt.generation.keySetSha256 });
  const original = bytes(fixture({ sequence: 2, keySetVersion: 2, keys: [first, rotated] }));
  const rewrapped = bytes(fixture({ sequence: 2, keySetVersion: 2, keys: [
    { ...first, signatures: [...first.signatures].reverse() }, rotated,
  ] }));
  assert.deepEqual(verifyOffline(rewrapped, policy), verifyOffline(original, policy));
  await assert.rejects(preparePublication(rewrapped, policy, root, baseline.directory), /Previous immutable asset.*\/1\.json/u);
  assert.equal((await readdir(root)).length, 1);
  const updated = await preparePublication(original, policy, root, baseline.directory);
  assert.equal((await checkPublication(original, policy, updated.directory, baseline.directory)).generation.keySetVersion, 2);
});

test('CLI accepts cumulative progress with a confirmed candidate and detects a missing asset', async (context) => {
  const root = await mkdtemp(join(tmpdir(), 'catalog-publication-cli-'));
  context.after(() => rm(root, { recursive: true, force: true }));
  const keys = [keySet()];
  const previous = join(root, 'previous.json');
  const input = join(root, 'input.json');
  const pins = join(root, 'pins.json');
  await writeFile(previous, bytes(fixture({ sequence: 4096, keys })));
  await writeFile(input, bytes(fixture({ sequence: 4097, keys })));
  await writeFile(pins, bytes({ channel: policy.channel, publicRoots: policy.publicRoots }));

  const cli = fileURLToPath(new URL('catalog-artifacts.ts', import.meta.url));
  const contract = await fixtureContract(join(root, 'contract'));
  const fixedClock = 'data:text/javascript,' + encodeURIComponent(`Date.now = () => ${NOW}`);
  const run = promisify(execFile);
  function invoke(command: string, file: string, output: string, baseline?: string) {
    const flags = baseline === undefined ? [] : ['--against', baseline];
    return run(process.execPath, [
      '--experimental-strip-types', '--import', fixedClock, cli, command, file, pins, policy.clientVersion, output, ...flags, ...contract,
    ], { timeout: 10_000 });
  }
  function candidate(stdout: string): string {
    const result = shape(parseWireJson(Buffer.from(stdout), MAX_ENVELOPE_BYTES), ['directory', 'receipt']);
    assert.ok(typeof result.directory === 'string');
    return result.directory;
  }
  const baseline = candidate((await invoke('prepare', previous, root)).stdout);
  await assert.rejects(invoke('prepare', input, root), /Sequence jump exceeds its limit/u);
  const next = candidate((await invoke('prepare', input, root, baseline)).stdout);
  assert.equal((await invoke('check-publication', input, next, baseline)).stdout,
    await readFile(join(next, 'release.json'), 'utf8'));
  await assert.rejects(invoke('prepare', previous, root, next), /Sequence rollback/u);

  const immutableObjects = join(next, 'immutable/v1/objects');
  const [filename] = await readdir(immutableObjects);
  assert.ok(filename);
  await rm(join(immutableObjects, filename));
  await assert.rejects(invoke('check-publication', input, next, baseline), (error: unknown) => {
    return error instanceof Error && 'stdout' in error && error.stdout === '' &&
      'stderr' in error && typeof error.stderr === 'string' && error.stderr.includes('immutable/v1/objects/');
  });
});

test('verifies the fixed independently signed exchange', async () => {
  const path = new URL('../test/fixtures/signed-v1/', import.meta.url);
  const pinBytes = await readFile(new URL('roots.json', path));
  const pins = shape(parseWireJson(pinBytes, 65_536), ['channel', 'publicRoots']);
  const roots: unknown = pins.publicRoots;
  assert.ok(Array.isArray(roots) && roots.every((item: unknown): item is string => typeof item === 'string'));
  const verified = verifyOffline(await readFile(new URL('offline.json', path)), { ...policy, publicRoots: roots });
  assert.equal(verified.sequence, 1);
  assert.equal(verified.epoch, 1);
  assert.equal(verified.keySetVersion, 1);
});

test('reproduces each stable receipt with the signed bytes, reviewed roots and client contract', {
  skip: contractDirectory === undefined && contractDigest === undefined ? 'Runtime contract artifact was not supplied.' : false,
}, async (context) => {
  assert.ok(contractDirectory && contractDigest);
  const contract = await loadRuntimeContract(contractDirectory, contractDigest);
  const release = new URL('../releases/stable/', import.meta.url);
  assert.equal(hash(await readFile(new URL('roots.json', release))),
    '27110b9883aa21e14c994968a65812b97ca9503e6be5cf15190c854f06258f8d');
  const { readPolicy } = await import('./catalog-policy.ts');
  const stable = await readPolicy(fileURLToPath(new URL('roots.json', release)), '0.1.1', contract);
  const historical = { ...stable, now: Date.parse('2026-12-16T00:00:00Z') };
  const root = await mkdtemp(join(tmpdir(), 'catalog-stable-'));
  context.after(() => rm(root, { recursive: true, force: true }));
  let previous: string | undefined;
  for (const [directory, digest] of [
    ['1-1', '91c47dabc06301056e1e334ac5928060febeff40af8f390f1e14b402ff6b8f3b'],
    ['1-2', '57d609a0bc28db7822d106b6eace30f0b0b58e6d19d30ee29d523e12951d83a8'],
    ['1-3', 'b1c26cfdbccdbbc6c9da0a58c418bbfce2e1241ececc54d39bc357a0a7616f6f'],
    ['1-4', 'f1b996f3379c125d90ee71d90777d305475aec1bbf7e53e099b1579de0c26c9b'],
  ] as const) {
    const exchange = await readFile(new URL(directory + '/offline.json', release));
    const identity = verifyOffline(exchange, historical);
    assert.equal(identity.channel, 'stable');
    assert.equal(identity.manifestSha256, digest);
    const candidate = await preparePublication(exchange, historical, root, previous);
    assert.deepEqual(await checkPublication(exchange, historical, candidate.directory, previous),
      JSON.parse(await readFile(new URL(directory + '/release.json', release), 'utf8')));
    const expiry = Date.parse(directory === '1-4' ? '2027-01-14T23:36:00Z' : '2027-01-14T17:36:00Z');
    assert.deepEqual(verifyOffline(exchange, { ...historical, now: expiry - 1 }), identity);
    refusal(() => verifyOffline(exchange, { ...historical, now: expiry }),
      'Manifest outside its validity interval');
    previous = candidate.directory;
  }
});
