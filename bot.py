"""Optional single-user Telegram bot for a dedicated Google Sheets tab."""

import os
import sys
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

from fuel import COMMAND, parse_message, resolve_mileage

KST = timezone(timedelta(hours=9))
HEADER = ["날짜", "구분", "누적 주행거리", "메모"]
SCOPE = "https://www.googleapis.com/auth/spreadsheets"


class MileageSheet:
    def __init__(self, session, spreadsheet_id: str):
        self.session = session
        cells = quote("'주행거리'!A:D", safe="")
        self.url = (
            f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}/values/{cells}"
        )

    def read(self) -> list:
        response = self.session.get(
            self.url, params={"valueRenderOption": "UNFORMATTED_VALUE"}, timeout=15
        )
        response.raise_for_status()
        rows = response.json().get("values", [])
        if not rows or rows[0] != HEADER:
            raise RuntimeError("주행거리 탭의 첫 행을 확인하세요.")
        return rows[1:]

    def append(self, row: list) -> None:
        response = self.session.post(
            self.url + ":append",
            params={"valueInputOption": "RAW", "insertDataOption": "INSERT_ROWS"},
            json={"values": [row]},
            timeout=15,
        )
        response.raise_for_status()
        if response.json().get("updates", {}).get("updatedRows") != 1:
            raise RuntimeError("한 행이 추가되었는지 확인할 수 없습니다.")


def reply_for(update: dict, owner: int, sheet: MileageSheet) -> str | None:
    message = update.get("message", {})
    chat = message.get("chat", {})
    if (
        chat.get("type") != "private"
        or chat.get("id") != owner
        or message.get("from", {}).get("id") != owner
        or not isinstance(message.get("text"), str)
    ):
        return None

    try:
        digits = parse_message(message["text"])
    except ValueError as exc:
        return str(exc)

    rows = sheet.read()
    marker = f"tg:{message['message_id']}"
    if any(len(row) >= 4 and row[3] == marker for row in rows):
        return "이미 저장한 메시지입니다."

    previous = None
    if rows:
        if len(rows[-1]) < 3 or type(rows[-1][2]) is not int:
            return "시트의 마지막 누적 주행거리를 정수로 입력하세요."
        previous = rows[-1][2]
    try:
        km = resolve_mileage(digits, previous)
    except ValueError as exc:
        return str(exc)

    day = datetime.fromtimestamp(message["date"], KST).date().isoformat()
    sheet.append([day, COMMAND, km, marker])
    return f"{day} · {COMMAND} · {km:,} km 저장했습니다."


def poll(telegram, owner: int, sheet: MileageSheet) -> None:
    offset = 0
    while True:
        updates = telegram("getUpdates", offset=offset, timeout=30, allowed_updates=["message"])
        for update in updates:
            reply = reply_for(update, owner, sheet)
            if reply:
                telegram("sendMessage", chat_id=owner, text=reply)
            offset = update["update_id"] + 1


def main() -> None:
    import requests
    from google.auth.exceptions import GoogleAuthError
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2.service_account import Credentials

    required = (
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_USER_ID",
        "SPREADSHEET_ID",
        "GOOGLE_APPLICATION_CREDENTIALS",
    )
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise SystemExit("필수 환경 변수 누락 — " + ", ".join(missing))
    token, user_id, spreadsheet_id, key_path = (os.environ[name] for name in required)
    if not user_id.isdecimal() or int(user_id) < 1:
        raise SystemExit("TELEGRAM_USER_ID에 본인의 숫자 ID를 입력하세요.")

    def telegram(method, **data):
        response = requests.post(
            f"https://api.telegram.org/bot{token}/{method}", json=data, timeout=45
        )
        response.raise_for_status()
        result = response.json()
        if not result.get("ok"):
            raise RuntimeError("Telegram request failed")
        return result["result"]

    try:
        credentials = Credentials.from_service_account_file(key_path, scopes=[SCOPE])
        with AuthorizedSession(credentials) as session:
            sheet = MileageSheet(session, spreadsheet_id)
            sheet.read()  # Check the target tab before accepting messages.
            print("주유 기록 봇 대기 중", flush=True)
            poll(telegram, int(user_id), sheet)
    except KeyboardInterrupt:
        return
    except (
        requests.RequestException,
        GoogleAuthError,
        OSError,
        RuntimeError,
        ValueError,
        KeyError,
    ) as exc:
        # HTTP errors can contain the bot token in a URL. Do not log their text.
        sys.exit(f"연결 또는 저장 실패 ({type(exc).__name__}). 설정과 마지막 행을 확인하세요.")


if __name__ == "__main__":
    main()
