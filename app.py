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
        choice = input("1 각도별 레벨 | 2 두 배우 비교 | 3 붐 각도 추천 | 0 종료 > ").strip()
        if choice == "0":
            return
        if choice == "1":
            angle = read_angle("마이크 기준 배우 방향(°): ")
            level = levels(model, angle, 0)[0]
            print(f"실측 최대 응답 대비 예상 레벨 {level:+.2f} dB")
        elif choice == "2":
            actor_a = read_angle("공통 기준 배우 A 방향(°): ")
            actor_b = read_angle("공통 기준 배우 B 방향(°): ")
            aim = read_angle("같은 기준으로 마이크가 향하는 방향(°): ")
            a, b = levels(model, [actor_a, actor_b], aim)
            print(f"A {a:+.2f} dB | B {b:+.2f} dB | 차이 {abs(a-b):.2f} dB")
        elif choice == "3":
            actor_a = read_angle("공통 기준 배우 A 방향(°): ")
            actor_b = read_angle("공통 기준 배우 B 방향(°): ")
            # Search the shorter arc between actors, including both endpoints.
            span = (actor_b - actor_a + 180) % 360 - 180
            aims = np.linspace(actor_a, actor_a + span, int(np.ceil(abs(span))) + 1)
            a = levels(model, actor_a, aims)
            b = levels(model, actor_b, aims)
            best = np.argmax(np.minimum(a, b))
            aim = (aims[best] + 180) % 360 - 180
            print(f"추천 방향 {aim:+.1f}° | A {a[best]:+.2f} dB | B {b[best]:+.2f} dB")
        else:
            print("메뉴 번호를 선택하세요.")


if __name__ == "__main__":
    main()
