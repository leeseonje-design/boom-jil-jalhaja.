"""두 배우를 같은 거리에서 수음하는 고정 붐 방향 도우미."""
from pathlib import Path

import joblib
import numpy as np

from geometry import direction_vectors


def read_angle(prompt):
    while True:
        try:
            value = float(input(prompt))
            if np.isfinite(value) and -180 <= value <= 180:
                return value
        except ValueError:
            pass
        print("-180부터 180 사이의 숫자를 입력하세요.")


def levels(model, source_angle, aim):
    # The horizontal plane lies between the two nearest measured elevation rings.
    return model.predict(direction_vectors(np.asarray(source_angle) - aim, 0))


def main():
    model = joblib.load(Path(__file__).with_name("c414.joblib"))
    print("AKG C414 슈퍼카디오이드 · 2 kHz 대역 · 거리 1.5 m · 수평면 추정")
    while True:
        choice = input("1 각도별 레벨 | 0 종료 > ").strip()
        if choice == "0":
            return
        if choice == "1":
            angle = read_angle("마이크 기준 배우 방향(°): ")
            level = levels(model, angle, 0)[0]
            print(f"실측 최대 응답 대비 예상 레벨 {level:+.2f} dB")
        else:
            print("메뉴 번호를 선택하세요.")


if __name__ == "__main__":
    main()
