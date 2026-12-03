from pathlib import Path

import h5py
import numpy as np


source = Path.home() / "Downloads" / "AKG_c480_c414_CUBE.sofa"
output = Path(__file__).with_name("measurement_positions.csv")

with h5py.File(source, "r") as sofa:
    positions = sofa["SourcePosition"][:]

# 이 DirPat 파일은 단위 표기와 달리 각도값이 라디안 범위로 저장돼 있다.
# 거리(세 번째 열)는 이미 미터이므로 그대로 둔다.
angles_deg = np.rad2deg(positions[:, :2])
distance_m = positions[:, 2]

# 원본의 위치 행 번호를 보존해 나중에 응답 데이터와 대조한다.
position_row = np.arange(len(positions))
table = np.column_stack((position_row, angles_deg, distance_m))

np.savetxt(
    output,
    table,
    delimiter=",",
    header="position_row,azimuth_deg,second_angle_deg,distance_m",
    comments="",
    fmt=["%d", "%.3f", "%.3f", "%.3f"],
)

print(f"{output.name} 저장 완료: {len(table)}개 방향")