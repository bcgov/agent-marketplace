# Subnet snapshot format

`map_spoke_subnets.py --snapshot` and `render_subnet_treemap.py --input` both read the JSON that a live run writes as `<env>-subnets.json`. It is processed data, not raw `az` output; resource or subnet CSV exports from the portal are not accepted.

A fictional, complete example is in [example-subnets.json](../assets/example-subnets.json). Use it to try the scripts without Azure access.

## Top level

| Key | Meaning |
|---|---|
| `environment` | Environment label |
| `capturedAt` | Capture date, `YYYY-MM-DD` |
| `captureSource` | `live_az`, or a label; values starting `planned_target` mark a plan |
| `subscriptionName` | Display name |
| `vnet` | `name`, `resourceGroup`, `location`, `addressPrefixes` (list), `totalIps`, `allocatedIps`, `freeIps`, `deployedBy`, optional `controlOwner` |
| `subnets` | List of rows |

## Subnet row

| Key | Meaning |
|---|---|
| `name`, `cidr` | Subnet name and range |
| `total_ips`, `usable_ips` | Usable is total minus 5 Azure-reserved |
| `net_aca_ips` | Container Apps capacity, or `""` |
| `ip_configs`, `sals` | Counts of IP configurations (not always addresses in use) and service association links |
| `delegations` | Service name, or `none` |
| `nsg` | Security group name |
| `control_owner`, `resources`, `recommendation` | Free text |

The mapping scripts don't recalculate totals or check input. After editing a snapshot by hand, validate it first:

```bash
python3 scripts/validate_snapshot.py <snapshot.json>
```

## Try it

Run from the skill folder:

```bash
python3 scripts/validate_snapshot.py assets/example-subnets.json
python3 scripts/map_spoke_subnets.py --resource-group example-networking --vnet-name example-vwan-spoke   --env-label example --snapshot assets/example-subnets.json --out-dir out
python3 scripts/render_subnet_treemap.py --input out/example-subnets.json --out-dir out
```
