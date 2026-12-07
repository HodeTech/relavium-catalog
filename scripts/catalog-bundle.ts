import { createHash } from 'node:crypto';
import { gzipSync } from 'node:zlib';
import { integerMembers, parseWireJson, wireCheck, type WireValueRules } from './wire-json.ts';

export const MAX_ENVELOPE_BYTES = 64 * 1024;
export const MAX_TRANSFER_BYTES = 8 * 1024 * 1024;
export const MAX_EXPANDED_BYTES = 24 * 1024 * 1024;
export const MAX_OFFLINE_BYTES = 16 * 1024 * 1024;
const MAX_PROVIDERS = 512;
const MAX_MODELS = 25_000;
const MAX_FACTS = 100_000;
const factsBudget = { maxItems: MAX_FACTS };
const modelsBudget = { maxItems: MAX_MODELS };
const record: WireValueRules = { kind: '{' };
const factList: WireValueRules = { kind: '[', itemBudget: factsBudget, items: record };
const BUNDLE_RULES: WireValueRules = {
  kind: '{',
  closed: true,
  members: {
    ...integerMembers('schemaVersion', 'epoch', 'sequence'),
    channel: { kind: '"' },
    providers: {
      kind: '[', maxItems: MAX_PROVIDERS,
      items: { kind: '{', members: { models: { kind: '[', itemBudget: modelsBudget, items: record } } },
    },
    prices: factList,
    evidence: factList,
    changes: { kind: '[', maxItems: MAX_FACTS, items: record },
  },
};

export type Channel = 'stable' | 'staging';
export type JsonRecord = Record<string, unknown>;

export interface GenerationIdentity {
  readonly channel: Channel;
  readonly epoch: number;
  readonly sequence: number;
}

export interface BundleDescriptor {
  readonly sha256: string;
  readonly bytes: number;
  readonly expandedBytes: number;
  readonly compression: 'none' | 'gzip';
  readonly payloadSchemaVersion: 1;
}

function isObject(value: unknown): value is JsonRecord {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

export function object(value: unknown): JsonRecord {
  wireCheck(isObject(value), 'Expected JSON object');
  return value;
}

export function shape(value: unknown, keys: readonly string[], optional: readonly string[] = []): JsonRecord {
  const record = object(value);
  wireCheck(
    keys.every((key) => Object.hasOwn(record, key)) &&
      Object.keys(record).every((key) => keys.includes(key) || optional.includes(key)),
    'Unexpected JSON object fields',
  );
  return record;
}

export function positive(value: unknown, maximum = Number.MAX_SAFE_INTEGER): number {
  wireCheck(typeof value === 'number' && Number.isSafeInteger(value) && value > 0 && value <= maximum, 'Invalid integer');
  return value;
}

export function channel(value: unknown): Channel {
  wireCheck(value === 'stable' || value === 'staging', 'Invalid catalog channel');
  return value;
}

export function sha256(bytes: Uint8Array): string {
  return createHash('sha256').update(bytes).digest('hex');
}

export function digest(value: unknown): string {
  wireCheck(typeof value === 'string' && value.length === 64 && /^[a-f0-9]{64}$/u.test(value), 'Invalid SHA-256 digest');
  return value;
}

export function jsonRecords(value: unknown, maximum: number): readonly JsonRecord[] {
  wireCheck(Array.isArray(value) && value.length <= maximum, 'Invalid JSON record list length');
  return value.map((entry: unknown) => object(entry));
}

export function describeBundle(value: unknown): BundleDescriptor {
  const row = shape(value, ['sha256', 'bytes', 'expandedBytes', 'compression', 'payloadSchemaVersion']);
  wireCheck(row.compression === 'none' || row.compression === 'gzip', 'Invalid compression');
  wireCheck(row.payloadSchemaVersion === 1, 'Unsupported payload schema');
  return {
    sha256: digest(row.sha256),
    bytes: positive(row.bytes, MAX_TRANSFER_BYTES),
    expandedBytes: positive(row.expandedBytes, MAX_EXPANDED_BYTES),
    compression: row.compression,
    payloadSchemaVersion: 1,
  };
}

/** Read the shared wire structure. Record semantics are supplied by the versioned schema. */
export function readBundle(bytes: Uint8Array, maxBytes: number): { value: JsonRecord; identity: GenerationIdentity } {
  const value = parseWireJson(bytes, maxBytes, BUNDLE_RULES);
  const row = shape(value, ['schemaVersion', 'channel', 'epoch', 'sequence', 'providers', 'prices', 'evidence', 'changes']);
  wireCheck(row.schemaVersion === 1, 'Unsupported payload schema');
  return {
    value: row,
    identity: { channel: channel(row.channel), epoch: positive(row.epoch), sequence: positive(row.sequence) },
  };
}

function stableJson(value: unknown): string {
  if (value === null || typeof value === 'boolean' || typeof value === 'number' || typeof value === 'string') {
    return JSON.stringify(value);
  }
  if (Array.isArray(value)) return '[' + value.map((entry: unknown) => stableJson(entry)).join(',') + ']';
  const record = object(value);
  return '{' + Object.keys(record).sort().map((key) => JSON.stringify(key) + ':' + stableJson(record[key])).join(',') + '}';
}

export function encodeCatalogJson(value: JsonRecord): Buffer {
  return Buffer.from(stableJson(value), 'utf8');
}

function compressBundle(source: Uint8Array): Buffer {
  const gzip = gzipSync(source, { level: 9 });
  // RFC 1952: clear the optional timestamp and record the producer OS as unknown.
  gzip.writeUInt32LE(0, 4);
  gzip.writeUInt8(255, 9);
  return gzip;
}

/** Bundle a pre-normalized fixture. Array order is part of the publisher input. */
export function buildBundle(
  source: Uint8Array,
  compression: BundleDescriptor['compression'],
  validate?: (bundle: JsonRecord) => void,
): { identity: GenerationIdentity; descriptor: BundleDescriptor; bytes: Buffer } {
  const { value, identity } = readBundle(source, MAX_EXPANDED_BYTES);
  validate?.(value);
  const canonical = encodeCatalogJson(value);
  wireCheck(canonical.length <= MAX_EXPANDED_BYTES, 'Expanded bundle too large');
  const bytes = compression === 'gzip' ? compressBundle(canonical) : canonical;
  wireCheck(bytes.length <= MAX_TRANSFER_BYTES, 'Transfer bundle too large');
  return {
    identity,
    descriptor: {
      sha256: sha256(bytes),
      bytes: bytes.length,
      expandedBytes: canonical.length,
      compression,
      payloadSchemaVersion: 1,
    },
    bytes,
  };
}
