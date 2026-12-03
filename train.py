"""Train on DirPat's 1.5 m, 2 kHz C414 supercardioid measurements."""
from pathlib import Path

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline

from geometry import direction_vectors

ROOT = Path(__file__).resolve().parent


def train():
    positions = np.loadtxt(ROOT / "measurement_positions.csv", delimiter=",", skiprows=1)
    levels = np.loadtxt(ROOT / "c414_levels_2khz.csv", delimiter=",", skiprows=1)
    if positions.shape != (480, 4) or levels.shape != (480, 2):
        raise ValueError("DirPat 원본에서 추출한 480행 CSV 두 개가 필요합니다.")
    for table in (positions, levels):
        if not np.array_equal(table[:, 0], np.arange(480)):
            raise ValueError("측정 행 순서가 변경되었습니다.")

    # DirPat stores directions in azimuth-major order and IRs in polar-angle-major order.
    grid = positions[:, 1:].reshape(30, 16, 3)
    azimuth, polar_angle, _ = grid.transpose(1, 0, 2).reshape(480, 3).T
    x = direction_vectors(azimuth, 90 - polar_angle)
    y = levels[:, 1]
    # Every fifth azimuth, at all 16 elevations, is held out before model selection.
    test = np.isin(azimuth, np.unique(azimuth)[2::5])
    groups = azimuth[~test]
    candidates = [
        ("다항 회귀", make_pipeline(PolynomialFeatures(include_bias=False), Ridge()),
         {"polynomialfeatures__degree": [2, 4, 6], "ridge__alpha": [0.001, 0.1]}),
        ("커널 릿지 회귀", KernelRidge(kernel="rbf"),
         {"gamma": [1, 3, 8], "alpha": [0.0001, 0.01]}),
    ]
    results = []
    for name, estimator, params in candidates:
        search = GridSearchCV(estimator, params, cv=GroupKFold(5), scoring="neg_mean_absolute_error")
        search.fit(x[~test], y[~test], groups=groups)
        print(f"{name}: 검증 MAE {-search.best_score_:.3f} dB, {search.best_params_}")
        results.append((search.best_score_, name, search.best_estimator_))
    _, name, model = max(results, key=lambda result: result[0])
    predicted = model.predict(x[test])
    print(f"{name} | 시험 {test.sum()}행 | R² {r2_score(y[test], predicted):.4f} | "
          f"MAE {mean_absolute_error(y[test], predicted):.3f} dB")
    joblib.dump(clone(model).fit(x, y), ROOT / "c414.joblib")


if __name__ == "__main__":
    train()
