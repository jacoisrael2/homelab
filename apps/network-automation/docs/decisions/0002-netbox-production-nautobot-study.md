# 0002. NetBox in production, Nautobot in the study lab

## Context

Production runs NetBox on Kubernetes. I am evaluating Nautobot as a possible next step, mainly for its Jobs, GraphQL
and App ecosystem (Golden Config, Data Validation Engine).

## Decision

Keep the automation independent of the source of truth product where possible. The rendering and deployment code reads
a neutral data structure; thin adapters read it from NetBox or Nautobot. The NetBox to Nautobot migration is rehearsed in
the lab with a pilot export and validated counts (see [`source-of-truth/nautobot`](../../source-of-truth/nautobot)).

## Consequences

- The Junos templates and pipelines do not depend on which product is chosen.
- Adapters add a small amount of code but make a future switch a configuration change instead of a rewrite.
