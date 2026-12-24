"""Generate an NFC link or preview one fuel entry, entirely offline."""

import argparse
import re
from urllib.parse import urlencode

COMMAND = "주유완료"
MAX_ADVANCE_KM = 2_000
USAGE = "주유완료 뒤에 공백과 계기판 숫자를 입력하세요. 예) 주유완료 0320"


def nfc_link(username: str) -> str:
    username = username.removeprefix("@")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{1,28}[Bb][Oo][Tt]", username):
        raise ValueError("Telegram 봇 사용자 이름을 입력하세요. 예) example_fuel_bot")
    # Encode only the command. Some clients truncate a trailing %20.
    return f"https://t.me/{username}?" + urlencode({"text": COMMAND})


def parse_message(text: str) -> str:
    """Keep leading zeroes until we know whether the reading is abbreviated."""
    match = re.fullmatch(rf"{COMMAND}[ \t]+([0-9]{{4}}|[1-9][0-9]{{4,6}})", text.strip())
    if not match:
        raise ValueError(USAGE)
    return match[1]


def resolve_mileage(digits: str, previous: int | None) -> int:
    """Expand a four-digit reading forward from the previous odometer value."""
    if previous is not None and (type(previous) is not int or previous < 10_000):
        raise ValueError("직전 누적 주행거리를 확인하세요.")
    if re.fullmatch(r"[1-9][0-9]{4,6}", digits):
        reading = int(digits)
        if previous is not None and reading < previous:
            raise ValueError("전체 주행거리가 직전 기록보다 작습니다.")
        return reading
    if not re.fullmatch(r"[0-9]{4}", digits):
        raise ValueError(USAGE)
    if previous is None:
        raise ValueError("첫 기록에는 전체 누적 주행거리(5~7자리)를 입력하세요.")

    advance = (int(digits) - previous) % 10_000
    if advance > MAX_ADVANCE_KM:
        raise ValueError("증가량이 2,000km를 넘습니다. 전체 누적 주행거리를 입력하세요.")
    return previous + advance


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    link = commands.add_parser("link", help="NFC에 쓸 Telegram URL 생성")
    link.add_argument("username", help="봇 사용자 이름")
    preview = commands.add_parser("preview", help="시트에 저장하지 않고 결과 확인")
    preview.add_argument("message", help='예) "주유완료 0320"')
    preview.add_argument("--previous", type=int, help="직전 누적 주행거리 (km)")
    args = parser.parse_args()
    try:
        if args.action == "link":
            print(nfc_link(args.username))
        else:
            km = resolve_mileage(parse_message(args.message), args.previous)
            print(f"{COMMAND} · {km:,} km")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
