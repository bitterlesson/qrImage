# Drama Script to DOCX Converter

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
