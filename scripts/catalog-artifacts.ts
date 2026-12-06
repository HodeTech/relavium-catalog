import { constants } from 'node:fs';
import { link, mkdtemp, open, rm } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import {
  MAX_ENVELOPE_BYTES,
  MAX_EXPANDED_BYTES,
  MAX_OFFLINE_BYTES,
  MAX_TRANSFER_BYTES,
  buildBundle,
  channel,
  shape,
} from './catalog-bundle.ts';
import { ENVELOPE_RULES } from './catalog-signatures.ts';
import { KEY_SET_LIST_RULES, MAX_KEY_SETS, verifyOffline, type VerificationPolicy } from './verify-offline.ts';
import { CatalogWireError, parseWireJson, wireCheck } from './wire-json.ts';

async function boundedRead(path: string, limit: number): Promise<Buffer> {
  const handle = await open(path, constants.O_RDONLY | constants.O_NONBLOCK);
  try {
    const metadata = await handle.stat();
    wireCheck(metadata.isFile() && metadata.size <= limit, 'Unreadable or oversized input');
    const storage = Buffer.allocUnsafe(metadata.size + 1);
    let offset = 0;
    while (offset < storage.length) {
      const { bytesRead } = await handle.read(storage, offset, storage.length - offset, offset);
      if (bytesRead === 0) break;
      offset += bytesRead;
    }
    wireCheck(offset === metadata.size, 'Input size changed while reading');
    return storage.subarray(0, offset);
  } finally {
    await handle.close();
  }
}

async function readPolicy(path: string, clientVersion: string): Promise<VerificationPolicy> {
  const policy = shape(parseWireJson(await boundedRead(path, MAX_ENVELOPE_BYTES), MAX_ENVELOPE_BYTES), [
    'channel', 'publicRoots',
  ]);
  wireCheck(
    Array.isArray(policy.publicRoots) && policy.publicRoots.length === 3 &&
      policy.publicRoots.every((root: unknown): root is string => typeof root === 'string'),
    'Invalid root pins',
  );
  return { channel: channel(policy.channel), publicRoots: policy.publicRoots, clientVersion, now: Date.now() };
}

async function writeArtifact(output: string, bytes: Uint8Array): Promise<void> {
  const staging = await mkdtemp(join(dirname(output), '.relavium-catalog-'));
  const staged = join(staging, 'artifact');
  try {
    const handle = await open(staged, 'wx');
    try {
      await handle.writeFile(bytes);
      await handle.sync();
    } finally {
      await handle.close();
    }
    try {
      await link(staged, output);
    } catch (cause) {
      if (cause instanceof Error && 'code' in cause && cause.code === 'EEXIST') {
        throw new CatalogWireError('Output already exists. Choose a new output path.', { cause });
      }
      throw cause;
    }
  } finally {
    await rm(staging, { recursive: true, force: true });
  }
}

async function run(args: readonly string[]): Promise<void> {
  const [command, ...operands] = args;
  if (command === 'build') {
    const [source, output, compression] = operands;
    wireCheck(
      operands.length === 3 && source !== undefined && output !== undefined &&
        (compression === 'gzip' || compression === 'none'),
      'Usage: pnpm catalog:artifacts build <normalized.json> <output> <gzip|none>',
    );
    const bundle = buildBundle(await boundedRead(source, MAX_EXPANDED_BYTES), compression);
    await writeArtifact(output, bundle.bytes);
    process.stdout.write(JSON.stringify({ ...bundle.identity, bundle: bundle.descriptor }) + '\n');
    return;
  }
  if (command === 'verify') {
    const [input, pins, version] = operands;
    wireCheck(
      operands.length === 3 && input !== undefined && pins !== undefined && version !== undefined,
      'Usage: pnpm catalog:artifacts verify <offline.json> <root-pins.json> <client-version>',
    );
    const identity = verifyOffline(await boundedRead(input, MAX_OFFLINE_BYTES), await readPolicy(pins, version));
    process.stdout.write(JSON.stringify(identity) + '\n');
    return;
  }
  if (command === 'pack') {
    const [manifest, keySets, bundle, pins, version, output] = operands;
    wireCheck(
      operands.length === 6 && manifest !== undefined && keySets !== undefined && bundle !== undefined &&
        pins !== undefined && version !== undefined && output !== undefined,
      'Usage: pnpm catalog:artifacts pack <manifest.json> <key-sets.json> <bundle> <root-pins.json> <client-version> <output>',
    );
    const keySetListLimit = MAX_KEY_SETS * MAX_ENVELOPE_BYTES + MAX_ENVELOPE_BYTES;
    const exchange = Buffer.from(JSON.stringify({
      schemaVersion: 1,
      manifest: parseWireJson(await boundedRead(manifest, MAX_ENVELOPE_BYTES), MAX_ENVELOPE_BYTES, ENVELOPE_RULES),
      keySets: parseWireJson(await boundedRead(keySets, keySetListLimit), keySetListLimit, KEY_SET_LIST_RULES),
      bundle: (await boundedRead(bundle, MAX_TRANSFER_BYTES)).toString('base64'),
    }));
    const identity = verifyOffline(exchange, await readPolicy(pins, version));
    await writeArtifact(output, exchange);
    process.stdout.write(JSON.stringify(identity) + '\n');
    return;
  }
  throw new CatalogWireError('Usage: pnpm catalog:artifacts <build|pack|verify> …');
}

try {
  await run(process.argv.slice(2));
} catch (error) {
  const message = error instanceof CatalogWireError ? error.message : 'Could not read or write the catalog artifact';
  process.stderr.write(message + '\n');
  process.exitCode = 1;
}
