# 개인용 유틸리티 모음

이 저장소는 두 가지 유용한 개인용 도구를 포함하고 있습니다:
1. **KVCA 채용공고 알림** - KVCA 채용게시판 신규 공고 이메일 알림
2. **드라마 스크립트 변환기** - 미국 드라마 스크립트를 영어 공부용 Word 문서로 변환

---

# 📧 KVCA 채용공고 알림 (Job Posting Notifier)

한국벤처캐피탈협회(KVCA) 채용게시판을 자동으로 모니터링하여 신규 채용공고가 올라올 때마다 이메일로 알려주는 도구입니다.

## 주요 기능

- 🔍 KVCA 채용게시판 자동 스크래핑
- 📧 신규 공고 발견 시 이메일 알림 발송
- 💾 이전 공고 자동 추적 (중복 알림 방지)
- ⏰ 주기적 자동 체크 (설정 가능)
- 📊 알림 히스토리 저장
- 🎨 깔끔한 HTML 이메일 템플릿

## 설치 방법

### 1. 필요한 라이브러리 설치

```bash
pip install -r requirements.txt
```

### 2. 이메일 설정

`.env.example` 파일을 `.env`로 복사하고 본인의 이메일 정보를 입력하세요:

```bash
cp .env.example .env
```

`.env` 파일을 편집:

```ini
# Gmail 사용 예시
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-app-password
RECIPIENT_EMAIL=your-email@gmail.com
USE_TLS=true
CHECK_INTERVAL_MINUTES=60
```

#### Gmail 앱 비밀번호 생성 방법:

1. Google 계정 설정 > 보안
2. 2단계 인증 활성화
3. "앱 비밀번호" 생성 (메일 선택)
4. 생성된 16자리 비밀번호를 `SENDER_PASSWORD`에 입력

#### 다른 이메일 서비스:

- **Naver**: `smtp.naver.com`, 포트 587
- **Outlook/Hotmail**: `smtp-mail.outlook.com`, 포트 587

## 사용 방법

### 일회성 실행 (테스트)

```bash
python3 job_notifier.py --once
```

### 이메일 연결 테스트

```bash
python3 job_notifier.py --test-email
```

### 스케줄러로 지속 실행

```bash
python3 job_notifier.py
```

프로그램이 실행되면 설정된 주기(기본 60분)마다 자동으로 채용 공고를 확인합니다.

### 백그라운드 실행 (Linux/Mac)

```bash
nohup python3 job_notifier.py > output.log 2>&1 &
```

종료하려면:
```bash
ps aux | grep job_notifier.py
kill [PID]
```

### systemd 서비스로 실행 (Linux)

1. 서비스 파일 생성:

```bash
sudo nano /etc/systemd/system/kvca-notifier.service
```

2. 다음 내용 입력:

```ini
[Unit]
Description=KVCA Job Posting Notifier
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/qrImage
ExecStart=/usr/bin/python3 /path/to/qrImage/job_notifier.py
Restart=always

[Install]
WantedBy=multi-user.target
```

3. 서비스 활성화:

```bash
sudo systemctl enable kvca-notifier
sudo systemctl start kvca-notifier
sudo systemctl status kvca-notifier
```

## 파일 구조

```
qrImage/
├── job_notifier.py          # 메인 애플리케이션
├── kvca_scraper.py          # 웹 스크래핑 모듈
├── storage.py               # 데이터 저장 모듈
├── email_notifier.py        # 이메일 발송 모듈
├── .env                     # 설정 파일 (직접 생성)
├── .env.example             # 설정 파일 템플릿
├── seen_postings.json       # 확인한 공고 기록 (자동 생성)
└── job_notifier.log         # 로그 파일 (자동 생성)
```

## 로그 확인

```bash
tail -f job_notifier.log
```

## 문제 해결

### 403 에러가 발생하는 경우
웹사이트에서 요청을 차단할 수 있습니다. `CHECK_INTERVAL_MINUTES`를 60 이상으로 설정하세요.

### 이메일이 발송되지 않는 경우
- 이메일 설정이 올바른지 확인
- `--test-email` 옵션으로 연결 테스트
- Gmail의 경우 앱 비밀번호를 사용하고 있는지 확인
- 방화벽이 SMTP 포트를 차단하지 않는지 확인

### 중복 알림이 오는 경우
`seen_postings.json` 파일을 삭제하고 다시 시작하세요.

