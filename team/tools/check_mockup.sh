#!/bin/sh
# 시안 검사기(check_mockup.py)를 이 PC의 파이썬으로 부른다. mac은 python3만, Windows는 python만 있는 경우가 있다.
# 사용: sh ../team/tools/check_mockup.sh <시안.html> [<명세서.md>]   |   sh ../team/tools/check_mockup.sh --changed .
# 훅: sh ../team/tools/check_mockup.sh --hook post|stop   (표준 입력 JSON, 실패면 exit 2)
here="$(cd "$(dirname "$0")" && pwd)"
for py in python3 python; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >/dev/null 2>&1; then
    PYTHONIOENCODING=utf-8 exec "$py" "$here/check_mockup.py" "$@"
  fi
done
echo "시안 검사기: 파이썬 3을 찾지 못해 건너뛰었어요." >&2
exit 0
