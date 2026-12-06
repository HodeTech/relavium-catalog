# Catalog browser

The browser explores provider and model routes, and shows the scope and
evidence behind recorded tariffs. It runs as static HTML, CSS, JavaScript
and one JSON projection. The application loads its data from the same
origin and never calls provider endpoints. Provider documentation and
price evidence links open only when selected.

## Run locally

Use Python 3.11 or later. The output directory must be new and its parent
must exist. Each build writes exactly `index.html`, `styles.css`,
`app.js`, `catalog.js` and `catalog.json`.

```bash
preview="$(mktemp -d)"
python3 -B scripts/build_catalog_site.py "$preview/catalog" --source curation
python3 -m http.server 8896 --bind 127.0.0.1 --directory "$preview"
```

Open `http://127.0.0.1:8896/catalog/`. Use `/` or Ctrl/Command+K to
focus search. Search matches model names, IDs and providers. Select up
to three routes for comparison. Model details and comparisons have
copyable links. A link resolves against the catalog served by that
origin and path.

Substitute `--demo` for `--source curation` to build a synthetic preview
with example prices, token bounds and credits. Publish only the
synthetic build to GitHub Pages. The real-data projection contains
draft records for local review and is subject to the [source and
distribution prerequisites](../README.md#integration-prerequisites).

## Understand prices and identity

A model is identified by its provider and exact API model ID. A route
identifies the protocol under that provider. Similar names, and the
same model available from more than one provider, remain separate
entries.

Summary and comparison amounts are in USD per million tokens. An exact
input and output pair is included when every non-held USD observation
that records input or output tokens has the same unconditioned pair
using that denominator, and those observations have no explicit date
or input-length bounds. Cache and reasoning meters appear in the
tariff details. Tariff scope text still applies. The comparison displays neither credit
conversions nor estimated costs. Zero is an explicit amount. Missing
rates and limits stay unknown.

Details show each observation's route, scope, currency or credit unit,
rate denominators, meter conditions, input-token bounds and validity
dates where recorded. Evidence links and timestamps come from the
associated source record. An observation-only label marks a held
record. See the [contributor runbook](../runbooks/contribute-catalog-data.md)
for how source evidence and tariff conditions are recorded.

## Deploy the synthetic preview

Build the demo from a reviewed commit into a fresh directory. Place
only its five generated files under `catalog/` on the existing Pages
fixture branch. Inspect the full candidate diff before pushing, retain
the existing rehearsal files, then match the Pages deployment to the
candidate commit. Check the browser at `/catalog/` and verify that the
fixture artifact bytes are preserved.

The browser projection is an independent display format with a local
schema marker. The [prepared publication contract](prepared-publication.md)
defines the signed artifacts supplied to Relavium.
