# Migrating and Repurposing Subnets

How to reclaim space in a full spoke VNet without breaking workloads. Names and addresses are examples; confirm each step against your own plan before running it.

## Core rule: empty a subnet before shrinking it

Azure rejects a resize (`InUsePrefixCannotBeDeleted`) while any IP configuration, private endpoint or service association link is attached, even if the used addresses fit the new range. See [subnet settings](https://learn.microsoft.com/azure/virtual-network/virtual-network-manage-subnet#change-subnet-settings).

A subnet delegated to Power Platform can't have its range changed, even when empty ([Microsoft Learn](https://learn.microsoft.com/power-platform/admin/vnet-support-overview)).

## 1. Retire a single-app Container Apps environment

1. Point the app's infrastructure code at the shared environment. Changing the environment destroys and recreates the app: plan for an outage, lost in-memory state and a new FQDN.
2. Review the plan, apply, and don't cancel a running apply.
3. Wait until the links clear (`null` or `[]`) before touching the subnet ([troubleshooting](https://learn.microsoft.com/troubleshoot/azure/virtual-network/virtual-network-troubleshoot-cannot-delete-modify-subnet#troubleshoot-subnet-deletion)):

```bash
az network vnet subnet show -g <network-rg> --vnet-name <vnet> -n <subnet> --query serviceAssociationLinks -o json
```

## 2. Resize a VM subnet

Move the NIC to an empty temporary subnet (with an NSG and no delegation), resize, and move it back. The VM is offline meanwhile.

```bash
nrg=<network-rg>; v=<vnet>; rg=<vm-rg>
sn="/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$nrg/providers/Microsoft.Network/virtualNetworks/$v/subnets"
az vm deallocate -g $rg -n <vm>
az network nic ip-config update -g $rg --nic-name <nic> -n <ip-config> --subnet "$sn/<temporary-subnet>"
az network vnet subnet update -g $nrg --vnet-name $v -n <vm-subnet> --address-prefixes 10.20.30.192/28
az network nic ip-config update -g $rg --nic-name <nic> -n <ip-config> --subnet "$sn/<vm-subnet>"
az vm start -g $rg -n <vm>
```

## 3. Reallocate freed space

Do this with your own infrastructure code, previewing first:

1. Confirm each subnet to be changed is empty and the new ranges don't overlap.
2. Move or resize the empty subnets and set their delegations.
3. Create the NSG, then the Application Gateway subnet with the NSG attached in the same request. For a private gateway's rules, follow [Microsoft Learn](https://learn.microsoft.com/azure/application-gateway/application-gateway-private-deployment#network-security-group-control).
4. Check the reserved range is still free.

## 4. Shrinking a private endpoint subnet

Private endpoints can't move subnets in place. Treat this as its own change: inventory endpoint owners, DNS records and consumers, create and verify replacements (including any endpoint your deployment tooling depends on), then remove the old ones. You may need temporary extra address space.

## 5. Refresh the subnet map

Re-run `map_spoke_subnets.py` and review the result against the plan.
