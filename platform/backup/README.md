# Scheduled cluster backups

`backup.sh` runs daily at 03:30 from a systemd user timer on the management host (`Persistent=true`, so a missed run
happens at the next boot). Backups are written to local disk, organized by daily and weekly folders and dated per run, with a
`STATUS.txt` summary per run.

| Scope | What is backed up |
|---|---|
| Daily | etcd snapshot, Talos configuration, every Kubernetes object as YAML (Secrets encrypted with `age`), logical dumps of the databases, application volumes copied through a read-only helper pod |
| Weekly | Larger object-store volumes and cold copies of stateful services that cannot be dumped online |
| Retention | 7 daily and 2 weekly copies. Old backups are removed only after a successful run. Free-space guards and a `flock` lock prevent overlapping or disk-filling runs |

Known gaps: no off-box copy yet, no alerting on failure (only `STATUS.txt`), and caches such as Redis are not covered.
The `age` private key is not in this repository and is required to open the encrypted exports.

```sh
install -D talos-backup.service talos-backup.timer ~/.config/systemd/user/
systemctl --user enable --now talos-backup.timer
```
