# NFC Fuel Logger

주유할 때 NFC 스티커에 휴대폰을 대면 Telegram 봇 대화창에 `주유완료`가 미리 입력됩니다. 한 칸 띄우고 **처음에는 전체 누적 주행거리(5~7자리)**, 이후에는 **계기판 뒤 네 자리**를 입력해 보내세요. 봇이 누적 주행거리를 계산해 Google Sheets에 저장합니다. 금액과 주유량은 입력하지 않습니다.

> 직전 기록이 **49,850 km**이고 계기판에 **50,320 km**가 표시됩니다.<br>
> 스티커를 읽으면 Telegram 입력창에 `주유완료`가 채워집니다.<br>
> 공백과 `0320`을 더해 **직접 전송**하면 시트에 **50,320 km**가 기록됩니다.

차량 한 대와 운전자 한 명을 위한 도구입니다. **스티커 제작과 입력창 확인은 휴대폰만으로 가능합니다.** 시트에 저장하려면 2단계에서 봇을 실행하세요.

## 1. 주유용 NFC 스티커 만들기

NFC Tools에 미리 등록할 값은 **Telegram 입력창에 `주유완료`를 채우는 URL 한 개**입니다. 이 URL에 이름을 붙여 **태그 프로필**로 저장하면, 나중에 원본 스티커 없이도 불러와 새 스티커에 쓸 수 있습니다.

