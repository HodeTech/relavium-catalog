import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdtemp, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { buildBundle } from './catalog-bundle.ts';
import { fixtureContract } from './catalog-contract-test-fixture.ts';

const run = promisify(execFile);
const source = fileURLToPath(new URL('../test/fixtures/signed-v1/source.json', import.meta.url));
const cli = fileURLToPath(new URL('catalog-artifacts.ts', import.meta.url));

test('concurrent artifact builds publish one complete file and clean staging', async (context) => {
  const staging = await mkdtemp(join(tmpdir(), 'catalog-artifacts-test-'));
  context.after(() => rm(staging, { recursive: true, force: true }));
  const output = join(staging, 'bundle.json');
  const contract = await fixtureContract(join(staging, 'contract'));
  const args = ['--experimental-strip-types', cli, 'build', source, output, 'none', ...contract];
  const attempts = await Promise.allSettled([
    run(process.execPath, args, { timeout: 10_000 }),
    run(process.execPath, args, { timeout: 10_000 }),
  ]);

  const written = attempts.filter((result) => result.status === 'fulfilled');
  const rejected = attempts.find((result) => result.status === 'rejected');
  assert.equal(written.length, 1);
  assert.ok(rejected);
  const failure: unknown = rejected.reason;
  assert.ok(failure instanceof Error);
  assert.match(failure.message, /Output already exists/u);
  assert.deepEqual(await readFile(output), buildBundle(await readFile(source), 'none').bytes);
  assert.deepEqual((await readdir(staging)).sort(), ['bundle.json', 'contract']);
});

test('an altered contract or a rejected catalog writes no artifact', async (context) => {
  const staging = await mkdtemp(join(tmpdir(), 'catalog-contract-test-'));
  context.after(() => rm(staging, { recursive: true, force: true }));
  const directory = join(staging, 'contract');
  const contract = await fixtureContract(directory);
  const rejected = join(staging, 'rejected.json');
  await writeFile(rejected, (await readFile(source, 'utf8')).replace('"sequence": 1', '"sequence": 2'));
  const args = ['--experimental-strip-types', cli, 'build', rejected, join(staging, 'bundle.json'), 'none'];
  const invoke = (flags: string[]) => run(process.execPath, [...args, ...flags], { timeout: 10_000 });

  await assert.rejects(invoke([]), /Supply --contract/u);
  await assert.rejects(invoke(contract), /Catalog records failed runtime contract validation/u);
  await writeFile(join(directory, 'catalog-contract-v1.mjs'), 'export const invalid = true');
  await assert.rejects(invoke(contract), /Runtime contract asset digest mismatch/u);
  assert.deepEqual((await readdir(staging)).sort(), ['contract', 'rejected.json']);
});
