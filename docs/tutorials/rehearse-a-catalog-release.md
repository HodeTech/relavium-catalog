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

## Build a contract-qualified fixture

Build the runtime contract from a reviewed Relavium checkout. Set
`relavium_checkout` to that checkout's absolute path. Read the digest from
the output file in this local exercise. For production, take the digest
from the independently approved release record.

```bash
catalog_lab="$(mktemp -d "${TMPDIR:-/tmp}/relavium-catalog.XXXXXX")"
(cd "$relavium_checkout" && node tools/model-catalog/export-contract.mjs \
  "$catalog_lab/contract") > "$catalog_lab/contract-info.json"
contract_digest="$(node -p \
  'JSON.parse(require("node:fs").readFileSync(process.argv[1], "utf8")).sha256' \
  "$catalog_lab/contract-info.json")"
contract_flags=(--contract "$catalog_lab/contract" --contract-sha256 "$contract_digest")

node --input-type=module - "$catalog_lab/contract/catalog-bundle-v1.cases.json" <<'NODE' \
  > "$catalog_lab/normalized.json"
import { readFileSync } from 'node:fs'
const samples = JSON.parse(readFileSync(process.argv[2], 'utf8'))
console.log(JSON.stringify(samples.find((sample) => sample.subject === 'bundle' && sample.valid).payload))
NODE

pnpm --silent catalog:artifacts build \
  "$catalog_lab/normalized.json" "$catalog_lab/bundle.json" gzip \
  "${contract_flags[@]}"
```

The build confirms that the publisher accepts the runtime's reviewed
example. The fixed-clock rehearsal above covers wire signatures and
rotation with synthetic keys.

## Prepare the candidate and recheck its files

Use a current, separately authorized staging exchange whose normalized data
passes this contract. Set `staging_exchange` and `staging_pins` to its paths
and `client_version` to the tested client version. The preparation calls
use the current UTC clock.

```bash
pnpm --silent catalog:artifacts prepare \
  "$staging_exchange" "$staging_pins" "$client_version" \
  "$catalog_lab" "${contract_flags[@]}" > "$catalog_lab/prepared.json"

candidate_dir="$(node --input-type=module -e \
  'import { readFileSync } from "node:fs"; console.log(JSON.parse(readFileSync(process.argv[1], "utf8")).directory)' \
  "$catalog_lab/prepared.json")"

pnpm --silent catalog:artifacts check-publication \
  "$staging_exchange" "$staging_pins" "$client_version" \
  "$candidate_dir" "${contract_flags[@]}" > "$catalog_lab/checked.json"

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
test ! -e "$local_origin/v1/staging/manifest.json"

cp "$candidate_dir/manifest-pointer/v1/staging/manifest.json" \
  "$local_origin/v1/staging/manifest.json"
cmp "$candidate_dir/manifest-pointer/v1/staging/manifest.json" \
  "$local_origin/v1/staging/manifest.json"
```

The checks show that the generation pointer stays absent until its referenced
fixture files and keys pointer are present. Use the receipt to compare the copied pointers with their immutable
counterparts for the selected generation. Use the [promotion runbook](../runbooks/promote-and-recover-a-catalog.md)
for the additional checks against a qualified HTTPS origin and installed clients.
