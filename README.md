# 두 배우를 위한 고정 붐 마이크 각도 추천

AKG C414 슈퍼카디오이드의 실측 지향성을 학습해 두 배우를 함께 수음할 방향을 추천하는 Python CLI입니다. 1.5 m에서 측정한 2 kHz 중심 1/3옥타브 대역을 사용합니다. 출력 단위는 전체 측정 최대 응답을 기준으로 한 상대 dB입니다.

## 실행
Python 3.13에서 검증했습니다. 저장된 모델과 전처리 CSV를 포함합니다.

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

메뉴 1에서 정면 기준 배우 방향을 입력합니다. 메뉴 2와 3에서는 임의로 정한 공통 0°에서 배우와 마이크 방향을 잽니다. 각도 범위는 −180°~180°입니다. 두 배우의 발성 크기와 거리가 같다고 가정합니다. 수평면은 인접 측정 고도 사이를 모델이 추정합니다.

| 기능 | 예시 입력 | 결과 |
|---|---|---|
| 1. 각도별 레벨 | 배우 +30° | −0.91 dB |
| 2. 두 배우 비교 | A 0°, B +40°, 마이크 0° | A −0.17, B −1.56, 차이 1.39 dB |
| 3. 고정 각도 추천 | A 0°, B +40° | +21°, A −0.51, B −0.52 dB |

## 재학습과 검증
`.venv/bin/python train.py`로 실행합니다. 방위각 30개 중 6개(96행)를 시험용으로 분리했습니다. 나머지에서 방위각별 5겹 교차검증 평균절대오차를 최소화하는 모델과 설정을 선택했습니다. 다항 회귀 0.602 dB, RBF 커널 릿지 회귀 0.343 dB였습니다. 선택한 모델의 시험 R²는 0.9920, MAE는 0.185 dB였습니다. 시험 평가 후 전체 데이터로 다시 학습한 모델을 joblib로 저장합니다. 이는 같은 기종과 대역에서 새로운 방향을 예측한 결과입니다. 실제 배우 음성, 실내 반사음 또는 다른 마이크 기종의 성능은 별도 평가가 필요합니다.

## 원자료에서 재현
그라츠 예술대학 [DirPat 저장소](https://phaidra.kug.ac.at/o:68229)에서 AKG_c480_c414_CUBE.sofa를 다운로드 폴더에 놓습니다. inspect_sofa.py, prepare_positions.py, prepare_levels.py, train.py 순으로 실행합니다. 44.1 kHz에서 측정한 256샘플의 FFT 중 해당 대역에 든 세 성분의 평균 파워로 레벨을 계산합니다. 위치의 두 각도는 라디안에서 도로 변환합니다. 채널은 원자료의 c414/c414S입니다.

자료 출처: M. Brandner, M. Frank, D. Rudrich, *DirPat*, 144th AES Convention, 2018. 좌표 행 순서 보정은 [Pyroomacoustics의 DirPat 판독 코드](https://github.com/LCAV/pyroomacoustics/blob/bf26e579d5a44d07b477c5061a2954648a0c39e8/pyroomacoustics/directivities/sofa.py#L311)를 참고했습니다. SOFA 위치는 방위각 우선, 응답은 극각 우선으로 나열됩니다. 가장 강한 실측 응답은 방위각 0°, 고도 +5.625°입니다.
