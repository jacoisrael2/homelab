#!/usr/bin/env bash
# Backup do cluster talos-prod para o disco da Pi5.
# Usage: backup.sh            (daily; on Sundays it also runs the weekly set)
#        backup.sh semanal    (forces the weekly set: object-store volume and cold copies, scaling some apps down for a few minutes)
set -uo pipefail
umask 077
export PATH=/usr/local/bin:/usr/bin:/bin KUBECONFIG=$HOME/.kube/config
T=${TALOS_DIR:-$HOME/talos-prod}   # folder with talosctl/talosconfig (outside git)
RAIZ=$HOME/backups/talos
CHAVE=$HOME/backups/age-k8s.key
MANTER_DIARIOS=7
MANTER_SEMANAIS=2
mkdir -p "$RAIZ"/{diario,semanal}
exec 9>"$RAIZ/.lock"; flock -n 9 || { echo "another backup is already running"; exit 1; }
R=$(age-keygen -y "$CHAVE") || exit 1
K(){ kubectl --context talos-prod --request-timeout=0 "$@"; }
FALHAS=()
run(){ local n=$1; shift; if "$@"; then echo "OK      $n"; else echo "FALHOU  $n"; FALHAS+=("$n"); fi; }
livre_gb(){ df -BG --output=avail "$RAIZ" | tail -1 | tr -dc 0-9; }

