# A3-1 문서 스캐너

비스듬하게 촬영된 문서를 OpenCV와 NumPy로 찾아 반듯하게 펴는 문서 스캐너입니다.
과제 안내는 [subject.md](subject.md)를 참고하세요.

## 환경 준비

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install opencv-python numpy matplotlib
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
