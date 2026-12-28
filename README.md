# NFC Fuel Logger

스티커를 읽으면 Telegram에 `주유완료`가 미리 입력됩니다. 한 칸 띄우고 주행거리를 적어 **직접 전송**하면 봇이 Google Sheets에 기록합니다.

![스티커를 읽고 Telegram에서 주유완료 0320을 직접 전송하면 봇이 직전 거리 49850을 기준으로 시트에 50320을 저장합니다.](docs/refuel-flow.svg)

- **처음에는** `주유완료 49850`처럼 전체 누적 거리(5~7자리)를 보냅니다.
- **다음부터는** 계기판의 뒤 네 자리를 보냅니다. 50,320 km라면 앞의 `0`을 포함해 `주유완료 0320`을 보내세요.

직전 기록 이후 **2,000 km를 넘게** 달렸다면 전체 거리를 보내세요.

**스티커**　[새로 만들기](#1-주유용-nfc-스티커-만들기) · [원본 복제](#기존-주유-스티커-복제하기)<br>
**프로필**　[저장하기](#주유-프로필-저장하기) · [불러오기](#저장한-프로필-불러오기)<br>
**자동화**　[봇과 시트 연결](#2-telegram과-google-sheets-연결하기) · [거리 계산 시험](#3-계정-없이-거리-계산-시험하기)

## 1. 주유용 NFC 스티커 만들기

NFC Tools에 **Telegram 링크 한 개**를 등록합니다. Python 파일을 가져오거나 [작업(Tasks)](https://www.wakdev.com/en/knowledge-base/troubleshooting/frequently-asked-question.html)을 등록할 필요가 없습니다.

![쓰기 탭에서 처음에는 레코드 추가로 URL을 등록하고, 기존 프로필이 있으면 추가 옵션에서 주유완료를 불러옵니다. 두 경우 모두 내 봇의 URL 한 개를 확인한 뒤 쓰기를 눌러 빈 스티커에 기록합니다.](docs/sticker-flow.svg)

휴대폰만으로 스티커를 만들고 입력창까지 확인할 수 있습니다. 시트에 저장하려면 [봇을 실행](#2-telegram과-google-sheets-연결하기)하세요.

### 준비물

- NFC 읽기·쓰기가 가능한 휴대폰, Telegram, NFC Tools([Android](https://www.wakdev.com/en/apps/nfc-tools-android.html) · [iPhone](https://www.wakdev.com/en/apps/nfc-tools-ios.html))
- 쓰기 가능한 빈 NFC 스티커 한 장. NDEF를 지원하는 [NTAG213(144바이트)](https://www.wakdev.com/en/knowledge-base/nfc-basics/choosing-the-right-nfc-chip.html)이면 충분합니다. 금속에 붙일 때는 금속 부착용을 고르세요.

갤럭시는 **설정 → 연결 → NFC 및 비접촉 결제**를 켜세요. **NFC 태그 읽기/쓰기** 항목이 있으면 함께 켭니다.

### 내 봇의 링크 만들기

1. 기존 주유 봇을 사용하거나 [BotFather](https://t.me/BotFather)에서 `/newbot`으로 봇을 만들고 개인 대화에서 **시작**을 누릅니다.
2. 아래의 `example_fuel_bot`만 내 봇의 사용자 이름으로 바꿉니다. 앞의 `@`는 빼고 **봇 토큰은 넣지 마세요.**

```text
https://t.me/example_fuel_bot?text=%EC%A3%BC%EC%9C%A0%EC%99%84%EB%A3%8C
```

휴대폰 브라우저에서 열어 내 봇의 입력창에 `주유완료`가 뜨는지 확인하세요. [초안 링크](https://core.telegram.org/api/links#public-username-links)는 자동 전송하지 않습니다.

<details>
<summary>PC에서 같은 링크 만들기</summary>

저장소 루트에서 예시 이름을 내 봇의 사용자 이름으로 바꿔 실행합니다.

```bash
python3 fuel.py link example_fuel_bot
```

</details>

### NFC Tools로 링크 쓰기

1. **쓰기(Write) → 레코드 추가(Add a record) → URL / URI**를 선택합니다.
2. [주소 입력 화면](https://www.wakdev.com/contents/apps/articles/nfc-tools-write-url-en-3.png)에서 앞칸이 `https://`라면 뒷칸에 아래 한 줄을 붙여 넣고 봇 이름을 바꿉니다. 입력칸이 하나면 [전체 주소](#내-봇의-링크-만들기)를 쓰세요.

```text
t.me/example_fuel_bot?text=%EC%A3%BC%EC%9C%A0%EC%99%84%EB%A3%8C
```

**확인(OK)** 버튼을 누르면 앱의 쓰기 목록에 URL이 추가됩니다. 아직 스티커는 비어 있습니다. 한 번만 쓰거나 저장 메뉴가 없으면 [스티커에 기록하기](#스티커에-기록하기)로 넘어가세요.

### 주유 프로필 저장하기

[Android용 NFC Tools Pro](https://www.wakdev.com/en/apps/other-apps/nfc-tools-pro-edition.html)에서는 스티커가 없어도 쓰기 목록을 **태그 프로필**로 미리 저장할 수 있습니다.

1. 쓰기 목록에 내 봇 URL 한 개만 있는지 확인합니다.
2. [쓰기 → 추가 옵션(More options)](https://www.wakdev.com/contents/apps/nfctools/max/nfc-tools-03.png)에서 **태그 프로필 저장(Save a tag profile)** 메뉴를 선택합니다.
3. 이름을 `주유완료`로 저장한 뒤 [프로필 관리(Manage tag profiles)](https://www.wakdev.com/contents/apps/nfctoolspro/max/nfctoolspro-04.png)에서 확인합니다.

프로필 이름은 앱에서 찾을 때 씁니다. Telegram 입력 문구는 URL의 `?text=` 값이 결정합니다.

### 저장한 프로필 불러오기

쓰기 목록이 비어 있을 때만 불러오세요. 이미 내 봇 URL 한 개가 있으면 [바로 기록](#스티커에-기록하기)할 수 있습니다.

1. **쓰기 → 추가 옵션 → 프로필 불러오기(Load from a tag profile)** 메뉴를 엽니다.
2. `주유완료`를 선택하고 쓰기 목록에 **내 봇 URL 한 개**가 보이면 [스티커에 기록](#스티커에-기록하기)하세요.

<details>
<summary>iPhone 저장 방법 · 저장 메뉴가 없을 때</summary>

- **iPhone**은 [쓰기 → 추가 옵션](https://www.wakdev.com/contents/newsletters/20191113.html)에서 `Save`로 저장하고 `Load`로 불러옵니다. [메뉴 화면 보기](https://www.wakdev.com/contents/newsletters/files/0fdf058d-4eb0-4c32-bdb0-76550a866f93.png)
- **저장 메뉴가 없으면** 내 봇의 전체 URL을 메모에 보관하고 필요할 때 [쓰기 목록에 추가](#nfc-tools로-링크-쓰기)하세요.

</details>

<details>
<summary>태그 가져오기 · 폰 교체 · 목록 비우기</summary>

Android Pro의 **쓰기 → 추가 옵션**에서 선택합니다.

- **실물 스티커**가 있으면 [Import records from tag](https://www.wakdev.com/contents/apps/nfctoolspro/max/nfctoolspro-06.png)를 누르고 원본을 읽은 뒤 떼세요. 필요하면 URL의 봇 이름을 바꾸고 [프로필로 저장](#주유-프로필-저장하기)합니다.
- **휴대폰을 바꿨다면** 기존 폰에서 `Export all tag profiles`로 내보낸 파일을 새 폰으로 옮깁니다. `Import tag profiles`로 파일을 가져온 뒤 `주유완료`를 불러오세요. 다른 프로필도 포함될 수 있으니 백업 파일은 공개하지 마세요.
- **쓰기 목록에 다른 내용이 있으면** 필요한 항목을 먼저 저장한 뒤 `Clear record list`로 현재 목록을 비우고 한 번만 불러오세요.

</details>

### 스티커에 기록하기

1. **읽기(Read)** 탭에서 빈 스티커의 쓰기 가능 여부를 확인하고 휴대폰에서 뗍니다.
2. **쓰기** 탭에서 URL 한 개를 확인하고 **쓰기(Write / … Bytes)** 버튼을 누릅니다.
3. 휴대폰 뒷면의 NFC 안테나를 스티커에 대고 완료 메시지가 뜰 때까지 기다립니다.

[NFC Tools 쓰기 화면](https://www.wakdev.com/en/knowledge-base/how-to-guides/how-to-write-a-link-url-on-an-nfc-chip.html)에서 버튼 위치를 볼 수 있습니다. [태그 잠금](https://www.wakdev.com/en/knowledge-base/videos/how-to-protect-your-nfc-tags.html)은 되돌릴 수 없으므로 선택하지 마세요.

### 붙이기 전에 확인하기

- [ ] **읽기** 탭에 내 봇의 URL 한 개가 있고 `?text=` 뒤의 값이 보입니다.
- [ ] 기존 초안을 비우고 Telegram 대화 목록으로 돌아갑니다. NFC Tools를 닫고 잠금을 푼 채 스티커를 읽으면 내 봇의 입력창에 `주유완료`가 뜹니다. 링크 알림이 뜨면 눌러 여세요.
- [ ] 차량에 붙일 위치에서도 같은 문구가 뜹니다. 전송하지 않고도 확인할 수 있습니다.

이제 주유할 때는 스티커만 읽으세요. 매번 프로필을 불러오거나 주행거리에 맞춰 스티커를 다시 쓸 필요가 없습니다.

### 기존 주유 스티커 복제하기

**원본 A 읽기 → A 떼기 → 빈 스티커 B에 쓰기** 순서입니다. 한 장씩만 대세요. 복사해도 시트에 주유 기록이 추가되지는 않습니다.

<details>
<summary>Android · iPhone 태그 복사 메뉴와 스캔 순서</summary>

쓰기 대상의 내용이 덮어써질 수 있습니다. 원본과 빈 스티커를 구분하세요.

1. **읽기**에서 A에는 주유 URL 한 개가 있고 B는 비어 있으며 쓰기 가능한지 확인합니다. 두 장을 모두 뗍니다.
2. Android는 [기타 → 태그 복사(Copy tag)](https://www.wakdev.com/contents/apps/nfctools/max/nfc-tools-05.png), iPhone은 [Other](https://www.wakdev.com/contents/apps/nfctools/ios/capt/max/img01.png) → [Copy Tag](https://www.wakdev.com/en/apps/nfc-tools-ios/release-notes.html)를 선택합니다.
3. 원본 읽기 안내가 뜨면 **A만** 다시 댑니다. 읽기가 끝나면 A를 떼어 따로 둡니다.
4. 쓰기 안내가 뜨면 **B만** 대고 완료될 때까지 기다립니다. 순서가 헷갈리면 취소하고 2번부터 다시 시작하세요.
5. B의 URL이 A와 같은지 보고 [입력창도 확인](#붙이기-전에-확인하기)합니다. [일련번호(UID)](https://www.wakdev.com/en/knowledge-base/nfc-chips/nxp-ntag213.html)는 달라도 정상입니다.

</details>

<details>
<summary>스티커가 안 읽히거나 Telegram 문구가 잘못 뜰 때</summary>

- **반응 없음** — [갤럭시 NFC 안테나 위치](https://www.samsungsvc.co.kr/solution/1565668)를 확인하고 케이스를 벗겨 금속에서 떨어진 곳에서 시도하세요.
- **쓰기 실패** — [잠금 상태와 남은 용량](https://www.wakdev.com/en/knowledge-base/troubleshooting/why-i-cannot-read-or-write-my-nfc-chips.html)을 확인하세요. 읽기 전용이면 새 스티커를 사용합니다.
- **링크가 열리지 않음** — 유형이 `URL / URI`인지, `https://`가 한 번만 있는지 확인하세요. 일반 텍스트로 기록했다면 URL로 다시 쓰세요.
- **문구 누락 또는 `주유완료%2` 표시** — 기존 초안을 비우고 대화 목록으로 나갔다가 다시 여세요. URL 끝에 공백이나 `%20`을 붙이지 마세요.
- **복사 메뉴가 없거나 원본이 손상됨** — [같은 봇의 링크](#내-봇의-링크-만들기)를 B에 쓰세요. 원본에 다른 레코드가 있을 때도 이 방법으로 주유 링크만 옮길 수 있습니다.

</details>

## 2. Telegram과 Google Sheets 연결하기

Python 3.10 이상이 설치된 컴퓨터에서 [bot.py](bot.py)를 실행하세요. 다른 프로그램과 메시지 수신이 겹치지 않도록 전용 봇 하나와 별도 테스트 시트로 시작합니다.

<details>
<summary><strong>Google Sheets 준비 · 환경 변수 4개 · 봇 실행 명령</strong></summary>

1. Google Cloud에서 Google Sheets API를 활성화하고 서비스 계정을 만듭니다. 키 JSON 파일은 저장소 밖에 보관합니다.
2. 새 스프레드시트를 서비스 계정 이메일에 편집자로 공유합니다. 탭 이름을 `주행거리`로 바꾸고 아래 한 줄을 복사해 **A1**에 붙여 넣으세요. 제목이 A1부터 D1까지 네 칸에 나뉘어야 합니다.

   ```text
   날짜	구분	누적 주행거리	메모
   ```

3. 봇을 실행할 환경에 다음 값을 설정합니다.

   - `TELEGRAM_BOT_TOKEN` — BotFather가 발급한 전용 봇 토큰
   - `TELEGRAM_USER_ID` — 본인의 숫자 Telegram 사용자 ID
   - `SPREADSHEET_ID` — 시트 주소의 `/d/` 다음부터 다음 `/` 전까지의 문서 ID
   - `GOOGLE_APPLICATION_CREDENTIALS` — 서비스 계정 키 JSON 파일의 절대 경로

4. 저장소 루트에서 가상 환경을 만들고 봇을 한 개만 실행합니다.

   ```bash
   python3 -m venv .venv
   . .venv/bin/activate
   python -m pip install -r requirements.txt
   python bot.py
   ```

</details>

**저장 확인** — `주유 기록 봇 대기 중`이 보이면 스티커를 읽고 아래 메시지를 순서대로 보내 보세요. 금액과 주유량은 입력하지 않습니다.

| 보낼 메시지 | 시트에 저장된 값 |
| --- | --- |
| `주유완료 49850` | C2에 `49850` |
| `주유완료 0320` | C3에 `50320` |

봇 답장에는 차례로 **49,850 km**와 **50,320 km**가 표시됩니다. 봇은 마지막 행의 C열을 직전 거리로 사용하므로 행 순서를 유지하고 주행거리는 정수로 두세요.

## 3. 계정 없이 거리 계산 시험하기

저장소 루트에서 Python 3.10 이상으로 실행합니다. 시트에 쓰지 않습니다.

```bash
python3 fuel.py preview "주유완료 49850"
# 주유완료 · 49,850 km

python3 fuel.py preview "주유완료 0320" --previous 49850
# 주유완료 · 50,320 km

python3 -m unittest -v
```

<details>
<summary>주행거리 계산 예시와 저장이 보류되는 경우</summary>

뒤 네 자리와 일치하는 값 중 직전 기록과 같거나 더 큰 가장 가까운 값을 찾습니다. 10,000 km 이상 건너뛴 경우는 뒤 네 자리만으로 판별할 수 없습니다. 전체 거리를 입력해도 직전 기록보다 작으면 저장하지 않습니다.

| 직전 기록 | 전송할 메시지 | 결과 |
| ---: | --- | --- |
| 없음 | `주유완료 0320` | 기준이 없어 저장 보류 |
| 49,850 km | `주유완료 0000` | 50,000 km |
| 49,850 km | `주유완료 1850` | 51,850 km (+2,000 km) |
| 49,850 km | `주유완료 1851` | +2,001 km라서 전체 거리 요청 |
| 49,850 km | `주유완료 9849` | +9,999 km로 해석되어 저장 보류 |
| 49,850 km | `주유완료 53900` | 53,900 km (전체 거리 입력) |

</details>

## 동작과 검증 범위

차량 한 대와 운전자 한 명을 위한 도구입니다.

- [fuel.py](fuel.py)가 링크 생성과 거리 계산을 담당합니다. [bot.py](bot.py)는 지정한 사용자의 [Telegram 개인 메시지](https://core.telegram.org/bots/api#getupdates)를 받아 [시트에 한 행](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets.values/append)을 추가합니다.
- [계산 테스트](test_fuel.py)와 [연동 테스트](test_bot.py)는 네트워크 없이 실행합니다. Telegram과 Sheets 응답은 모의 데이터입니다. 실물 태그와 실제 계정의 쓰기 권한은 위 절차로 확인하세요.

<details>
<summary>중복 저장과 연결 오류 처리</summary>

- 날짜는 전송 시각을 한국 시간으로 변환해 기록합니다. 메모 열의 메시지 번호(예를 들어 `tg:20`)로 같은 메시지의 재처리를 막습니다. 같은 내용을 새 메시지로 보내면 별도 기록입니다.
- 연결 오류가 발생하면 봇이 종료됩니다. 시트의 마지막 행과 연결 설정을 확인하고 다시 실행하세요. 여러 봇이 같은 시트에 동시에 쓸 때의 중복 방지는 지원하지 않습니다.

</details>
