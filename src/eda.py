"""이미지 탐색적 분석 (EDA).

이미지별 픽셀 히스토그램을 분석하고, 쉬운 케이스와 어려운 케이스의
밝기 분포 차이를 시각화한다.

실행 (프로젝트 루트에서): uv run python src/eda.py
결과: results/eda_stats.csv, results/eda_histogram.png
"""

import csv
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

from scanner import load_image

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"

# 파일명 앞부분을 그룹 이름으로 쓴다. (한글은 Matplotlib 기본 글꼴에서 깨진다)
EASY_GROUP = "easy"
HARD_GROUPS = ["shadow", "angle", "complex"]


def analyze(image: np.ndarray) -> tuple[float, float, np.ndarray]:
    """BGR 이미지의 밝기 평균, 표준편차, 정규화 히스토그램(256칸)을 반환한다."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    counts, _ = np.histogram(gray, bins=256, range=(0, 256))
    # 픽셀 수로 나눠 비율로 바꾸면 크기가 다른 사진끼리 비교할 수 있다.
    return gray.mean(), gray.std(), counts / gray.size


def analyze_all() -> list[dict]:
    """conditions.csv에 적힌 모든 이미지를 분석한다."""
    rows = []
    with open(ROOT / "conditions.csv", encoding="utf-8-sig", newline="") as f:
        for condition in csv.DictReader(f):
            name = condition["file"]
            image = load_image(ROOT / "images" / name)
            if image is None:
                print(f"건너뜀 (읽을 수 없음): {name}")
                continue

            mean, std, hist = analyze(image)
            rows.append(
                {
                    "file": name,
                    "group": name.split("_")[0],
                    "mean": round(mean, 1),
                    "std": round(std, 1),
                    "hist": hist,
                }
            )
    return rows


def save_table(rows: list[dict], path: Path) -> None:
    """이미지별 평균과 표준편차를 CSV로 저장한다. (hist는 제외)"""
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["file", "group", "mean", "std"], extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows)


def print_group_summary(rows: list[dict]) -> None:
    """그룹별로 이미지 평균과 표준편차의 평균을 출력한다."""
    for group in [EASY_GROUP, *HARD_GROUPS]:
        members = [r for r in rows if r["group"] == group]
        if not members:
            continue
        mean = np.mean([r["mean"] for r in members])
        std = np.mean([r["std"] for r in members])
        print(f"{group:8} {len(members)}장  평균 {mean:5.1f}  표준편차 {std:4.1f}")


def group_histogram(rows: list[dict], group: str) -> np.ndarray:
    """그룹에 속한 이미지들의 히스토그램 평균을 32칸(밝기 8단계씩)으로 묶는다."""
    hists = [r["hist"] for r in rows if r["group"] == group]
    # 256칸을 그대로 그리면 들쭉날쭉하므로 8칸씩 더하고, 비율을 %로 바꾼다.
    return np.mean(hists, axis=0).reshape(32, 8).sum(axis=1) * 100


def plot_groups(rows: list[dict], path: Path) -> None:
    """쉬운 케이스와 어려운 케이스 3그룹을 하나씩 겹쳐 비교하는 그래프를 저장한다."""
    # 막대 32개의 경계 위치 33개: [0, 8, 16, ..., 248, 256]
    edges = np.arange(0, 257, 8)
    easy = group_histogram(rows, EASY_GROUP)

    fig, axes = plt.subplots(
        1, 3, figsize=(13, 4.2), sharex=True, sharey=True, layout="constrained"
    )
    for ax, group in zip(axes, HARD_GROUPS):
        ax.stairs(easy, edges, color="#257de0", linewidth=2, label=EASY_GROUP)
        ax.stairs(
            group_histogram(rows, group),
            edges,
            color="#191919",
            linewidth=2,
            linestyle="--",
            label=group,
        )
        ax.set_title(f"{EASY_GROUP} vs {group}")
        ax.set_xlabel("Brightness (0 = black, 255 = white)")
        ax.set_xlim(0, 256)
        ax.set_xticks([0, 64, 128, 192, 255])
        ax.grid(axis="y", color="#e7e7e7")
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="upper left", frameon=False)
    axes[0].set_ylabel("Share of pixels (%)")
    axes[0].set_ylim(bottom=0)

    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    rows = analyze_all()
    missing = {EASY_GROUP, *HARD_GROUPS} - {r["group"] for r in rows}
    if missing:
        raise SystemExit(f"오류: 이미지가 없는 그룹이 있습니다: {sorted(missing)}")

    RESULTS_DIR.mkdir(exist_ok=True)
    table_path = RESULTS_DIR / "eda_stats.csv"
    plot_path = RESULTS_DIR / "eda_histogram.png"
    save_table(rows, table_path)
    plot_groups(rows, plot_path)

    print_group_summary(rows)
    print(f"저장: {table_path.relative_to(ROOT)}, {plot_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
