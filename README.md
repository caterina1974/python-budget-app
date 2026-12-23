# 나만의 용돈 기입장 (Python Budget App)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Tests](https://img.shields.io/badge/Local%20Tests-201%20Passed-brightgreen)
![Library](https://img.shields.io/badge/Library-Standard%20Library-orange)
![Storage](https://img.shields.io/badge/Storage-JSONL-blue)
![CI](https://github.com/caterina1974/python-budget-app/actions/workflows/tests.yml/badge.svg)

Python 표준 라이브러리만을 활용한 파일 기반 콘솔 가계부 프로그램입니다.

수입과 지출을 기록하고 검색하며, 월별 소비 내역과 예산 사용률을 분석할 수 있습니다.

백업 및 복구, 반복 거래 자동 생성, 한글 콘솔 테이블 정렬, 원자적 파일 저장 기능까지 구현했습니다.

![프로그램 실행 화면](docs/screenshots/13_월별요약.png)

## 1. 과제 정보 및 개발 환경

| 항목 | 내용 |
|---|---|
| 프로젝트 | 나만의 용돈 기입장 프로그램 만들기 |
| 분야 | AI/SW 기초 |
| 구분 | Python과 Git 심화 |
| 학습시간 | 60시간 |
| 필수/선택 | 필수 |
| 운영체제 | Windows 11 |
| 개발 Python | 3.15.3 |
| 지원 Python | 3.10 이상 |
| 개발 도구 | VS Code, PowerShell |
| 버전 관리 | Git / GitHub |
| 외부 라이브러리 | 사용하지 않음 |
| 저장 방식 | JSONL |
| 자동 테스트 | unittest 201개 통과 |

![개발 환경](docs/screenshots/00_개발환경.png)

## 2. 프로젝트 학습 목표

- Python 파일 입출력 및 데이터 영속성 이해
- 클래스와 모듈을 활용한 객체 지향 설계
- 제너레이터를 이용한 스트리밍 처리
- 데코레이터를 활용한 공통 예외 처리
- 타입 힌트 및 dataclass 활용
- 입력값 검증 및 오류 처리
- 자동 테스트를 통한 안정성 검증
- Git 브랜치 생성, 커밋, 병합 및 CI 활용

## 3. 필수 요구사항 구현 현황

| 요구사항 | 구현 내용 | 상태 |
|---|---|---|
| 거래 추가 | 대화형 입력 및 고유 ID 생성 | 완료 |
| 거래 조회 | 최신 날짜순 및 조회 개수 제한 | 완료 |
| 거래 검색 | 날짜, 타입, 카테고리, 메모, 태그 | 완료 |
| 거래 수정 | ID 기반 선택적 항목 수정 | 완료 |
| 거래 삭제 | ID 기반 삭제 및 존재 여부 검증 | 완료 |
| 월별 요약 | 총수입, 총지출, 잔액 | 완료 |
| 지출 분석 | 카테고리별 비율 및 상위 N개 | 완료 |
| 예산 관리 | 월별 예산 설정 및 초과 경고 | 완료 |
| 카테고리 | 추가, 조회, 삭제 및 삭제 제한 | 완료 |
| CSV 가져오기 | 정상 거래 저장 및 오류 행 보고 | 완료 |
| CSV 내보내기 | 월별 또는 날짜 범위 지정 | 완료 |
| 데이터 영속성 | JSONL 파일 저장 | 완료 |
| 제너레이터 | 목록 및 검색 스트리밍 | 완료 |
| 데코레이터 | 예외 처리, 실행 시간, 로그 | 완료 |
| 타입 힌트 | 주요 함수 및 클래스 적용 | 완료 |
| 객체 지향 | 모델, 저장소, 서비스 분리 | 완료 |
| 모듈화 | 기능별 모듈 구성 | 완료 |
| 예외 처리 | 오류 메시지 및 종료 코드 | 완료 |
| 자동 테스트 | unittest 기반 검증 | 완료 |

## 4. 보너스 요구사항 구현 현황

| 보너스 기능 | 구현 내용 | 상태 |
|---|---|---|
| 백업 및 복구 | 날짜별 ZIP 백업 및 무결성 검증 | 완료 |
| 반복 거래 | 월별 자동 생성, 중복 방지, 월말 보정 | 완료 |
| 콘솔 테이블 | 한글 표시 폭 계산 및 자동 줄바꿈 | 완료 |
| 원자적 저장 | 임시 파일, fsync, os.replace | 완료 |

## 5. 설치 및 실행 방법

Python 3.10 이상과 Git이 필요합니다.

외부 패키지를 사용하지 않으므로 pip 설치 과정은 필요하지 않습니다.

```powershell
git clone https://github.com/caterina1974/python-budget-app.git
cd python-budget-app
python --version
python -m budget_app -help
```

한글 인코딩 문제가 발생하면 다음과 같이 실행합니다.

```powershell
python -X utf8 -m budget_app -help
```

![CLI 도움말](docs/screenshots/03_CLI_도움말.png)

### 데이터 저장 폴더

기본 저장 위치는 data 폴더입니다.

일반 거래 명령어를 실행하면 필요한 데이터 파일이 자동 생성됩니다.

별도의 테스트용 저장 폴더도 지정할 수 있습니다.

```powershell
python -m budget_app -data-dir demo_data list
python -m budget_app list -data-dir demo_data
```

옵션은 단일 하이픈과 이중 하이픈을 모두 지원합니다.

## 6. 필수 기능 및 실행 결과

### 6.1 거래 추가

```powershell
python -m budget_app add
```

날짜, 타입, 카테고리, 금액, 메모, 태그를 대화형으로 입력합니다.

| 입력 항목 | 예시 |
|---|---|
| 날짜 | 2026-12-18 |
| 타입 | expense |
| 카테고리 | food |
| 금액 | 18000 |
| 메모 | 점심 식사 및 커피 |
| 태그 | meal,lunch |

거래 타입은 income 또는 expense이며 금액은 양의 정수입니다.

각 거래에는 고유한 ID가 부여됩니다.

![거래 추가](docs/screenshots/05_거래추가.png)

### 6.2 거래 목록 조회

```powershell
python -m budget_app list
python -m budget_app list -limit 5
```

최신 날짜순으로 거래를 출력합니다.

기본 조회 개수는 10건이며 제너레이터와 islice를 이용하여 필요한 개수만 조회합니다.

![거래 목록](docs/screenshots/06_거래목록.png)

### 6.3 조건별 거래 검색

```powershell
python -m budget_app search -category food
python -m budget_app search -type expense
python -m budget_app search -q "점심"
python -m budget_app search -tag lunch
python -m budget_app search -from 2026-12-01 -to 2026-12-31
python -m budget_app search -category food -type expense -tag lunch
```

여러 조건을 지정하면 모든 조건을 만족하는 거래를 조회합니다.

검색 결과가 없는 경우 별도의 안내 메시지를 출력합니다.

![복합 조건 검색](docs/screenshots/09_거래검색_복합조건.png)

추가 검증:

- [검색 결과 없음](docs/screenshots/09-1_검색결과없음.png)
- [잘못된 검색 기간](docs/screenshots/09-2_검색기간_오류처리.png)

### 6.4 거래 수정

```powershell
python -m budget_app update -id "거래ID" -amount 20000
python -m budget_app update -id "거래ID" -memo "수정된 메모"
```

거래ID는 목록에서 확인한 실제 ID로 변경합니다.

date, type, category, amount, memo, tags 중 필요한 항목만 수정할 수 있습니다.

수정 후에도 날짜순 정렬을 유지합니다.

![거래 수정](docs/screenshots/10_거래수정.png)

[수정 입력값 검증](docs/screenshots/10-1_거래수정_입력검증.png)

### 6.5 거래 삭제

```powershell
python -m budget_app delete -id "거래ID"
```

지정한 ID의 거래를 삭제합니다.

존재하지 않는 ID는 오류 메시지와 함께 처리합니다.

![거래 삭제](docs/screenshots/11_거래삭제.png)

[삭제 오류 처리](docs/screenshots/11-1_거래삭제_오류처리.png)

### 6.6 카테고리 관리

```powershell
python -m budget_app category list
python -m budget_app category add -name hobby
python -m budget_app category remove -name hobby
```

기본 카테고리는 다음 10개입니다.

food, transport, rent, salary, shopping, medical, education, utilities, leisure, other

중복 등록을 방지하고 기존 거래 또는 반복 거래에서 사용 중인 카테고리는 삭제할 수 없습니다.

![카테고리 관리](docs/screenshots/12_카테고리관리.png)

![사용 중 카테고리 삭제 방지](docs/screenshots/12-3_사용중카테고리삭제방지.png)

### 6.7 월별 요약 및 지출 분석

```powershell
python -m budget_app summary -month 2026-12
python -m budget_app summary -month 2026-12 -top 5
```

총수입, 총지출, 잔액, 카테고리별 지출 비율 및 상위 지출 항목을 표시합니다.

기본 상위 지출 조회 개수는 3개입니다.

실제 검증 결과:

| 항목 | 금액 |
|---|---:|
| 총수입 | 3,000,000원 |
| 총지출 | 23,000원 |
| 잔액 | 2,977,000원 |
| 식비 | 18,000원 |
| 교통비 | 5,000원 |

![지출 상위 N개](docs/screenshots/13-1_지출상위N개조회.png)

[거래가 없는 월의 요약](docs/screenshots/13-2_월별요약_빈데이터.png)

### 6.8 월별 예산 관리

```powershell
python -m budget_app budget set -month 2026-12 -amount 20000
python -m budget_app budget get -month 2026-12
python -m budget_app summary -month 2026-12
```

예산 사용률 = 총지출 / 설정 예산 × 100

예산 20,000원에 지출 23,000원인 경우 사용률은 115%이며 3,000원 초과 경고를 출력합니다.

![예산 설정 및 조회](docs/screenshots/14-1_월별예산설정조회.png)

![예산 초과 경고](docs/screenshots/14_예산초과경고.png)

예산 미설정, 정상 범위, 100% 사용, 초과 상태를 구분합니다.

- [예산 미설정](docs/screenshots/14-3_예산미설정조회.png)
- [정상 범위](docs/screenshots/14-5_예산범위내정상지출.png)
- [100% 경계값](docs/screenshots/14-6_예산100퍼센트_경계값검증.png)

### 6.9 CSV 가져오기

```powershell
python -m budget_app import --from examples/sample_import.csv
```

CSV 헤더 형식:

```csv
date,type,category,amount,memo,tags
2026-12-19,expense,food,12000,저녁 식사,"meal,dinner"
2026-12-20,income,salary,100000,추가 수입,bonus
```

UTF-8 및 UTF-8 BOM 입력을 지원합니다.

가져올 CSV의 경로는 `--from`으로 지정합니다.
기존 `-file`과 `--file`도 지원합니다.

![CSV 가져오기 5건 성공](docs/screenshots/31_CSV_가져오기_from옵션_검증.png)

정상 행은 저장하고 잘못된 행은 오류 이유와 함께 보고합니다.

![CSV 가져오기](docs/screenshots/15_CSV_가져오기.png)

정상 예제 검증 결과:

| 항목 | 결과 |
|---|---:|
| 전체 거래 | 5건 |
| 성공 | 5건 |
| 실패 | 0건 |
| 총수입 | 100,000원 |
| 총지출 | 55,000원 |
| 잔액 | 45,000원 |

오류 데이터 검증:

```powershell
python -m budget_app -data-dir demo_data import -file examples/sample_invalid.csv
```

잘못된 데이터 10건 중 정상 3건을 저장하고 오류 7건을 보고했습니다.

![CSV 오류 검증](docs/screenshots/16-4_CSV_잘못된데이터_검증.png)

같은 CSV를 반복해서 가져오면 거래가 중복 등록될 수 있습니다.

### 6.10 CSV 내보내기

```powershell
python -m budget_app export --out exports/december.csv --month 2026-12
python -m budget_app export --out exports/range.csv --from 2026-12-01 --to 2026-12-31
```

월별 또는 날짜 범위로 거래를 내보냅니다.

저장 경로는 `--out`으로 지정합니다.
기존 `-file`과 `--file`도 지원합니다.

내보내기에서 `--from`과 `--to`는 조회 시작일과 종료일입니다.

![2026년 12월 CSV 내보내기 5건 성공](docs/screenshots/32_CSV_내보내기_out옵션_검증.png)

**CSV 가져오기 및 내보내기 데이터 일치 검증**

임시 데이터 폴더에 예제 거래 5건을 가져온 뒤 2026년 12월 내역을 다시 내보냈습니다.

원본과 결과의 날짜, 타입, 카테고리, 금액, 메모, 태그를 행 순서와 관계없이 비교했습니다.

| 검증 항목 | 결과 |
|---|---|
| 원본 거래 건수 | 5건 |
| 내보낸 거래 건수 | 5건 |
| 비교 항목 | 6개 |
| 불일치 건수 | 0건 |
| 데이터 일치 검증 | PASS |

![CSV 6개 항목 비교 결과 불일치 0건](docs/screenshots/33_CSV_과제규격_데이터일치검증.png)

거래가 없는 경우에도 CSV 헤더를 저장합니다.

임시 파일을 이용하여 내보내기 중 오류가 발생했을 때 기존 결과 파일을 보호합니다.

![CSV 내보내기](docs/screenshots/16_CSV_내보내기.png)

[CSV 원본과 결과 데이터 일치 검증](docs/screenshots/16-3_CSV_데이터일치_검증.png)

## 7. 보너스 기능 및 실행 결과

### 7.1 데이터 백업

```powershell
python -m budget_app backup
python -m budget_app backup -list
```

날짜와 시간이 포함된 ZIP 백업 파일을 backups 폴더에 생성합니다.

백업에는 다음 파일이 포함됩니다.

- transactions.jsonl
- categories.jsonl
- budgets.jsonl
- recurring.jsonl
- manifest.json

manifest에는 각 데이터 파일의 크기와 SHA-256 체크섬을 기록합니다.

![백업 생성](docs/screenshots/19_백업기능.png)

[백업 목록 조회](docs/screenshots/19-1_백업목록조회.png)

### 7.2 데이터 복구

```powershell
python -m budget_app restore -file "backups/실제백업파일명.zip"
```

실제 백업 파일명을 입력하고 확인 질문에 y를 입력합니다.

복구 절차:

1. 백업 파일 존재 여부 확인
2. ZIP 구조 및 파일 구성 검증
3. SHA-256 체크섬 비교
4. 데이터 구조 및 유효성 검증
5. 기존 데이터의 안전 백업 생성
6. 데이터 파일 복구
7. 일반적인 저장 오류 발생 시 원상복구 시도

![복구 실행](docs/screenshots/20_복구기능.png)

![복구 데이터 일치 검증](docs/screenshots/20-2_복구데이터일치검증.png)

추가 안전성 검증:

- [백업 파일 없음](docs/screenshots/20-3_백업파일없음_오류처리.png)
- [손상된 ZIP](docs/screenshots/20-4_손상된ZIP_오류처리.png)
- [복구 실패 시 기존 데이터 보존](docs/screenshots/20-5_복구실패_데이터보존.png)

### 7.3 반복 거래 자동 생성

```powershell
python -m budget_app recurring add -type income -day 25 -amount 3000000 -category salary -memo "월급" -tags salary,monthly

python -m budget_app recurring add -type expense -day 31 -amount 500000 -category rent -memo "월세"

python -m budget_app recurring list
python -m budget_app recurring apply -month 2026-12
python -m budget_app recurring apply -month 2027-02
python -m budget_app recurring remove -id "반복거래ID"
```

등록한 반복 규칙을 기준으로 지정 월의 거래를 자동 생성합니다.

- 동일 규칙 및 동일 월의 중복 생성 방지
- 31일이 없는 달은 해당 월의 마지막 날짜 적용
- 윤년의 2월 29일 처리
- 반복 규칙 삭제 후에도 기존 생성 거래 유지

![반복 거래 자동 생성](docs/screenshots/21-1_반복거래_자동생성.png)

![중복 생성 방지](docs/screenshots/21-2_반복거래_중복방지.png)

![월말 날짜 조정](docs/screenshots/21-4_반복거래_월말날짜조정.png)

백그라운드 스케줄러가 아닌 사용자 실행 방식입니다.

### 7.4 콘솔 테이블 정렬

unicodedata.east_asian_width를 활용하여 한글과 영문 문자의 표시 폭 차이를 계산합니다.

긴 거래 ID, 카테고리, 금액, 메모 및 태그는 열 너비에 맞게 줄바꿈합니다.

외부 테이블 라이브러리를 사용하지 않습니다.

![테이블 정렬](docs/screenshots/22_테이블정렬_반복거래.png)

![긴 문자열 자동 줄바꿈](docs/screenshots/22-1_테이블정렬_긴문자열자동줄바꿈.png)

### 7.5 원자적 파일 저장

데이터를 직접 덮어쓰지 않고 임시 파일에 먼저 기록합니다.

저장 절차:

1. 대상 파일과 동일한 폴더에 임시 파일 생성
2. 새로운 데이터 기록
3. flush 및 os.fsync 실행
4. os.replace로 기존 파일 교체
5. 남은 임시 파일 정리

파일 교체 전에 오류가 발생하면 기존 데이터를 유지할 수 있습니다.

![원자적 저장 구현](docs/screenshots/23_원자적저장.png)

개별 파일의 원자적 교체이며 여러 파일의 완전한 트랜잭션을 보장하지는 않습니다.

### 7.6 거래 수정·삭제 전 자동 백업과 동시 수정 방지

두 작업이 같은 원본을 읽고 차례로 저장하면 먼저 저장한 변경이 사라질 수 있습니다.
TransactionRepository는 이러한 충돌을 방지하기 위해 ID 조회 전부터 저장이 끝날 때까지 잠금을 유지합니다.

#### 데이터 안전성 처리 절차

| 순서 | 처리 내용 | 오류 발생 시 동작 |
|---|---|---|
| 1. 파일 잠금 | add, update, delete 실행 시 transactions.lock 독점 생성 | 다른 변경 작업이 진행 중이면 차단 |
| 2. 거래 ID 확인 | 수정·삭제 대상 거래 존재 여부 확인 | 존재하지 않으면 백업 및 변경 중단 |
| 3. 자동 백업 | 변경 전 JSONL 파일 4개를 ZIP으로 저장 | 백업 실패 시 원본 유지 |
| 4. 무결성 검증 | SHA-256 체크섬 및 데이터 구조 검사 | 검증 실패 시 변경 중단 |
| 5. 원자적 저장 | 임시 파일 작성 후 flush, fsync, os.replace 실행 | 파일 교체 실패 시 기존 데이터 유지 |
| 6. 작업 종료 | finally를 이용하여 임시 파일과 잠금 파일 정리 | 예외 발생 시에도 정리 시도 |

#### 수정·삭제 전 자동 백업

- 구현 모듈은 budget_app/repository.py와 budget_app/backup.py입니다.
- _backup_before_change()를 통해 거래 변경 직전에 백업합니다.
- create_backup()으로 ZIP 백업을 생성합니다.
- verify_backup()으로 백업 데이터의 무결성을 검사합니다.
- 기본 자동 백업 저장 위치는 backups/auto/입니다.
- 별도 데이터 폴더를 지정하면 해당 폴더 내부의 backups/auto/에 저장합니다.
- 백업 생성 또는 검증 실패 시 StorageError를 발생시키고 거래 변경을 중단합니다.
- 복구 명령은 JSONL 파일 4개를 모두 교체하므로 별도 폴더에 먼저 복구하여 확인할 수 있습니다.

#### 동시 수정 충돌 방지

budget_app/locking.py에서 os.O_CREAT와 os.O_EXCL을 사용하여 잠금 파일을 독점 생성합니다.

다른 프로세스가 이미 잠금을 획득한 경우 LockConflictError를 발생시켜 동시 변경을 차단합니다.
작업이 종료되면 잠금 파일을 삭제하여 다음 작업을 허용합니다.

원자적 저장은 파일 교체 도중 발생하는 손상 위험을 줄이고,
파일 잠금은 여러 프로세스가 동시에 변경하여 발생하는 데이터 유실을 방지합니다.

외부 편집기로 직접 JSONL 파일을 수정하는 경우에는 잠금이 적용되지 않습니다.
프로세스가 강제 종료되면 잠금 파일이 남을 수 있으므로 실행 중인 작업을 확인해야 합니다.

![동시 수정 충돌 방지 및 데이터 보존](docs/screenshots/28_동시수정_충돌방지_데이터보존.png)

#### 데이터 안전성 자동 테스트

| 검증 항목 | 결과 |
|---|---|
| 거래 수정 직전 자동 백업 | PASS |
| 거래 삭제 직전 자동 백업 | PASS |
| 불필요한 백업 생성 방지 | PASS |
| 백업 생성 실패 시 원본 보존 | PASS |
| 백업 검증 실패 시 원본 보존 | PASS |
| 동시 수정 충돌 시 백업 차단 | PASS |

예를 들어 기존 거래 금액 15,000원을 99,999원으로 수정하는 과정에서 파일 교체 오류를 발생시켜도 원본 파일과 기존 금액 15,000원이 유지되는 것을 자동 테스트로 검증했습니다.

![거래 수정·삭제 전 자동 백업 테스트](docs/screenshots/29_거래수정삭제_자동백업_전용자동테스트.png)

## 8. 프로젝트 구조 및 모듈화

```text
python-budget-app/
├── budget_app/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── models.py
│   ├── validators.py
│   ├── repository.py
│   ├── locking.py
│   ├── services.py
│   ├── decorators.py
│   ├── formatters.py
│   ├── csv_io.py
│   ├── backup.py
│   └── recurring.py
├── tests/
├── examples/
├── docs/screenshots/
├── .github/workflows/tests.yml
├── .gitignore
└── README.md
```

실행 과정에서 data, backups, exports, logs 등의 작업 폴더를 사용합니다.

![프로젝트 파일 구성](docs/screenshots/01_프로젝트_파일구성.png)

| 모듈 | 역할 |
|---|---|
| `__main__.py` | 프로그램 진입점 |
| cli.py | argparse 명령어 및 사용자 입력 |
| models.py | dataclass 기반 데이터 모델 |
| validators.py | 입력값 유효성 검증 |
| repository.py | JSONL 저장 및 조회 |
| locking.py | 거래 추가·수정·삭제 시 잠금 파일 생성, 충돌 감지 및 잠금 해제 |
| services.py | 거래 및 예산 비즈니스 로직 |
| decorators.py | 예외 처리 및 실행 로그 |
| formatters.py | 테이블 및 월별 요약 출력 |
| csv_io.py | CSV 입출력 |
| backup.py | 백업 및 복구 |
| recurring.py | 반복 거래 관리 |

프로그램 처리 흐름:

```text
사용자 입력
    ↓
CLI / argparse
    ↓
입력값 검증
    ↓
서비스 계층
    ↓
저장소 계층
    ↓
JSONL 파일
```

## 9. 핵심 Python 기술

### 9.1 객체 지향 설계 및 dataclass

| 클래스 | 역할 |
|---|---|
| Transaction | 개별 거래 데이터 |
| Category | 카테고리 데이터 |
| Budget | 월별 예산 데이터 |
| RecurringTransaction | 반복 거래 규칙 |
| MonthlySummary | 월별 집계 결과 |
| JsonlStore | JSONL 파일 입출력 |
| TransactionRepository | 거래 저장 및 조회 |
| BudgetService | 비즈니스 로직 |
| CsvManager | CSV 입출력 |
| BackupManager | 백업 및 복구 |
| RecurringManager | 반복 거래 관리 |

dataclass를 활용하여 데이터 모델의 반복적인 초기화 코드를 줄였습니다.

모델, 저장소, 서비스 및 사용자 인터페이스의 역할을 분리하여 유지보수성과 테스트 가능성을 높였습니다.

![데이터 모델 검증](docs/screenshots/02-2_데이터모델_검증.png)

### 9.2 JSONL 및 데이터 영속성

JSONL은 한 줄에 하나의 JSON 객체를 저장하는 형식입니다.

```json
{"id":"TX-example","date":"2026-12-18","type":"expense","amount":18000,"category":"food","memo":"점심 식사","tags":["meal","lunch"]}
```

| 저장 파일 | 내용 |
|---|---|
| transactions.jsonl | 수입 및 지출 거래 |
| categories.jsonl | 카테고리 |
| budgets.jsonl | 월별 예산 |
| recurring.jsonl | 반복 거래 규칙 |

프로그램을 종료하고 다시 실행해도 저장된 거래 및 예산이 유지됩니다.

![데이터 영속성 검증](docs/screenshots/17_데이터영속성.png)

#### JSONL과 CSV의 장단점 및 선택 근거

이 가계부는 거래 ID와 자료형을 유지하기 위해 내부 저장에 JSONL을 사용합니다.
스프레드시트에서 거래를 편집하거나 다른 프로그램과 주고받을 때는 CSV를 사용합니다.

**1. JSONL과 CSV 비교표**

| 비교 항목 | JSONL | CSV |
|---|---|---|
| 데이터 구조 | 한 줄에 JSON 객체 하나 저장 | 헤더와 열 순서에 맞춰 행 저장 |
| 데이터 표현 | 키와 값으로 구성 | 행과 열로 구성 |
| 자료형 | 숫자, 문자열, 배열 등 지원 | 기본적으로 문자열로 읽음 |
| 태그 저장 | 리스트 형태로 저장 가능 | 문자열 변환 및 분리 필요 |
| 확장성 | 새로운 필드 추가가 비교적 쉬움 | 헤더와 열 구조 변경 필요 |
| 파일 용량 | 필드 이름 반복으로 커질 수 있음 | 일반적인 표 데이터에서 상대적으로 작을 수 있음 |
| 가독성 | 개별 데이터의 의미 파악 용이 | 표 형태의 데이터 확인에 유리 |
| 스트리밍 | 한 줄씩 읽기 가능 | 한 행씩 읽기 가능 |
| 외부 프로그램 호환성 | JSON 처리 기능 필요 | Excel 등 스프레드시트에서 활용 가능 |
| 주요 장점 | 자료형 유지 및 복합 데이터 표현 | 편집 편의성 및 데이터 교환 |
| 주요 단점 | 필드 이름 반복 및 파일 크기 증가 | 자료형 및 목록 변환 규칙 필요 |
| 프로젝트 적용 | 내부 데이터 영구 저장 | 데이터 가져오기 및 내보내기 |

**2. 동일한 거래 데이터의 저장 형식 비교**

저녁 식사비 12,000원에 태그 두 개를 등록한 경우입니다.
예시의 거래 ID는 이해를 돕기 위해 짧게 표시했습니다.

JSONL 저장 예시

~~~json
{"id":"TX-001","type":"expense","date":"2026-12-19","amount":12000,"category":"food","memo":"저녁 식사","tags":["meal","dinner"]}
~~~

CSV 저장 예시

~~~csv
date,type,category,amount,memo,tags
2026-12-19,expense,food,12000,저녁 식사,"meal,dinner"
~~~

JSONL에서는 금액을 정수로, 태그를 배열로 저장할 수 있습니다.

CSV에서는 "meal,dinner"를 큰따옴표로 묶어 하나의 열로 처리합니다.
가져오기 과정에서 금액을 정수로 변환하고 태그 문자열을 다시 리스트로 변환해야 합니다.

**3. JSONL을 내부 저장 형식으로 선택한 이유**

- Transaction 데이터 클래스의 구조를 JSON 객체로 변환하기 쉽습니다.
- 거래 수정과 삭제에 필요한 고유 ID를 보존할 수 있습니다.
- 금액의 정수 자료형과 태그의 리스트 구조를 유지할 수 있습니다.
- 새로운 데이터 필드를 추가하기 비교적 쉽습니다.
- 각 줄을 독립적으로 해석할 수 있어 손상된 데이터의 줄 번호를 확인할 수 있습니다.
- yield 기반 제너레이터와 결합하여 전체 파일을 메모리에 적재하지 않고 순차적으로 조회할 수 있습니다.

**4. CSV를 가져오기 및 내보내기에 선택한 이유**

- Excel 등 스프레드시트 프로그램을 활용하여 편집하기 편리합니다.
- 별도의 외부 라이브러리 없이 Python 표준 csv 모듈로 처리할 수 있습니다.
- 고정된 6개 열을 사용하여 데이터 교환 규격을 통일할 수 있습니다.
- 사용자가 기존에 관리하던 거래 내역을 일괄 등록하기 편리합니다.

본 프로젝트의 CSV에는 원래 거래 ID가 포함되지 않습니다.
따라서 거래 ID까지 보존해야 하는 데이터 복구에는 JSONL 파일이 포함된 ZIP 백업을 사용합니다.

**5. 대용량 데이터 처리와 저장 방식의 한계**

JSONL과 CSV 모두 스트리밍 방식으로 처리할 수 있습니다.
본 프로젝트에서 JSONL을 선택한 핵심 이유는 거래 모델의 자료형과 태그 구조를 유지할 수 있기 때문입니다.

| 작업 | 시간 복잡도 | 설명 |
|---|---|---|
| 전체 순차 조회 | O(N) | 거래를 한 건씩 읽어 처리 |
| ID 검색 | 최악 O(N) | 일치하는 거래를 찾을 때까지 검색 |
| 거래 추가 | O(N) | 날짜 정렬을 유지하며 파일 재작성 |
| 거래 수정 | O(N) | 기존 거래를 검색하고 파일 재작성 |
| 거래 삭제 | O(N) | 삭제 대상을 제외하고 파일 재작성 |

위 시간 복잡도는 거래 한 건의 크기가 일정하다고 가정한 거래 저장소 기준이며,
자동 백업과 무결성 검증에는 별도의 처리 비용이 발생합니다.

제너레이터는 조회 과정의 메모리 사용량을 줄이는 데 효과적이지만
전체 파일을 순차 검색하는 시간까지 제거하지는 않습니다.

향후 거래 건수가 증가하고 동시 사용자가 많아지면
SQLite와 인덱스 및 트랜잭션을 활용하는 구조로 확장할 수 있습니다.

### 9.3 제너레이터와 스트리밍

JsonlStore.iter_records와 TransactionRepository.iter_transactions에서 yield를 사용합니다.

거래 목록 및 검색은 데이터를 순차적으로 처리하며 목록 조회에서는 islice를 사용합니다.

전체 거래를 한꺼번에 리스트에 적재하지 않으므로 조회 시 메모리 사용을 줄일 수 있습니다.

![제너레이터 검증](docs/screenshots/18_제너레이터.png)

### 9.4 데코레이터

command_handler 데코레이터를 CLI 진입점에 적용했습니다.

공통 예외 처리, 실행 시간 측정 및 종료 코드 기록을 한곳에서 관리합니다.

실행 로그는 logs/app.log에 저장합니다.

![데코레이터 실행 로그](docs/screenshots/08_데코레이터_실행로그.png)

### 9.5 타입 힌트

주요 함수와 클래스에 str, int, Path, Iterator 등의 타입 힌트를 적용했습니다.

타입 힌트는 함수의 입력값과 반환값을 이해하기 쉽게 하며 유지보수를 돕습니다.

#### 타입 힌트 적용 예시

**1. 거래 데이터 클래스의 타입 힌트**

구현 파일 [models.py](budget_app/models.py)

~~~python
@dataclass
class Transaction:
    """수입 및 지출 거래 데이터."""

    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)
~~~

| 타입 힌트 | 의미 |
|---|---|
| str | 문자열 |
| int | 정수 |
| list[str] | 문자열로 구성된 리스트 |

amount는 정수형 금액을 저장하고 tags는 여러 문자열 태그를 저장합니다.

타입 힌트만으로는 0원이나 음수를 막을 수 없으므로 실제 입력값은 validate_amount()를 통해 추가로 검증합니다.

**2. 거래 조회 메서드의 타입 힌트**

구현 파일 [repository.py](budget_app/repository.py)

~~~python
class TransactionRepository:
    def get(self, transaction_id: str) -> Transaction | None:
        """ID로 거래 한 건을 찾는다."""
        for transaction in self.iter_transactions():
            if transaction.id == transaction_id:
                return transaction

        return None
~~~

- transaction_id에 str을 지정하여 문자열 ID를 전달하도록 명시합니다.
- Transaction | None은 거래 객체 또는 None을 반환한다는 의미입니다.
- 해당 거래가 존재하지 않을 가능성을 호출하는 쪽에서 미리 파악할 수 있습니다.

**3. 금액 출력 함수의 타입 힌트**

구현 파일 [formatters.py](budget_app/formatters.py)

~~~python
def format_money(amount: int) -> str:
    """금액에 천 단위 쉼표를 추가한다."""
    return f"{amount:,}원"
~~~

| 구분 | 예시 |
|---|---|
| 입력 타입 | int |
| 입력값 | 15000 |
| 반환 타입 | str |
| 반환값 | 15,000원 |

계산에 사용하는 정수형 금액과 화면에 표시하는 문자열을 구분할 수 있습니다.

**4. 반환 타입을 활용한 오류 예방 예시**

~~~python
def show_amount(
    repo: TransactionRepository,
    tx_id: str,
) -> None:
    transaction = repo.get(tx_id)

    if transaction is None:
        print("거래를 찾을 수 없습니다.")
        return

    print(format_money(transaction.amount))
~~~

조회 결과가 None인 경우 먼저 함수를 종료하여 존재하지 않는 거래의 amount에 접근하는 오류를 예방합니다.

**5. 타입 힌트 적용의 장점**

| 항목 | 적용 효과 |
|---|---|
| 가독성 | 함수의 입력값과 반환값을 쉽게 파악 |
| 오류 예방 | 정적 타입 검사기를 활용하여 잘못된 타입 사용 발견 |
| 유지보수 | 함수 변경 시 영향을 받는 코드 파악 |
| 협업 | 개발자 간 데이터 전달 규칙 명확화 |
| 개발 편의성 | IDE 자동 완성 및 코드 분석 지원 |

Python의 타입 힌트는 실행 시 자료형을 자동으로 강제하지 않습니다.
따라서 본 프로젝트에서는 타입 힌트와 validators.py의 입력 검증 함수를 함께 사용하여 데이터의 유효성을 관리합니다.

타입 힌트가 런타임 입력 검증을 대신하지는 않으므로 별도의 validators 모듈을 사용합니다.

### 9.6 표준 라이브러리 활용

| 라이브러리 | 사용 목적 |
|---|---|
| argparse | CLI 명령어 처리 |
| dataclasses | 데이터 모델 |
| json | JSONL 데이터 처리 |
| csv | CSV 입출력 |
| pathlib | 파일 및 경로 관리 |
| datetime | 날짜 및 시간 처리 |
| calendar | 월말 및 윤년 처리 |
| uuid | 고유 ID 생성 |
| itertools | 제너레이터 조회 제한 |
| functools | 데코레이터 |
| logging | 실행 로그 |
| time | 실행 시간 측정 |
| tempfile | 임시 파일 생성 |
| os | 파일 동기화 및 교체 |
| zipfile | ZIP 백업 |
| hashlib | SHA-256 체크섬 |
| unicodedata | 한글 표시 폭 계산 |
| unittest | 자동 테스트 |

## 10. 입력 검증 및 예외 처리

| 오류 상황 | 처리 방법 |
|---|---|
| 잘못된 날짜 | 형식 및 실제 달력 검증 |
| 0원 또는 음수 | 양의 정수 검증 |
| 잘못된 거래 타입 | income, expense만 허용 |
| 존재하지 않는 카테고리 | 등록 여부 검증 |
| 존재하지 않는 거래 ID | 오류 메시지 |
| 잘못된 검색 기간 | 시작일과 종료일 비교 |
| CSV 형식 오류 | 오류 행 및 원인 보고 |
| 손상된 백업 | ZIP 및 체크섬 검증 |
| 잘못된 반복 거래 날짜 | 1일부터 31일까지 허용 |

종료 코드:

| 코드 | 의미 |
|---|---|
| 0 | 정상 종료 |
| 1 | 저장소 또는 실행 오류 |
| 2 | 입력 검증 및 명령어 오류 |
| 130 | 사용자 입력 중단 |

일반 사용자에게 Python traceback 대신 이해하기 쉬운 오류 메시지를 제공합니다.

![예외 처리 및 종료 코드](docs/screenshots/07_예외처리_종료코드.png)

## 11. 자동 테스트

### 11.1 전체 테스트 실행

```powershell
python -X utf8 -m unittest discover -s tests -v
```

최신 로컬 검증 결과:

```text
Ran 201 tests in 10.177s
OK
Exit code: 0
```

![로컬 자동 테스트 201개](docs/screenshots/30_데이터안전성_전체자동테스트_201개.png)

[이전 기록 · CLI 개선 당시 195개 통과](docs/screenshots/24-1_최종자동테스트_195개.png)

### 11.2 주요 테스트 항목

| 검증 영역 | 테스트 수 |
|---|---:|
| 입력 검증 | 17 |
| 저장소 | 16 |
| 거래 서비스 및 검색 | 18 |
| 기본 CLI | 15 |
| 거래 수정 및 삭제 | 18 |
| 카테고리 관리 | 20 |
| 월별 요약 및 예산 | 30 |
| CSV 입출력 | 30 |
| 백업 및 반복 거래 | 23 |
| 테이블 정렬 | 8 |
| 거래 수정·삭제 전 자동 백업 | 6 |
| 합계 | 201 |

자동 테스트에서는 임시 데이터 폴더를 사용하여 실제 거래 데이터와 분리합니다.

정상 입력뿐 아니라 잘못된 입력, 빈 데이터, 중복 등록, 날짜 경계값, 저장 실패 및 복구 실패 상황도 검증했습니다.

### 11.3 GitHub Actions

GitHub Actions를 사용하여 다음 Python 버전에서 자동 테스트를 실행하도록 구성했습니다.

- Python 3.10
- Python 3.11
- Python 3.12

Ubuntu 환경에서 push, pull request 및 수동 실행 시 테스트를 수행합니다.

![GitHub Actions 검증](docs/screenshots/26_GitHub_Actions.png)

위 사진은 192개 테스트 구성에서 세 Python 버전이 모두 성공한 기록입니다.

CLI 개선 당시 195개에 자동 백업 테스트 6개를 추가해 로컬에서 총 201개가 통과했습니다.

**[GitHub Actions 실행 #22](https://github.com/caterina1974/python-budget-app/actions/runs/51052795944) 검증 기록**

- 커밋: 5c03c52
- 브랜치: main
- 실행 시간: 38초
- 테스트 작업: 3개 모두 성공

![GitHub Actions 22번 실행 성공](docs/screenshots/26-1_GitHub_Actions_최종성공.png)


**[GitHub Actions 실행 #26](https://github.com/caterina1974/python-budget-app/actions/runs/51232385195) 검증 기록**

- 커밋 `ebbaa99` (main 브랜치)
- Python 3.10, 3.11, 3.12 테스트 작업 모두 성공
- 전체 실행 시간 34초

[최신 GitHub Actions 실행 목록](https://github.com/caterina1974/python-budget-app/actions)

## 12. Git 및 GitHub 활용

기능별 작업 내용을 구분하여 커밋했습니다.

| 커밋 유형 | 목적 |
|---|---|
| Init | 프로젝트 초기 구성 |
| Feat | 기능 구현 및 개선 |
| Test | 자동 테스트 추가 |
| CI | 자동 테스트 환경 구성 |
| Docs | 문서 및 증빙 추가 |
| Merge | 기능 브랜치 병합 |

### 기능 브랜치 생성 및 병합

feature/cli-improvements 브랜치를 생성하여 CLI 데이터 저장 경로 옵션을 개선했습니다.

관련 테스트 3개를 추가하고 전체 195개 테스트 통과 후 main 브랜치에 병합했습니다.

--no-ff 방식으로 병합하여 기능 브랜치의 작업 이력을 유지했습니다.

![Git 브랜치 병합](docs/screenshots/25_Git_브랜치병합.png)

### 주요 커밋

| 커밋 | 내용 |
|---|---|
| 79a90bd | CSV 입출력 |
| 2daecb2 | 백업 및 복구 |
| 33c7d38 | 반복 거래 |
| d78c10f | 테이블 정렬 및 데이터 안전성 |
| 358f709 | GitHub Actions 구성 |
| 1cf5107 | Actions 실행 환경 개선 |
| 6658c15 | CLI 데이터 경로 개선 |
| d382af7 | 기능 브랜치 병합 |

### 웹훅 연결

교육 플랫폼과 GitHub 저장소를 웹훅으로 연결했습니다.

초기 연결 과정에서 서명 검증 오류를 해결하고 정상 응답을 확인했습니다.

![웹훅 초기 연결](docs/screenshots/02-1_웹훅_연결완료.png)

#### 웹훅 최종 검증 결과

- 검증일: 2026-12-22
- HTTP 응답: 200 OK
- 서버 응답: STORED
- 응답 시간: 1.25초
- 데이터 전달: 성공

![웹훅 최종 연결 성공](docs/screenshots/27_웹훅_최종연결완료.png)


#### 웹훅 최종 검증 결과

- 검증일: 2026-12-22
- HTTP 응답: 200 OK
- 서버 응답: STORED
- 응답 시간: 1.25초
- 데이터 전달: 성공

![웹훅 최종 연결 성공](docs/screenshots/27_웹훅_최종연결완료.png)


## 13. 개인정보 및 데이터 안전성

.gitignore를 사용하여 실제 거래 데이터, 백업 파일, 내보내기 파일, 실행 로그, Python 캐시 및 환경 설정 파일 등을 Git 관리 대상에서 제외합니다.

백업 파일에는 실제 거래 정보가 포함될 수 있으므로 외부 공유에 주의해야 합니다.

SHA-256 체크섬은 파일의 무결성 확인에 사용하며 암호화나 사용자 인증을 제공하지는 않습니다.

예제 CSV와 자동 테스트는 검증용 데이터를 사용합니다.

## 14. 문제 해결 및 개선 과정

| 문제 | 해결 방법 |
|---|---|
| 한글 인코딩 문제 | UTF-8 실행 및 파일 저장 |
| 긴 문자열의 테이블 정렬 오류 | 표시 폭 계산 및 자동 줄바꿈 |
| 반복 거래 중복 생성 | 규칙 ID와 월 기반 거래 ID |
| 31일이 없는 달 | calendar.monthrange 활용 |
| 저장 중 오류 발생 | 임시 파일 및 원자적 교체 |
| 잘못된 백업 파일 | ZIP 구조 및 체크섬 검증 |
| 복구 중 저장 오류 | 안전 백업 및 원상복구 시도 |
| CLI 데이터 경로 옵션 위치 제한 | 하위 명령어 옵션 추가 |
| 웹훅 서명 검증 오류 | 연결 Secret 설정 수정 |

## 15. 프로그램의 한계 및 향후 개선 방향

| 현재 한계 | 향후 개선 방향 |
|---|---|
| JSONL 파일 기반 순차 검색 | SQLite 및 인덱스 적용 |
| 거래 수정 시 파일 재작성 | 데이터베이스 활용 |
| 거래 추가·수정·삭제에는 파일 잠금을 적용했지만 외부 편집기의 직접 수정은 막을 수 없음 | 앱을 통한 변경으로 편집 경로를 통일하고 다중 사용자 환경에서는 SQLite 트랜잭션 도입 |
| 여러 파일 복구의 완전한 원자성 미보장 | 트랜잭션 기반 복구 |
| 강제 종료 시 복구 보장 제한 | 복구 저널 도입 |
| 백업 암호화 및 인증 미지원 | 암호화 및 서명 검증 |
| 백업 데이터 정규화 검증에 한계 | 엄격한 스키마 검증 |
| 일부 유니코드 구분 문자의 백업 파싱 한계 | JSONL 파싱 방식 개선 |
| CSV 반복 가져오기 시 중복 가능 | 중복 거래 식별 정책 |
| CSV 처리 중 치명적 오류 발생 시 이전 정상 행 유지 | 일괄 가져오기 트랜잭션 |
| 반복 거래는 apply 실행 필요 | 스케줄러 연동 |
| 생성 거래 삭제 후 재생성 가능 | 생성 이력 별도 관리 |
| 고정 너비 콘솔 테이블 | 터미널 크기 기반 동적 출력 |
| 일부 특수문자 및 이모지 표시 폭 차이 | 유니코드 출력 개선 |
| 콘솔 기반 인터페이스 | GUI 또는 웹 인터페이스 |

원자적 저장은 개별 파일의 안전성을 높이지만 모든 장애 상황에서 데이터 안전을 보장하지는 않습니다.

## 16. 프로젝트 수행 결과

Python 표준 라이브러리만으로 거래 관리, 검색, 월별 분석, 예산 관리, CSV 입출력 및 네 가지 보너스 기능을 구현했습니다.

제너레이터, 데코레이터, dataclass, 타입 힌트, 객체 지향 설계, 파일 입출력 및 예외 처리를 실제 프로그램에 적용했습니다.

기능별 자동 테스트와 Git 브랜치 병합, GitHub Actions를 통해 개발 과정과 검증 결과를 기록했습니다.

최신 로컬 자동 테스트 201개가 모두 통과했습니다.

## 17. 전체 실행 증빙 목록

대표 스크린샷은 각 기능 설명 아래에 배치했습니다.

세부 실행 결과와 오류 처리, 자동 테스트 증빙은 다음 목록에서 확인할 수 있습니다.


| 번호 | 증빙 사진 |
|---:|---|
| 1 | [00_개발환경](docs/screenshots/00_개발환경.png) |
| 2 | [01_프로젝트_파일구성](docs/screenshots/01_프로젝트_파일구성.png) |
| 3 | [02-1_웹훅_연결완료](docs/screenshots/02-1_웹훅_연결완료.png) |
| 4 | [02-2_데이터모델_검증](docs/screenshots/02-2_데이터모델_검증.png) |
| 5 | [02-3_입력검증_자동테스트](docs/screenshots/02-3_입력검증_자동테스트.png) |
| 6 | [02_GitHub_초기등록](docs/screenshots/02_GitHub_초기등록.png) |
| 7 | [03_CLI_도움말](docs/screenshots/03_CLI_도움말.png) |
| 8 | [04-1_저장소_전체자동테스트](docs/screenshots/04-1_저장소_전체자동테스트.png) |
| 9 | [04-2_거래저장_조회검증](docs/screenshots/04-2_거래저장_조회검증.png) |
| 10 | [04_데이터_초기화](docs/screenshots/04_데이터_초기화.png) |
| 11 | [05_거래추가](docs/screenshots/05_거래추가.png) |
| 12 | [06_거래목록](docs/screenshots/06_거래목록.png) |
| 13 | [07_예외처리_종료코드](docs/screenshots/07_예외처리_종료코드.png) |
| 14 | [08-1_CLI_전체자동테스트](docs/screenshots/08-1_CLI_전체자동테스트.png) |
| 15 | [08_데코레이터_실행로그](docs/screenshots/08_데코레이터_실행로그.png) |
| 16 | [09-1_검색결과없음](docs/screenshots/09-1_검색결과없음.png) |
| 17 | [09-2_검색기간_오류처리](docs/screenshots/09-2_검색기간_오류처리.png) |
| 18 | [09-3_검색기능_전체자동테스트](docs/screenshots/09-3_검색기능_전체자동테스트.png) |
| 19 | [09_거래검색_복합조건](docs/screenshots/09_거래검색_복합조건.png) |
| 20 | [10-1_거래수정_입력검증](docs/screenshots/10-1_거래수정_입력검증.png) |
| 21 | [10_거래수정](docs/screenshots/10_거래수정.png) |
| 22 | [11-1_거래삭제_오류처리](docs/screenshots/11-1_거래삭제_오류처리.png) |
| 23 | [11-2_수정삭제_전체자동테스트](docs/screenshots/11-2_수정삭제_전체자동테스트.png) |
| 24 | [11-3_CLI수정삭제_전체자동테스트](docs/screenshots/11-3_CLI수정삭제_전체자동테스트.png) |
| 25 | [11_거래삭제](docs/screenshots/11_거래삭제.png) |
| 26 | [12-1_카테고리추가](docs/screenshots/12-1_카테고리추가.png) |
| 27 | [12-2_카테고리중복등록방지](docs/screenshots/12-2_카테고리중복등록방지.png) |
| 28 | [12-3_사용중카테고리삭제방지](docs/screenshots/12-3_사용중카테고리삭제방지.png) |
| 29 | [12-4_카테고리삭제](docs/screenshots/12-4_카테고리삭제.png) |
| 30 | [12-5_카테고리삭제오류처리](docs/screenshots/12-5_카테고리삭제오류처리.png) |
| 31 | [12-6_카테고리관리_전체자동테스트](docs/screenshots/12-6_카테고리관리_전체자동테스트.png) |
| 32 | [12_카테고리관리](docs/screenshots/12_카테고리관리.png) |
| 33 | [13-1_지출상위N개조회](docs/screenshots/13-1_지출상위N개조회.png) |
| 34 | [13-2_월별요약_빈데이터](docs/screenshots/13-2_월별요약_빈데이터.png) |
| 35 | [13-3_월별요약_입력오류처리](docs/screenshots/13-3_월별요약_입력오류처리.png) |
| 36 | [13_월별요약](docs/screenshots/13_월별요약.png) |
| 37 | [14-1_월별예산설정조회](docs/screenshots/14-1_월별예산설정조회.png) |
| 38 | [14-2_예산변경_데이터영속성](docs/screenshots/14-2_예산변경_데이터영속성.png) |
| 39 | [14-3_예산미설정조회](docs/screenshots/14-3_예산미설정조회.png) |
| 40 | [14-4_예산금액_입력검증](docs/screenshots/14-4_예산금액_입력검증.png) |
| 41 | [14-5_예산범위내정상지출](docs/screenshots/14-5_예산범위내정상지출.png) |
| 42 | [14-6_예산100퍼센트_경계값검증](docs/screenshots/14-6_예산100퍼센트_경계값검증.png) |
| 43 | [14-7_상위N개_입력오류처리](docs/screenshots/14-7_상위N개_입력오류처리.png) |
| 44 | [14-8_월별요약예산_전체자동테스트](docs/screenshots/14-8_월별요약예산_전체자동테스트.png) |
| 45 | [14_예산초과경고](docs/screenshots/14_예산초과경고.png) |
| 46 | [15-1_CSV_가져오기_월별요약](docs/screenshots/15-1_CSV_가져오기_월별요약.png) |
| 47 | [15_CSV_가져오기](docs/screenshots/15_CSV_가져오기.png) |
| 48 | [16-1_CSV_날짜범위_내보내기](docs/screenshots/16-1_CSV_날짜범위_내보내기.png) |
| 49 | [16-2_CSV_빈데이터_내보내기](docs/screenshots/16-2_CSV_빈데이터_내보내기.png) |
| 50 | [16-3_CSV_데이터일치_검증](docs/screenshots/16-3_CSV_데이터일치_검증.png) |
| 51 | [16-4_CSV_잘못된데이터_검증](docs/screenshots/16-4_CSV_잘못된데이터_검증.png) |
| 52 | [16-5_CSV_정상거래만_저장](docs/screenshots/16-5_CSV_정상거래만_저장.png) |
| 53 | [16-6_CSV_파일없음_오류처리](docs/screenshots/16-6_CSV_파일없음_오류처리.png) |
| 54 | [16-7_CSV_헤더_오류처리](docs/screenshots/16-7_CSV_헤더_오류처리.png) |
| 55 | [16-8_CSV_내보내기기간_오류처리](docs/screenshots/16-8_CSV_내보내기기간_오류처리.png) |
| 56 | [16-9_CSV_확장자_오류처리](docs/screenshots/16-9_CSV_확장자_오류처리.png) |
| 57 | [16-10_CSV_전용자동테스트](docs/screenshots/16-10_CSV_전용자동테스트.png) |
| 58 | [16-11_CSV_전체자동테스트](docs/screenshots/16-11_CSV_전체자동테스트.png) |
| 59 | [16_CSV_내보내기](docs/screenshots/16_CSV_내보내기.png) |
| 60 | [17_데이터영속성](docs/screenshots/17_데이터영속성.png) |
| 61 | [18_제너레이터](docs/screenshots/18_제너레이터.png) |
| 62 | [19-1_백업목록조회](docs/screenshots/19-1_백업목록조회.png) |
| 63 | [19_백업기능](docs/screenshots/19_백업기능.png) |
| 64 | [20-1_복구데이터조회](docs/screenshots/20-1_복구데이터조회.png) |
| 65 | [20-2_복구데이터일치검증](docs/screenshots/20-2_복구데이터일치검증.png) |
| 66 | [20-3_백업파일없음_오류처리](docs/screenshots/20-3_백업파일없음_오류처리.png) |
| 67 | [20-4_손상된ZIP_오류처리](docs/screenshots/20-4_손상된ZIP_오류처리.png) |
| 68 | [20-5_복구실패_데이터보존](docs/screenshots/20-5_복구실패_데이터보존.png) |
| 69 | [20-6_백업복구_전용자동테스트](docs/screenshots/20-6_백업복구_전용자동테스트.png) |
| 70 | [20-7_백업복구_전체자동테스트](docs/screenshots/20-7_백업복구_전체자동테스트.png) |
| 71 | [20_복구기능](docs/screenshots/20_복구기능.png) |
| 72 | [21-1_반복거래_자동생성](docs/screenshots/21-1_반복거래_자동생성.png) |
| 73 | [21-2_반복거래_중복방지](docs/screenshots/21-2_반복거래_중복방지.png) |
| 74 | [21-3_반복거래_생성내역](docs/screenshots/21-3_반복거래_생성내역.png) |
| 75 | [21-4_반복거래_월말날짜조정](docs/screenshots/21-4_반복거래_월말날짜조정.png) |
| 76 | [21-5_반복거래_삭제및기존데이터보존](docs/screenshots/21-5_반복거래_삭제및기존데이터보존.png) |
| 77 | [21-6_반복거래_날짜입력오류처리](docs/screenshots/21-6_반복거래_날짜입력오류처리.png) |
| 78 | [21-7_반복거래_전용자동테스트](docs/screenshots/21-7_반복거래_전용자동테스트.png) |
| 79 | [21-8_반복거래_전체자동테스트](docs/screenshots/21-8_반복거래_전체자동테스트.png) |
| 80 | [21_반복거래](docs/screenshots/21_반복거래.png) |
| 81 | [22-1_테이블정렬_긴문자열자동줄바꿈](docs/screenshots/22-1_테이블정렬_긴문자열자동줄바꿈.png) |
| 82 | [22-2_테이블정렬_자동테스트](docs/screenshots/22-2_테이블정렬_자동테스트.png) |
| 83 | [22_테이블정렬_반복거래](docs/screenshots/22_테이블정렬_반복거래.png) |
| 84 | [23-1_데이터안전성_전체자동테스트](docs/screenshots/23-1_데이터안전성_전체자동테스트.png) |
| 85 | [23_원자적저장](docs/screenshots/23_원자적저장.png) |
| 86 | [24-1_최종자동테스트_195개](docs/screenshots/24-1_최종자동테스트_195개.png) |
| 87 | [24_자동테스트](docs/screenshots/24_자동테스트.png) |
| 88 | [25_Git_브랜치병합](docs/screenshots/25_Git_브랜치병합.png) |
| 89 | [26-1_GitHub_Actions_최종성공](docs/screenshots/26-1_GitHub_Actions_최종성공.png) |
| 90 | [26_GitHub_Actions](docs/screenshots/26_GitHub_Actions.png) |
| 91 | [27_웹훅_최종연결완료](docs/screenshots/27_웹훅_최종연결완료.png) |
| 92 | [28_동시수정_충돌방지_데이터보존](docs/screenshots/28_동시수정_충돌방지_데이터보존.png) |
| 93 | [29_거래수정삭제_자동백업_전용자동테스트](docs/screenshots/29_거래수정삭제_자동백업_전용자동테스트.png) |
| 94 | [30_데이터안전성_전체자동테스트_201개](docs/screenshots/30_데이터안전성_전체자동테스트_201개.png) |
| 95 | [31_CSV_가져오기_from옵션_검증](docs/screenshots/31_CSV_가져오기_from옵션_검증.png) |
| 96 | [32_CSV_내보내기_out옵션_검증](docs/screenshots/32_CSV_내보내기_out옵션_검증.png) |
| 97 | [33_CSV_과제규격_데이터일치검증](docs/screenshots/33_CSV_과제규격_데이터일치검증.png) |

## GitHub 저장소

https://github.com/caterina1974/python-budget-app
