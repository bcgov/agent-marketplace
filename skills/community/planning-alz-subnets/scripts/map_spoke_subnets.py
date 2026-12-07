"""Live Azure spoke subnet discovery and map generator.

Purpose:
    Queries a B.C. Gov Azure Landing Zone spoke VNet via Azure CLI (or reads an
    exported JSON snapshot) and generates standardized Markdown, Mermaid, CSV,
    and JSON subnet maps plus right-sizing recommendations.

Usage Example:
    python3 scripts/map_spoke_subnets.py \
      --resource-group abc123-test-networking \
      --vnet-name abc123-test-vwan-spoke \
      --env-label abc123-test \
      --out-dir docs/architecture/subnet-map

Key Input Dependencies:
    - Azure CLI (`az`) authenticated to the target subscription (unless `--snapshot` is used)
    - Templates:
        - `assets/subnet-map.md.tmpl.txt`
        - `assets/subnet-map.mmd.tmpl.txt`

Function Index:
    - `run_az_json(args: list[str], subscription: str | None = None) -> Any`
    - `cidr_total_ips(cidr: str) -> int`
    - `_normalize_id(resource_id: str | None) -> str`
    - `_resource_name_from_id(resource_id: str | None) -> str`
    - `_escape_mermaid(text: str) -> str`
    - `_escape_md_cell(text: str) -> str`
    - `_safe_node_id(name: str, idx: int) -> str`
    - `_subnet_prefixes(subnet: dict[str, Any]) -> list[str]`
    - `_index_resources(envs, apps, pes, nics, bastions, appgws) -> dict[str, list[str]]`
    - `classify_subnet(subnet: dict[str, Any], resources: dict[str, list[str]], app_counts: dict[str, int]) -> dict[str, Any]`
    - `build_sizing_notes(rows: list[dict[str, Any]], free_ips: int) -> str`
    - `_build_output_payloads(data: dict[str, Any], env_label: str) -> dict[str, str]`
    - `render_outputs(data: dict[str, Any], out_dir: Path, env_label: str) -> None`
    - `collect_live_data(rg: str, vnet_name: str, env_label: str, subscription: str | None = None) -> dict[str, Any]`
    - `main() -> int`
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import ipaddress
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from string import Template
from typing import Any


TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "assets"
CSV_FIELDNAMES = [
    "name", "cidr", "total_ips", "usable_ips", "net_aca_ips",
    "ip_configs", "sals", "delegations", "nsg",
    "control_owner", "resources", "recommendation",
]


# Run an `az` CLI command with optional explicit subscription and parse JSON output.
def run_az_json(args: list[str], subscription: str | None = None) -> Any:
    """Run an `az` CLI command and parse its JSON output."""
    # On Windows the CLI is az.cmd, which subprocess cannot launch by the bare name.
    cmd = [shutil.which("az") or "az", *args]
    if subscription:
        cmd.extend(["--subscription", subscription])
    cmd.extend(["-o", "json"])
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Azure CLI failed ({' '.join(cmd)}): {proc.stderr.strip()}")
    return json.loads(proc.stdout or "[]")


# Calculate total IPv4 addresses in a CIDR block.
def cidr_total_ips(cidr: str) -> int:
    """Return total IPv4 address count for a CIDR block."""
    return ipaddress.ip_network(cidr, strict=False).num_addresses


# Normalize an Azure resource ID for case-insensitive exact matching across VNets.
def _normalize_id(resource_id: str | None) -> str:
    """Normalize an Azure resource ID by stripping trailing slashes and lowercasing."""
    return (resource_id or "").strip().rstrip("/").lower()


# Extract the trailing resource name from an Azure resource ID for display.
def _resource_name_from_id(resource_id: str | None) -> str:
    """Extract the trailing resource name from an Azure resource ID."""
    if not resource_id:
        return "none"
    return resource_id.rstrip("/").split("/")[-1]


# Escape quotes and angle brackets for Mermaid node labels.
def _escape_mermaid(text: str) -> str:
    """Escape characters that can break Mermaid quoted node labels."""
    return (
        text.replace('"', "&quot;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("[", "(")
        .replace("]", ")")
    )


# Escape pipe characters for Markdown table cells.
def _escape_md_cell(text: str) -> str:
    """Escape pipe characters so Markdown table columns stay aligned."""
    return text.replace("|", "\\|")


# Generate a deterministic Mermaid-safe node identifier.
def _safe_node_id(name: str, idx: int) -> str:
    """Return a valid Mermaid node identifier."""
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", name)
    return f"S{idx}_{cleaned}"


# Extract all CIDR prefixes from `addressPrefixes`, `addressPrefix`, or `prefix`.
def _subnet_prefixes(subnet: dict[str, Any]) -> list[str]:
    """Return all CIDR prefixes configured on an Azure subnet."""
    prefixes = subnet.get("addressPrefixes") or []
    single = subnet.get("addressPrefix") or subnet.get("prefix")
    if not prefixes and single:
        prefixes = [single]
    return [str(p) for p in prefixes if p]


# Index all discovered Azure resources by full normalized subnet resource ID.
def _index_resources(
    envs: list[dict[str, Any]],
    apps: list[dict[str, Any]],
    pes: list[dict[str, Any]],
    nics: list[dict[str, Any]],
    bastions: list[dict[str, Any]],
    appgws: list[dict[str, Any]],
) -> tuple[dict[str, list[str]], dict[str, int]]:
    """Map normalized subnet IDs to resource descriptions and app counts."""
    by_subnet: dict[str, list[str]] = {}
    apps_by_env: dict[str, list[str]] = {}
    app_counts: dict[str, int] = {}

    for app in apps:
        env_id = _normalize_id(app.get("envId"))
        if env_id:
            apps_by_env.setdefault(env_id, []).append(app["name"])

    for env in envs:
        snet_id = _normalize_id(env.get("subnetId"))
        env_apps = apps_by_env.get(_normalize_id(env.get("id")), [])
        app_counts[snet_id] = app_counts.get(snet_id, 0) + len(env_apps)
        app_list = ", ".join(env_apps) or "no apps"
        by_subnet.setdefault(snet_id, []).append(
            f"{env['name']} (ILB {env.get('staticIp', 'n/a')}): {app_list}"
        )

    nic_ips = {
        _normalize_id(nic.get("peId")): nic.get("privateIp")
        for nic in nics
        if nic.get("peId") and nic.get("privateIp")
    }
    for pe in pes:
        snet_id = _normalize_id(pe.get("subnetId"))
        ip = pe.get("ip") or nic_ips.get(_normalize_id(pe.get("id")), "n/a")
        by_subnet.setdefault(snet_id, []).append(f"{pe['name']} ({ip})")

    for bastion in bastions:
        snet_id = _normalize_id(bastion.get("subnetId"))
        if snet_id:
            by_subnet.setdefault(snet_id, []).append(f"{bastion['name']} ({bastion.get('sku', 'Bastion')})")

    for gw in appgws:
        snet_id = _normalize_id(gw.get("subnetId"))
        if snet_id:
            by_subnet.setdefault(snet_id, []).append(f"{gw['name']} ({gw.get('sku', 'WAF_v2')})")

    for nic in nics:
        if not nic.get("peId"):
            snet_id = _normalize_id(nic.get("subnet"))
            by_subnet.setdefault(snet_id, []).append(
                f"{nic['name']} ({nic.get('privateIp', 'n/a')})"
            )
    return by_subnet, app_counts


# Classify a subnet's IP capacity, ownership boundary, and right-sizing note.
def classify_subnet(
    subnet: dict[str, Any],
    resources: dict[str, list[str]],
    app_counts: dict[str, int],
) -> dict[str, Any]:
    """Classify a subnet's IP math, control owner, and right-sizing recommendation."""
    name = subnet["name"]
    snet_id = _normalize_id(subnet.get("id"))
    prefixes = _subnet_prefixes(subnet)
    ipv4_prefixes = [p for p in prefixes if ":" not in p]
    total = sum(cidr_total_ips(p) for p in ipv4_prefixes)
    usable = sum(max(cidr_total_ips(p) - 5, 0) for p in ipv4_prefixes)
    delegations = subnet.get("delegations") or []
    is_aca = "Microsoft.App/environments" in delegations
    net_aca: int | str = sum(max(cidr_total_ips(p) - 14, 0) for p in ipv4_prefixes) if is_aca else ""
    res_list = resources.get(snet_id, [])
    ip_configs = subnet.get("ipConfigCount", 0)
    sals = subnet.get("salCount", 0)
    has_pe = any("pe-" in r.lower() or "privateendpoint" in r.lower() for r in res_list)

    if not res_list and (ip_configs > 0 or sals > 0):
        res_text = f"unmatched attachments ({ip_configs} ipConfigs, {sals} SALs — inspect subnet)"
    elif ip_configs > len(res_list) and not is_aca:
        res_text = f"{'; '.join(res_list)} (+ unmatched attachments: {ip_configs} ipConfigs total)"
    else:
        res_text = "; ".join(res_list) if res_list else "none"

    if name == "AzureBastionSubnet":
        owner = "app_team (MS /26 min locked)"
        action = "Locked at /26 minimum for current Azure Bastion deployments."
    elif is_aca and total == 32:
        owner = "app_team (assumed)"
        count = app_counts.get(snet_id, 0)
        action = (
            f"Consolidation candidate (Option A): {count} app(s) detected; verify jobs, "
            "isolation, and shared CAE capacity before migrating."
        )
    elif has_pe and total >= 64:
        owner = "app_team (assumed)"
        action = (
            f"Currently {ip_configs} ipConfigs on /26; verify planned PE growth before "
            "sizing future PE subnets to /27 (27 usable)."
        )
    else:
        owner = "app_team (assumed)"
        action = "Keep current CIDR."

    return {
        "name": name,
        "cidr": ", ".join(prefixes) if prefixes else "none",
        "total_ips": total,
        "usable_ips": usable,
        "net_aca_ips": net_aca,
        "ip_configs": ip_configs,
        "sals": sals,
        "delegations": ", ".join(delegations) if delegations else "none",
        "nsg": _resource_name_from_id(subnet.get("nsg")),
        "control_owner": owner,
        "resources": res_text,
        "recommendation": action,
    }