etcd(){
  local ip
  for ip in 192.168.1.242 192.168.1.241 192.168.1.243; do
    rm -f etcd.snapshot
    "$T/talosctl" --context talos-prod -n $ip etcd snapshot etcd.snapshot >/dev/null 2>&1 && [ -s etcd.snapshot ] &&
      age -r "$R" -o cluster/etcd.snapshot.age etcd.snapshot && { rm -f etcd.snapshot; return 0; }
  done
  rm -f etcd.snapshot; return 1
}
talos_cfg(){ tar -C "$T" --exclude='*.iso' --exclude=talosctl -cf - . | age -r "$R" > cluster/talos-prod.tar.age; }
segredos(){ K get secrets -A -o yaml | age -r "$R" > cluster/secrets.yaml.age; }
objetos(){
  local r n=0
  for r in $(K api-resources --verbs=list -o name | grep -vE '^(secrets|events|events\.events\.k8s\.io|componentstatuses|endpoints|endpointslices\.discovery\.k8s\.io|pods|replicasets\.apps|controllerrevisions\.apps|leases\.coordination\.k8s\.io|ciliumendpoints\.cilium\.io|ciliumidentities\.cilium\.io)$|metrics\.k8s\.io'); do
    K get "$r" -A -o yaml > "cluster/$r.yaml" 2>/dev/null && n=$((n+1))
  done
  [ $n -gt 20 ]
}
# arquivo marcador_final comando...
dump(){ local f=db/$1.sql.gz m=$2; shift 2; "$@" | gzip > "$f" && gzip -t "$f" && zcat "$f" | tail -20 | grep -qi "$m"; }
pg(){ K exec -n $1 $2 -- sh -c 'export PGPASSWORD="$POSTGRES_PASSWORD"; exec pg_dumpall -U "${POSTGRES_USER:-postgres}" -h 127.0.0.1'; }
pg_netbox(){ K exec -n netbox netbox-postgresql-0 -- sh -c 'export PGPASSWORD="$(cat "$POSTGRES_POSTGRES_PASSWORD_FILE")"; exec pg_dumpall -U postgres -h 127.0.0.1'; }
pg_infrahub(){ K exec -n infrahub infrahub-postgresql-0 -- sh -c 'export PGPASSWORD="$POSTGRES_PASSWORD"; exec pg_dump -h 127.0.0.1 -U "$POSTGRES_USER" --create "$POSTGRES_DATABASE"'; }
pg_main(){ K exec -n postgres "$(K -n postgres get cluster pg-main -o jsonpath='{.status.currentPrimary}')" -c postgres -- pg_dumpall -U postgres; }
pg_dci(){ K exec -n dc-insight dc-insight-postgres-1 -c postgres -- pg_dumpall; }
maria(){ K exec -n zabbix-lab zabbix-db-0 -- sh -c 'MYSQL_PWD="$MARIADB_ROOT_PASSWORD" exec mariadb-dump -uroot --all-databases --single-transaction --routines --triggers --events'; }
ch_q(){ K exec -n flow-lab clickhouse-0 -- clickhouse-client "$@"; }
clickhouse(){
  local t tables
  mkdir -p db/clickhouse
  tables=$(ch_q -q "select name from system.tables where database='default'") || return 1
  [ -n "$tables" ] || return 1
  for t in $tables; do ch_q --format TSVRaw -q "show create table default.\`$t\`" > "db/clickhouse/$t.sql" || return 1; done
  for t in $(ch_q -q "select name from system.tables where database='default' and engine like '%MergeTree'"); do
    ch_q -q "select * from default.\`$t\` format Native" | gzip > "db/clickhouse/$t.native.gz" && gzip -t "db/clickhouse/$t.native.gz" || return 1
  done
}
gitlab_bkp(){
  local f=/var/opt/gitlab/backups/auto_gitlab_backup.tar rc=0
  K exec -n gitlab deploy/gitlab -- gitlab-backup create STRATEGY=copy BACKUP=auto > db/gitlab-backup.log 2>&1 || return 1
  K exec -n gitlab deploy/gitlab -- cat $f > files/gitlab-backup.tar && tar -tf files/gitlab-backup.tar >/dev/null || rc=1
  K exec -n gitlab deploy/gitlab -- rm -f $f
  return $rc
}
gitlab_etc(){ K exec -n gitlab deploy/gitlab -- tar -C /etc/gitlab -cf - . | age -r "$R" > cluster/gitlab-etc.tar.age; }
# Reads a volume through a helper pod (read-only), without relying on tar inside the app image
volume(){ # namespace pvc
  local ns=$1 pvc=$2 p="bkp-$(echo -n $2 | md5sum | cut -c1-8)" f="files/$1-$2.tar.gz" rc=0 t
  K -n $ns delete pod $p --ignore-not-found --wait=true >/dev/null
  local pv aff=""
  pv=$(K -n $ns get pvc $pvc -o jsonpath='{.spec.volumeName}' 2>/dev/null)
  [ -n "$pv" ] && [ -n "$(K get pv $pv -o jsonpath='{.spec.nfs.server}' 2>/dev/null)" ] &&
    aff='affinity: {nodeAffinity: {requiredDuringSchedulingIgnoredDuringExecution: {nodeSelectorTerms: [{matchExpressions: [{key: kubernetes.io/hostname, operator: NotIn, values: [talos-03]}]}]}}}'
  cat <<Y | K -n $ns apply -f - >/dev/null || return 1
apiVersion: v1
kind: Pod
metadata: {name: $p, labels: {app: backup-leitor}}
spec:
  restartPolicy: Never
  automountServiceAccountToken: false
  $aff
  containers: [{name: r, image: "redis:7.4.11-alpine", command: ["sleep","7200"], volumeMounts: [{name: d, mountPath: /d, readOnly: true}]}]
  volumes: [{name: d, persistentVolumeClaim: {claimName: $pvc, readOnly: true}}]
Y
  if K -n $ns wait --for=condition=Ready pod/$p --timeout=240s >/dev/null; then
    K -n $ns exec $p -- tar -C /d -cf - . | gzip > "$f"; t=("${PIPESTATUS[@]}")
    [ "${t[0]}" = 0 ] && [ "${t[1]}" = 0 ] && tar -tzf "$f" >/dev/null || rc=1
  else rc=1; fi
  K -n $ns delete pod $p --wait=true >/dev/null
  return $rc
}
INFRAHUB_APPS="infrahub-infrahub-server infrahub-infrahub-task-worker prefect-server"
declare -A REPLICAS=()
religar_infrahub(){
  local d
  [ ${#REPLICAS[@]} -gt 0 ] || return 0
  K -n infrahub scale sts/infrahub-database --replicas=${REPLICAS[db]}
  K -n infrahub rollout status sts/infrahub-database --timeout=300s
  for d in $INFRAHUB_APPS; do K -n infrahub scale deploy/$d --replicas=${REPLICAS[$d]}; done
  REPLICAS=()
}
neo4j_frio(){
  local d rc=0 n
  for d in $INFRAHUB_APPS; do n=$(K -n infrahub get deploy $d -o jsonpath='{.spec.replicas}') || return 1; REPLICAS[$d]=$n; done
  n=$(K -n infrahub get sts infrahub-database -o jsonpath='{.spec.replicas}') || return 1; REPLICAS[db]=$n
  for d in $INFRAHUB_APPS; do K -n infrahub scale deploy/$d --replicas=0 >/dev/null; done
  K -n infrahub scale sts/infrahub-database --replicas=0 >/dev/null
  K -n infrahub wait --for=delete pod/infrahub-database-0 --timeout=180s >/dev/null && volume infrahub data-infrahub-database-0 || rc=1
  religar_infrahub >/dev/null || rc=1
  return $rc
}
trap religar_infrahub EXIT
trap 'exit 130' INT TERM

fechar(){ # pasta tipo quantos_manter
  find . -type f ! -name SHA256SUMS ! -name backup.log -print0 | xargs -0 sha256sum > SHA256SUMS
  local res="OK" 
  [ ${#FALHAS[@]} -eq 0 ] || res="FALHOU: ${FALHAS[*]}"
  echo "$(date '+%F %T')  $2  $res  $(du -sh . | cut -f1)  $1" | tee -a "$RAIZ/STATUS.txt"
  cd "$RAIZ"
  if [ ${#FALHAS[@]} -eq 0 ]; then
    mv "$1" "${1%-incompleto}"
    # delete old backups only after a complete run
    ls -1d $2/*/ | grep -v incompleto | sort | head -n -$3 | xargs -r rm -rf
    ls -1d $2/*-incompleto/ 2>/dev/null | xargs -r rm -rf
  else
    ls -1d $2/*-incompleto/ | sort | head -n -2 | xargs -r rm -rf
    return 1
  fi
}

diario(){
  local d=$RAIZ/diario/$(date +%F_%H%M)-incompleto
  [ "$(livre_gb)" -ge 15 ] || { echo "$(date '+%F %T')  diario  FALHOU: menos de 15G livres" | tee -a "$RAIZ/STATUS.txt"; return 1; }
  FALHAS=(); mkdir -p $d/{cluster,db,files}; cd $d
  run etcd etcd
  run talos-config talos_cfg
  run objetos objetos
  run secrets segredos
  run pg-finlog dump finlog 'dump complete' pg finlog postgres-0
  run pg-travel-log dump travel-log 'dump complete' pg travel-log postgres-0
  run pg-travel-budget dump travel-budget 'dump complete' pg travel-budget travel-postgres-0
  run pg-netbox dump netbox 'dump complete' pg_netbox
  run pg-infrahub dump infrahub 'dump complete' pg_infrahub
  run pg-main dump pg-main 'dump complete' pg_main
  run pg-dc-insight dump dc-insight 'dump complete' pg_dci
  run mariadb-zabbix dump zabbix 'dump completed' maria
  run clickhouse clickhouse
  run gitlab gitlab_bkp
  run gitlab-etc gitlab_etc
  local v
  for v in forgejo/forgejo-data homarr/homarr-database mealie/mealie-data \
           netbox/netbox-media travel-log/app-uploads infrahub/infrahub-infrahub-server-storage-data zabbix-lab/grafana-zbx-data; do
    run $v volume ${v%/*} ${v#*/}
  done
  fechar diario/$(basename $d) diario $MANTER_DIARIOS
}
semanal(){
  local d=$RAIZ/semanal/$(date +%F_%H%M)-incompleto
  [ "$(livre_gb)" -ge 25 ] || { echo "$(date '+%F %T')  semanal  FALHOU: menos de 25G livres" | tee -a "$RAIZ/STATUS.txt"; return 1; }
  FALHAS=(); mkdir -p $d/files; cd $d
  run minio-dc-insight volume dc-insight data-dc-insight-minio-0
  run neo4j-infrahub neo4j_frio
  fechar semanal/$(basename $d) semanal $MANTER_SEMANAIS
}

rc=0
case "${1:-auto}" in
  semanal) semanal || rc=1 ;;
  *) diario || rc=1; if [ "$(date +%u)" = 7 ]; then semanal || rc=1; fi ;;
esac
exit $rc
