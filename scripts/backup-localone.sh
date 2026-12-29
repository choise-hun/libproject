#!/usr/bin/env bash
# 백업 장치에서 실행한다. Docker context는 운영 호스트를 가리켜야 한다.
set -euo pipefail
umask 077
: "${LOCALONE_PROJECT:?Coolify Compose 프로젝트 이름이 필요합니다}"
: "${BACKUP_MOUNT:?별도 백업 디스크의 마운트 경로가 필요합니다}"
mountpoint -q -- "$BACKUP_MOUNT" || { echo '백업 디스크가 마운트되지 않았습니다.' >&2; exit 1; }
root="$BACKUP_MOUNT/localone-backups"
mkdir -p -- "$root"
exec 9>"$root/.lock"
flock -n 9 || exit 1

container() {
  local ids
  ids=$(docker ps -q --filter "label=com.docker.compose.project=$LOCALONE_PROJECT" \
    --filter "label=com.docker.compose.service=$1")
  [[ "$ids" =~ ^[a-f0-9]{12}$ ]] || { echo "$1 컨테이너가 정확히 하나여야 합니다." >&2; return 1; }
  printf '%s' "$ids"
}
db=$(container db)
api=$(container api)
stamp=$(date -u +%Y%m%dT%H%M%SZ)
stage=$(mktemp -d "$root/.partial.XXXXXXXX")
docker exec "$db" pg_dump -U localone -d localone -Fc > "$stage/db.dump"
docker exec -i "$db" pg_restore --list < "$stage/db.dump" >/dev/null
docker exec "$api" tar -C /data/photos -cf - . > "$stage/photos.tar"
tar -tf "$stage/photos.tar" >/dev/null
(cd "$stage" && sha256sum db.dump photos.tar > SHA256SUMS && sha256sum -c SHA256SUMS)
mv -T -- "$stage" "$root/$stamp"
echo "백업 저장 완료 $stamp"