# Build concise Markdown right-sizing bullets from classified subnet rows.
def build_sizing_notes(rows: list[dict[str, Any]], free_ips: int) -> str:
    """Build concise Markdown right-sizing bullets from classified subnet rows."""
    lines = [f"- **Unallocated VNet IPv4 space:** `{free_ips}` free IPs."]
    for row in rows:
        lines.append(
            f"- **`{row['name']}` (`{row['cidr']}`, `{row['total_ips']}` IPs):** {row['recommendation']}"
        )
    return "\n".join(lines)


# Render all four file payloads in memory before writing to disk.
def _build_output_payloads(data: dict[str, Any], env_label: str) -> dict[str, str]:
    """Render Markdown, Mermaid, CSV, and JSON file contents in memory."""
    rows: list[dict[str, Any]] = data["subnets"]
    md_name = f"{env_label}-subnet-map.md"
    mmd_name = f"{env_label}-subnet-map.mmd"
    csv_name = f"{env_label}-subnets.csv"
    json_name = f"{env_label}-subnets.json"

    is_planned = str(data.get("captureSource", "")).startswith("planned_target")
    inventory_heading = "Planned Subnet & IP Allocation Inventory" if is_planned else "Live Subnet & IP Allocation Inventory"
    resources_col = "Planned Resources" if is_planned else "Live Resources"
    configs_col = "Target `ipConfigs` / `SALs`" if is_planned else "Live `ipConfigs` / `SALs`"

    table_header = (
        f"| Subnet | CIDR | Total IPs | Usable / Net ACA | {configs_col} | "
        f"Delegation | NSG | {resources_col} |\n"
        "|---|---|---:|---:|---:|---|---|---|"
    )
    table_rows = [
        f"| `{_escape_md_cell(r['name'])}` | `{_escape_md_cell(r['cidr'])}` | {r['total_ips']} | "
        f"`{r['usable_ips']}`" + (f" (`{r['net_aca_ips']}` ACA)" if r["net_aca_ips"] != "" else "") +
        f" | `{r['ip_configs']}` / `{r['sals']}` | `{_escape_md_cell(r['delegations'])}` | "
        f"`{_escape_md_cell(r['nsg'])}` | {_escape_md_cell(r['resources'])} |"
        for r in rows
    ]

    md_tmpl = Template((TEMPLATE_DIR / "subnet-map.md.tmpl.txt").read_text(encoding="utf-8"))
    md_text = md_tmpl.substitute(
        env_label=env_label,
        capture_source=data.get("captureSource", "live_az"),
        captured_at=data["capturedAt"],
        subscription_name=data.get("subscriptionName", "unknown"),
        vnet_name=data["vnet"]["name"],
        vnet_rg=data["vnet"]["resourceGroup"],
        address_prefixes=", ".join(data["vnet"]["addressPrefixes"]),
        total_ips=data["vnet"]["totalIps"],
        free_ips=data["vnet"]["freeIps"],
        deployed_by=data["vnet"]["deployedBy"],
        vnet_owner=data["vnet"].get("controlOwner", "bcgov_public_cloud (assumed)"),
        mmd_filename=mmd_name,
        csv_filename=csv_name,
        json_filename=json_name,
        inventory_heading=inventory_heading,
        subnet_table="\n".join([table_header, *table_rows]),
        sizing_notes=build_sizing_notes(rows, data["vnet"]["freeIps"]),
    )

    nodes, edges = [], []
    for idx, r in enumerate(rows):
        nid = _safe_node_id(r["name"], idx)
        label = "<br/>".join([
            _escape_mermaid(r["name"]),
            _escape_mermaid(f"{r['cidr']} ({r['total_ips']} IPs | {r['usable_ips']} usable)"),
            _escape_mermaid(f"Owner: {r['control_owner']} | NSG: {r['nsg']}"),
            _escape_mermaid(r["resources"]),
        ])
        nodes.append(f'    {nid}["{label}"]')
        edges.append(f"  VNet --> {nid}")

    mmd_tmpl = Template((TEMPLATE_DIR / "subnet-map.mmd.tmpl.txt").read_text(encoding="utf-8"))
    mmd_text = mmd_tmpl.substitute(
        vnet_name=_escape_mermaid(data["vnet"]["name"]),
        vnet_rg=_escape_mermaid(data["vnet"]["resourceGroup"]),
        address_prefixes=_escape_mermaid(", ".join(data["vnet"]["addressPrefixes"])),
        total_ips=data["vnet"]["totalIps"],
        allocated_ips=data["vnet"]["allocatedIps"],
        free_ips=data["vnet"]["freeIps"],
        deployed_by=_escape_mermaid(str(data["vnet"]["deployedBy"])),
        subnet_nodes="\n".join(nodes),
        subnet_edges="\n".join(edges),
    )

    csv_buf = io.StringIO()
    writer = csv.DictWriter(csv_buf, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()
    writer.writerows(rows)

    return {
        md_name: md_text,
        mmd_name: mmd_text,
        csv_name: csv_buf.getvalue(),
        json_name: json.dumps(data, indent=2) + "\n",
    }


# Write all rendered files atomically via temp files so partial failures don't mix outputs.
def render_outputs(data: dict[str, Any], out_dir: Path, env_label: str) -> None:
    """Render Markdown, Mermaid, CSV, and JSON subnet maps into `out_dir`."""
    payloads = _build_output_payloads(data, env_label)
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_paths: list[tuple[Path, Path]] = []
    for filename, content in payloads.items():
        target = out_dir / filename
        tmp = out_dir / f".{filename}.tmp"
        tmp.write_text(content, encoding="utf-8")
        tmp_paths.append((tmp, target))
    for tmp, target in tmp_paths:
        os.replace(tmp, target)


# Collect live VNet, subnet, CAE, PE, Bastion, AppGW, and NIC state via `az`.
def collect_live_data(
    rg: str,
    vnet_name: str,
    env_label: str,
    subscription: str | None = None,
) -> dict[str, Any]:
    """Query live Azure resources and assemble normalized VNet/subnet inventory."""
    acct = run_az_json(["account", "show", "--query", "{id:id,name:name}"], subscription)
    sub_id = subscription or acct["id"]
    sub_name = acct.get("name", "unknown")

    vnet = run_az_json([
        "network", "vnet", "show", "-g", rg, "-n", vnet_name,
        "--query", "{name:name,rg:resourceGroup,location:location,addressPrefixes:addressSpace.addressPrefixes,tags:tags}",
    ], sub_id)
    subnets = run_az_json([
        "network", "vnet", "subnet", "list", "-g", rg, "--vnet-name", vnet_name,
        "--query", "[].{id:id,name:name,prefix:addressPrefix,addressPrefixes:addressPrefixes,nsg:networkSecurityGroup.id,delegations:delegations[].serviceName,ipConfigCount:length(ipConfigurations || `[]`),salCount:length(serviceAssociationLinks || `[]`)}",
    ], sub_id)
    envs = run_az_json([
        "containerapp", "env", "list",
        "--query", "[].{id:id,name:name,rg:resourceGroup,subnetId:properties.vnetConfiguration.infrastructureSubnetId,staticIp:properties.staticIp}",
    ], sub_id)
    apps = run_az_json([
        "containerapp", "list",
        "--query", "[].{name:name,rg:resourceGroup,envId:properties.environmentId}",
    ], sub_id)
    pes = run_az_json([
        "network", "private-endpoint", "list",
        "--query", "[].{id:id,name:name,rg:resourceGroup,subnetId:subnet.id,ip:customDnsConfigs[0].ipAddresses[0]}",
    ], sub_id)
    nics = run_az_json([
        "network", "nic", "list",
        "--query", "[].{name:name,rg:resourceGroup,peId:privateEndpoint.id,privateIp:ipConfigurations[0].privateIPAddress,subnet:ipConfigurations[0].subnet.id}",
    ], sub_id)
    bastions = run_az_json([
        "network", "bastion", "list",
        "--query", "[].{name:name,sku:sku.name,subnetId:ipConfigurations[0].subnet.id}",
    ], sub_id)
    appgws = run_az_json([
        "network", "application-gateway", "list",
        "--query", "[].{name:name,sku:sku.tier,subnetId:gatewayIPConfigurations[0].subnet.id}",
    ], sub_id)

    res_index, app_counts = _index_resources(envs, apps, pes, nics, bastions, appgws)
    rows = [classify_subnet(s, res_index, app_counts) for s in subnets]
    ipv4_vnet = [p for p in vnet.get("addressPrefixes", []) if ":" not in p]
    total_ips = sum(cidr_total_ips(p) for p in ipv4_vnet)
    allocated_ips = sum(r["total_ips"] for r in rows)

    return {
        "captureSource": "live_az",
        "capturedAt": dt.date.today().isoformat(),
        "subscriptionName": sub_name,
        "environment": env_label,
        "vnet": {
            "name": vnet["name"],
            "resourceGroup": vnet["rg"],
            "location": vnet.get("location", "unknown"),
            "addressPrefixes": vnet.get("addressPrefixes", []),
            "totalIps": total_ips,
            "allocatedIps": allocated_ips,
            "freeIps": max(total_ips - allocated_ips, 0),
            "deployedBy": (vnet.get("tags") or {}).get("deployedBy", "unknown"),
            "controlOwner": "bcgov_public_cloud (assumed)",
        },
        "subnets": rows,
    }


# CLI entrypoint for live spoke subnet discovery and map generation.
def main() -> int:
    """CLI entrypoint for live spoke subnet discovery and map generation."""
    parser = argparse.ArgumentParser(description="Discover Azure spoke subnets and generate .md/.mmd/.csv/.json maps.")
    parser.add_argument("--resource-group", required=True, help="Networking resource group (e.g. abc123-test-networking)")
    parser.add_argument("--vnet-name", required=True, help="Spoke VNet name (e.g. abc123-test-vwan-spoke)")
    parser.add_argument("--env-label", required=True, help="Environment label for filenames (e.g. abc123-test)")
    parser.add_argument("--out-dir", required=True, help="Output directory for generated subnet map files")
    parser.add_argument("--subscription", help="Explicit Azure subscription ID or name")
    parser.add_argument("--snapshot", help="Optional pre-captured JSON snapshot path instead of live az calls")
    parser.add_argument("--dry-run", action="store_true", help="Preview without calling Azure or writing files")
    args = parser.parse_args()
    if args.dry_run:
        source = f"snapshot {args.snapshot}" if args.snapshot else f"live az queries for {args.resource_group}/{args.vnet_name}"
        print(f"[DryRun] Would read {source} and write {args.env_label} maps to {args.out_dir}.")
        return 0

    if args.snapshot:
        data = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
        data.setdefault("captureSource", f"snapshot:{Path(args.snapshot).name}")
    else:
        data = collect_live_data(args.resource_group, args.vnet_name, args.env_label, args.subscription)

    render_outputs(data, Path(args.out_dir), args.env_label)
    print(f"Generated subnet map artifacts in {args.out_dir} for {args.env_label}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
