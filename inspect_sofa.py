from pathlib import Path

import h5py


# 맥의 다운로드 폴더에 있는 원본 측정 파일
file_path = Path.home() / "Downloads" / "AKG_c480_c414_CUBE.sofa"

with h5py.File(file_path, "r") as sofa:
    responses = sofa["Data.IR"]
    positions = sofa["SourcePosition"]
    coordinates = positions[:]
    sample_rate = sofa["Data.SamplingRate"][0]

    print("응답 배열 크기 (측정 방향, 마이크 설정, 샘플):", responses.shape)
    print(f"샘플링 주파수: {sample_rate:.0f} Hz")
    print("마이크 설정:", sofa.attrs.get("Comment"))
    print("좌표계:", positions.attrs.get("Type"))
    print("파일에 적힌 좌표 단위:", positions.attrs.get("Units"))

    print("\n처음 5개 측정 위치:")
    print(coordinates[:5])

    print("\n좌표별 최솟값:", coordinates.min(axis=0))
    print("좌표별 최댓값:", coordinates.max(axis=0))