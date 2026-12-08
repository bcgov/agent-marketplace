---
name: planning-alz-subnets
description: "Inventories live B.C. Gov Azure Landing Zone spoke VNets and subnets, separates Public Cloud platform-owned resources from app-team-managed subnets, sizes Container Apps, Private Endpoints, Bastion, VM, and Application Gateway subnets accurately, and generates .md, .mmd, .csv, and .json subnet maps. Use when mapping IP allocations, diagnosing /24 spoke exhaustion, deciding which subnets to resize or repurpose, or refreshing docs/architecture/subnet-map/."
owner: richfrem
tags: [azure, networking, landing-zone, subnets]
---

# Planning ALZ Subnets

Discover live spoke VNet allocations, separate Landing Zone platform boundaries from app-team-controlled subnets, analyze right-sizing, and generate repeatable `.md`, `.mmd`, `.csv`, and `.json` subnet maps.

## Use When
- Mapping IP allocations in an Azure Landing Zone spoke VNet.
- Diagnosing exhaustion of a /24 spoke.
- Deciding which subnets to resize or repurpose, or refreshing a subnet map.

## Don't Use When
- Designing hub networking or changing the platform-owned VNet address space (raise a Public Cloud request).
- Applying network changes: this skill inventories, sizes and documents.
- Creating subnets, NSGs or delegations, or debugging deployment errors (use `azure-networking`).

## Workflow
### Control Boundaries
| Layer | Owner | Can App Team Modify? |
|---|---|---|
| Hub-peered VNet & `addressSpace` (`abc123-<env>-vwan-spoke` in `<product>-<env>-networking`) | **BC Gov Public Cloud** (`azure-lz-vending-live`) | **No** — adding a new CIDR prefix requires a Public Cloud request |
| `AzureBastionSubnet` | **App Team (Bastion bootstrap)** | **Name & `/26` min locked by Microsoft** (older legacy deployments may be grandfathered) |
| Workload & PE Subnets (`snet-...-app`, `snet-...-pe`, `snet-...-vm`, `snet-...-powerplatform`, `snet-...-appgw`) | **App Team (Terraform / CLI)** | **Yes** — empty subnets can be edited in-place; occupied subnets require migrating/recreating attached resources. Power Platform-delegated subnets can't be resized |

### Right-Sizing Rules
1. **5 Azure reserved IPs per subnet:** usable IPs = `2^(32 - prefix) - 5`.
2. **Container Apps Environment (Workload Profiles):** Microsoft reserves `14` total addresses in its `/27`/`/26` sizing table (`18` net in `/27`, `50` net in `/26`, `498` net in `/23`). **Never** allocate a dedicated `/27` CAE per single app without isolation need—share one `/26` internal CAE.
3. **Application Gateway (`WAF_v2`):** `/27` **project minimum** (`27` usable; Microsoft strongly recommends `/24` for full 125-instance `WAF_v2` autoscale/maintenance). Size to accommodate `max_capacity` instances + private frontend + 5 Azure reserved IPs. Delegation to `Microsoft.Network/applicationGateways` is required specifically for **private (network-isolated)** Application Gateway deployments.
4. **Private Endpoints (`snet-...-pe`):** Size according to planned endpoint IP count and growth (`/27` gives `27` usable IPs; `/26` gives `59` usable IPs).
5. **Jumpbox VM (`snet-...-vm`):** Uses 1 IP per VM NIC; `/28` (`11` usable) conserves `/24` space; `/27` (`27` usable) when space is plentiful.
6. **Power Platform VNet Integration (`Microsoft.PowerPlatform/enterprisePolicies`):** Microsoft Learn recommends `25–30` IPs for production (`/27`–`/26`) and `6–10` IPs for non-prod (`/28` = `11` usable) in paired regions. A subnet delegated to Power Platform can't have its range changed, even when empty ([Microsoft Learn](https://learn.microsoft.com/power-platform/admin/vnet-support-overview)). *(See [ideal-spoke-subnet-architecture.md](references/ideal-spoke-subnet-architecture.md) for official Microsoft Learn links.)*

```bash
python3 scripts/map_spoke_subnets.py \
  --resource-group abc123-test-networking \
  --vnet-name abc123-test-vwan-spoke \
  --env-label abc123-test \
  --out-dir docs/architecture/subnet-map
```

Add `--dry-run` to preview without calling Azure or writing files.

