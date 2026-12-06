import type { Dirent } from 'node:fs';
import { lstat, readdir } from 'node:fs/promises';
import { join } from 'node:path';

type LayoutIssue = 'not-a-directory' | 'unreadable-directory' | 'invalid-entry' | 'unknown-provider' | 'provider-without-models';

const ISSUE_TEXT: Readonly<Record<LayoutIssue, string>> = {
  'not-a-directory': 'Expected a regular directory',
  'unreadable-directory': 'Could not read the directory',
  'invalid-entry': 'Expected a regular entry with a portable catalog filename',
  'unknown-provider': 'Model directory has no matching provider definition',
  'provider-without-models': 'Keep the provider in the intake queue until it has at least one model record',
};

export class CatalogLayoutError extends Error {
  override readonly name = 'CatalogLayoutError';
  readonly code: LayoutIssue;
  readonly location: string;

  constructor(code: LayoutIssue, location: string, options?: ErrorOptions) {
    super(ISSUE_TEXT[code], options);
    this.code = code;
    this.location = location;
  }
}

export interface CatalogInventory {
  readonly providers: readonly string[];
  readonly models: readonly string[];
  readonly evidence: readonly string[];
}

const PROVIDER_ID = /^[a-z0-9][a-z0-9-]{1,31}$/u;
const FILE_ID = /^[a-z0-9][a-z0-9_.-]{0,126}$/u;
const RESERVED_NAME = /^(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|$)/u;

function isPortableId(value: string, pattern: RegExp): boolean {
  return pattern.test(value) && !value.endsWith('.') && !RESERVED_NAME.test(value);
}

async function readDirectory(root: string, location: string): Promise<Dirent[]> {
  const directory = join(root, location);
  try {
    if (!(await lstat(directory)).isDirectory()) {
      throw new CatalogLayoutError('not-a-directory', location);
    }
    const entries = await readdir(directory, { withFileTypes: true });
    return entries.sort((left, right) => {
      if (left.name < right.name) return -1;
      if (left.name > right.name) return 1;
      return 0;
    });
  } catch (cause) {
    if (cause instanceof CatalogLayoutError) throw cause;
    throw new CatalogLayoutError('unreadable-directory', location, { cause });
  }
}

async function listRecords(
  root: string,
  location: string,
  extension: '.toml' | '.json',
  idPattern: RegExp,
): Promise<string[]> {
  const entries = await readDirectory(root, location);
  return entries.map((entry) => {
    const path = location + '/' + entry.name;
    const id = entry.name.slice(0, -extension.length);
    if (!entry.isFile() || !entry.name.endsWith(extension) || !isPortableId(id, idPattern)) {
      throw new CatalogLayoutError('invalid-entry', path);
    }
    return path;
  });
}

export async function inventoryCatalogSources(root: string): Promise<CatalogInventory> {
  const providers = await listRecords(root, 'providers', '.toml', PROVIDER_ID);
  const providerIds = new Set(providers.map((path) => path.slice('providers/'.length, -'.toml'.length)));
  const modelDirectories = await readDirectory(root, 'models');
  const models: string[] = [];

  for (const directory of modelDirectories) {
    const path = 'models/' + directory.name;
    if (!directory.isDirectory() || !isPortableId(directory.name, PROVIDER_ID)) {
      throw new CatalogLayoutError('invalid-entry', path);
    }
    if (!providerIds.has(directory.name)) {
      throw new CatalogLayoutError('unknown-provider', path);
    }
    const records = await listRecords(root, path, '.toml', FILE_ID);
    if (records.length > 0) providerIds.delete(directory.name);
    models.push(...records);
  }
  for (const provider of providerIds) {
    throw new CatalogLayoutError('provider-without-models', `providers/${provider}.toml`);
  }

  const evidence = await listRecords(root, 'evidence', '.json', FILE_ID);
  return { providers, models, evidence };
}
