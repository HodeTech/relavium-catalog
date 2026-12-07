import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { sha256 } from './catalog-bundle.ts';

export async function fixtureContract(directory: string) {
  await mkdir(directory);
  const schema = { $schema: 'https://json-schema.org/draft/2020-12/schema', type: 'object' };
  async function write(name: string, text: string) {
    const bytes = Buffer.from(text, 'utf8');
    await writeFile(join(directory, name), bytes);
    return { name, sha256: sha256(bytes) };
  }
  const manifest = await write('contract.json', JSON.stringify({
    version: 1,
    validator: await write(
      'catalog-contract-v1.mjs',
      `export function describeCatalogV1() { return ${JSON.stringify(schema)} }
export function validateCatalogV1(payload) { return Number.isSafeInteger(payload.sequence) && payload.sequence !== 2 }
export function validateCatalogRevocations(payload) { return Array.isArray(payload) && payload.length === 0 }`,
    ),
    schema: await write('catalog-bundle-v1.schema.json', JSON.stringify(schema)),
    examples: await write('catalog-bundle-v1.cases.json', JSON.stringify([
      { name: 'pass', subject: 'bundle', valid: true, payload: { sequence: 1 } },
      { name: 'refuse', subject: 'bundle', valid: false, payload: { sequence: 2 } },
      { name: 'empty', subject: 'revocations', valid: true, payload: [] },
      { name: 'malformed', subject: 'revocations', valid: false, payload: [{}] },
    ])),
  }));
  return ['--contract', directory, '--contract-sha256', manifest.sha256];
}
