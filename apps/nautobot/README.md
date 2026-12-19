# Nautobot — projeto de estudo (Source of Truth + automação)

Laboratório para estudar o Nautobot como **Source of Truth (SoT)** de rede, migrar o inventário de um NetBox
e automatizar com Ansible e Python (Terraform a seguir). Roda no cluster Talos do homelab
(`nautobot.jaco.lab`), com banco no CloudNativePG (`pg-main`).

> Repositório público. **Nunca versionar** dados exportados do NetBox, tokens ou senhas (veja `.gitignore`).

## Estrutura
| Pasta | Conteúdo |
|---|---|
| `k8s/` | values do chart Helm do Nautobot, Redis, Ingress (interno e público), cluster `pg-main` (CNPG), metrics-server |
| `migracao/` | `exportar_netbox.py` (API → JSON), `migrar.py` (JSON → Nautobot, idempotente), `validar.py` |
| `automacao/` | inventário dinâmico Ansible, playbook de relatório (somente leitura), exemplo `pynautobot`/GraphQL |
| `docs/` | anotações de estudo |

## Como subir (resumo)
```bash
kubectl apply -f k8s/pg-main.yaml                      # Postgres (CloudNativePG)
# criar role/banco `nautobot` e os Secrets nautobot-db/redis/django/superuser (não versionados)
kubectl apply -f k8s/nautobot-redis.yaml
helm upgrade --install nautobot nautobot/nautobot --version 3.2.1 -n nautobot -f k8s/nautobot-values.yaml
kubectl apply -f k8s/nautobot-ingress.yaml
```

## Migração NetBox → Nautobot
Decisões validadas no piloto (22 devices, 2.556 interfaces, 3 VRFs, 0 erros):
- **1 Namespace por VRF** (o NetBox tinha 69 prefixos repetidos entre VRFs).
- IPs sem prefixo pai ganham prefixo pai sintético (o Nautobot exige).
- Campos NetBox do tipo *objeto* viram texto; Sites sem região ganham a região "Sem regiao".
- Fora do escopo do script: histórico, usuários, tokens, webhooks, scripts (viram Jobs).

```bash
NB_TOKEN=... python3 migracao/exportar_netbox.py       # exporta (somente leitura) -> NETBOX_EXPORT_DIR
NT=...       python3 migracao/migrar.py piloto|completo
NT=...       python3 migracao/validar.py
```
`NETBOX_EXPORT_DIR` (padrão `~/talos-prod/migracao-nautobot/export`) fica **fora do Git**.

## Automação
```bash
cd automacao && ./rodar.sh inventario|relatorio|validacao|versao|python
```
Usa `port-forward` e lê o token do Secret `nautobot-superuser` (nada é gravado).

## Roadmap de estudo
- [ ] Completar a migração: VLANs, VMs/interfaces, cabos, circuitos, ASNs, config contexts
- [ ] Rodar a migração completa no lab e validar contagens
- [ ] Imagem customizada com Apps: Data Validation Engine, Golden Config (Nautobot 3 compatível)
- [ ] Gerar config Junos com Jinja a partir do SoT (`--check`, sem aplicar)
- [ ] Terraform: ler prefixos/VRFs do Nautobot para provisionar no OpenStack
- [ ] Cloudflare Access na frente de `nautobot.jaconetops.net` + trocar senha do admin
