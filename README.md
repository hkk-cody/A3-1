# A3-1 문서 스캐너

비스듬하게 촬영된 문서를 OpenCV와 NumPy로 찾아 반듯하게 펴는 문서 스캐너입니다.
과제 안내는 [subject.md](subject.md)를 참고하세요.

## 환경 준비

[uv](https://docs.astral.sh/uv/)로 관리합니다. Python 3.10 이상이 필요하며, 없으면 uv가 자동으로 내려받습니다.

```bash
uv sync                      # .venv 생성 + pyproject.toml/uv.lock 기준으로 패키지 설치
uv run python src/scanner.py images/easy_01.png   # 가상환경 활성화 없이 실행
```

패키지 추가는 `uv add <패키지>`로 합니다.

### uv를 쓸 수 없는 경우

Python 3.10 이상이 설치되어 있다면 `venv`와 `pip`로 실행할 수 있습니다.

```bash
python3 --version             # 3.10 이상인지 확인
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install "opencv-python>=4.5" "numpy>=1.20" "matplotlib>=3.5"
python src/scanner.py images/easy_01.png
```

이후 다른 명령도 `uv run`을 빼고 실행합니다. 이 방법은 `uv.lock`을 쓰지 않으므로 설치되는 패키지 버전이 다를 수 있습니다.

## 디렉토리 구조

```text
A3-1/
├── src/              # 소스 코드 (프로젝트 루트에서 실행)
│   ├── scanner.py    # 메인 앱: 경로 입력 → 5개 창 + 트랙바
│   ├── geometry.py   # 꼭짓점 정렬 등 직접 구현한 기하 함수
│   ├── eda.py        # 히스토그램 분석
│   └── evaluate.py   # 20장 일괄 처리
├── REPORT.md         # 분석 보고서
├── conditions.csv    # 촬영 조건 기록
├── images/           # 테스트 이미지 20장 (git 제외, 아래 방법으로 다운로드)
├── results/          # 스캔 결과 이미지 (scanned_001.jpg ...)
├── docs/             # 학습 가이드
├── subject.md        # 과제 안내
├── pyproject.toml    # 의존성 목록
└── uv.lock           # 고정된 패키지 버전
```

## 테스트 데이터

테스트 이미지(Codyssey 표준 테스트셋 20장)는 저장소에 포함하지 않습니다. 아래 방법으로 받아 `images/` 폴더에 넣으세요.

```bash
curl -fL -o cv19_test_images.zip https://download.codyssey.kr/cv19_test_images.zip
mkdir -p images
python3 -c '
import zipfile, os, csv, unicodedata
nfc = lambda s: unicodedata.normalize("NFC", s)
# conditions.csv: 원래 한글 이름 -> 영문 이름
rename = {nfc(r["original_name"]): r["file"]
          for r in csv.DictReader(open("conditions.csv", encoding="utf-8"))}
with zipfile.ZipFile("cv19_test_images.zip") as z:
    for i in z.infolist():
        name = i.filename
        if not (i.flag_bits & 0x800):  # UTF-8 플래그가 없으면 한글 파일명 복원
            name = name.encode("cp437").decode("utf-8")
        new = rename[nfc(os.path.basename(name))]
        with open(os.path.join("images", new), "wb") as f:
            f.write(z.read(i))
'
ls images   # angle_01.png ... shadow_04.png (20장)
```

> 이 zip은 파일명 인코딩 정보가 없어서 `unzip`으로 풀면 한글 파일명이 깨집니다. 그래서 위의 Python 명령으로 풀면서, [conditions.csv](conditions.csv)를 기준으로 `easy_01.png`처럼 영문 이름으로 바꿉니다. 원래 이름은 CSV의 `original_name` 열에 남아 있습니다.

## 촬영 조건

각 이미지의 그룹과 촬영 조건(조명, 각도, 배경)은 [conditions.csv](conditions.csv)에 기록합니다.

| 접두어 | 그룹 | 장수 |
| --- | --- | --- |
| `easy_` | 단순 배경 + 정면 | 7 |
| `shadow_` | 그림자 있음 | 4 |
| `angle_` | 45도 이상 기울어짐 | 4 |
| `complex_` | 복잡한 배경 | 5 |
