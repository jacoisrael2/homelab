# 0001. Public reference implementation, private production

## Context

The automation is developed in the homelab and then applied to a customer's production network. The homelab
repository is public and part of my portfolio; the production environment and its data are not mine to publish.

## Decision

- This folder holds a **generic, sanitized reference implementation**. It shows the design, the code and the
  workflow, using documentation address ranges, private ASNs and invented names.
- Anything specific to the customer (names, real addresses, ASNs, hostnames, topology, credentials, tickets) stays in a
  **private repository**.
- Code moves from private to public only after it is generalized, never copied as is.

## Consequences

- Examples are slightly artificial, but the public project stays safe to share.
- A check (`tools/check-sanitized.sh`) scans for terms from a local denylist before every commit to this folder.
  The denylist itself is kept outside the repository.
- If something sensitive reaches a commit, history has to be rewritten, so prevention matters more than cleanup.
