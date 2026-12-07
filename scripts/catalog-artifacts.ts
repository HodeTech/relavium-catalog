import {
  MAX_ENVELOPE_BYTES,
  MAX_EXPANDED_BYTES,
  MAX_OFFLINE_BYTES,
  MAX_TRANSFER_BYTES,
  buildBundle,
  channel,
  shape,
} from './catalog-bundle.ts';
import { boundedRead, writeArtifact } from './catalog-files.ts';
import { checkPublication, preparePublication } from './catalog-publication.ts';
import { ENVELOPE_RULES } from './catalog-signatures.ts';
import { loadRuntimeContract, type RuntimeContract } from './runtime-contract.ts';
import { KEY_SET_LIST_RULES, MAX_KEY_SETS, verifyOffline, type VerificationPolicy } from './verify-offline.ts';
import { CatalogWireError, parseWireJson, wireCheck } from './wire-json.ts';

async function readPolicy(path: string, clientVersion: string, contract: RuntimeContract): Promise<VerificationPolicy> {
  const policy = shape(parseWireJson(await boundedRead(path, MAX_ENVELOPE_BYTES), MAX_ENVELOPE_BYTES), [
    'channel', 'publicRoots',
  ]);
  wireCheck(
    Array.isArray(policy.publicRoots) && policy.publicRoots.length === 3 &&
      policy.publicRoots.every((root: unknown): root is string => typeof root === 'string'),
    'Invalid root pins',
  );
  return { channel: channel(policy.channel), publicRoots: policy.publicRoots, clientVersion, now: Date.now(), contract };
}

async function run(args: readonly string[]): Promise<void> {
  const [directoryFlag, directory, digestFlag, contractSha256] = args.slice(-4);
  wireCheck(directoryFlag === '--contract' && directory !== undefined &&
    digestFlag === '--contract-sha256' && contractSha256 !== undefined,
    'Supply --contract <Relavium contract-directory> --contract-sha256 <approved-manifest-digest>');
  const contract = await loadRuntimeContract(directory, contractSha256);
  const [command, ...operands] = args.slice(0, -4);
  if (command === 'build') {
    const [source, output, compression] = operands;
    wireCheck(
      operands.length === 3 && source !== undefined && output !== undefined &&
        (compression === 'gzip' || compression === 'none'),
      'Usage: pnpm catalog:artifacts build <normalized.json> <output> <gzip|none>',
    );
    const bundle = buildBundle(await boundedRead(source, MAX_EXPANDED_BYTES), compression, contract.validate);
    await writeArtifact(output, bundle.bytes);
    process.stdout.write(JSON.stringify({ ...bundle.identity, contractSha256, bundle: bundle.descriptor }) + '\n');
    return;
  }
  if (command === 'verify') {
    const [input, pins, version] = operands;
    wireCheck(
      operands.length === 3 && input !== undefined && pins !== undefined && version !== undefined,
      'Usage: pnpm catalog:artifacts verify <offline.json> <root-pins.json> <client-version>',
    );
    const identity = verifyOffline(await boundedRead(input, MAX_OFFLINE_BYTES), await readPolicy(pins, version, contract));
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
    const identity = verifyOffline(exchange, await readPolicy(pins, version, contract));
    await writeArtifact(output, exchange);
    process.stdout.write(JSON.stringify(identity) + '\n');
    return;
  }
  if (command === 'prepare' || command === 'check-publication') {
    const [input, pins, version, directory, option, previous] = operands;
    const destination = command === 'prepare' ? 'output-directory' : 'candidate-directory';
    wireCheck(
      input !== undefined && pins !== undefined && version !== undefined && directory !== undefined &&
        (operands.length === 4 || (operands.length === 6 && option === '--against' && previous !== undefined)),
      `Usage: pnpm catalog:artifacts ${command} <offline.json> <root-pins.json> <client-version> <${destination}> [--against <published-candidate>]`,
    );
    const bytes = await boundedRead(input, MAX_OFFLINE_BYTES);
    const policy = await readPolicy(pins, version, contract);
    const result = command === 'prepare'
      ? await preparePublication(bytes, policy, directory, previous)
      : await checkPublication(bytes, policy, directory, previous);
    process.stdout.write(JSON.stringify(result) + '\n');
    return;
  }
  throw new CatalogWireError('Usage: pnpm catalog:artifacts <build|pack|verify|prepare|check-publication> …');
}

try {
  await run(process.argv.slice(2));
} catch (error) {
  const message = error instanceof CatalogWireError ? error.message : 'Could not read or write the catalog artifact';
  process.stderr.write(message + '\n');
  process.exitCode = 1;
}
