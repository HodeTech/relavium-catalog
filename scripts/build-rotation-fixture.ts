import { mkdir, mkdtemp, rm } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { MAX_ENVELOPE_BYTES, MAX_OFFLINE_BYTES, sha256, shape } from './catalog-bundle.ts';
import { boundedRead, writeArtifact } from './catalog-files.ts';
import { checkPublication, preparePublication } from './catalog-publication.ts';
import { CatalogWireError, parseWireJson, wireCheck } from './wire-json.ts';

type Receipt = Awaited<ReturnType<typeof checkPublication>>;
type Phase = Receipt['steps'][number]['directory'];

const deployments = ['baseline', 'immutable', 'keys-pointer', 'manifest-pointer'];

async function fixtureFile(name: string, limit: number): Promise<Buffer> {
  return boundedRead(fileURLToPath(new URL('../test/fixtures/signed-rotation-v1/' + name, import.meta.url)), limit);
}

async function build(args: readonly string[]): Promise<void> {
  const [parent, phase] = args;
  const stage = deployments.findIndex((candidate) => candidate === phase);
  wireCheck(args.length === 2 && parent !== undefined && parent !== '' && stage >= 0,
    'Usage: pnpm catalog:rotation-fixture <existing-output-directory> <baseline|immutable|keys-pointer|manifest-pointer>');

  const pins = shape(parseWireJson(await fixtureFile('roots.json', MAX_ENVELOPE_BYTES), MAX_ENVELOPE_BYTES),
    ['channel', 'publicRoots']);
  wireCheck(pins.channel === 'staging' && Array.isArray(pins.publicRoots) &&
    pins.publicRoots.every((root: unknown): root is string => typeof root === 'string'), 'Invalid fixture roots');
  const policy = {
    channel: 'staging' as const, publicRoots: pins.publicRoots, clientVersion: '0.2.0',
    now: Date.parse('2026-12-06T12:00:00Z'),
  };

  const work = await mkdtemp(join(resolve(parent), 'catalog-rotation-'));
  try {
    const initial = await fixtureFile('initial.json', MAX_OFFLINE_BYTES);
    const updated = await fixtureFile('updated.json', MAX_OFFLINE_BYTES);
    const before = await preparePublication(initial, policy, work);
    const after = await preparePublication(updated, policy, work, before.directory);
    await checkPublication(initial, policy, before.directory);
    await checkPublication(updated, policy, after.directory, before.directory);
    wireCheck(before.receipt.generation.epoch === 1 && before.receipt.generation.sequence === 1 &&
      before.receipt.generation.keySetVersion === 1 && after.receipt.generation.epoch === 1 &&
      after.receipt.generation.sequence === 2 && after.receipt.generation.keySetVersion === 2,
    'Unexpected rotation fixture generations');

    const site = join(work, 'rotation-fixture');
    const written = new Map<string, string>();
    async function stageFiles(candidate: typeof before, group: Phase): Promise<void> {
      const step = candidate.receipt.steps.find((entry) => entry.directory === group);
      wireCheck(step !== undefined, 'Missing rotation fixture group');
      for (const asset of step.assets) {
        const prior = written.get(asset.path);
        if (prior !== undefined) {
          wireCheck(prior === asset.sha256, 'Rotation changed an occupied immutable path');
          continue;
        }
        const bytes = await boundedRead(join(candidate.directory, group, asset.path), asset.bytes);
        wireCheck(sha256(bytes) === asset.sha256, 'Rotation fixture bytes changed');
        const destination = join(site, asset.path);
        await mkdir(dirname(destination), { recursive: true });
        await writeArtifact(destination, bytes);
        written.set(asset.path, asset.sha256);
      }
    }

    await stageFiles(before, 'immutable');
    if (stage >= 1) await stageFiles(after, 'immutable');
    await stageFiles(stage >= 2 ? after : before, 'keys-pointer');
    await stageFiles(stage >= 3 ? after : before, 'manifest-pointer');
    const manifest = stage >= 3 ? 2 : 1;
    const keys = stage >= 2 ? 2 : 1;
    const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Catalog rotation rehearsal</title>
</head>
<body><main data-stage="${phase}">
<h1>Relavium Catalog rotation rehearsal</h1>
<p>This delivery test uses synthetic provider data and independent fixture roots.</p>
<ul>
<li><a href="v1/staging/manifest.json">Manifest sequence ${manifest}</a></li>
<li><a href="v1/staging/keys/latest.json">Key set ${keys}</a></li>
</ul>
</main></body>
</html>
`;
    await writeArtifact(join(site, 'index.html'), Buffer.from(html));
    await rm(before.directory, { recursive: true });
    await rm(after.directory, { recursive: true });
    process.stdout.write(JSON.stringify({ site, phase, manifest, keys }) + '\n');
  } catch (error) {
    await rm(work, { recursive: true, force: true });
    throw error;
  }
}

try {
  await build(process.argv.slice(2));
} catch (error) {
  const message = error instanceof CatalogWireError ? error.message : 'Could not build the rotation fixture';
  process.stderr.write(message + '\n');
  process.exitCode = 1;
}
