import { join } from 'node:path';
import { digest, sha256, shape, type JsonRecord } from './catalog-bundle.ts';
import { boundedRead } from './catalog-files.ts';
import { CatalogWireError, parseWireJson, wireCheck } from './wire-json.ts';

export interface RuntimeContract {
  readonly sha256: string;
  readonly validate: (payload: JsonRecord) => void;
  readonly validateRevocations: (payload: unknown) => void;
}

const manifestLimit = 4096;
const assetLimit = 1024 * 1024;
const json = (bytes: Uint8Array) => parseWireJson(bytes, assetLimit);

/** Load the exact build artifact whose manifest digest was approved independently. */
export async function loadRuntimeContract(directory: string, expected: string): Promise<RuntimeContract> {
  const manifestBytes = await boundedRead(join(directory, 'contract.json'), manifestLimit);
  wireCheck(sha256(manifestBytes) === digest(expected), 'Runtime contract manifest digest mismatch');
  const manifest = shape(json(manifestBytes), ['version', 'validator', 'schema', 'examples']);
  wireCheck(manifest.version === 1, 'Unsupported runtime contract version');

  async function read(field: keyof JsonRecord, name: string): Promise<Buffer> {
    const entry = shape(manifest[field], ['name', 'sha256']);
    wireCheck(entry.name === name, 'Unexpected runtime contract filename');
    const bytes = await boundedRead(join(directory, name), assetLimit);
    wireCheck(sha256(bytes) === digest(entry.sha256), 'Runtime contract asset digest mismatch');
    return bytes;
  }
  const [validator, schemaBytes, examplesBytes] = await Promise.all([
    read('validator', 'catalog-contract-v1.mjs'),
    read('schema', 'catalog-bundle-v1.schema.json'),
    read('examples', 'catalog-bundle-v1.cases.json'),
  ]);
  const examples = json(examplesBytes);
  const schema = json(schemaBytes);
  wireCheck(Array.isArray(examples) && examples.length >= 2 && examples.length <= 32, 'Missing runtime contract cases');
  wireCheck(typeof schema === 'object' && schema !== null && '$schema' in schema &&
    schema.$schema === 'https://json-schema.org/draft/2020-12/schema', 'Unsupported runtime contract schema');

  try {
    const imported: unknown = await import('data:text/javascript;base64,' + validator.toString('base64'));
    const { describeCatalogV1: describe, validateCatalogV1: validate, validateCatalogRevocations: revocations } = shape(imported, [
      'describeCatalogV1', 'validateCatalogV1', 'validateCatalogRevocations',
    ]);
    wireCheck(typeof describe === 'function' && typeof validate === 'function' && typeof revocations === 'function', 'Incomplete runtime contract module');
    const described: unknown = Reflect.apply(describe, undefined, []);
    wireCheck(JSON.stringify(described) === JSON.stringify(schema), 'Runtime contract schema differs from its module');
    const results = new Set<string>();
    for (const sample of examples) {
      const { payload, valid, name, subject } = shape(sample, ['name', 'payload', 'valid', 'subject']);
      wireCheck((subject === 'bundle' || subject === 'revocations') && typeof name === 'string' &&
        typeof valid === 'boolean' && Reflect.apply(subject === 'bundle' ? validate : revocations, undefined, [payload]) === valid,
        'Runtime contract case result mismatch');
      results.add(subject + ':' + String(valid));
    }
    wireCheck(results.size === 4, 'Runtime contract needs positive and negative bundle and withdrawal cases');
    return {
      sha256: expected,
      validate(payload) {
        try {
          wireCheck(Reflect.apply(validate, undefined, [payload]) === true, 'Catalog records failed runtime contract validation');
        } catch (cause) {
          throw new CatalogWireError('Catalog records failed runtime contract validation', { cause });
        }
      },
      validateRevocations(payload) {
        wireCheck(Reflect.apply(revocations, undefined, [payload]) === true, 'Invalid or duplicate catalog revocation');
      },
    };
  } catch (cause) {
    if (cause instanceof CatalogWireError) throw cause;
    throw new CatalogWireError('The approved runtime contract could not be loaded', { cause });
  }
}
