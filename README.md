# Smart Daepa · Raspberry Pi

> Arduino 센서 데이터를 시리얼로 수신하고, 재배 상태를 기록하는 Raspberry Pi 팀 프로젝트

인하공업전문대학 무선네트워크 · 2023년 2학기

## 제가 구현한 부분

토양센서 데이터가 들어오면 **9600 baud 시리얼에서 수분값을 읽어 팀의 `savedata` 함수로 전달**하도록 연결했습니다. [시리얼 수신과 저장 호출 추가](https://github.com/smart-daepa/raspberry-pi/commit/eeb1617) · [수분값 파싱 변경](https://github.com/smart-daepa/raspberry-pi/commit/7d93548)

포트폴리오 버전의 [토양센서 수신 코드](soil/soil.py)는 단독 스케치가 출력하는 `토양 습도(%) : 39` 형식을 읽고 수분 범위를 검증한 뒤 저장 함수에 전달합니다. 카메라·Telegram·InfluxDB 저장 함수는 아래 팀 문서와 코드에서 살펴볼 수 있습니다.

## 장비 없이 실행하는 시리얼 재현 데모

Python 3으로 통합 스케치의 [샘플 프레임](samples/serial.txt)을 파싱하고 로컬 SQLite에 저장합니다. 첫 실행에서는 **4개 레코드와 40% 미만 2건**이 집계됩니다. 같은 파일에 다시 실행하면 읽은 레코드가 누적됩니다.

```bash
python replay.py --db demo.sqlite3
python -m unittest -v
```

저장된 통합 시리얼 파일은 `python -B inspect_serial.py samples/serial.txt`로 읽기 전용 점검할 수 있습니다. 정상·빈 행·불량 행, 처음 다섯 불량 행 번호와 정상 관측의 토양 수분 범위를 표시합니다. 누락된 필드와 범위 밖 값은 불량 행입니다. 종료 코드는 정상 0, 빈 입력 또는 품질 문제 1, 입력 파일 오류 2입니다.

| 코드 | 확인할 내용 |
| --- | --- |
| [telemetry.py](telemetry.py) | 단독 토양 수분 포맷과 조도·온습도·토양 수분 통합 프레임 파싱 |
| [replay.py](replay.py) | 검증한 센서 레코드를 SQLite에 저장하고 건조 상태 집계 |
| [test_telemetry.py](test_telemetry.py) | 잘린 프레임 거부, 실제 SQL 저장 및 40% 경계 확인 |

[프로젝트 전체 소개](https://github.com/withoutsultang/smart-daepa-profile) · [Arduino 펌웨어](https://github.com/withoutsultang/smart-daepa-arduino)

## 팀 프로젝트 기록
----
# 라즈베리 파이 카메라 사용 & 텔레그램 연동 - 이강현
## 라즈베리파이 카메라 작동확인 코드 입력
>raspistill -o 파일명.jpg

## 텔레그램 봇 생성
> 1. 텔레그램에서 봇생성 봇 검색 - botfather
> 2. botfather내에 채팅창에 다음을 입력
> /start -> /newbot -> 봇이름_bot -> 사용자 봇 token 확인
> 3. 텔레그램 사용자 검색으로 Get My Id 검색후 입장
> /start로 봇 user ID, chat ID 확인
> 4. 봇 생성 완료

## 라즈베리파이에 Telegram API 설치
> 1. pip3 install python-telegram-bot --upgrade
> 2. git clone https://github.com/python-telegram-bot/python-telegram-bot --recursive

## 텔레그램 봇 확인 용 코드 실행
>vim telebot_test.py

## 카메라와 텔레그램 연동 코드
>timerbot.py를 수정하여 daepaphoto.py작성

## timerbot에서 수정할 내용
> 1. ~~카메라가 지정한 시간마다 찍도록 스케줄링해야한다.~~
> 2. 텔레그램에서 /start 로 실행시켜야한다.
> 3. ~~텔레그램에서 /stop 으로 정지시켜야한다.~~
> 4. 불필요한 명령어는 삭제한다.

## daepaphoto.py의 구현 기능
> 1. 라즈베리파이에 연결된 파이 카메라를 사용하여 사진촬영
> 2. 촬영된 사진을 텔레그램 봇에 전송
> 3. ~~텔레그램 명령어인 /start 실행시 정해둔 시간마다 사진촬영하여 텔레그램에 전송~~
> 4. 사진을 매 시간 보낼 필요 없다 판단되어 /photo 명령어를 입력시 촬영되게 변경

## 구현 결과
> ![KakaoTalk_20231203_194805509](https://github.com/smart-daepa/raspberry-pi/assets/35716755/c00bf771-de1a-4ebc-81da-5e1b2fa73b6a)

----