---

# 📝 Drama Script to DOCX Converter

미국 드라마 스크립트(txt 파일)를 영어 공부에 최적화된 형태로 편집하고 Word(docx) 포맷으로 변환하는 도구입니다.

## 주요 기능

- 📝 드라마 스크립트 자동 파싱 (캐릭터, 대사, 씬, 지문 구분)
- 🎨 영어 학습에 최적화된 포맷팅
  - 캐릭터 이름 강조 (빨간색, 볼드체)
  - 대사 내용 정리 (들여쓰기, 적절한 간격)
  - 씬 헤더 구분 (큰 제목, 파란색)
  - 지문/액션 구분 (이탤릭체, 회색)
- 📖 각 대사마다 단어/표현 노트 공간 자동 추가
- 📚 어휘 정리 섹션 자동 생성 (선택 사항)
- 💾 Word 문서(.docx) 형식으로 출력

## 설치 방법

### 1. Python 설치 확인
Python 3.7 이상이 필요합니다.

```bash
python3 --version
```

### 2. 필요한 라이브러리 설치

```bash
pip install -r requirements.txt
```

또는 직접 설치:

```bash
pip install python-docx
```

## 사용 방법

### 기본 사용법

```bash
python3 script_to_docx.py example_script.txt
```

이 명령어는 `example_script.txt`를 읽어서 `example_script.docx`를 생성합니다.

### 출력 파일명 지정

```bash
python3 script_to_docx.py input.txt -o output.docx
```

### 어휘 정리 섹션 제외

```bash
python3 script_to_docx.py input.txt --no-vocab
```

### 도움말 보기

```bash
python3 script_to_docx.py --help
```

## 스크립트 포맷 가이드

이 도구는 다음과 같은 일반적인 드라마 스크립트 포맷을 지원합니다:

### 씬 헤더
```
INT. COFFEE SHOP - DAY
EXT. PARK - NIGHT
```

### 캐릭터와 대사
```
SARAH
I can't believe the deadline is tomorrow.
```

또는

```
SARAH: I can't believe the deadline is tomorrow.
```

### 지문/액션
```
(glances at her watch)

Sarah walks to the door and pauses.
```

## 예제

프로젝트에 포함된 `example_script.txt`를 사용하여 테스트할 수 있습니다:

```bash
python3 script_to_docx.py example_script.txt
```

생성된 `example_script.docx` 파일을 열어보면 다음과 같은 기능을 확인할 수 있습니다:

- 씬별로 구분된 대사
- 캐릭터 이름 강조
- 각 대사 아래 노트 작성 공간
- 마지막에 어휘 정리표

## 출력 문서 구조

1. **제목**: 파일명 기반 자동 생성
2. **씬별 구성**:
   - 씬 헤더 (큰 제목, 파란색)
   - 지문/액션 (이탤릭, 회색)
   - 캐릭터 이름 (볼드, 빨간색)
   - 대사 (들여쓰기)
   - 노트 공간 (회색 밑줄)
3. **어휘 정리 섹션**:
   - 단어/표현, 의미, 예문을 기록할 수 있는 표

## 영어 학습 활용 팁

1. **대사 따라 읽기**: 캐릭터별로 대사를 소리내어 읽어보세요
2. **노트 활용**: 각 대사 아래 노트 공간에 모르는 단어나 표현을 적어보세요
3. **어휘 정리**: 마지막 섹션의 표를 활용해 중요한 단어를 정리하세요
4. **반복 학습**: Word 문서이므로 자유롭게 편집하고 개인화할 수 있습니다
5. **발음 연습**: 대사를 녹음하고 원본과 비교해보세요

## 기술 스택

- Python 3.7+
- python-docx: Word 문서 생성

## 라이선스

MIT License

## 기여

버그 리포트나 기능 제안은 GitHub Issues를 통해 해주세요.

## 문제 해결

### 한글이 깨져 보이는 경우
입력 파일이 UTF-8 인코딩인지 확인하세요.

### 스크립트 파싱이 제대로 안 되는 경우
스크립트 포맷이 일반적인 형식을 따르고 있는지 확인하세요. 필요시 `script_to_docx.py`의 파싱 규칙을 수정할 수 있습니다.

### 모듈을 찾을 수 없다는 오류
```bash
pip install python-docx
```
명령어로 필요한 라이브러리를 설치하세요.
