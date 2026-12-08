"""Unit tests for `map_spoke_subnets.py`."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import map_spoke_subnets as m  # noqa: E402
import render_subnet_treemap as t  # noqa: E402


def test_index_resources_uses_full_normalized_subnet_id() -> None:
  """Identical subnet names in different VNets must not collide."""
  envs = [
    {
      "id": (
        "/subscriptions/s1/resourceGroups/rg1/providers/Microsoft.App/"
        "managedEnvironments/cae1"
      ),
      "name": "cae1",
      "subnetId": (
        "/subscriptions/s1/resourceGroups/rg1/providers/Microsoft.Network/"
        "virtualNetworks/vnet1/subnets/snet-app"
      ),
      "staticIp": "10.0.0.10",
    },
    {
      "id": (
        "/subscriptions/s1/resourceGroups/rg2/providers/Microsoft.App/"
        "managedEnvironments/cae2"
      ),
      "name": "cae2",
      "subnetId": (
        "/subscriptions/s1/resourceGroups/rg2/providers/Microsoft.Network/"
        "virtualNetworks/vnet2/subnets/snet-app"
      ),
      "staticIp": "10.1.0.10",
    },
  ]
  apps = [
    {"name": "app1", "envId": envs[0]["id"]},
    {"name": "app2", "envId": envs[1]["id"]},
  ]
  by_snet, counts = m._index_resources(envs, apps, [], [], [], [])
  k1 = envs[0]["subnetId"].lower()
  k2 = envs[1]["subnetId"].lower()
  assert counts[k1] == 1 and counts[k2] == 1
  assert "cae1" in by_snet[k1][0] and "cae2" not in by_snet[k1][0]


def test_multi_prefix_and_empty_csv_schema(tmp_path: Path) -> None:
  """Empty subnet list still emits the full 12-column CSV header."""
  data = {
    "captureSource": "snapshot:test.json",
    "capturedAt": "2026-12-04",
    "subscriptionName": "test-sub",
    "environment": "empty-env",
    "vnet": {
      "name": "vnet-empty",
      "resourceGroup": "rg-net",
      "location": "canadacentral",
      "addressPrefixes": ["10.0.0.0/24"],
      "totalIps": 256,
      "allocatedIps": 0,
      "freeIps": 256,
      "deployedBy": 'tag"quote',
      "controlOwner": "bcgov_public_cloud (assumed)",
    },
    "subnets": [],
  }
  m.render_outputs(data, tmp_path, "empty-env")
  with (tmp_path / "empty-env-subnets.csv").open(encoding="utf-8") as fh:
    header = next(csv.reader(fh))
  assert header == m.CSV_FIELDNAMES
  mmd = (tmp_path / "empty-env-subnet-map.mmd").read_text(encoding="utf-8")
  assert "&quot;" in mmd
  assert (
    json.loads((tmp_path / "empty-env-subnets.json").read_text(encoding="utf-8"))[
      "vnet"
    ]["freeIps"]
    == 256
  )


def test_subnet_prefixes_supports_address_prefixes() -> None:
  """Subnets exposing `addressPrefixes`, `addressPrefix`, or `prefix` are handled."""
  assert m._subnet_prefixes({"addressPrefixes": ["10.0.0.0/27", "10.0.1.0/27"]}) == [
    "10.0.0.0/27",
    "10.0.1.0/27",
  ]
  assert m._subnet_prefixes({"addressPrefix": "10.0.0.0/26"}) == ["10.0.0.0/26"]
  assert m._subnet_prefixes({"prefix": "10.0.0.64/26"}) == ["10.0.0.64/26"]


def test_treemap_nodes_include_reserve_and_sum_correctly() -> None:
  """Treemap builder includes subnet children and unallocated reserve cleanly."""
  data = {
    "vnet": {
      "name": "vnet-test",
      "addressPrefixes": ["10.0.0.0/24"],
      "totalIps": 256,
      "allocatedIps": 224,
      "freeIps": 32,
    },
    "subnets": [
      {
        "name": "snet-app",
        "cidr": "10.0.0.0/26",
        "total_ips": 64,
        "usable_ips": 59,
        "net_aca_ips": 50,
        "delegations": "Microsoft.App/environments",
        "nsg": "nsg-app",
        "resources": "cae-spoke",
        "recommendation": "Keep /26.",
      }
    ],
  }
  nodes = t.build_treemap_nodes(data)
  assert nodes["values"][0] == 256
  assert "vnet-test/allocated" in nodes["ids"]
  assert "vnet-test/unallocated-reserve" in nodes["ids"]
  idx = nodes["ids"].index("vnet-test/unallocated-reserve")
  assert nodes["values"][idx] == 32 and nodes["colors"][idx] == t.RESERVE_COLOR


def test_treemap_roles_ink_and_reserve_row() -> None:
  """Roles fold to three hues; ink contrasts; the free gap is listed in order."""
  assert t.short_name("snet-myapp-abc123-test-powerplatform") == "powerplatform"
  assert t.short_name("AzureBastionSubnet") == "AzureBastionSubnet"
  assert t.role_for({"name": "snet-x-appgw"}) == "Ingress"
  assert t.role_for({"name": "AzureBastionSubnet"}) == "Management"
  assert t.role_for({"name": "snet-x-vm"}) == "Management"
  assert t.role_for({"name": "snet-x-powerplatform"}) == "Workload"
  assert (
    t.text_ink("#0e3d7e") == t.INK_LIGHT and t.text_ink(t.RESERVE_COLOR) == t.INK_DARK
  )
  data = {
    "vnet": {
      "name": "v",
      "addressPrefixes": ["10.0.0.0/24"],
      "totalIps": 256,
      "allocatedIps": 96,
      "freeIps": 160,
    },
    "subnets": [
      {
        "name": "snet-a-app",
        "cidr": "10.0.0.0/26",
        "total_ips": 64,
        "usable_ips": 59,
        "net_aca_ips": 50,
        "delegations": "",
      },
      {
        "name": "snet-a-pe",
        "cidr": "10.0.0.64/27",
        "total_ips": 32,
        "usable_ips": 27,
        "net_aca_ips": "",
        "delegations": "",
      },
    ],
  }
  rows = t.build_table_rows(data)
  assert [r["cidr"] for r in rows] == [
    "10.0.0.0/26",
    "10.0.0.64/27",
    "10.0.0.96/27",
    "10.0.0.128/25",
  ]
  assert rows[2]["role"] == "Reserve" and rows[2]["usable"] is None


def test_validate_snapshot_accepts_example_and_rejects_bad_math() -> None:
  """The shipped example is valid; wrong totals and overlaps are reported."""
  import validate_snapshot as v

  example = Path(__file__).resolve().parent.parent / "assets" / "example-subnets.json"
  data = json.loads(example.read_text(encoding="utf-8"))
  assert v.validate_snapshot(data) == []
  data["subnets"][1]["cidr"] = "10.20.30.0/26"
  data["vnet"]["freeIps"] = 0
  problems = " | ".join(v.validate_snapshot(data))
  assert "overlaps" in problems and "freeIps" in problems
  assert v.validate_snapshot({}) != []
