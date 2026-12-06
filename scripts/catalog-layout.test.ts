import assert from 'node:assert/strict';
import { cp, mkdir, mkdtemp, rename, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { CatalogLayoutError, inventoryCatalogSources } from './catalog-layout.ts';

const fixture = fileURLToPath(new URL('../test/fixtures/example-catalog/', import.meta.url));

async function copyFixture(): Promise<{ root: string; cleanup: () => Promise<void> }> {
  const temporary = await mkdtemp(join(tmpdir(), 'relavium-catalog-test-'));
  const root = join(temporary, 'catalog');
  await cp(fixture, root, { recursive: true });
  return { root, cleanup: () => rm(temporary, { recursive: true, force: true }) };
}

test('lists each fixture record independently of its contents', async () => {
  assert.deepEqual(await inventoryCatalogSources(fixture), {
    providers: ['providers/example-ai.toml'],
    models: ['models/example-ai/chat-v1.toml'],
    evidence: ['evidence/example-model-v1.json'],
  });
});

test('returns paths in stable order when files were created out of order', async (t) => {
  const { root, cleanup } = await copyFixture();
  t.after(cleanup);
  await writeFile(join(root, 'providers', 'zeta.toml'), '');
  await writeFile(join(root, 'providers', 'alpha.toml'), '');
  await mkdir(join(root, 'models', 'zeta'));
  await mkdir(join(root, 'models', 'alpha'));
  await writeFile(join(root, 'models', 'zeta', 'chat.toml'), '');
  await writeFile(join(root, 'models', 'alpha', 'chat.toml'), '');
  await writeFile(join(root, 'models', 'example-ai', 'zeta.toml'), '');
  await writeFile(join(root, 'models', 'example-ai', 'alpha.toml'), '');

  const { providers, models } = await inventoryCatalogSources(root);
  assert.deepEqual(providers, [
    'providers/alpha.toml',
    'providers/example-ai.toml',
    'providers/zeta.toml',
  ]);
  assert.deepEqual(models, [
    'models/alpha/chat.toml',
    'models/example-ai/alpha.toml',
    'models/example-ai/chat-v1.toml',
    'models/example-ai/zeta.toml',
    'models/zeta/chat.toml',
  ]);
});

test('rejects a provider with a missing or empty model directory', async (t) => {
  const { root, cleanup } = await copyFixture();
  t.after(cleanup);
  await writeFile(join(root, 'providers', 'pending.toml'), '');
  const missingModels = (error: unknown) => error instanceof CatalogLayoutError &&
    error.code === 'provider-without-models' && error.location === 'providers/pending.toml';
  await assert.rejects(inventoryCatalogSources(root), missingModels);
  await mkdir(join(root, 'models', 'pending'));
  await assert.rejects(inventoryCatalogSources(root), missingModels);
});

test('rejects a model directory without a matching provider definition', async (t) => {
  const { root, cleanup } = await copyFixture();
  t.after(cleanup);
  await mkdir(join(root, 'models', 'unregistered'));
  await assert.rejects(
    inventoryCatalogSources(root),
    (error: unknown) =>
      error instanceof CatalogLayoutError &&
      error.code === 'unknown-provider' &&
      error.location === 'models/unregistered',
  );
});

test('rejects a nonportable evidence filename', async (t) => {
  const { root, cleanup } = await copyFixture();
  t.after(cleanup);
  await writeFile(join(root, 'evidence', 'Invalid.json'), '{}');
  await assert.rejects(
    inventoryCatalogSources(root),
    (error: unknown) =>
      error instanceof CatalogLayoutError &&
      error.code === 'invalid-entry' &&
      error.location === 'evidence/Invalid.json',
  );
});

test('rejects a linked source directory', async (t) => {
  const { root, cleanup } = await copyFixture();
  t.after(cleanup);
  const original = join(root, 'original-providers');
  const providers = join(root, 'providers');
  await rename(providers, original);
  await symlink(original, providers, 'junction');
  await assert.rejects(
    inventoryCatalogSources(root),
    (error: unknown) =>
      error instanceof CatalogLayoutError &&
      error.code === 'not-a-directory' &&
      error.location === 'providers',
  );
});
