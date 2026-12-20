# portfolio · jaconetops.net

Site profissional (PT, EN, ES) servido pelo cluster, com tema claro e escuro e o design system preto e amarelo claro
(seção `#design` na home e página completa em `/design-system.html`).

```
apps/portfolio/
├── k8s/
│   ├── site/              # index.html, cv.html, design-system.html, banner.html, tokens.css, theme.js, logos, PNGs, PDF
│   ├── nginx.conf         # nginx sem root, porta 8080, headers de segurança
│   ├── deployment.yaml    # 2 réplicas nginx-unprivileged, rootfs somente leitura
│   ├── service.yaml · ingress.yaml · networkpolicy.yaml · namespace.yaml
│   └── kustomization.yaml # configMapGenerator empacota site/ (texto e binários em ConfigMaps separados)
├── logo-gen.py            # regera os SVGs do logo <IP/>
└── logo-animated-gen.py   # regera o logo animado
```

Não há imagem para buildar: o kustomize gera os ConfigMaps com hash no nome, então qualquer
mudança em `k8s/site/` troca o hash e o Deployment faz rollout sozinho.

## Publicar (Talos + Cloudflare Tunnel)
Como os outros apps de `apps/`, este é aplicado com kustomize (o Flux hoje só gerencia `clusters/homelab`).

1. Aplicar no cluster, de uma máquina com o kubeconfig do Talos (ex.: o Raspberry Pi 5):
   ```bash
   kubectl apply -k apps/portfolio/k8s
   kubectl -n portfolio rollout status deploy/portfolio
   kubectl -n portfolio get pods,ingress
   ```
2. Testar pela LAN antes de abrir para a internet:
   ```bash
   curl -sI -H 'Host: jaconetops.net' http://192.168.1.110/ | head -1   # IP do Traefik no MetalLB
   ```
3. Cloudflare Zero Trust → Networks → Tunnels → túnel do cluster (o mesmo de `nautobot.jaconetops.net`
   e `argocd.jaconetops.net`) → **Public Hostnames** → adicionar `jaconetops.net` (subdomínio vazio) e
   `www.jaconetops.net`, com o **mesmo Service** que esses hostnames já usam. O Traefik escolhe o site pelo `Host`.
   Se o apex já tiver um registro DNS, o Cloudflare pede para substituir; confirme só se ele não serve outra coisa.
4. SSL/TLS → Edge Certificates: **Always Use HTTPS** ligado. O certificado universal já cobre `jaconetops.net` e `www`.
5. Testar: `curl -I https://jaconetops.net` e `curl -I https://www.jaconetops.net`.

Para atualizar o site depois: editar `k8s/site/`, commit e rodar `kubectl apply -k apps/portfolio/k8s` de novo.

## Editar
- Texto em português: direto no HTML.
- CV: `cv.html` mostra a versão curta no site; o PDF (`@media print`) inclui todas as experiências em uma página. Inglês e espanhol: objeto `T` no fim do `index.html` (mesma chave `data-i`).
- Cores, fontes e espaçamentos: só em `k8s/site/tokens.css` (tokens semânticos para tema escuro e claro). A referência visual fica em `/design-system.html`.
- Tema: `theme.js` aplica a escolha salva antes de pintar; sem escolha, segue o sistema operacional.
- Carreira e stack: arrays `jobs` e `stack` no script do `index.html`.

## Verificar
```bash
kubectl -n portfolio get pods,ingress
kubectl -n portfolio logs deploy/portfolio
```

## Logo
`<IP/>` em `k8s/site/logo-dark.svg`, `logo-light.svg` e `favicon.svg`, com o texto já convertido em curvas.
Para regerar: `pip install fonttools` e `python3 apps/portfolio/logo-gen.py` (precisa da Space Grotesk em ~/.fonts).

Logo animado (container + engrenagem + switch): inline no topo do `index.html` e em `logo-animated-dark.svg` / `logo-animated-light.svg`. Respeita "reduzir movimento".

## CV
`k8s/site/cv.html` é o CV completo (inglês), com tema claro/escuro e estilo de impressão A4. O PDF para download é gerado da própria página:
```bash
cd apps/portfolio/k8s/site
google-chrome --headless=new --no-pdf-header-footer --virtual-time-budget=4000 \
  --print-to-pdf=$PWD/Israel_Pinheiro_Resume.pdf "file://$PWD/cv.html"
```
PNGs e PDF ficam no ConfigMap `portfolio-assets` (limite de 1 MiB por ConfigMap).

## Banner do LinkedIn
`k8s/site/banner.html` desenha o banner (1584 × 396, exportado em 2x: 3168 × 792) com os tokens do design system, em versão escura e clara.
Para regerar os PNGs depois de mudar o texto:
```bash
cd apps/portfolio/k8s/site
for v in dark light; do
  google-chrome --headless=new --hide-scrollbars --force-device-scale-factor=2 --window-size=1584,396 \
    --virtual-time-budget=4000 --screenshot=$PWD/banner-$v.png "file://$PWD/banner.html#export-$v"
done
```
