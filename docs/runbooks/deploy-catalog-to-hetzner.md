# Operate catalog hosting on Hetzner

The first Hetzner release serves the reviewed browser at
`https://catalog.relavium.ai/catalog/` and its provider directory at
`https://catalog.relavium.ai/catalog/providers.json`. The short URL
`https://catalog.relavium.ai/` takes readers to the browser. The display
directory and the signed client feed have separate publication procedures.
See [the catalog browser reference](../reference/catalog-browser.md) for
the review that controls which records appear in the public build.

`https://catalog.relavium.com/` redirects permanently to the browser on
`catalog.relavium.ai`. Other paths redirect to the same path on the canonical
hostname. Query strings are preserved, including on the short URL. Clients
that fetch catalog files should use `catalog.relavium.ai` directly.

## Order the instance and reserve the hostname

| Hetzner resource | Initial selection |
| --- | --- |
| Cloud project | `relavium-production` |
| Server | `catalog-prod-01`, CX23 x86 in Falkenstein (`fsn1`) or Nuremberg (`nbg1`), Ubuntu 24.04 LTS |
| IP | Primary IPv4 for DNS and CI. Advertise IPv6 in DNS after checking reachability. |
| Backups | Enable the server backup option and deletion protection. |
| Firewall | TCP 80 and 443 from the internet, TCP 22 from the operator CIDR, and TCP 2222 for the restricted deploy listener. |

