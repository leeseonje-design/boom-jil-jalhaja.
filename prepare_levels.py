from pathlib import Path

import h5py
import numpy as np


source = Path.home() / "Downloads" / "AKG_c480_c414_CUBE.sofa"
output = Path(__file__).with_name("c414_levels_2khz.csv")

with h5py.File(source, "r") as sofa:
    mic_labels = sofa.attrs["Comment"].decode().split()
    mic_index = mic_labels.index("c414/c414S")
    responses = sofa["Data.IR"][:, mic_index, :]
    sample_rate = float(sofa["Data.SamplingRate"][0])

# 각 측정 응답의 256개 샘플을 주파수 성분으로 분해한다.
frequencies = np.fft.rfftfreq(responses.shape[1], d=1 / sample_rate)
spectrum = np.fft.rfft(responses, axis=1)

# 2kHz 중심의 1/3옥타브 대역에 들어가는 성분들의 평균 파워를 구한다.
lower = 2000 / 2 ** (1 / 6)
upper = 2000 * 2 ** (1 / 6)
in_band = (frequencies >= lower) & (frequencies <= upper)
band_power = np.mean(np.abs(spectrum[:, in_band]) ** 2, axis=1)

# 가장 강한 측정 응답을 0dB로 둔다.
relative_db = 10 * np.log10(band_power / band_power.max())

np.savetxt(
    output,
    np.column_stack((np.arange(len(relative_db)), relative_db)),
    delimiter=",",
    header="response_row,level_db_relative_to_peak",
    comments="",
    fmt=["%d", "%.3f"],
)

print(f"{output.name} 저장 완료: {len(relative_db)}개 응답")
print("처음 3개 응답(dB):", np.round(relative_db[:3], 3))