### Scripts & Templates
- [scripts/map_spoke_subnets.py](scripts/map_spoke_subnets.py) — Queries live Azure (`az`) or a JSON snapshot and renders `<env>-subnet-map.md`, `<env>-subnet-map.mmd`, `<env>-subnets.csv`, and `<env>-subnets.json`.
- [scripts/render_subnet_treemap.py](scripts/render_subnet_treemap.py) — Renders an HTML page with a proportional treemap colored by role (Workload, Ingress, Management; palette validated for colorblind readers), a legend and an address-ordered table that shows the free reserve. `--self-contained` inlines plotly.js for offline viewing; `--png` needs `kaleido` and a local Chrome. Dependencies: [requirements.in](assets/requirements.in.txt) / [requirements.txt](assets/requirements.txt).
- [scripts/validate_snapshot.py](scripts/validate_snapshot.py) — Checks a snapshot's structure and IP math before `--snapshot` or `--input`.
- [references/snapshot-format.md](references/snapshot-format.md) — Input JSON format for `--snapshot` and `--input`, with a fictional [example](assets/example-subnets.json).
- [references/ideal-spoke-subnet-architecture.md](references/ideal-spoke-subnet-architecture.md) — Expert `/24` spoke right-sizing blueprint (fits ACA, Bastion, PE, VM, AppGW + 48 free IPs in one `/24`).
- [references/migrating-and-repurposing-subnets.md](references/migrating-and-repurposing-subnets.md) — Reclaiming space: environment consolidation, VM subnet resize, reallocation and private endpoint subnet shrink.
- [assets/subnet-map.md.tmpl.txt](assets/subnet-map.md.tmpl.txt) — Markdown report template.
- [assets/subnet-map.mmd.tmpl.txt](assets/subnet-map.mmd.tmpl.txt) — Mermaid flowchart template.

### Optional Treemap Dependencies

Install the optional Plotly/Kaleido visual dependencies into your virtual environment before running `render_subnet_treemap.py`:

```bash
pip install -r assets/requirements.txt
python3 scripts/render_subnet_treemap.py \
  --input docs/architecture/subnet-map/abc123-test-target-subnets.json \
  --out-dir docs/architecture/subnet-map
```

### Planning Review
Always do this; the scripts do not do it for you.

1. Before recommending sizes, ask which services the team expects to add and how much they will grow.
2. After mapping, report to the user:
   - whether at least one contiguous `/27` is still unallocated (a free-address total does not show this);
   - subnets that look oversized or undersized for current and future needs;
   - what each resize would involve: services must be removed first, so say what stops and for how long;
   - answers to the decision checklist in the ideal spoke subnet architecture reference.
3. Recommend; the team decides. Do not apply network changes.

## Rules
1. Always pass `--subscription` (or resolve the active subscription explicitly and record it in metadata) so discovery never mixes VNets across subscriptions.
2. Match Azure attachments using normalized full Azure resource IDs, never trailing resource names alone.
3. Inspect `ipConfigurations`, `serviceAssociationLinks`, `delegations`, Bastion hosts, Application Gateways, Container Apps, and Private Endpoints before declaring any subnet empty or oversized.
4. Never print secrets or raw subscription/tenant IDs in skill prose; read them from `.env` or `az account show`.
5. **Plan for future state, not day-one only:** never allocate 100% of a `/24` spoke—keep at least one `/27` (`32` IPs) unallocated for a future gateway/service, and empty a subnet before shrinking (`InUsePrefixCannotBeDeleted`).

## Examples
- "Why is our test spoke out of IP addresses?" -> run the subnet map, then compare against the right-sizing rules.
- "Refresh the subnet map for dev" -> run `scripts/map_spoke_subnets.py`, with `--dry-run` first to preview.

## Edge Cases
- `ip_configs` counts IP configurations, which can be lower than the addresses Azure has in use (for example on Azure Bastion). Check the portal's Available IPs before relying on free space.
- Run `pytest scripts/test_map_spoke_subnets.py`.
- Confirm every subnet CIDR (`addressPrefix` and `addressPrefixes`), `ipConfigCount`, `salCount`, delegation, and resource matches live `az network vnet subnet list`.

- Azure CLI not signed in: run `az login`, or pass `--snapshot` with a captured JSON file.

## References
- [Ideal spoke subnet architecture](references/ideal-spoke-subnet-architecture.md)
- [Migrating and repurposing subnets](references/migrating-and-repurposing-subnets.md)
