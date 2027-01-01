"""촬영 시뮬레이션 조건별 사본 식별률 측정 (README 의 수치).

실행 (watermark/ 에서): python bench_capture.py
샘플 문서 1종, 발급 사본 4개, 후보 12명, 조건마다 20장(사본 4개 x 시드 5개).
실제 휴대폰으로 찍은 사진이 아니라 capture_sim 으로 만든 이미지다.
"""
import numpy as np

from watermark.capture_sim import capture
from watermark.detect import detect
from watermark.embed import add_frame, embed_auto
from watermark.utils import make_sample

KEY = "bench-key"
IDS = [2624297755, 1309005247, 2875376312, 423040168]
OTHERS = [int(x) for x in np.random.default_rng(1).integers(0, 2**32, 8)]
CONDITIONS = {
    "정면": dict(angle=0), "15도": dict(angle=15), "30도": dict(angle=30), "45도": dict(angle=45),
    "15도, JPEG 60": dict(angle=15, jpeg=60), "15도, JPEG 40": dict(angle=15, jpeg=40),
    "15도, JPEG 20": dict(angle=15, jpeg=20),
    "15도, 배율 1.0": dict(angle=15, zoom=1.0), "15도, 배율 0.7": dict(angle=15, zoom=0.7),
}


def main():
    img = make_sample()
    candidates = [dict(id=i, size=[img.shape[1], img.shape[0]]) for i in IDS + OTHERS]
    issued = {i: add_frame(embed_auto(img, i, KEY)[0]) for i in IDS}

    for name, kw in CONDITIONS.items():
        results = [(i, detect(capture(issued[i], seed=100 + s, **kw), KEY, candidates)) for i in IDS for s in range(5)]
        ok = sum(bool(r["found"]) and r["recipient_id"] == i for i, r in results)
        wrong = sum(bool(r["found"]) and r["recipient_id"] != i for i, r in results)
        print(f"{name}: 식별 {ok}/{len(results)}, 오식별 {wrong}")

    clean = add_frame(img)
    false = sum(bool(detect(capture(clean, a, seed=200 + s), KEY, candidates)["found"])
                for a in (0, 15, 30) for s in range(10))
    print(f"워터마크 없는 문서: 오탐 {false}/30")


if __name__ == "__main__":
    main()
