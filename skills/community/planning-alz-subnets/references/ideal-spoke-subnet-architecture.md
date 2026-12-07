# Ideal Azure Landing Zone Spoke Subnet Architecture

**Core principle:** B.C. Gov spoke VNets are vended as a `/24` by default (about 251 addresses). Size every subnet for its Azure reservation plus realistic growth; don't default to `/26`.

The example below is fictional (`10.20.30.0/24`).

---

## 1. Example: a full `/24` and its right-sized target

An oversized private endpoint subnet and a dedicated Container Apps environment for one small app can consume all 256 addresses:

| Subnet role | Over-allocated | Right-sized | Usable / net capacity |
|---|---|---|---|
| Shared Container Apps (`snet-...-app`) | `.0/26` | `.0/26` | 50 net ACA |
| Private endpoints (`snet-...-pe`) | `.64/26` | `.64/27` | 27 usable |
| Unallocated reserve | none | `.96/27` | future gateway or environment |
| Azure Bastion (`AzureBastionSubnet`) | `.128/26` | `.128/26` | 59 usable |
| VM / runner (`snet-...-vm`) | `.192/27` | `.192/28` | 11 usable |
| Power Platform, non-prod | none | `.208/28` | 11 usable |
| Single-app Container Apps environment | `.224/27` | removed (app moved to shared) | - |
| Internal Application Gateway (`snet-...-appgw`) | none | `.224/27` | 27 usable |

The target allocates 224 addresses and keeps 32 free.

---

## 2. Sizing Rules by Azure Resource Type

1. **Application Gateway (`WAF_v2`, Private / Network-Isolated):**
   - **Project minimum:** `/27` (`27` usable after 5 Azure reserved IPs). Accommodates private static frontend (pick from upper half) + autoscale `1..5` instances + rolling upgrade headroom.
   - **Microsoft recommendation:** a `/24` subnet is not required for v2 but is highly recommended, especially to scale toward `125` instances ([Microsoft Learn](https://learn.microsoft.com/azure/application-gateway/configuration-infrastructure)).
   - **Consolidation rule:** Use **one shared internal `WAF_v2` gateway** per spoke with multi-site HTTPS listeners—never create one Application Gateway per app.
2. **Azure Container Apps Environment (Workload Profiles / Consumption):**
   - **Minimum / Recommended:** `/27` (`18` net available) for small single-purpose environments; **`/26` (`50` net available)** for the shared spoke CAE.
   - **Consolidation rule:** Host all internal APIs, agents and MCP servers in the **shared `/26` CAE** (`external_enabled = true` only for gateway-fronted apps; `external_enabled = false` for internal-only `*.internal` agents).
3. **Private Endpoints (`snet-...-pe`):**
   - **Recommended:** `/27` (`27` usable IPs) covers Key Vault, ACR, PostgreSQL, Storage (tfstate + blob), Redis, and AI Search with 3x–5x headroom. Only use `/26` (`59` usable) if >20 Private Endpoints are expected.
4. **Jumpbox / Self-Hosted Runner (`snet-...-vm`):**
   - **Recommended:** `/28` (`11` usable IPs) when conserving a `/24`; `/27` (`27` usable) only when VNet space is plentiful.
5. **Azure Bastion (`AzureBastionSubnet`):**
   - **Hard requirement:** `/26` (`59` usable) and exact name `AzureBastionSubnet` (for deployments on/after Nov 2, 2021; older `/27` deployments are grandfathered).
6. **Power Platform VNet Integration (`Microsoft.PowerPlatform/enterprisePolicies`):**
   - **Microsoft Learn sizing:** **25–30 IPs** for production environments (`/27` = `27` usable, or `/26` if >27 IPs needed) and **6–10 IPs** for non-production sandbox/dev/test (`/28` = `11` usable), delegated to `Microsoft.PowerPlatform/enterprisePolicies` in paired Azure regions (e.g., `canadacentral` + `canadaeast`).

---

## 3. Official Microsoft Learn References

- [Azure Bastion configuration settings](https://learn.microsoft.com/azure/bastion/configuration-settings)
- [Azure Container Apps virtual network sizing](https://learn.microsoft.com/azure/container-apps/custom-virtual-networks)
- [Application Gateway infrastructure configuration](https://learn.microsoft.com/azure/application-gateway/configuration-infrastructure) & [Private Application Gateway deployment](https://learn.microsoft.com/azure/application-gateway/application-gateway-private-deployment)
- [Power Platform Azure VNet support overview](https://learn.microsoft.com/power-platform/admin/vnet-support-overview#estimating-subnet-size-for-power-platform-environments)
- [Azure Virtual Network private IP address allocation (5 reserved IPs)](https://learn.microsoft.com/azure/virtual-network/ip-services/private-ip-addresses#allocation-method)

---

## 4. Decision Checklist Before Creating Any Subnet

1. **Can this workload share an existing subnet/environment?** (e.g., add a Container App to `cae-...-spoke`, or add a listener to `agw-...-internal`).
2. **Are we leaving at least one contiguous `/27` or `/26` unallocated** in the `/24` for future platform/service needs?
3. **Is the NSG created and attached in the same step** (`NSG-first`), with `defaultOutboundAccess = false` (Private Subnet) and required delegation (`Microsoft.App/environments` for CAE, `Microsoft.Network/applicationGateways` for private network-isolated AppGW; check current Microsoft Learn guidance for other gateway types)?
4. **Did you count multi-IP Private Endpoints?** (ACR = 2 IPs, Cosmos DB = 2 IPs, Azure AI Services = up to 3 IPs per PE — size `snet-...-pe` for worst-case sub-resources.)
5. **Are sibling subnet writes serialized?** (ARM rejects concurrent subnet PUTs on the same VNet with `AnotherOperationInProgress`.)
6. **Need more VNet address space, spoke-to-spoke peering, or custom UDRs?** Submit a [B.C. Gov Public Cloud Service Request](https://citz-do.atlassian.net/servicedesk/customer/portal/3) rather than modifying platform-protected VNet properties.

---

## 5. When to add a second Container Apps environment

Per [Microsoft Learn](https://learn.microsoft.com/azure/container-apps/environment):

- Billing and RBAC separation don't need a separate environment: use separate resource groups, tags and managed identities.
- An environment is either internal or public. In the B.C. Gov landing zone keep it internal and publish through an approved WAF or perimeter.
- A second `/27` environment is justified when public-facing apps need their own load balancer or strict isolation. Take it from the reserve, or request more address space from Public Cloud.
