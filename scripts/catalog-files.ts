import { constants } from 'node:fs';
import { link, mkdtemp, open, rm } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { CatalogWireError, wireCheck } from './wire-json.ts';

export async function boundedRead(
  path: string,
  limit: number,
  expected?: { readonly dev: number; readonly ino: number },
): Promise<Buffer> {
  const noFollow = expected === undefined ? 0 : (constants.O_NOFOLLOW ?? 0);
  const handle = await open(path, constants.O_RDONLY | constants.O_NONBLOCK | noFollow);
  try {
    const metadata = await handle.stat();
    wireCheck(metadata.isFile() && metadata.size <= limit, 'Unreadable or oversized input');
    wireCheck(expected === undefined || (metadata.dev === expected.dev && metadata.ino === expected.ino), 'Input was replaced while opening');
    const storage = Buffer.allocUnsafe(metadata.size + 1);
    let offset = 0;
    while (offset < storage.length) {
      const { bytesRead } = await handle.read(storage, offset, storage.length - offset, offset);
      if (bytesRead === 0) break;
      offset += bytesRead;
    }
    wireCheck(offset === metadata.size, 'Input size changed while reading');
    return storage.subarray(0, offset);
  } finally {
    await handle.close();
  }
}

export async function writeArtifact(output: string, bytes: Uint8Array): Promise<void> {
  const staging = await mkdtemp(join(dirname(output), '.relavium-catalog-'));
  const staged = join(staging, 'artifact');
  try {
    const handle = await open(staged, 'wx');
    try {
      await handle.writeFile(bytes);
      await handle.sync();
    } finally {
      await handle.close();
    }
    try {
      await link(staged, output);
    } catch (cause) {
      if (cause instanceof Error && 'code' in cause && cause.code === 'EEXIST') {
        throw new CatalogWireError('Output already exists. Choose a new output path.', { cause });
      }
      throw cause;
    }
  } finally {
    await rm(staging, { recursive: true, force: true });
  }
}
