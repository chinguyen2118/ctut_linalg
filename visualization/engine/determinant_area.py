"""Định thức: diện tích (2×2) hoặc thể tích (3×3) hình bình hành / hộp."""
from __future__ import annotations

from typing import Any, Dict

import numpy as np

from .core import (
    VizResult,
    arrow_trace_2d,
    arrow_trace_3d,
    auto_range_2d,
    auto_span_3d,
    as_mat,
    base_layout_2d,
    base_layout_3d,
    mat_to_text,
    nearly_eq,
    parallelepiped_mesh,
    polygon_trace_2d,
)


def render_determinant_area(params: Dict[str, Any]) -> VizResult:
    A = as_mat(params.get("A"), "Ma trận A", square=True)
    n = A.shape[0]
    det = float(np.linalg.det(A))
    measure = abs(det)
    colors = ["#0b5cad", "#c45c26", "#7b2d8e"]
    cols = [A[:, i] for i in range(n)]

    if n == 2:
        c1, c2 = cols
        para = [(0, 0), c1, c1 + c2, c2]
        xr, yr = auto_range_2d(c1, c2, c1 + c2)
        fill = "rgb(19,121,91)" if det >= 0 else "rgb(180,35,24)"
        traces = [
            polygon_trace_2d(para, f"H.bình hành (S={measure:g})", fill, 0.3),
            arrow_trace_2d((0, 0), c1, "Cột 1", colors[0]),
            arrow_trace_2d((0, 0), c2, "Cột 2", colors[1]),
            polygon_trace_2d([(0, 0), (1, 0), (1, 1), (0, 1)], "Vuông đơn vị (S=1)", "rgb(100,120,140)", 0.1),
        ]
        fig = {"data": traces, "layout": base_layout_2d("Định thức = diện tích (2×2)", xr, yr)}
        measure_name = "diện tích"
    else:
        span = auto_span_3d(*cols, cols[0] + cols[1] + cols[2])
        fill = "rgb(19,121,91)" if det >= 0 else "rgb(180,35,24)"
        traces = [
            parallelepiped_mesh(cols[0], cols[1], cols[2], f"Hộp (V={measure:g})", fill, 0.3),
            parallelepiped_mesh(np.array([1.,0,0]), np.array([0.,1,0]), np.array([0.,0,1]),
                               "Khối đơn vị (V=1)", "rgb(100,120,140)", 0.08),
        ]
        for i, c in enumerate(cols):
            traces.append(arrow_trace_3d((0, 0, 0), c, f"Cột {i+1}", colors[i]))
        fig = {"data": traces, "layout": base_layout_3d("Định thức = thể tích (3×3)", span)}
        measure_name = "thể tích"

    orient = "dương (giữ hướng)" if det > 0 else ("âm (đảo hướng)" if det < 0 else "0 – suy biến")
    result = VizResult(
        success=True, kind="matrix", title=f"Định thức – {measure_name} ({n}×{n})",
        plotly_fig=fig, dim=n,
        annotations=[
            f"det(A) = {det:g} → {measure_name} = {measure:g}",
            f"Dấu: {orient}",
            f"Các cột của A tạo thành {'cạnh hình bình hành' if n == 2 else 'cạnh hình hộp'}.",
        ],
        geometric_facts={
            "dim": n, "A": A.tolist(), "det": det,
            "measure": measure, "measure_name": measure_name, "orientation": orient,
            "columns": [c.tolist() for c in cols],
        },
        solver_hint={"type": "determinant", "matrix": mat_to_text(A)},
    )
    result.add_check(f"|det| = {measure_name}", nearly_eq(measure, abs(np.linalg.det(A))))
    result.add_check("det khớp NumPy", nearly_eq(det, np.linalg.det(A)))
    result.add_check("det=0 ⇔ suy biến", (abs(det) < 1e-10) == (np.linalg.matrix_rank(A) < n))
    return result
