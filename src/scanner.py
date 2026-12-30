"""문서 스캐너 메인 앱.

이미지 경로를 입력받아 원본 → 전처리 → 엣지 → 윤곽선 → 결과 5개 창을 띄우고,
트랙바로 블러 강도와 Canny 임계값을 실시간으로 조절한다.

실행:
    uv run python src/scanner.py images/easy_01.png
"""

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

CONTROLS = "Controls"  # 트랙바를 붙일 창 이름


def load_image(path: str | Path) -> np.ndarray | None:
    """이미지 경로를 받아 BGR NumPy 배열을 반환한다. 실패하면 None을 반환한다.

    cv2.imread는 Windows에서 한글 등 비ASCII 경로를 읽지 못하므로,
    바이트로 읽은 뒤 cv2.imdecode로 디코딩한다.
    """
    image_path = Path(path)
    if not image_path.is_file():
        return None

    data = np.fromfile(image_path, dtype=np.uint8)
    if data.size == 0:
        return None

    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def resize_for_processing(
    image: np.ndarray,
    max_side: int = 800,
) -> tuple[np.ndarray, float]:
    """긴 변이 max_side가 되도록 축소하고 (축소본, 축소 비율)을 반환한다.

    세로 사진과 가로 사진이 같은 크기 기준으로 처리되도록 긴 변을 기준으로 한다.
    긴 변이 max_side 이하이면 확대하지 않고 비율 1.0으로 반환한다.

    축소본 좌표 = 원본 좌표 * scale 이므로,
    축소본에서 찾은 좌표를 원본 좌표로 되돌리려면 scale로 나눈다.
    """
    height, width = image.shape[:2]
    long_side = max(height, width)
    if long_side <= max_side:
        return image.copy(), 1.0

    scale = max_side / long_side
    new_width = max(1, round(width * scale))
    new_height = max(1, round(height * scale))
    # cv2.resize의 크기 인자는 (너비, 높이) 순서
    resized = cv2.resize(
        image,
        (new_width, new_height),
        interpolation=cv2.INTER_AREA,
    )
    return resized, scale


def print_image_info(image: np.ndarray, label: str = "이미지") -> None:
    """이미지의 배열 정보(shape, dtype, 최소/최대/평균 밝기)를 출력한다."""
    print(
        f"[{label}] shape={image.shape}, dtype={image.dtype}, "
        f"min={image.min()}, max={image.max()}, mean={image.mean():.2f}"
    )


def preprocess(image: np.ndarray, ksize: int) -> np.ndarray:
    """BGR 이미지를 그레이스케일로 바꾸고 블러를 적용한다. ksize는 양의 홀수.

    입력 (H, W, 3) → 출력 (H, W)
    """
    # TODO 1: 그레이스케일로 변환한다. (cv2.cvtColor)
    # TODO 2: 가우시안 블러를 적용해 반환한다. (cv2.GaussianBlur)
    raise NotImplementedError("preprocess를 채워 주세요")


def detect_edges(blurred: np.ndarray, low: int, high: int) -> np.ndarray:
    """Canny로 엣지를 찾는다. 엣지는 255, 나머지는 0인 (H, W) 배열을 반환한다."""
    # TODO 3: Canny 결과를 반환한다. (cv2.Canny)
    raise NotImplementedError("detect_edges를 채워 주세요")


def create_controls() -> None:
    """블러와 Canny 값을 조절하는 트랙바 3개를 만든다."""
    cv2.namedWindow(CONTROLS)
    # TODO 4: 트랙바 3개를 만든다. (cv2.createTrackbar)
    #   이름            초기값   최댓값
    #   "Blur Kernel"   2       10      (위치 2 → 커널 크기 5)
    #   "Canny Low"     50      255
    #   "Canny High"    150     255
    raise NotImplementedError("create_controls를 채워 주세요")


def read_controls() -> tuple[int, int, int]:
    """트랙바의 현재 값을 읽어 (ksize, low, high)로 반환한다."""
    # TODO 5: 트랙바 3개의 값을 읽는다. (cv2.getTrackbarPos)
    # TODO 6: 블러 트랙바 위치(0, 1, 2, ...)를 홀수 커널 크기(1, 3, 5, ...)로 바꾼다.
    raise NotImplementedError("read_controls를 채워 주세요")


def run_viewer(image: np.ndarray) -> None:
    """트랙바 값에 따라 전처리와 엣지 결과를 계속 갱신해 보여 준다. q를 누르면 끝난다."""
    create_controls()
    cv2.imshow("Original", image)

    while True:
        # TODO 7: 트랙바 값을 읽고, 전처리한 뒤, 엣지를 찾는다. (위에서 만든 함수 3개 사용)
        # TODO 8: 결과를 "Preprocessed", "Edges" 창에 보여 준다. (cv2.imshow)

        # waitKey를 호출해야 창이 실제로 그려진다.
        if cv2.waitKey(30) & 0xFF == ord("q"):
            break

    cv2.destroyAllWindows()


def parse_args() -> argparse.Namespace:
    """CLI 인자를 파싱한다."""
    parser = argparse.ArgumentParser(description="OpenCV 문서 스캐너")
    parser.add_argument("image_path", help="스캔할 이미지 파일 경로")
    return parser.parse_args()


def main() -> None:
    """이미지를 불러와 정보를 출력하고, 축소본으로 조절 창을 띄운다."""
    args = parse_args()
    image_path = Path(args.image_path)

    # sys.exit에 문자열을 넘기면 stderr로 출력하고 종료 코드 1로 끝난다.
    if not image_path.is_file():
        sys.exit(f"오류: 파일이 없습니다 ({image_path}). 경로를 확인하세요.")

    image = load_image(image_path)
    if image is None:
        sys.exit(
            f"오류: 이미지로 읽을 수 없습니다 ({image_path}). "
            "jpg, png 등 이미지 파일인지 확인하세요."
        )

    print_image_info(image, label="원본")

    resized, scale = resize_for_processing(image, max_side=800)
    print_image_info(resized, label="처리용 축소본")
    print(f"[축소 비율] scale={scale:.4f}")

    run_viewer(resized)


if __name__ == "__main__":
    main()
