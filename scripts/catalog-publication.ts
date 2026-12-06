import { lstat, mkdir, mkdtemp, rm } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { encodeCatalogJson, sha256 } from './catalog-bundle.ts';
import { boundedRead, writeArtifact } from './catalog-files.ts';
import { readVerifiedExchange, type VerificationPolicy, type Watermark } from './verify-offline.ts';
import { wireCheck } from './wire-json.ts';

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

function planPublication(input: Uint8Array, policy: VerificationPolicy): { steps: readonly Step[]; receipt: Receipt } {
  const { identity, manifest, keySets, descriptor, transfer } = readVerifiedExchange(input, policy);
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
        { path: `v1/snapshots/${channel}/${epoch}/${sequence}/manifest.json`, contentType: 'application/json', bytes: manifestBytes },
      ],
    },
    { directory: 'keys-pointer', assets: [{ ...latestKeys, path: `${publicKeysPath}/latest.json` }] },
    { directory: 'manifest-pointer', assets: [{ path: `v1/${channel}/manifest.json`, contentType: 'application/json', bytes: manifestBytes }] },
  ];
  const receipt: Receipt = {
    schemaVersion: 1,
    generation: identity,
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
): Promise<{ directory: string; receipt: Receipt }> {
  const { steps, receipt } = planPublication(input, policy);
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
): Promise<Receipt> {
  const { steps, receipt } = planPublication(input, policy);
  const root = resolve(directory);
  const rootMetadata = await lstat(root).catch(() => undefined);
  wireCheck(rootMetadata?.isDirectory(), 'The candidate path must be a directory');
  async function check(path: string, expected: Buffer): Promise<void> {
    const diagnostic = `Staged publication is missing or differs at ${path}`;
    let parent = root;
    for (const part of path.split('/').slice(0, -1)) {
      parent = join(parent, part);
      const metadata = await lstat(parent).catch(() => undefined);
      wireCheck(metadata?.isDirectory(), diagnostic);
    }
    const file = join(root, path);
    const metadata = await lstat(file).catch(() => undefined);
    wireCheck(metadata?.isFile(), diagnostic);
    const actual = await boundedRead(file, expected.length).catch(() => undefined);
    wireCheck(actual !== undefined && expected.equals(actual), diagnostic);
  }
  await check('release.json', receiptBytes(receipt));
  for (const step of steps) {
    for (const asset of step.assets) {
      await check(`${step.directory}/${asset.path}`, asset.bytes);
    }
  }
  return receipt;
}
