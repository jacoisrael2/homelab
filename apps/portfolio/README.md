# Portfolio website

Personal NetDevOps portfolio (Portuguese, English and Spanish) served from the cluster, with light and dark themes and
a small design system (`/design-system.html`). It is a static site delivered by **Flux CD** straight from this repository.

```text
apps/portfolio/
├── k8s/
│   ├── site/              # HTML, CSS tokens, theme script, logos, banners, resume PDF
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

## Editing

- Content: HTML in `k8s/site/`. English and Spanish strings live in the `T` object at the end of `index.html`.
- Colors, fonts and spacing: `k8s/site/tokens.css` (semantic tokens for both themes).
- Career and stack data: the `jobs` and `stack` arrays in `index.html`.
