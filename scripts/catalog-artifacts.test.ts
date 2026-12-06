import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdtemp, readdir, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { buildBundle } from './catalog-bundle.ts';

const run = promisify(execFile);

test('concurrent artifact builds publish one complete file and clean staging', async (context) => {
  const staging = await mkdtemp(join(tmpdir(), 'catalog-artifacts-test-'));
  context.after(() => rm(staging, { recursive: true, force: true }));
  const output = join(staging, 'bundle.json');
  const source = fileURLToPath(new URL('../test/fixtures/signed-v1/source.json', import.meta.url));
  const cli = fileURLToPath(new URL('catalog-artifacts.ts', import.meta.url));
  const args = ['--experimental-strip-types', cli, 'build', source, output, 'none'];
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
  assert.deepEqual(await readdir(staging), ['bundle.json']);
});
