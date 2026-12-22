# Relavium Catalog

Relavium Catalog is the publisher repository for public provider definitions,
model metadata, dated rates and their evidence. Its local tools build bundle
bytes, verify signed exchanges and prepare files for static distribution. Start with
the [publication architecture](docs/architecture/publication-flow.md) to see how
the publisher and Relavium client fit together.

The [December 22 inventory review](curation/model-coverage.md#inventory-refresh-2026-12-22-pm)
selects 170 deployments from 20 providers for the next browser build.
The [route audit](docs/reference/model-coverage-2026-12-22-pm.md) lists evidence and gaps for all 213 drafts.
Signed setup 1/4 still covers 138 deployments.

## Start locally

Open the [public catalog browser](https://catalog.relavium.ai/catalog/)
to explore reviewed provider facts and dated prices. The [browser reference](docs/reference/catalog-browser.md)
documents the publication scope and shows how to browse the full draft locally.

Use Node.js 22.13.0 or newer and pnpm 9.12.3. Price source checks use Python 3.11
or newer with its standard library. The first dependency install may
use the package registry. The checks and fixture tools run locally.

```bash
pnpm install --frozen-lockfile
pnpm typecheck
pnpm test
pnpm --silent catalog:check-layout test/fixtures/example-catalog
pnpm --silent catalog:check-layout curation
python3 -B scripts/catalog_prices.py curation
review="$(mktemp -d)"
python3 -B scripts/compare_catalog.py curation > "$review/comparison.json"
```

The [reader comparison](docs/reference/publisher-cli.md#compare-a-candidate-with-the-client)
lists reviewed setup, tool proofs, excluded deployments and price holds.
The [browser selection](docs/reference/catalog-browser.md) adds 36 deployments
and omits four compared with the [signed setup release](releases/stable/README.md).
The next setup requires a matching reviewed client export.
Rebuild older development clients before updating to 1/4. Full seed migration still requires native coverage,
a verified baseline, rate evidence, visible text streams on every selected
route and round trips for each runtime tool claim. The comparison lists
outstanding facts per route under `coverage[].missingFacts`.

The layout check prints a JSON inventory of the supplied source tree. Follow the
[release rehearsal](docs/tutorials/rehearse-a-catalog-release.md) to verify a signed
exchange and prepare its publication candidate.

[Catalog checks](.github/workflows/catalog-checks.yml) run the same checks on pull
requests and `development`. The job validates local inputs and fixture delivery
snapshots and reports price changes against the base commit with a read-only token.

## Documentation

| I want to | Read |
| --- | --- |
| Find the right document or understand the current scope | [Documentation index](docs/README.md) |
| Browse providers, model routes and price evidence | [Catalog browser](docs/reference/catalog-browser.md) |
| Add a provider, model, rate or source observation | [Contribute catalog data](docs/runbooks/contribute-catalog-data.md) |
| Look up commands, arguments, diagnostics and output | [Publisher CLI](docs/reference/publisher-cli.md) |
| Consume the candidate directory or inspect `release.json` | [Prepared publication format](docs/reference/prepared-publication.md) |
| Rehearse a promotion, resume a partial upload or investigate an incident | [Promote and recover a catalog](docs/runbooks/promote-and-recover-a-catalog.md) |
| Test delivery of signed fixture files on GitHub Pages | [Rehearse static delivery](docs/runbooks/rehearse-pages-delivery.md) |
| Set up Hetzner and deploy the reviewed catalog browser | [Operate catalog hosting on Hetzner](docs/runbooks/deploy-catalog-to-hetzner.md) |

Test fixtures use separate synthetic keys. Stable releases contain only
public artifacts verified against the pinned Relavium runtime contract.
Release signing happens outside the repository. The site deployment and
the [signed publication procedure](docs/runbooks/promote-and-recover-a-catalog.md)
are independent. See the [integration prerequisites](docs/README.md#integration-prerequisites).
