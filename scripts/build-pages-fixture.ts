import { mkdir, mkdtemp, rm } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';
import { MAX_ENVELOPE_BYTES, MAX_OFFLINE_BYTES, shape } from './catalog-bundle.ts';
import { boundedRead, writeArtifact } from './catalog-files.ts';
import { checkPublication, preparePublication } from './catalog-publication.ts';
import { CatalogWireError, parseWireJson, wireCheck } from './wire-json.ts';

const phases = [
  { id: 'immutable', description: 'Immutable files are available. The keys and manifest pointers follow in later deployments.' },
  { id: 'keys-pointer', description: 'Immutable files and the keys pointer are available. The manifest pointer follows in the final deployment.' },
  { id: 'manifest-pointer', description: 'The signed synthetic manifest and all referenced files are available.' },
];

function landingPage(phase: number, description: string): string {
  const keys = phase >= 1 ? '<li><a href="fixture/v1/staging/keys/latest.json">Keys pointer</a></li>' : '';
  const manifest = phase >= 2 ? '<li><a href="fixture/v1/staging/manifest.json">Manifest pointer</a></li>' : '';
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Relavium Catalog publication rehearsal</title>
</head>
<body>
<main>
<h1>Relavium Catalog publication rehearsal</h1>
<p>This public test uses synthetic model data and fixture signing keys. Use it to check static delivery only.</p>
<p>${description}</p>
<ul>
<li><a href="fixture/v1/snapshots/staging/1/1/manifest.json">Immutable snapshot</a></li>
<li><a href="fixture/probe.json.gz">Gzip delivery probe</a></li>
${keys}
${manifest}
</ul>
</main>
</body>
</html>
`;
}

async function build(args: readonly string[]): Promise<void> {
  const [parent, phase] = args;
  const phaseIndex = phases.findIndex((candidate) => candidate.id === phase);
  const stage = phases[phaseIndex];
  wireCheck(args.length === 2 && parent !== undefined && parent !== '' && stage !== undefined,
    'Usage: pnpm catalog:pages-fixture <existing-output-directory> <immutable|keys-pointer|manifest-pointer>');

  const fixture = new URL('../test/fixtures/signed-v1/', import.meta.url);
  const rootBytes = await boundedRead(fileURLToPath(new URL('roots.json', fixture)), MAX_ENVELOPE_BYTES);
  const pins = shape(parseWireJson(rootBytes, MAX_ENVELOPE_BYTES), ['channel', 'publicRoots']);
  wireCheck(pins.channel === 'staging' && Array.isArray(pins.publicRoots) &&
    pins.publicRoots.every((root: unknown): root is string => typeof root === 'string'),
  'Invalid staging fixture roots');
  const policy = {
    channel: 'staging' as const,
    clientVersion: '0.2.0',
    now: Date.parse('2026-12-06T12:00:00Z'),
    publicRoots: pins.publicRoots,
  };
  const exchange = await boundedRead(fileURLToPath(new URL('offline.json', fixture)), MAX_OFFLINE_BYTES);
  const work = await mkdtemp(join(resolve(parent), 'catalog-pages-'));
  try {
    const candidate = await preparePublication(exchange, policy, work);
    const receipt = await checkPublication(exchange, policy, candidate.directory);
    wireCheck(receipt.generation.epoch === 1 && receipt.generation.sequence === 1,
      'Unexpected staging fixture generation');

    const site = join(work, 'site');
    await mkdir(join(site, 'fixture'), { recursive: true });
    for (const step of receipt.steps.slice(0, phaseIndex + 1)) {
      for (const asset of step.assets) {
        const destination = join(site, 'fixture', asset.path);
        await mkdir(dirname(destination), { recursive: true });
        await writeArtifact(destination,
          await boundedRead(join(candidate.directory, step.directory, asset.path), asset.bytes));
      }
    }
    await writeArtifact(join(site, 'fixture/probe.json.gz'),
      gzipSync(Buffer.from('{"fixture":"relavium-catalog-pages"}\n')));
    await writeArtifact(join(site, '.nojekyll'), Buffer.alloc(0));
    await writeArtifact(join(site, 'index.html'), Buffer.from(landingPage(phaseIndex, stage.description)));
    await rm(candidate.directory, { recursive: true });
    process.stdout.write(JSON.stringify({ site, phase: stage.id }) + '\n');
  } catch (error) {
    await rm(work, { recursive: true, force: true });
    throw error;
  }
}

try {
  await build(process.argv.slice(2));
} catch (error) {
  const message = error instanceof CatalogWireError ? error.message : 'Could not build the Pages fixture';
  process.stderr.write(message + '\n');
  process.exitCode = 1;
}
