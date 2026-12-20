# OpenStack networking (Neutron)

Provisioning of tenant networking in OpenStack from the same data used for the physical network: provider and tenant
networks, subnets, routers and security groups.

Planned content:

- Terraform modules for Neutron resources, with per-tenant variable files generated from the source of truth
- Ansible tasks for operations Terraform does not cover well
- drift detection: compare what the source of truth says with what Neutron reports and flag the differences
- documentation of how provider networks map to VLANs and VNIs on the Juniper fabric
