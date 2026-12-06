# Rehearse static delivery on GitHub Pages

Use GitHub Pages to exercise public delivery of synthetic signed catalog
artifacts. The site contains a labeled landing page and a `/fixture/`
subtree. Its `v1/` paths are relative to that subtree. Production client
trust, domain, signer and acceptance follow [the operating
runbook](https://github.com/HodeTech/Relavium/blob/development/docs/runbooks/operate-the-model-catalog.md).

## Build the site snapshots

Run the following from a clean, reviewed catalog source commit. The command prints JSON
with the exact `site` directory to publish. Each invocation creates a separate
directory beneath the supplied parent. It verifies the checked-in fixture at
its fixed test time before deriving any published file.

```bash
rehearsal="$(mktemp -d)"
pnpm --silent catalog:pages-fixture "$rehearsal" immutable
pnpm --silent catalog:pages-fixture "$rehearsal" keys-pointer
pnpm --silent catalog:pages-fixture "$rehearsal" manifest-pointer
```

Configure Pages to publish from `codex/catalog-pages-fixture` at `/ (root)`.
Start this branch from an independent root commit and use only the generated
`site/` contents, including `.nojekyll`. Before pushing, use
`git ls-tree -r <candidate-commit>` to verify that every entry is an expected
regular file with mode `100644`. Compare the bytes of each staged blob with
its generated file using `git show <candidate-commit>:<path>` and `cmp`.
The generated tree keeps source, curation, fixture pins, offline exchange
and release receipts outside the site. The unsigned gzip probe lives outside
the signed `v1/` tree.

## Publish in order and read back

| Deployment | `keys/latest.json` | `manifest.json` |
| --- | --- | --- |
| `immutable` | Direct `404` | Direct `404` |
| `keys-pointer` | Direct `200` and byte match with the numbered key set | Direct `404` |
| `manifest-pointer` | Direct `200` and byte match with the numbered key set | Direct `200` and byte match with the immutable snapshot |

For each phase, match the successful Pages deployment to the pushed commit.
Recheck the phase-specific landing page, bundle, numbered key set, immutable
manifest and gzip probe against the local bytes and record their response
headers. Inspect cache directives separately from validators. On the final
deployment, make a conditional GET using the actual pointer ETag whenever the
host supplies one. A `304` alone cannot establish the revalidation policy.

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
readback="$(mktemp -d "$rehearsal/readback.XXXXXX")" &&
status="$(curl --disable --proto '=https' --silent --show-error --fail --max-time 20 \
  --header 'Accept-Encoding: identity' \
  --dump-header "$readback/headers" --output "$readback/body" \
  --write-out '%{http_code}' "$pages_url/$asset")" &&
  test "$status" = 200 && cmp "$site/$asset" "$readback/body"
```

Repeat for the other public assets and for `fixture/probe.json.gz`. Require a
direct `200` for present paths. Compare response content types, encodings and
cache directives with the [distribution
contract](https://github.com/HodeTech/Relavium/blob/development/docs/reference/shared-core/signed-model-catalog.md#distribution-contract)
and [prepared publication format](../reference/prepared-publication.md#ordered-delivery).
For a `404` or `304` probe, keep the same HTTPS and curl configuration flags,
omit `--fail`, capture fresh headers, and compare the status to the single
expected value.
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
