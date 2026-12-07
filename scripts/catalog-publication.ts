import { lstat, mkdir, mkdtemp, rm } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { MAX_ENVELOPE_BYTES, channel, digest, encodeCatalogJson, jsonRecords, object, positive, sha256, shape } from './catalog-bundle.ts';
import { boundedRead, writeArtifact } from './catalog-files.ts';
import { decodeEnvelope, ENVELOPE_RULES, MANIFEST_TYPE } from './catalog-signatures.ts';
import { MAX_KEY_SETS, readVerifiedExchange, type VerificationPolicy, type Watermark } from './verify-offline.ts';
import { CatalogWireError, integerMembers, parseWireJson, wireCheck } from './wire-json.ts';

type Phase = 'immutable' | 'keys-pointer' | 'manifest-pointer';
type ContentType = 'application/json' | 'application/gzip';

interface Asset {
  readonly path: string;
  readonly contentType: ContentType;
  readonly bytes: Buffer;
}

interface Step {
  readonly directory: Phase;
  readonly assets: readonly Asset[];
}

interface Receipt {
  readonly schemaVersion: 1;
  readonly generation: Watermark;
  readonly contractSha256?: string;
  readonly steps: readonly {
    readonly directory: Phase;
    readonly cachePolicy: 'immutable' | 'revalidate';
    readonly assets: readonly {
      readonly path: string;
      readonly sha256: string;
      readonly bytes: number;
      readonly contentType: ContentType;
    }[];
  }[];
}

async function candidateRoot(directory: string): Promise<string> {
  const root = resolve(directory);
  const metadata = await lstat(root).catch(() => undefined);
  wireCheck(metadata?.isDirectory(), 'The candidate path must be a directory');
  return root;
}

async function readCandidateFile(root: string, path: string, limit: number): Promise<Buffer> {
  let parent = root;
  for (const part of path.split('/').slice(0, -1)) {
    parent = join(parent, part);
    wireCheck((await lstat(parent)).isDirectory(), 'A candidate path must use ordinary directories');
  }
  const file = join(root, path);
  const metadata = await lstat(file);
  wireCheck(metadata.isFile(), 'A candidate asset must be a regular file');
  return boundedRead(file, limit, metadata);
}

async function checkAsset(root: string, path: string, expected: Buffer, diagnostic: string): Promise<void> {
  let actual: Buffer;
  try {
    actual = await readCandidateFile(root, path, expected.length);
  } catch (cause) {
    throw new CatalogWireError(diagnostic, { cause });
  }
  wireCheck(expected.equals(actual), diagnostic);
}

async function readBaseline(directory: string): Promise<{ root: string; generation: Watermark }> {
  const root = await candidateRoot(directory);
  const data = await readCandidateFile(root, 'release.json', MAX_ENVELOPE_BYTES);
  const receipt = shape(parseWireJson(data, MAX_ENVELOPE_BYTES, {
    members: {
      ...integerMembers('schemaVersion'),
      generation: { members: integerMembers('epoch', 'sequence', 'keySetVersion') },
    },
  }), ['schemaVersion', 'generation', 'steps'], ['contractSha256']);
  wireCheck(receipt.schemaVersion === 1 && Array.isArray(receipt.steps), 'Invalid previous publication receipt');
  if (receipt.contractSha256 !== undefined) digest(receipt.contractSha256);
  const identity = shape(receipt.generation, ['channel', 'epoch', 'sequence', 'manifestSha256', 'keySetVersion', 'keySetSha256']);
  return {
    root,
    generation: {
      channel: channel(identity.channel),
      epoch: positive(identity.epoch),
      sequence: positive(identity.sequence),
      manifestSha256: digest(identity.manifestSha256),
      keySetVersion: positive(identity.keySetVersion, MAX_KEY_SETS),
      keySetSha256: digest(identity.keySetSha256),
    },
  };
}

function sameGeneration(left: Watermark, right: Watermark): boolean {
  return left.channel === right.channel && left.epoch === right.epoch && left.sequence === right.sequence &&
    left.manifestSha256 === right.manifestSha256 && left.keySetVersion === right.keySetVersion &&
    left.keySetSha256 === right.keySetSha256;
}

function manifestWithdrawalScopes(envelope: unknown, expected: string): ReadonlySet<string> {
  const { bytes } = decodeEnvelope(envelope, MANIFEST_TYPE);
  wireCheck(sha256(bytes) === expected, 'Previous manifest payload differs from the accepted release record');
  const row = object(parseWireJson(bytes, MAX_ENVELOPE_BYTES));
  const withdrawals = jsonRecords(row.revocations, 25_000);
  return new Set(withdrawals.map(({ kind, id }) => JSON.stringify([kind, id])));
}

