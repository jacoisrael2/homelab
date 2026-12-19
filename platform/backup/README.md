# Automatic cluster backup (runs on the Raspberry Pi 5)

`backup.sh` is run daily at 03:30 by a systemd **user** timer (`talos-backup.timer`, `Persistent=true`, linger enabled).
Everything is stored **only on the Pi 5 disk** (`~/backups/talos/{diario,semanal}/<date>/` + `STATUS.txt`).

| Scope | What |
|---|---|
| Daily | etcd snapshot (`talosctl etcd snapshot`), Talos config, every Kubernetes object as YAML (Secrets encrypted with `age`), logical dumps of PostgreSQL / MariaDB / ClickHouse, GitLab backup, app volumes copied by a read-only helper pod |
| Weekly (Sunday) | MinIO volume and a cold Neo4j copy (the Infrahub apps are scaled to 0 for a few minutes and restored by a trap) |
| Retention | 7 daily + 2 weekly; old backups are deleted only after a successful run; free-space guards; `flock` lock |

Not covered: Kafka/Redis/Valkey data, an off-box copy and failure alerts (only `STATUS.txt`).
The `age` private key (`~/backups/age-k8s.key`) is **not** in this repo and is required to open the encrypted files.

```sh
install -D talos-backup.service talos-backup.timer ~/.config/systemd/user/
systemctl --user enable --now talos-backup.timer
```
