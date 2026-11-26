"""Create/check a complete product contract copy, without model-only directives.

This checks preservation, not product correctness or publication safety.
"""
import argparse
from pathlib import Path
import re
import sys


class CopyError(ValueError):
    pass


def product_copy(text):
    """Remove only the known quoted model-instruction blocks; keep all other lines."""
    lines = text.splitlines(keepends=True)
    result = []
    skipping = False
    for line in lines:
        if line.startswith("> **구현 Claude 필수 지침**:"):
            skipping = True
            continue
        if skipping and line.startswith(">"):
            if not re.match(r"^>\s*(?:[12]\.\s|\s*$)", line):
                raise CopyError("알 수 없는 AI 지시 블록: 공개 범위를 D가 먼저 확인해야 합니다")
            continue
        skipping = False
        result.append(line)
    return "".join(result)


def step_parts(text, step):
    lines = text.splitlines(keepends=True)
    found = [i for i, line in enumerate(lines)
             if re.match(r"^## " + re.escape(step) + r"(?:\s|$)", line)]
    if len(found) != 1:
        raise CopyError(f"실제 계약의 '## {step}' 절이 정확히 하나여야 합니다")
    start = found[0]
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].startswith("## ")), len(lines))
    return lines[:start], lines[start:end], lines[end:]


def cells(line):
    line = line.strip()
    return [cell.strip() for cell in line[1:-1].split("|")] if (
        line.startswith("|") and line.endswith("|")) else None


def preserved(before, after):
    if before == after:
        return True
    # Only fill originally empty table cells; populated values cannot disappear.
    old, new = cells(before), cells(after)
    return bool(old and new and len(old) == len(new)
                and all(not a or a == b for a, b in zip(old, new)))


def check(source, candidate, step):
    baseline = product_copy(source)
    if product_copy(candidate) != candidate:
        raise CopyError("수정본에 AI 전용 지시가 남아 있습니다")
    prefix, old, suffix = step_parts(baseline, step)
    new_prefix, new, new_suffix = step_parts(candidate, step)
    if prefix != new_prefix or suffix != new_suffix:
        raise CopyError("대상 Step 밖의 계약 본문/제목/다른 Step이 원본과 다릅니다")
    # Existing populated lines must remain in order. Additions are permitted.
    cursor = 0
    for line in old:
        if not line.strip():
            continue
        while cursor < len(new) and not preserved(line, new[cursor]):
            cursor += 1
        if cursor == len(new):
            raise CopyError("원본 행/문구/골격/테스트 누락 또는 변경: " + line.strip()[:160])
        cursor += 1
    return len(old), len(new)


def read(path):
    data = Path(path).read_bytes()
    if data.startswith(b"\xef\xbb\xbf") or b"\r" in data:
        raise CopyError(f"UTF-8(BOM 없음)/LF가 아닙니다: {path}")
    return data.decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="고정 SHA에서 추출한 실제 기능 계약 파일")
    parser.add_argument("candidate", help="완전한 기능 계약 수정본")
    parser.add_argument("--step", required=True)
    parser.add_argument("--init", action="store_true", help="없는 경로에만 전체 제품 계약 복사")
    args = parser.parse_args()
    try:
        source = read(args.source)
        if args.init:
            text = product_copy(source)
            step_parts(text, args.step)
            target = Path(args.candidate)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(text)
            print("전체 제품 계약 복사 완료. 대상 Step의 열린 항목을 원본 행을 보존하며 보완하세요.")
        else:
            old, new = check(source, read(args.candidate), args.step)
            print(f"보존 검사 통과: {args.step} 원본 {old}줄 / 수정본 {new}줄. 제품 의미·공개 범위는 별도 검토.")
    except (CopyError, OSError, UnicodeError) as exc:
        print(f"계약 복사 검사 실패: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
