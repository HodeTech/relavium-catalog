# Catalog browser

The browser shows model capabilities, token limits and published prices
for each provider route. It runs as static HTML, CSS, JavaScript and one
JSON projection. The application loads its data from the same origin.
Provider documentation and evidence links open when selected.

## Run locally

Use Python 3.11 or later. The output directory must be new and its parent
must exist. Each build writes `index.html` and a content-versioned
`assets/` subdirectory. The stylesheet, modules, JSON and included
brand assets share a directory so a cached page resolves matching files.

```bash
preview="$(mktemp -d)"
python3 -B scripts/build_catalog_site.py "$preview/catalog" --source curation
python3 -m http.server 8896 --bind 127.0.0.1 --directory "$preview"
```

Open `http://127.0.0.1:8896/catalog/`. Use `/` or Ctrl/Command+K to
focus search. Search matches model names, IDs, developers and providers. The
provider view matches words in any order across the provider name and ID.
Each provider card links to its models and any approved documentation.
Filter models by provider, tariff availability, verified text streaming, tool calling, reasoning
controls, image input, structured output or prompt caching. The verified
tool filter requires a route-specific round trip. The listed support filters
also include provider-reported claims. Open **Filters & sort** on narrow
screens. Select a sortable table heading again to reverse the order.
Exact maximum output limits sort numerically in either direction.
Rounded provider limits carry a tilde, sort after exact values and never
win comparisons. The footer offers 10, 25, 50 and 100 rows
per page. Filters, sort direction, page size and page position travel in the URL.

Select up to three routes for comparison. The comparison aligns token
limits, comparable tariffs and scopes, capabilities, and route details.
**Differences only** hides matching rows. The table highlights the
largest exact limits and lowest displayed comparable tariffs when at
least two values differ. Open a model from comparison to check its evidence
and tariff conditions. The back control restores the comparison. You
can remove routes in either the selection tray or comparison. Model
details and comparisons have copyable links that resolve against the
catalog at that origin and path. An unavailable or ambiguous link displays
a message and keeps any comparison routes it can resolve.

If two models on the same provider route share a display name, the tray
and comparison headings show the exact API IDs. Browser Back, Escape and
Close preserve changes to the comparison selection when returning from
a detail page opened in the catalog. On short screens the column headers
scroll with the data.

Model details include text streaming, tool calling, parallel tool calls,
image and audio input, structured output, reasoning controls and prompt
caching. Where recorded, reasoning shows the effort values accepted by
the API, aliases, defaults, whether thinking is mandatory, and any
conditions on disabling it. A numeric effort range and a reasoning token
budget have different units. The filter requires a listed control. An
offer can list reasoning without specifying any controls.
Cache details include automatic and explicit modes, opt-in requirements,
minimum prompt size and available lifetimes where known. Tariffs list separate
cache and reasoning meters when recorded. A verified label for text
streaming or tool calling requires checked conformance for the exact
route profile. Documented means the serving API describes a feature.
Reported (`advertised`) means the provider's inventory lists it. Upstream
selection, credentials, region and quota can affect account access.

The browser omits optional features without approved evidence. A “Not
listed” cell in a comparison or table leaves support open. Filters also
ignore unlinked claims in older public projections. Independent stream
and tool checks retain their own qualification. Selecting a route here
adds it to a comparison. It never activates an account or sends a prompt.

Substitute `--demo` for `--source curation` to build a synthetic preview
with example prices, token bounds and credits. The draft build contains
all provider and model rows with their recorded tariffs. The public site uses
the reviewed projection described below.

Public builds also emit `/catalog/providers.json` at a stable path. This
display-only directory follows the same review and contains a schema version
and the provider ID, name and reviewed model counts. A client's directory
refresh can use this path without downloading the full browsing dataset.
Draft and synthetic builds omit it. Signed channel manifests and artifacts
have their own publication and verification flow.

## Understand prices and identity

A model is identified by its provider and exact API model ID. A route
identifies the protocol under that provider. Similar names, and the
same model available from more than one provider, remain separate
entries.

The [public review record](../../curation/browser-publication.toml) names
the developer for each model, using exact IDs for providers that host
other developers' models. The provider column identifies the serving
service. Developer names are shown in model details and comparisons as
well as the table. The [brand registry](../../site/brand-marks.toml)
maps provider marks by exact provider ID and display name, and
developer marks by the reviewed developer name. A hosted model keeps its
developer's mark. Distinct serving brands use their own identity, as
with Tencent and Tencent Cloud TokenHub, Google and Gemini, and Amazon
and Bedrock. EVREN uses the mark in its [qualification record](../../curation/evren-qualification.md).

