# Portfolio website

Personal NetDevOps portfolio (Portuguese and English) served from the cluster, with light and dark themes.
It is a static site delivered by **Flux CD** straight from this repository.

```text
apps/portfolio/
├── k8s/
│   ├── site/              # HTML, CSS tokens, theme script, logos, banners, resume PDF
│   ├── topology/          # homelab diagrams shown in the Homelab section (copied from docs/img)
│   ├── nginx.conf         # unprivileged nginx on port 8080 with security headers
│   ├── deployment.yaml    # 2 replicas, read-only root filesystem, spread across nodes
│   ├── service.yaml, ingress.yaml, networkpolicy.yaml, namespace.yaml
│   └── kustomization.yaml # packs site/ into ConfigMaps
├── logo-gen.py            # regenerates the static logo SVGs
└── logo-animated-gen.py   # regenerates the animated logo
```

## How it is delivered

There is no image to build. Kustomize packs `k8s/site/` into ConfigMaps whose names carry a content hash, so any
change to the site rolls the Deployment out by itself.

Flux watches this repository (`clusters/homelab/apps/portfolio.yaml`, path `./apps/portfolio/k8s`) and applies the
change after every merge to `main`: **edit the site, commit, push**. There is no `kubectl apply` step.

```bash
flux get kustomization portfolio
flux reconcile kustomization portfolio --with-source   # force an immediate sync
kubectl -n portfolio get pods,ingress
```

A GitHub Actions check (`validate-flux`) renders the manifests on every pull request, so a broken change is caught
before Flux sees it. Once a change is merged, the site updates within about two minutes.

## Hardening

- Non-root nginx, read-only root filesystem, all capabilities dropped, `RuntimeDefault` seccomp, no service account token.
- A `NetworkPolicy` allows ingress only from the Traefik namespace and blocks all egress.
- Strict response headers (CSP, `X-Frame-Options`, `nosniff`, referrer policy).
- Public HTTPS terminates at the Cloudflare edge; traffic reaches the cluster through a Cloudflare Tunnel into Traefik.

## Homelab section

The Homelab section of the home page shows the cluster topology and the network automation workflow
(light and dark SVGs that follow the site theme), links to the interactive viewer and lists what is published in the lab. The diagrams in `k8s/topology/` are copies
of the ones in `docs/img/`: after regenerating them there, copy `topology.svg`, `topology-dark.svg` and `topology.html`
over, and bump the `?v=` value on the diagram URLs in `index.html`: Cloudflare keeps static files in the visitors' browsers for 4 hours, so a changed image under the same URL looks stale. They are split across two ConfigMaps because each one is limited to 1 MiB.

## Editing

- Content: HTML in `k8s/site/`. English strings live in the `T` object at the end of `index.html`.
- Colors, fonts and spacing: `k8s/site/tokens.css` (semantic tokens for both themes).
- Career and stack data: the `jobs` and `stack` arrays in `index.html`.