The 2026-12-14 budget for CX23, IPv4 and server backups is approximately
**€7.09/month before VAT** (€5.49 + €0.50 + 20% of the VM price). Confirm
the checkout price and capacity in your selected location. If CX23 is
unavailable, CAX11 is an Arm option at approximately €7.69/month on the same
basis. The catalog runs with Caddy and Python on either architecture.
The base deployment needs one server and uses its local disk.
[Server prices](https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/)
· [Primary IP prices](https://docs.hetzner.com/cloud/servers/primary-ips/overview/)
· [Backup prices](https://docs.hetzner.com/cloud/billing/faq/)

Attach the operator's public SSH key and the firewall when creating the server.
Use separate operator and CI keys. GitHub-hosted runners have changing egress
addresses, so port 2222 is public in this design. Enable that rule after
installing the deploy-only listener. The operator's normal SSH listener
stays behind the operator CIDR.
[Hetzner Firewall](https://docs.hetzner.com/cloud/firewalls/overview/)
· [GitHub runner networking](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#ip-addresses)

Add an `A` record for `catalog.relavium.ai` at the authoritative DNS provider
and point it to the VM IPv4. Use a short TTL during migration if offered.
If `AAAA` is configured, verify both protocols before production deployment.
Caddy also expects separate DNS records for the `catalog.relavium.com` alias
and the `catalog-staging.relavium.ai` rehearsal hostname. Point each to the
same origin when using this configuration.
Caddy obtains and renews the public certificate automatically once DNS and
the HTTP/HTTPS firewall rules are in place.
[Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https)

## Install and configure the VM

Start with a tested operator SSH session. Apply Ubuntu security updates and
verify the unattended security update policy. Install the official Caddy
package as a systemd service.
[Caddy installation on Ubuntu](https://caddyserver.com/docs/install#debian-ubuntu-raspbian)

Copy the files in `infra/hetzner/` from the reviewed commit to the operator's
working directory on the VM. Run the following commands there on initial setup.

```sh
sudo useradd --system --user-group --shell /bin/sh --no-create-home catalog-deploy
sudo usermod -aG catalog-deploy caddy
sudo install -d -o catalog-deploy -g catalog-deploy -m 0750 \
  /srv/relavium-catalog /srv/relavium-catalog/assets /srv/relavium-catalog/releases
sudo install -d -o root -g root -m 0755 /srv/relavium-catalog-wire/stable
sudo install -D -m 0644 catalog-deploy.py /usr/local/libexec/catalog-deploy.py
sudo install -m 0644 catalog-deploy-sshd.conf /etc/ssh/catalog-deploy-sshd.conf
sudo install -m 0644 catalog-deploy-sshd.service /etc/systemd/system/
sudo install -m 0644 Caddyfile /etc/caddy/Caddyfile
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl restart caddy
```

Generate a dedicated Ed25519 CI key in operator custody. Install the public
key in `/etc/ssh/catalog-deploy.keys`, one line prefixed with `restrict `.
Set ownership to root and mode to 0644. The listener restricts login to
`catalog-deploy` and invokes only the browser uploader. That account owns the
browser release directory and has no sudo access. Run
`sudo systemctl daemon-reload` and
`sudo systemctl enable --now catalog-deploy-sshd.service`. Then enable the
TCP 2222 firewall rule and test that an SSH command other than `publish` is
rejected. Check both Caddy and the deploy listener in `journalctl`.

## Configure and run the GitHub deployment

The catalog repository uses environment `catalog-hetzner-production` with
deployments restricted to `development`. Its required reviewer is
`cemililik`, self-approval is allowed for the sole operator, and administrator
bypass is disabled. The workflow also checks the original dispatch actor
and the actor initiating each re-run. On manual dispatch it runs the existing
catalog checks and builds a downloadable artifact before requesting approval
for the deploy job. To add a release operator, give them repository Write
access, add their login to both workflow checks in a reviewed PR, and add
them as an environment reviewer if they should also approve releases.
[GitHub deployment environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)

| Setting | Value |
| --- | --- |
| Environment variable `CATALOG_DEPLOY_HOST` | VM's public IPv4 |
| Environment variable `CATALOG_KNOWN_HOSTS` | Line in the form `[VM_IPV4]:2222 ssh-ed25519 AAAA...` using the public host key from `/etc/ssh/ssh_host_ed25519_key.pub`, obtained through the trusted console or operator session |
| Environment secret `CATALOG_DEPLOY_KEY` | Dedicated CI private key |

Before the first release with the custom 404 page, install the matching
`infra/hetzner/catalog-deploy.py` at `/usr/local/libexec/catalog-deploy.py`.
Update the catalog host block in the active Caddy configuration, keeping
other sites and imports on the same server. Validate it with `caddy validate`
and reload Caddy before dispatching the workflow. Older browser releases
without `404.html` continue to return a plain 404.

Once the workflow is in the default branch and TLS is verified, open
**Deploy catalog browser to Hetzner** in GitHub Actions, select
`development`, run it and approve the production job. The uploader stages
the build, keeps the older versioned assets available for open pages and
switches the live release in one filesystem operation. The workflow fetches every published file over
the public hostname and compares its bytes against the artifact. It expects
HTTP 200 for published pages and assets and HTTP 404 for an unknown browser
route. Keep the GitHub Pages URL available while checking
the new site and any consumers that use the existing provider-directory URL.
Switch those consumers separately once verified.

For an initial smoke test, open the browser, try a bookmarked model detail
or comparison URL, and check the provider directory and a missing asset.
Check HTTPS from a second network after cutover. Set an external uptime
check for `/catalog/` and `/catalog/providers.json` and watch VM disk usage
as browser assets and signed generations accumulate.

## Restore a browser release

The deploy job prints the published release directory. Use
`readlink /srv/relavium-catalog/current` to see the live release. If external
readback fails after the switch, inspect the live state and logs before
retrying. Use the following command to restore a verified browser release.

```sh
sudo -u catalog-deploy /usr/bin/python3 -I /usr/local/libexec/catalog-deploy.py rollback release-REPLACE_WITH_ID
```

Recheck the browser and provider directory through HTTPS. Keep a copy of
the known-good artifact and server configuration outside the VM, then
test restore onto a replacement before relying on it. Hetzner server backups
cover the server disk. Separately attached Volumes need their own backup
procedure. Review old browser releases and asset versions periodically and
allow time for older cached pages before pruning their assets.
[Hetzner backup and snapshot coverage](https://docs.hetzner.com/cloud/servers/backups-snapshots/faq/)

## Qualify the signed feed separately

The Caddy config serves `/v1/` from a separate operator-owned directory.
The public rehearsal hostname `catalog-staging.relavium.ai` has its own
operator-owned root at `/srv/relavium-catalog-wire/staging` and a no-index
header. Use it only for synthetic fixtures. Keep test roots and offline
exchanges outside the served directory.
Use the existing synthetic rotation builder to stage a baseline and two
generations. Put its `v1/` directory under the staging wire root and advance
the phases at the same hostname. Follow the repository's
[rotation rehearsal](rehearse-pages-delivery.md#rehearse-a-key-and-generation-rotation)
and [promotion and recovery runbook](promote-and-recover-a-catalog.md).

| URL or condition | Expected response |
| --- | --- |
| Mutable key and manifest pointers | `no-cache, must-revalidate`, validators present, an old validator returns current bytes after an update |
| Versioned keys, snapshots and bundles | Long cache lifetime with `immutable`, exact bytes retained |
| `.json.gz` object | `application/gzip` and identity HTTP encoding |
| Missing or unpublished feed file | Direct `404` with `Cache-Control: no-store` |

Read back bytes, validators and response headers after each of the three
publication steps from independent networks. Verify the installed client
with a second generation and rehearse interrupted promotion. Use a
protected operator to serialize writes, restore missing assets exactly and
publish signed forward corrections. A browser rollback changes only the
browser release. Retain the signed artifacts and receipts independently and
complete catalog qualification before activating the stable feed.

For stable operation, take the verified release receipt as the upload list.
Stage each file outside the public `v1/` tree on the same filesystem.
Rename new immutable files into place once their size and digest match.
Check occupied paths before writing. Advance each pointer with a separate
atomic rename after public readback of the preceding step. Keep the previous
generation's immutable paths at the same URLs. When automating this flow,
use a separate writer and GitHub environment for the signed feed. The
signer and trust roots stay in their independent custody.

### Hosted rehearsal on 2026-12-14

The staging host served synthetic generations 1 and 2 from the CLI test
publisher. The CLI downloader and installer were exercised with test trust
roots and a temporary SQLite store at Relavium checkout `33340cdcb`.
The first generation remained installed while generation 2's immutable
files and then its new key set became available. Updating the manifest
installed generation 2. A subsequent conditional refresh retained it.

All four views were read back byte for byte from the operator network and
from a [GitHub-hosted runner](https://github.com/HodeTech/relavium-catalog/actions/runs/49283554454).
Both networks checked pointer revalidation, direct `404` responses,
long-lived caching for immutable files, and identity transport for the gzip
objects. A controlled missing-object exercise on staging left generation 1
installed. Replacing the exact gzip bytes allowed the same test reader to
install generation 2. The fixture signatures expire on 2026-12-20.
These results cover the synthetic test environment only.

The main site and portal can use separate hostnames and services as they
become ready. Choose the portal's compute, database and backup arrangement
after its requirements are known. Keep its deployment credentials and
data separate from the catalog.