The model table and provider directory share a 36 × 36 CSS-pixel frame.
Each image fits proportionally within a 26 × 26 canvas. Tencent uses
the compact symbol its [visual guide describes for small surfaces](https://www.tencent.net.cn/wp-content/uploads/2022/12/Tencent_Visual-Identity-Guideline_200323_compressed.pdf#page=17).
Names remain available as text and an unavailable image keeps its
allocated space. The public build test checks coverage for every
published provider and model developer.

The registry records the first-party reference, original download,
archive entry when applicable, and checked-in SHA-256 for each mark.
PNG renditions of icons preserve the original colors and proportions.
The build embeds the registry in the app module and serves the images
from the catalog's own origin. The footer links to the sources.
Artwork belongs to its respective owners.

The brand owners publish their own conditions for using artwork.
Keep those conditions with the source record when reviewing changes
to catalog placement or distribution. [AWS](https://aws.amazon.com/trademark-guidelines/) ·
[Anthropic](https://assets.claude.com/f7874b435aabdaee5f836e888b4439b9b56a934b.pdf) ·
[DeepSeek](https://github.com/deepseek-ai/awesome-deepseek-integration/blob/main/docs/_logo%20svg/guidelines.md) ·
[Google](https://about.google/brand-resource-center/guidance/) ·
[Kimi](https://www.kimi.ai/resources/kimi-brand) ·
[Meta](https://www.meta.com/brand/resources/meta/company-brand/) ·
[Mistral AI](https://mistral.ai/brand/) ·
[NVIDIA](https://www.nvidia.com/en-eu/about-nvidia/legal-info/logo-brand-usage/)

## Context and output capacity

The context window describes the named provider route. Give its source
priority over bounds published for the underlying checkpoint or another
host. A leading `~` marks the provider's published shorthand when its
exact usable capacity is unclear. Context sorting groups exact numbers
first, then shorthand, then unknown values in both directions. Shorthand
values are ordered by their published magnitudes within that group. A fixed
maximum output is recorded only when separately supported by the source.
For limits with dedicated evidence, the model detail links to it.
When an installed signed catalog still imposes a lower ceiling, the
browser shows the provider maximum and the retained setup limit separately.
NVIDIA Build route cards supply exact values through their
`specifications.contextLength` metadata. Fireworks details describe
usable context in shorthand when the serverless listing gives a
different nominal window.

The 2026-12-06 context review covers all 107 public routes. It records
72 exact context windows and 35 reported shorthand values. The
Relavium runtime obtains capacity from the resolved provider. Its
automatic compaction uses the provider's context limit, measured input
size and the reserved output budget. The website projection serves
model discovery and source inspection. [Runtime compaction and request limits](https://github.com/HodeTech/Relavium/blob/development/packages/core/src/engine/agent-session.ts)

## Lifecycle and account access

The public preview shows provider-reported lifecycle when the exact route
has a reviewed source. Deprecated models show a label and the announced
retirement date when available. Public builds reject retired models and
require a fresh selection review when the review date reaches a scheduled
retirement. Historical builds use their original review date. Details and
comparison show the reported status and details link to the source.
Account access and Relavium support vary by route.

## Tariff comparison

Summary and comparison amounts are in USD per million tokens. An exact
input and output pair is included when every non-held USD observation
that records input or output tokens has the same unconditioned pair
using that denominator, and those observations have no explicit date
or input-length bounds. Conditional input or output rates appear in the
tariff details alongside cache and reasoning meters. Tariff scope text
still applies. The comparison displays neither credit
conversions nor estimated costs. Zero is an explicit amount. Missing
rates and limits stay unknown.

Details show each observation's route, scope, currency or credit unit,
rate denominators, meter conditions, input-token bounds and validity
dates where recorded. Evidence links and timestamps come from the
associated source record. An observation-only label marks a held
record. The draft labels superseded observations as historical quotes.
Only the latest reviewed offers appear in the public build. A partial
tariff has some source observations outside the
public review scope, so the model has no summary or comparison amount.
Model links and comparisons identify the provider, route and entire exact
upstream ID. Old provider/model links resolve only if there is a single
matching deployment; ambiguous links ask the reader to choose a route.
See the [contributor runbook](../runbooks/contribute-catalog-data.md)
for how source evidence and tariff conditions are recorded.

## Public source review

The [2027-01-01 candidate](../../curation/model-coverage.md#inventory-refresh-2027-01-01)
includes 194 deployments across 20 providers and 350 price observations
on 187 deployments. Compared with signed setup 1/4 it adds 63 rows and
omits seven. These include two EVREN models, two OpenRouter variants,
two Together AI Qwen models and DeepInfra Ling 3.2 Flash. The archive
also contains the browser-only Kimi K3 TEE variant that lost its route. A link to the free
Muse Ember 1.1 route cannot select the paid route.
Feature-specific links identify the source for each exception to the
general capability citation. The browser shows conditional output limits
and shared context constraints without ranking them as fixed maxima.
The **Exact context and output limits** filter matches 105 cards. It requires
both numeric limits used by the custom-route CLI probe. A shared budget,
rounded label or per-mode output cap does not supply a fixed maximum.
Details identify the missing values before the API model ID. Account
permission and price admission still need separate checks.
Use **In signed setup 1/4** to see the 131 exact provider, route and model
combinations present in that release. The build checks the compressed
[setup bundle](../../releases/stable/1-4/offline.json) against the reviewed
digest before comparing IDs. The other 63 cards warn **Outside setup 1/4**.
Details and comparisons show the distinction. A local installation can
use an earlier generation. Account access and stream checks are independent.
Choose **Show tested streams** to restrict the current results to routes
with a recorded visible text stream. Three rows carry the **Stream tested**
badge. Provider documentation alone cannot qualify a stream. The
[route audit](model-coverage-2027-01-01.md) separates stream and tool proofs.
Fourteen rows flag account restrictions. Four legacy Bedrock routes show
**Existing customers only**. The other ten show **Check access**.
Details and comparisons link to the applicable policy. On ten Bedrock
Responses routes the structured output field explains when to disable
streaming for JSON Schema. Cache retention floors appear separately from
selectable durations. The four direct Kimi K3 cards show **Automatic TTL**.
Their API lets callers choose a retention period for automatic writes and
rejects explicit cache breakpoints. Direct SubQ Savant 1.5
and xAI Grok 5 Beta require early access and appear only in the draft.
The direct Savant cards explain how reasoning can use the entire output
budget before the model returns visible text. A recommended budget stays
outside the ranking of exact output limits.
The tariff details mark offers with explicit start or end times as
**Upcoming quote** or **Expired quote** outside the effective window.
The pricing filter includes **Token Plan credits** and **Free developer access**.
Open **View billing** for terms and a provider link. The four Token Plan
routes include an interactive-use restriction and a separate policy link.
Qwen3.8 Max and Flash show the Personal Edition discount. Neither billing
category enters numeric comparisons. Request notes explain which parameters to omit,
how to check reuse and where an API differs from another service tier.
Each note needs its own public citation and cannot qualify a capability filter.
An archived route stays outside the browser selection until its availability
warning has been reviewed. The draft shows historical details and hides **Copy ID** for archived routes.
The publication policy can approve an exact `documentation_pages` URL for
a model author's card without approving other pages on the same host.
OpenRouter details and comparisons show the active endpoint count, context
range, tool and structured output coverage. Parallel calls count only on
endpoints that list both tools and parallel calls. Each snapshot has a
model-specific source. The implicit caching flag and documented caching
controls can differ. An endpoint flag cannot prove a cache hit.
When cache support varies across active endpoints, the detail shows the
observed fraction. A matching prefix alone leaves the activation method open.
For MiMo V2.6 Pro the cache details link to the request and response
showing a hit without a cache setting. Removing the example citation
also removes that observation while preserving the pricing guide.
For Gemini Helium the shared context view labels the default output budget
separately from a fixed maximum. Direct Grok routes show the default
visible answer budget. Sorting by maximum output ignores both defaults.
Fireworks structured output details flag that JSON schema mode suppresses
reasoning output.
The browser identifies sources that require authentication,
including EVREN's model controls. The link identifies the endpoint. The site
never fetches account data. A partial price flag means one or more rates
were omitted from the public projection, including when no tier can be shown.
For a single unchanged quote that needs a public source, `price_confirmations` pins the SHA-256 of
the normalized browser price with its original citation. A separate public
API capture must match the provider, model and serving route. Any change
to the quote requires a fresh review. The original quote and its source
stay in the draft and billing input. Other approved tiers retain their own
citations. If two quotes need new sources, a single confirmation cannot
authorize either one.
Only the individually reviewed OpenRouter records in the
[publication policy](../../curation/browser-publication.toml) are included.
See the [comparison procedure](publisher-cli.md#reproduce-the-pinned-inputs).

### Earlier browser releases

The 2026-12-12 review covered 111 routes across 20 providers, with 202
tariff observations on 102 routes. The four [GPT-6.3 Astra routes](../../curation/model-coverage.md)
use OpenAI Responses, Bedrock Runtime Responses (US and global) and OpenRouter
Chat Completions. OpenRouter's `included_models` list limits publication to
this ID in that revision. The review covers the [individual listing](https://openrouter.ai/openai/gpt-6.3-astra)
and [single-model lookup](https://openrouter.ai/api/v1/model/openai/gpt-6.3-astra).
The full model feed remains outside the browser selection. Routed quotes are
observation-only. The provider mark comes from the [OpenRouter brand kit](https://openrouter.ai/brand).
Browser inclusion leaves the signed runtime and packaged CLI setup unchanged.

The Relavium Catalog maintainers approved the 2026-12-06 browser
publication of factual model identifiers, published limits and dated
tariffs with first-party attribution. The [review record](../../curation/browser-publication.toml)
lists eligible documentation hosts, exact public feeds and explicit
model exclusions. Each model links to its source. Each tariff credits
its source URL, method and observation time. The preview uses the
public issue tracker for correction and removal requests. Include the
provider, API model ID, route, affected fields and public evidence.

The first release covers 107 model routes across 19 providers, with 194
tariff observations on 98 routes. EVREN prices retain their published credit units and
observation-only status. The Bedrock projection extracts selected
dated, region-specific rates from the public AWS Price List and links
back to the published sources. The DeepInfra model inventory uses
public model documentation. Its rates from the full API list await
redistribution review. OpenRouter's API-list records await clarification
of the provider's automated copying and reuse terms. The Fireworks
serverless route for `gpt-oss-120b` and NVIDIA's deprecated hosted
`nvidia/nemotron-3-super-120b-a12b` route are outside the initial release.

The preview is published for browsing. Provider terms and third-party
rights apply to downstream reuse. Provider names identify
the sources and routes. The build contains editorially selected facts
and source links. Vendor text, bulk feeds, private contracts and
account responses stay outside those assets. See [AWS Price List](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/price-changes.html)
and [OpenRouter terms](https://openrouter.ai/terms).

## Deploy the public preview

For the [hosted browser](https://catalog.relavium.ai/catalog/) use the
[Hetzner deployment and rollback procedure](../runbooks/deploy-catalog-to-hetzner.md).
The following procedure describes the separate Pages rehearsal.

Build from a reviewed commit into a fresh directory.

```bash
release="$(mktemp -d)"
python3 -B scripts/build_catalog_site.py "$release/catalog" --source curation \
  --public-review curation/browser-publication.toml
```

The build compares the exact JSON projection against the reviewed
SHA-256 digest and fails before writing output if it changed. Review a
public data change, update the source record and digest in the same
commit, and use a clean checkout of that commit for deployment.
Place its generated files under `catalog/` on the existing Pages fixture
branch, preserving the versioned asset path in the output. Retain the
previous asset directories so cached pages can still load. Inspect the
full candidate diff and retain the existing rehearsal files. Match the
Pages deployment to the candidate commit, check the browser at
`/catalog/` and verify that the fixture artifact bytes are preserved.

The 2026-12-07 deployment publishes 19 providers and 107 reviewed models
through the display directory. The live response returned HTTP 200 and
matched all 1,507 generated bytes with SHA-256
`785d039c69d8fd7b1cbd453bbaa32974ac337077dcba4e831faa6ddaac641406`.
The versioned browser and earlier fixture trees remain on the same site.
[Provider directory](https://catalog.relavium.ai/catalog/providers.json) ·
[Pages deployment](https://github.com/HodeTech/relavium-catalog/actions/runs/47801628663)

The 2026-12-08 (Istanbul) follow-up publishes the reviewed source projection
from `53f59f4` in Pages commit `a5e4c1d`. It retains the same 19
providers, 107 model deployments and 1,507-byte directory, adding 26
Bedrock lifecycle source references. The new versioned projection
`8493ade7eea05c5170893493/catalog.json` is 221,900 bytes with SHA-256
`073d9c90276e1c3fc462f7aba7747d3899340653c4866eb3194d37e4cf0e488d`.
All 33 generated browser files and 15 existing fixture files returned
direct HTTP 200 with identical bytes on readback, completed at
2026-12-07T21:25:14Z. The source branch checks and Pages build passed.
The directory URL itself also returned the exact generated index.
This is a display publication only; it does not activate stable
signed catalog authority.
[Catalog checks](https://github.com/HodeTech/relavium-catalog/actions/runs/47922292672) ·
[Pages deployment](https://github.com/HodeTech/relavium-catalog/actions/runs/47922427373)

The lifecycle candidate adds statuses and existing evidence references to
26 Bedrock rows in the reviewed projection from publisher commit `0c4c472`.
The two Deprecated rows are `mistral.devstral-2-123b` and
`qwen.qwen3-coder-480b-a35b-v1:0`. AWS reported the other 24 as Active.
The candidate uses the same source records, tariff rows, provider directory
and exact deployment identities as the projection in Pages commit `b38fcc4`.
Its SHA-256 is `6f83c20c5f6aa5d9db051fc2fe6aa7b5ab0f918cda031ecc398fca08fd9f58d2`.
See the [Bedrock lifecycle follow-up](../../curation/qualification-2026-12-07.md#bedrock-lifecycle-follow-up).

The browser projection is an independent display format with a local
schema marker. The [prepared publication contract](prepared-publication.md)
defines the signed artifacts supplied to Relavium. Signed client
publication follows its own [integration prerequisites](../README.md#integration-prerequisites).
