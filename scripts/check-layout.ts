import { CatalogLayoutError, inventoryCatalogSources } from './catalog-layout.ts';

const [root, ...extraArgs] = process.argv.slice(2);
if (root === undefined || root.length === 0 || extraArgs.length > 0) {
  process.stderr.write('Usage: pnpm catalog:check-layout <source-directory>\n');
  process.exitCode = 2;
} else {
  try {
    const inventory = await inventoryCatalogSources(root);
    process.stdout.write(JSON.stringify(inventory, null, 2) + '\n');
  } catch (error) {
    if (error instanceof CatalogLayoutError) {
      const location = error.location.replace(/[^\x20-\x7e]/gu, '?');
      process.stderr.write(error.code + ' at ' + JSON.stringify(location) + '. ' + error.message + '.\n');
      process.exitCode = 1;
    } else {
      throw error;
    }
  }
}