- 처음이라면 [내 봇의 링크 만들기](#내-봇의-링크-만들기) → [쓰기 목록에 URL 추가](#nfc-tools로-링크-쓰기) → [프로필 저장](#주유-프로필-저장하기) 순서로 진행하세요.
- 이미 등록했다면 [저장한 프로필 불러오기](#저장한-프로필-불러오기)부터 시작하세요.
- 실물 스티커가 있고 같은 스티커를 한 장 더 만들려면 [기존 주유 스티커 복제하기](#기존-주유-스티커-복제하기)를 보세요.

**자동화는 어디서 실행되나요?** [fuel.py](fuel.py)는 링크를 만듭니다. NFC Tools의 **쓰기(Write)** 탭에서 이 링크를 표준 NFC 형식(NDEF)으로 스티커에 기록합니다. 스티커를 읽고 Telegram에서 메시지를 보내면 컴퓨터에서 실행 중인 [bot.py](bot.py)가 거리를 계산해 시트에 저장합니다. Python 파일을 앱에 가져오거나 [작업(Tasks)](https://www.wakdev.com/en/knowledge-base/troubleshooting/frequently-asked-question.html)을 등록할 필요가 없습니다.

### 준비물

- **쓰기 가능한 빈 NFC 스티커 한 장**을 준비합니다. NDEF 형식을 지원하는 [NTAG213(144바이트)](https://www.wakdev.com/en/knowledge-base/nfc-basics/choosing-the-right-nfc-chip.html)이면 충분합니다. 금속에 붙일 때는 금속 부착용(Anti-Metal) 제품을 고르세요.
- **NFC 읽기·쓰기를 지원하는 휴대폰**에 Telegram과 NFC Tools([Android](https://www.wakdev.com/en/apps/nfc-tools-android.html) · [iOS](https://www.wakdev.com/en/apps/nfc-tools-ios.html))를 설치합니다. 갤럭시는 **설정 → 연결 → NFC 및 비접촉 결제**에서 NFC를 켜고, **NFC 태그 읽기/쓰기** 항목이 있으면 함께 켭니다.

### 내 봇의 링크 만들기

기존 주유 봇이 있으면 그 봇의 사용자 이름을 사용합니다. 처음이라면 [BotFather](https://t.me/BotFather)에서 `/newbot`으로 전용 봇을 만들고, 만든 봇과의 개인 대화에서 **시작**을 누릅니다.

아래 주소를 복사해 `example_fuel_bot` 부분만 내 봇의 **사용자 이름**으로 바꾸세요. 앞의 `@`는 뺍니다. **봇 토큰은 스티커에 쓰지 마세요.**

```text
https://t.me/example_fuel_bot?text=%EC%A3%BC%EC%9C%A0%EC%99%84%EB%A3%8C
```

PC에서는 아래 명령의 `example_fuel_bot`을 내 봇의 사용자 이름으로 바꿔 같은 주소를 만들 수 있습니다.

```bash
python3 fuel.py link example_fuel_bot
```

**쓰기 전에** 휴대폰 브라우저에서 완성한 주소를 열어 내 봇의 입력창에 `주유완료`가 뜨는지 확인합니다. [Telegram 초안 링크](https://core.telegram.org/api/links#public-username-links)는 메시지를 자동으로 보내지 않습니다. 확인한 문구를 지우고 대화 목록으로 돌아가세요.

### NFC Tools로 링크 쓰기

1. **쓰기(Write) → 레코드 추가(Add a record) → URL / URI**를 선택합니다. **텍스트**를 선택하면 링크가 일반 글자로 저장됩니다.
2. [주소 입력 화면](https://www.wakdev.com/contents/apps/articles/nfc-tools-write-url-en-3.png)에서 앞칸을 `https://`로 선택하고, **뒷칸에 아래 한 줄을 복사**해 `example_fuel_bot`만 내 봇의 사용자 이름으로 바꿉니다.

   ```text
   t.me/example_fuel_bot?text=%EC%A3%BC%EC%9C%A0%EC%99%84%EB%A3%8C
   ```

   접두사를 고르는 칸이 없으면 [위의 전체 주소](#내-봇의-링크-만들기)를 사용합니다. 완성된 주소는 `https://t.me/`로 시작해야 합니다. `?text=` 뒤의 값은 그대로 두세요.

3. **확인(OK)** 버튼을 누르면 쓰기 목록에 URL이 추가됩니다. 내 봇의 URL 한 개만 있는지 확인하세요. 이 시점에는 스티커에 아무것도 쓰지 않았습니다.
4. 다음에도 쓰려면 아래에서 프로필로 저장하세요. 한 번만 쓰거나 저장 메뉴가 없으면 [스티커에 기록하기](#스티커에-기록하기)로 바로 이동하세요.

### 주유 프로필 저장하기

[Android NFC Tools Pro Edition](https://www.wakdev.com/en/apps/other-apps/nfc-tools-pro-edition.html) 기준입니다. 처음 한 번은 본인 봇 주소로 휴대폰에 프로필을 만듭니다. 이때는 실물 스티커가 없어도 됩니다.

1. **쓰기(Write)** 탭에 내 봇의 URL 한 개만 있는지 확인합니다. 기존 스티커에서 링크를 가져오려면 빈 쓰기 목록에서 **추가 옵션(More options)** → [태그에서 레코드 가져오기(Import records from tag)](https://www.wakdev.com/contents/apps/nfctoolspro/max/nfctoolspro-06.png)를 선택해 원본을 읽고 떼세요. 다른 봇을 쓰려면 URL에서 사용자 이름을 수정합니다.
2. [쓰기 → 추가 옵션](https://www.wakdev.com/contents/apps/nfctools/max/nfc-tools-03.png)에서 **태그 프로필 저장(Save a tag profile)** 메뉴를 선택합니다.
3. 이름을 `주유완료`로 입력하고 저장합니다. **추가 옵션 → 프로필 관리(Manage tag profiles)** 목록에 `주유완료`가 보이면 등록된 것입니다. 프로필 이름은 앱에서 찾을 때 쓰고, Telegram에 채워지는 문구는 URL의 `?text=` 값이 결정합니다.

[Android 프로필 메뉴 화면](https://www.wakdev.com/contents/apps/nfctoolspro/max/nfctoolspro-04.png) · [iPhone 저장·불러오기 화면](https://www.wakdev.com/contents/newsletters/files/0fdf058d-4eb0-4c32-bdb0-76550a866f93.png)

### 저장한 프로필 불러오기

1. NFC Tools를 다시 열어 **쓰기(Write)** 탭을 확인합니다. 내 봇의 URL 한 개만 남아 있으면 [바로 스티커에 기록](#스티커에-기록하기)해도 됩니다. 다른 내용이 남아 있으면 필요한 항목을 먼저 저장하고 **추가 옵션 → 쓰기 목록 비우기(Clear record list)** 메뉴로 현재 목록을 비웁니다.
2. **쓰기(Write) → 추가 옵션(More options) → 프로필 불러오기(Load from a tag profile)** 메뉴에서 `주유완료`를 선택합니다.
3. 쓰기 목록에 **내 봇의 URL 한 개**가 다시 나타나면 불러오기가 끝났습니다. 봇 사용자 이름과 `?text=` 뒤의 값을 확인한 다음 [스티커에 기록](#스티커에-기록하기)하세요.

- **휴대폰을 바꿨다면** 이전 기기의 추가 옵션에서 `Export all tag profiles`로 내보낸 파일을 새 기기로 옮깁니다. 새 기기의 `Import tag profiles`로 파일을 가져온 뒤 위 순서대로 `주유완료`를 불러옵니다. 백업에는 다른 프로필도 들어갈 수 있으므로 공개 저장소에 올리지 마세요.
- **iPhone**에서는 [쓰기 → 추가 옵션](https://www.wakdev.com/contents/newsletters/20191113.html)에서 `Save`로 저장하고 `Load`로 불러옵니다. 앱 버전에 따라 메뉴 이름은 다를 수 있습니다.
- **프로필 메뉴가 없다면** 내 봇의 전체 URL을 메모에 보관하고 필요할 때 [쓰기 목록에 다시 추가](#nfc-tools로-링크-쓰기)하세요.

### 스티커에 기록하기

1. **읽기(Read)** 탭에서 새 스티커가 비어 있고 쓰기 가능한지 확인한 뒤 휴대폰에서 뗍니다.
2. **쓰기(Write)** 탭에 내 봇의 URL 한 개만 있는지 확인하고 **쓰기(Write / … Bytes)** 버튼을 누릅니다.
3. 휴대폰 뒷면의 NFC 안테나 부분을 새 스티커에 대고 완료 메시지가 뜰 때까지 기다립니다. [동작 확인](#붙이기-전에-확인하기)까지 끝나면 이후 주유할 때는 스티커만 읽으면 됩니다. 매번 프로필을 불러올 필요가 없습니다.

[NFC Tools 공식 화면 안내](https://www.wakdev.com/en/knowledge-base/how-to-guides/how-to-write-a-link-url-on-an-nfc-chip.html)에서 버튼 위치를 볼 수 있습니다. [태그 잠금](https://www.wakdev.com/en/knowledge-base/videos/how-to-protect-your-nfc-tags.html)은 되돌릴 수 없으므로 선택하지 마세요.

### 기존 주유 스티커 복제하기

**원본 A 읽기 → A 떼기 → 빈 스티커 B에 쓰기** 순서입니다. 기존 봇과 시트를 그대로 사용하며, 스티커를 복제해도 시트에 주유 기록이 추가되지는 않습니다.

1. **두 장을 구분합니다.** NFC Tools의 **읽기(Read)** 탭에서 한 장씩 확인합니다. A에는 내 봇으로 연결되는 `https://t.me/…?text=…` URL 한 개가 있어야 합니다. B는 쓰기 가능한 빈 스티커여야 합니다. 두 장을 모두 휴대폰에서 떼세요.
2. **복사 메뉴를 엽니다.** Android는 [기타(Other) → 태그 복사(Copy tag)](https://www.wakdev.com/contents/apps/nfctools/max/nfc-tools-05.png)를 누릅니다. iPhone은 [첫 화면의 Other](https://www.wakdev.com/contents/apps/nfctools/ios/capt/max/img01.png)에서 [Copy Tag](https://www.wakdev.com/en/apps/nfc-tools-ios/release-notes.html)를 선택합니다.
3. **원본을 읽으라는 안내가 뜨면 A만 댑니다.** 1번에서 이미 읽었어도 복사 메뉴에서 다시 읽어야 합니다. 읽기가 끝나면 A를 떼어 따로 둡니다.
4. **다음 태그에 쓰라는 안내가 뜨면 B만 댑니다.** 쓰기 대상의 내용은 덮어써질 수 있으므로 순서가 헷갈리면 취소하고 2번부터 다시 시작하세요. 완료 메시지가 뜰 때까지 B를 움직이지 마세요.
5. **B를 확인합니다.** 읽기 탭에서 B의 URL이 A와 같은지 확인합니다. 두 스티커의 [일련번호(UID)](https://www.wakdev.com/en/knowledge-base/nfc-chips/nxp-ntag213.html)는 달라도 정상입니다. 이어서 [B로 Telegram 입력창을 확인](#붙이기-전에-확인하기)하세요.

**복사 메뉴가 없거나 원본이 손상됐다면** [같은 봇의 링크를 만들어](#내-봇의-링크-만들기) B에 쓰면 됩니다. 원본에 다른 레코드도 들어 있다면 이 방법으로 주유 링크만 옮기세요.

### 붙이기 전에 확인하기

1. **읽기** 탭에서 다시 스캔해 URL이 하나이고 내 봇 이름과 `?text=` 뒤의 내용이 보이는지 확인합니다.
2. Telegram에 남은 초안을 비우고 대화 목록으로 돌아갑니다. NFC Tools를 닫고 화면 잠금을 푼 상태에서 **새 스티커만** 다시 읽습니다. 링크 알림이 뜨면 눌러 Telegram으로 엽니다. 내 봇 입력창에 **`주유완료`만** 뜨면 성공입니다. 전송하지 않아도 확인할 수 있습니다.
3. 차량의 센터 콘솔처럼 휴대폰을 대기 쉬운 평평한 곳에서 한 번 더 시험한 뒤 부착합니다. 주행거리가 바뀌어도 스티커를 다시 쓸 필요가 없습니다.

| 증상 | 확인할 내용 |
| --- | --- |
| 스티커에 반응이 없음 | [갤럭시 NFC 안테나 위치](https://www.samsungsvc.co.kr/solution/1565668)를 참고해 휴대폰을 대는 위치를 바꿔 보세요. 케이스를 벗기고 금속에서 떨어진 곳에서도 시도해 보세요. |
| 읽기는 되지만 쓰기가 실패함 | **읽기** 탭에서 [잠금 상태와 사용 가능한 용량](https://www.wakdev.com/en/knowledge-base/troubleshooting/why-i-cannot-read-or-write-my-nfc-chips.html)을 확인하세요. 읽기 전용이면 쓰기 가능한 새 스티커를 사용하세요. |
| 브라우저에서 열리지만 스티커로는 안 열림 | **읽기** 탭에서 레코드 유형이 URL / URI인지, 주소에 `https://`가 중복되지 않았는지 확인하세요. |
| 대화만 열리거나 `주유완료%2`가 보임 | 기존 초안을 지우고 대화 목록으로 나온 뒤 링크를 다시 여세요. 주소 끝에 공백이나 `%20`을 붙이지 마세요. 공백은 전송할 때 직접 입력합니다. |

## 2. Telegram과 Google Sheets 연결하기

실제로 저장하려면 Python 3.10 이상이 설치된 컴퓨터에서 봇을 실행해야 합니다. **전용 봇과 별도 테스트 시트**로 시작하세요. 다른 프로그램이 이미 처리 중인 봇으로 실행하면 메시지 수신이 충돌할 수 있습니다.

1. Google Cloud 프로젝트에서 Google Sheets API를 활성화하고 서비스 계정을 준비합니다. 키 JSON 파일은 저장소 밖에 보관합니다.
2. 새 스프레드시트를 서비스 계정 이메일에 편집자로 공유합니다. 탭 이름을 `주행거리`로 지정하고 **첫 행 A1:D1에 아래 네 제목만** 입력합니다.

   | 날짜 | 구분 | 누적 주행거리 | 메모 |
   | --- | --- | --- | --- |
   | 2024-01-01 | 주유완료 | 49850 | tg:19 |
   | 2024-01-02 | 주유완료 | 50320 | tg:20 |

   두 번째와 세 번째 행은 아래 시험을 마친 뒤의 예시입니다. 날짜와 메시지 번호는 달라질 수 있습니다. 마지막 행의 C열을 직전 거리로 사용하므로 행은 입력 순서대로 두고, 해당 열의 값은 정수로 유지하세요.

3. 봇 실행 환경에 아래 값을 설정합니다.

   | 환경 변수 | 값 |
   | --- | --- |
   | `TELEGRAM_BOT_TOKEN` | BotFather에서 발급한 전용 봇 토큰 |
   | `TELEGRAM_USER_ID` | 봇을 사용할 본인의 숫자 사용자 ID |
   | `SPREADSHEET_ID` | 시트 주소에서 `/d/`와 그다음 `/` 사이의 문서 ID |
   | `GOOGLE_APPLICATION_CREDENTIALS` | 서비스 계정 키 JSON 파일의 절대 경로 |

4. 가상 환경을 만들고 봇을 한 개만 실행합니다.

   ```bash
   python3 -m venv .venv
   . .venv/bin/activate
   python -m pip install -r requirements.txt
   python bot.py
   ```

5. `주유 기록 봇 대기 중`이 표시되면 스티커를 읽고 `주유완료` 뒤에 **공백 한 칸과 전체 거리**를 입력해 `주유완료 49850`을 보냅니다. 봇의 저장 답장과 시트 C2의 `49850`을 확인합니다.
6. 다시 스티커를 읽고 이번에는 `주유완료 0320`을 보냅니다. 앞의 `0`을 포함해야 합니다. 봇이 `50,320 km`로 답하고 C3에 `50320`이 기록되면 연동까지 완료된 것입니다.

## 3. 계정 없이 거리 계산 시험하기

Python 3.10 이상에서 저장소 루트에 들어가 실행하세요.

```bash
python3 fuel.py preview "주유완료 0320" --previous 49850
# 주유완료 · 50,320 km

python3 fuel.py preview "주유완료 49850"
# 주유완료 · 49,850 km

python3 -m unittest -v
```

처음에는 전체 누적 주행거리(5~7자리)를 입력합니다. 이후에는 직전 기록과 같거나 더 큰 값 중 끝 네 자리가 일치하는 가장 가까운 값을 찾습니다.

| 직전 기록 | 전송할 메시지 | 결과 |
| ---: | --- | --- |
| 없음 | `주유완료 0320` | 기준이 없어 저장 보류 |
| 49,850 km | `주유완료 0000` | 50,000 km |
| 49,850 km | `주유완료 1850` | 51,850 km (+2,000 km) |
| 49,850 km | `주유완료 1851` | +2,001 km라서 전체 거리 요청 |
| 49,850 km | `주유완료 9849` | +9,999 km로 해석되어 저장 보류 |
| 49,850 km | `주유완료 53900` | 53,900 km (전체 거리 입력) |

네 자리만으로는 직전 기록 이후 10,000 km 이상 운전했는지 판별할 수 없습니다. 기록 간격이 길거나 2,000 km를 넘게 운전했다면 전체 거리를 입력하세요. 전체 거리도 직전 기록보다 작으면 저장하지 않습니다.

## 동작과 검증 범위

- [fuel.py](fuel.py)는 링크 생성, 메시지 형식 검사와 누적 거리 계산을 담당합니다. [bot.py](bot.py)는 [Telegram 메시지 수신](https://core.telegram.org/bots/api#getupdates)과 [시트 행 추가](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets.values/append)를 담당합니다.
- 지정한 사용자의 개인 대화만 처리합니다. 전송 시각을 한국 시간으로 변환하고, 같은 메시지가 다시 들어오면 메모 열의 메시지 번호로 중복 저장을 막습니다. 사용자가 같은 내용을 새 메시지로 보내면 별도 기록입니다.
- 연결 오류가 발생하면 봇이 종료됩니다. 시트의 마지막 행과 연결 설정을 확인한 뒤 다시 실행하세요. 여러 봇이 같은 시트에 동시에 쓸 때의 중복 방지는 지원하지 않습니다.
- [계산 테스트](test_fuel.py)와 [연동 테스트](test_bot.py)는 네트워크 없이 실행합니다. Telegram과 Sheets의 응답은 테스트에서 모의로 제공합니다. 실물 태그 인식과 실제 계정의 쓰기 권한은 위 절차로 별도 확인해야 합니다.
