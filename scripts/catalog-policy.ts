import { MAX_ENVELOPE_BYTES, channel, shape } from './catalog-bundle.ts';
import { boundedRead } from './catalog-files.ts';
import type { RuntimeContract } from './runtime-contract.ts';
import type { VerificationPolicy } from './verify-offline.ts';
import { parseWireJson, wireCheck } from './wire-json.ts';

export async function readPolicy(path: string, clientVersion: string, contract: RuntimeContract): Promise<VerificationPolicy> {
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
