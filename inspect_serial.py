"""Inspect a saved integrated serial sample without opening hardware or a database."""
import argparse
from pathlib import Path

from telemetry import parse_serial


def inspect_lines(lines):
    total = blank = valid = invalid = dry = 0
    lowest = highest = None
    examples = []
    for total, line in enumerate(lines, 1):
        if not line.strip():
            blank += 1
            continue
        try:
            reading = parse_serial(line)
        except ValueError:
            invalid += 1
            if len(examples) < 5:
                examples.append(str(total))
            continue
        valid += 1
        moisture = reading.soil_humidity
        dry += moisture < 40
        lowest = moisture if lowest is None else min(lowest, moisture)
        highest = moisture if highest is None else max(highest, moisture)

    print(f"전체 {total}행 · 정상 {valid} · 빈 행 {blank} · 불량 {invalid}")
    if valid:
        print(f"정상 관측의 토양 수분: {lowest:g}~{highest:g}% · 40% 미만 {dry}건")
    else:
        print("유효한 관측이 없습니다.")
    if examples:
        print("불량 행 번호 (처음 5개): " + ", ".join(examples))
    return 0 if valid and not (blank or invalid) else 1


def main():
    parser = argparse.ArgumentParser(description="저장된 통합 시리얼 기록의 관측 품질 점검")
    parser.add_argument("input", type=Path, help="UTF-8 통합 프레임 텍스트 파일")
    args = parser.parse_args()
    try:
        if not args.input.is_file():
            parser.exit(2, "입력 오류: 일반 파일을 지정하세요.\n")
        with args.input.open(encoding="utf-8-sig") as lines:
            return inspect_lines(lines)
    except (OSError, UnicodeError) as error:
        parser.exit(2, f"입력 오류: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
