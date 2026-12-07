"""Validate a subnet snapshot JSON file before mapping or rendering it.

Purpose:
    Checks the format described in `references/snapshot-format.md`: required keys
    and types, CIDR arithmetic, subnets inside the VNet without overlap, and VNet
    totals that agree with the subnet rows. Reads one file; calls nothing.

Usage Example:
    python3 scripts/validate_snapshot.py assets/example-subnets.json

Key Input Dependencies:
    - Python standard library only

Function Index:
    - `validate_snapshot(data: Any) -> list[str]`
    - `main(argv: list[str] | None = None) -> int`
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
from pathlib import Path
from typing import Any

TOP_KEYS = {"environment": str, "capturedAt": str, "captureSource": str, "vnet": dict, "subnets": list}
VNET_KEYS = {
    "name": str, "resourceGroup": str, "addressPrefixes": list,
    "totalIps": int, "allocatedIps": int, "freeIps": int, "deployedBy": str,
}
ROW_TEXT = ("name", "cidr", "delegations", "nsg", "control_owner", "resources", "recommendation")
ROW_COUNTS = ("total_ips", "usable_ips", "ip_configs", "sals")


def _check_keys(obj: dict[str, Any], spec: dict[str, type], where: str) -> list[str]:
    """Report missing or wrongly typed keys."""
    return [
        f"{where}: '{key}' is missing or not a {kind.__name__}"
        for key, kind in spec.items()
        if not isinstance(obj.get(key), kind)
    ]


def _ipv4_networks(values: list[str], where: str, errors: list[str]) -> list[ipaddress.IPv4Network]:
    """Parse IPv4 prefixes, ignoring IPv6 and recording invalid ones."""
    networks = []
    for value in values:
        if ":" in value:
            continue
        try:
            networks.append(ipaddress.IPv4Network(value))
        except ValueError as exc:
            errors.append(f"{where}: invalid CIDR '{value}' ({exc})")
    return networks


def validate_snapshot(data: Any) -> list[str]:
    """Return a list of problems; an empty list means the snapshot is usable."""
    if not isinstance(data, dict):
        return ["top level must be a JSON object"]
    errors = _check_keys(data, TOP_KEYS, "top level")
    if errors:
        return errors
    vnet = data["vnet"]
    errors = _check_keys(vnet, VNET_KEYS, "vnet")
    spec = {**{k: str for k in ROW_TEXT}, **{k: int for k in ROW_COUNTS}}
    for index, row in enumerate(data["subnets"]):
        if not isinstance(row, dict):
            errors.append(f"subnets[{index}]: must be an object")
            continue
        errors += _check_keys(row, spec, f"subnets[{index}]")
        if "net_aca_ips" not in row:
            errors.append(f"subnets[{index}]: 'net_aca_ips' is missing (use \"\" if not applicable)")
    if errors:
        return errors

    spaces = _ipv4_networks([str(p) for p in vnet["addressPrefixes"]], "vnet", errors)
    seen: list[tuple[str, ipaddress.IPv4Network]] = []
    allocated = 0
    for row in data["subnets"]:
        name = row["name"]
        networks = _ipv4_networks([p for p in re.split(r"[,; ]+", row["cidr"]) if p], name, errors)
        total = sum(n.num_addresses for n in networks)
        allocated += total
        if row["total_ips"] != total:
            errors.append(f"{name}: total_ips is {row['total_ips']}, CIDR gives {total}")
        usable = total - 5 * len(networks)
        if row["usable_ips"] != usable:
            errors.append(f"{name}: usable_ips is {row['usable_ips']}, expected {usable}")
        for network in networks:
            if not any(network.subnet_of(space) for space in spaces):
                errors.append(f"{name}: {network} is outside the VNet address space")
            errors += [f"{name}: {network} overlaps {other}" for other, n in seen if network.overlaps(n)]
            seen.append((name, network))

    total = sum(space.num_addresses for space in spaces)
    for key, expected in (("totalIps", total), ("allocatedIps", allocated), ("freeIps", total - allocated)):
        if vnet[key] != expected:
            errors.append(f"vnet: {key} is {vnet[key]}, expected {expected}")
    return errors


def main(argv: list[str] | None = None) -> int:
    """Validate one snapshot file; exit 0 only when it has no problems."""
    parser = argparse.ArgumentParser(description="Validate a subnet snapshot JSON file.")
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.snapshot.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read {args.snapshot}: {exc}")
        return 1
    errors = validate_snapshot(data)
    for error in errors:
        print(f"ERROR: {error}")
    if not errors:
        print(f"OK: {args.snapshot.name} ({len(data['subnets'])} subnets)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
