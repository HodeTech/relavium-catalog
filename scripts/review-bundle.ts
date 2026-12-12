// Offline bridge for compare_catalog.py. Load the pinned validator before reading any candidate.
import { buildBundle, MAX_EXPANDED_BYTES, MAX_OFFLINE_BYTES, readBundle } from './catalog-bundle.ts';
import { boundedRead } from './catalog-files.ts';
import { readPolicy } from './catalog-policy.ts';
import { readVerifiedExchange } from './verify-offline.ts';
import { loadRuntimeContract } from './runtime-contract.ts';
import { wireCheck } from './wire-json.ts';

const [directory, digest, ...files] = process.argv.slice(2);
wireCheck(directory && digest, 'Supply the contract and its approved digest');
const contract = await loadRuntimeContract(directory, digest);
wireCheck(contract.review, 'The pinned contract lacks deployment review cases');
if (files[0] === '--seed') {
  const [, exchange, roots, version] = files;
  wireCheck(exchange && roots && version && files.length === 4, 'Supply an exchange, root pins and reader version');
  const bytes = await boundedRead(exchange, MAX_OFFLINE_BYTES);
  const policy = await readPolicy(roots, version, contract);
  const verified = readVerifiedExchange(bytes, policy);
  process.stdout.write(JSON.stringify({
    verifiedAt: new Date(policy.now).toISOString(),
    identity: verified.identity, descriptor: verified.descriptor, revocations: verified.revocations,
    bundle: verified.bundle, profiles: verified.profiles,
  }) + '\n');
} else {
  for (const path of files) {
    const input = await boundedRead(path, MAX_EXPANDED_BYTES);
    const { value } = readBundle(input, MAX_EXPANDED_BYTES);
    const normalized = buildBundle(input, 'none', contract.validate);
    const gzip = buildBundle(input, 'gzip');
    process.stdout.write(JSON.stringify({
      profiles: contract.review(value),
      normalized: normalized.descriptor,
      gzip: gzip.descriptor,
    }) + '\n');
  }
}