async function planPublication(
  input: Uint8Array,
  policy: VerificationPolicy,
  previousDirectory?: string,
): Promise<{ steps: readonly Step[]; receipt: Receipt }> {
  const baseline = previousDirectory === undefined ? undefined : await readBaseline(previousDirectory);
  wireCheck(baseline === undefined || policy.known === undefined || sameGeneration(policy.known, baseline.generation),
    'Conflicting previous publication state');
  const admittedPolicy = baseline === undefined ? policy : { ...policy, known: baseline.generation };
  const { identity, manifest, keySets, descriptor, transfer } = readVerifiedExchange(input, admittedPolicy);
  const { channel, epoch, sequence } = identity;
  const publicKeysPath = `v1/${channel}/keys`;
  const keyAssets = keySets.map(({ version, envelope }): Asset => ({
    path: `${publicKeysPath}/${version}.json`,
    contentType: 'application/json',
    bytes: encodeCatalogJson(envelope),
  }));
  const latestKeys = keyAssets.at(-1);
  wireCheck(latestKeys !== undefined, 'Missing verified key set');
  const manifestBytes = encodeCatalogJson(manifest);
  const compressed = descriptor.compression === 'gzip';
  const snapshot: Asset = {
    path: `v1/snapshots/${channel}/${epoch}/${sequence}/manifest.json`,
    contentType: 'application/json',
    bytes: manifestBytes,
  };
  if (baseline !== undefined) {
    if (epoch === baseline.generation.epoch) {
      const path = `immutable/v1/snapshots/${channel}/${epoch}/${baseline.generation.sequence}/manifest.json`;
      const previous = parseWireJson(await readCandidateFile(baseline.root, path, MAX_ENVELOPE_BYTES), MAX_ENVELOPE_BYTES, ENVELOPE_RULES);
      const carried = manifestWithdrawalScopes(manifest, identity.manifestSha256);
      wireCheck([...manifestWithdrawalScopes(previous, baseline.generation.manifestSha256)].every((scope) => carried.has(scope)),
        'A catalog publication must carry all known withdrawals in the current epoch');
    }
    const existing = keyAssets.slice(0, baseline.generation.keySetVersion);
    if (epoch === baseline.generation.epoch && sequence === baseline.generation.sequence) existing.push(snapshot);
    for (const asset of existing) {
      await checkAsset(baseline.root, `immutable/${asset.path}`, asset.bytes,
        `Previous immutable asset is missing or differs at ${asset.path}`);
    }
  }
  const steps: readonly Step[] = [
    {
      directory: 'immutable',
      assets: [
        {
          path: `v1/objects/${descriptor.sha256}.json${compressed ? '.gz' : ''}`,
          contentType: compressed ? 'application/gzip' : 'application/json',
          bytes: transfer,
        },
        ...keyAssets,
        snapshot,
      ],
    },
    { directory: 'keys-pointer', assets: [{ ...latestKeys, path: `${publicKeysPath}/latest.json` }] },
    { directory: 'manifest-pointer', assets: [{ path: `v1/${channel}/manifest.json`, contentType: 'application/json', bytes: manifestBytes }] },
  ];
  const receipt: Receipt = {
    schemaVersion: 1,
    generation: identity,
    ...(policy.contract === undefined ? {} : { contractSha256: policy.contract.sha256 }),
    steps: steps.map(({ directory, assets }) => ({
      directory,
      cachePolicy: directory === 'immutable' ? 'immutable' : 'revalidate',
      assets: assets.map(({ path, bytes, contentType }) => ({
        path, contentType, bytes: bytes.length, sha256: sha256(bytes),
      })),
    })),
  };

  return { steps, receipt };
}

function receiptBytes(receipt: Receipt): Buffer {
  return Buffer.from(JSON.stringify(receipt) + '\n');
}

/** Prepare a local publication candidate. Receiving hosts consume the steps in their recorded order. */
export async function preparePublication(
  input: Uint8Array,
  policy: VerificationPolicy,
  parent: string,
  previousDirectory?: string,
): Promise<{ directory: string; receipt: Receipt }> {
  const { steps, receipt } = await planPublication(input, policy, previousDirectory);
  const { channel, epoch, sequence } = receipt.generation;
  const directory = await mkdtemp(join(resolve(parent), `release-${channel}-${epoch}-${sequence}-`));
  try {
    for (const step of steps) {
      for (const asset of step.assets) {
        const destination = join(directory, step.directory, asset.path);
        await mkdir(dirname(destination), { recursive: true });
        await writeArtifact(destination, asset.bytes);
      }
    }
    await writeArtifact(join(directory, 'release.json'), receiptBytes(receipt));
    return { directory, receipt };
  } catch (error) {
    await rm(directory, { recursive: true, force: true });
    throw error;
  }
}

/** Re-verify staged files against the signed exchange, independent of any on-disk receipt. */
export async function checkPublication(
  input: Uint8Array,
  policy: VerificationPolicy,
  directory: string,
  previousDirectory?: string,
): Promise<Receipt> {
  const { steps, receipt } = await planPublication(input, policy, previousDirectory);
  const root = await candidateRoot(directory);
  function check(path: string, expected: Buffer): Promise<void> {
    return checkAsset(root, path, expected, `Staged publication is missing or differs at ${path}`);
  }
  await check('release.json', receiptBytes(receipt));
  for (const step of steps) {
    for (const asset of step.assets) {
      await check(`${step.directory}/${asset.path}`, asset.bytes);
    }
  }
  return receipt;
}
