# Rehearse a catalog release

This exercise follows a synthetic catalog from source inventory to a verified
static publication candidate. Run the commands from the repository root after
[local setup](../../README.md#start-locally). Keep the same shell session so
the temporary paths stay available.

## Run the fixture checks

```bash
pnpm --silent catalog:check-layout test/fixtures/example-catalog
pnpm --silent exec node --experimental-strip-types --test \
  scripts/catalog-publication.test.ts scripts/verify-offline.test.ts
```

The inventory lists one provider, one model and one evidence record. The
fixed-clock tests verify the independently signed fixture, detect a changed or
missing asset and exercise rotation and progress against a prior candidate.
This test path remains reproducible across the fixture's signed dates.

The manual exercise below uses the current UTC clock, as the normal CLI
does. The checked-in manifest was issued at `2026-12-06T00:00:00Z` and
expires at `2027-01-01T00:00:00Z`. Run the manual steps within that window.
Outside the window, use the fixed-clock tests above for this fixture or the
[CLI reference](../reference/publisher-cli.md) for a current authorized exchange.

## Build and verify an exchange

Create a fresh scratch directory. Build the identity transfer bytes and
extract the existing signed envelopes from the synthetic exchange.

```bash
catalog_lab="$(mktemp -d "${TMPDIR:-/tmp}/relavium-catalog.XXXXXX")"
fixture_dir="test/fixtures/signed-v1"
client_version="0.2.0"

pnpm --silent catalog:artifacts build \
  "$fixture_dir/source.json" "$catalog_lab/bundle.json" none \
  > "$catalog_lab/build.json"

node --input-type=module - "$fixture_dir/offline.json" "$catalog_lab" <<'NODE'
import { readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const [input, directory] = process.argv.slice(2)
const exchange = JSON.parse(readFileSync(input, 'utf8'))
writeFileSync(join(directory, 'manifest.json'), JSON.stringify(exchange.manifest), { flag: 'wx' })
writeFileSync(join(directory, 'key-sets.json'), JSON.stringify(exchange.keySets), { flag: 'wx' })
NODE
```

Repack the original signatures with the newly built transfer bytes. Verify the
packed file and compare the two reported identities.

```bash
pnpm --silent catalog:artifacts pack \
  "$catalog_lab/manifest.json" "$catalog_lab/key-sets.json" \
  "$catalog_lab/bundle.json" "$fixture_dir/roots.json" "$client_version" \
  "$catalog_lab/offline.json" > "$catalog_lab/packed-identity.json"

pnpm --silent catalog:artifacts verify \
  "$catalog_lab/offline.json" "$fixture_dir/roots.json" "$client_version" \
  > "$catalog_lab/verified-identity.json"

cmp "$catalog_lab/packed-identity.json" "$catalog_lab/verified-identity.json"
```

The fixed fixture reports channel `staging`, epoch `1`, sequence `1` and key-set
version `1`. A passing `pack` establishes that the newly built transfer bytes
match the independently signed descriptor.

## Prepare the candidate and recheck its files

```bash
pnpm --silent catalog:artifacts prepare \
  "$catalog_lab/offline.json" "$fixture_dir/roots.json" "$client_version" \
  "$catalog_lab" > "$catalog_lab/prepared.json"

candidate_dir="$(node --input-type=module -e \
  'import { readFileSync } from "node:fs"; console.log(JSON.parse(readFileSync(process.argv[1], "utf8")).directory)' \
  "$catalog_lab/prepared.json")"

pnpm --silent catalog:artifacts check-publication \
  "$catalog_lab/offline.json" "$fixture_dir/roots.json" "$client_version" \
  "$candidate_dir" > "$catalog_lab/checked.json"

cmp "$candidate_dir/release.json" "$catalog_lab/checked.json"
```

Open `$candidate_dir/release.json` to inspect the three ordered publication
groups, asset sizes and digests. The [format reference](../reference/prepared-publication.md)
explains every field. The first upload of a channel uses bootstrap boundaries.
An operator uses `--against <published-candidate>` for an existing channel.

## Simulate delivery to a local directory

Create an empty directory that stands in for the receiving origin. Copy the
immutable files, then the keys pointer, then the manifest pointer.

```bash
local_origin="$catalog_lab/origin"
mkdir "$local_origin"
cp -R "$candidate_dir/immutable/v1" "$local_origin/"
test ! -e "$local_origin/v1/staging/manifest.json"

cp "$candidate_dir/keys-pointer/v1/staging/keys/latest.json" \
  "$local_origin/v1/staging/keys/latest.json"
cmp "$local_origin/v1/staging/keys/1.json" "$local_origin/v1/staging/keys/latest.json"
test ! -e "$local_origin/v1/staging/manifest.json"

cp "$candidate_dir/manifest-pointer/v1/staging/manifest.json" \
  "$local_origin/v1/staging/manifest.json"
cmp "$local_origin/v1/snapshots/staging/1/1/manifest.json" \
  "$local_origin/v1/staging/manifest.json"
```

The checks show that the generation pointer stays absent until its referenced
fixture files and keys pointer are present. The copied pointers match their
immutable counterparts. Use the [promotion runbook](../runbooks/promote-and-recover-a-catalog.md)
for the additional checks against a qualified HTTPS origin and installed clients.
