# Rehearse static delivery on GitHub Pages

Use GitHub Pages to exercise public delivery of synthetic signed catalog
artifacts. The site contains a labeled landing page and a `/fixture/`
subtree. Its `v1/` paths are relative to that subtree. Production client
trust, domain, signer and acceptance follow [the operating
runbook](https://github.com/HodeTech/Relavium/blob/development/docs/runbooks/operate-the-model-catalog.md).

## Build the site snapshots

Run the following from the catalog source checkout. The command prints JSON
with the exact `site` directory to publish. Each invocation creates a separate
directory beneath the supplied parent. It verifies the checked-in fixture at
its fixed test time before deriving any published file.

```bash
rehearsal="$(mktemp -d)"
pnpm --silent catalog:pages-fixture "$rehearsal" immutable
pnpm --silent catalog:pages-fixture "$rehearsal" keys-pointer
pnpm --silent catalog:pages-fixture "$rehearsal" manifest-pointer
```

Publish from the root of the dedicated `codex/catalog-pages-fixture` branch.
Use only the generated `site/` contents, including `.nojekyll`. This keeps the
checkout, curation tree, fixture root-pin file, offline exchange, and
release receipt outside the site. The gzip probe is an unsigned delivery
sample outside the signed `v1/` tree.

## Publish in order and read back

1. Deploy `immutable`. Check the bundle, numbered key set and immutable
   manifest against their local byte counts and SHA-256 hashes. Record
   response headers for those paths and the gzip probe.
2. Deploy `keys-pointer`. Confirm that the key pointer matches the numbered
   key set while the manifest pointer is still absent. Confirm the existing
   immutable bytes can still be retrieved.
3. Deploy `manifest-pointer`. Confirm that the manifest pointer matches the
   immutable snapshot and that all prior immutable files are still present.
   Run an unconditional GET and a conditional GET using the actual pointer
   ETag if the host supplies one. Inspect cache directives separately from
   validators. A `304` alone cannot establish the revalidation policy.

Pages deploys full site snapshots. Retain the immutable files in every
snapshot. Wait for public readback after each deployment before publishing
the next one. A missing file is verified by its HTTP status, and a successful
file must match its local bytes.

For example, substitute the reported `site` directory and the HTTPS Pages URL.
The command keeps the response headers and the raw body separate, and leaves
redirects unfollowed. Request identity content encoding even when the asset
is itself gzip.

```bash
asset="fixture/v1/staging/manifest.json"
curl --silent --show-error --fail --max-time 20 \
  --header 'Accept-Encoding: identity' \
  --dump-header "$rehearsal/headers" --output "$rehearsal/body" \
  --write-out '%{http_code}\n' "$pages_url/$asset"
cmp "$site/$asset" "$rehearsal/body"
```

Repeat for the other public assets and for `fixture/probe.json.gz`. Require a
direct `200` for present paths. Compare response content types, encodings and
cache directives with the [distribution
contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#distribution-contract)
and [prepared publication format](../reference/prepared-publication.md#ordered-delivery).
For `If-None-Match`, pass the exact ETag as returned, including its quotes.

## Interpret the results

Record the site deployment and probe UTC times, branch commit, network,
HTTP status, ETag, Cache-Control, Content-Type, Content-Encoding and byte
comparison. Repeat on independent networks before using observations as
regional evidence. Qualify a second signed generation, mixed cache state,
forward correction and recovery through the Relavium client before
considering a production deployment.

Pages has its own public publishing and usage constraints. Confirm that
the proposed production use is eligible and that the serving policy can
distinguish immutable assets from revalidated pointers. A successful fixture
rehearsal only qualifies the behaviors that were measured. [GitHub Pages
publishing sources](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
· [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
