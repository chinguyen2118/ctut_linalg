"""Phép biến đổi tuyến tính T(x)=Ax trên ℝ² hoặc ℝ³."""
from __future__ import annotations

from typing import Any, Dict, List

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


def render_linear_map(params: Dict[str, Any]) -> VizResult:
    A = as_mat(params.get("A"), "Ma trận A", square=True)
    n = A.shape[0]
    show_grid = bool(params.get("show_grid", True))

    eye = np.eye(n)
    cols = [A @ eye[:, i] for i in range(n)]
    det = float(np.linalg.det(A))

    if n == 2:
        e1, e2 = eye[:, 0], eye[:, 1]
        Ae1, Ae2 = cols[0], cols[1]
        square = [(0, 0), e1, e1 + e2, e2]
        image = [(0, 0), Ae1, Ae1 + Ae2, Ae2]
        pts: List = [e1, e2, Ae1, Ae2, Ae1 + Ae2]
        if show_grid:
            for i in range(-2, 3):
                for j in range(-2, 3):
                    pts.append(A @ np.array([float(i), float(j)]))
        xr, yr = auto_range_2d(*pts)
        traces = [
            polygon_trace_2d(square, "Hình vuông đơn vị", "rgb(11,92,173)", 0.15),
            polygon_trace_2d(image, "Ảnh T(hình vuông)", "rgb(19,121,91)", 0.25),
            arrow_trace_2d((0, 0), e1, "e₁", "#88a"),
            arrow_trace_2d((0, 0), e2, "e₂", "#88a"),
            arrow_trace_2d((0, 0), Ae1, "T(e₁)=cột 1", "#0b5cad"),
            arrow_trace_2d((0, 0), Ae2, "T(e₂)=cột 2", "#c45c26"),
        ]
        if show_grid:
            for i in range(-3, 4):
                xs, ys = [], []
                for t in np.linspace(-3, 3, 30):
                    p = A @ np.array([t, float(i)])
                    xs.append(float(p[0])); ys.append(float(p[1]))
                traces.append({"type": "scatter", "mode": "lines", "x": xs, "y": ys,
                               "line": {"color": "rgba(100,120,140,0.3)", "width": 1},
                               "showlegend": False, "hoverinfo": "skip"})
                xs, ys = [], []
                for t in np.linspace(-3, 3, 30):
                    p = A @ np.array([float(i), t])
                    xs.append(float(p[0])); ys.append(float(p[1]))
                traces.append({"type": "scatter", "mode": "lines", "x": xs, "y": ys,
                               "line": {"color": "rgba(100,120,140,0.3)", "width": 1},
                               "showlegend": False, "hoverinfo": "skip"})
        fig = {"data": traces, "layout": base_layout_2d("Biến đổi tuyến tính ℝ²", xr, yr)}
        scale_note = f"|det A| = {abs(det):g} = hệ số co giãn diện tích"
    else:
        # 3D: unit cube → parallelepiped
        e = [eye[:, i] for i in range(3)]
        Ae = cols
        span = auto_span_3d(*e, *Ae, Ae[0] + Ae[1] + Ae[2])
        traces = [
            parallelepiped_mesh(e[0], e[1], e[2], "Khối lập phương đơn vị", "rgb(11,92,173)", 0.12),
            parallelepiped_mesh(Ae[0], Ae[1], Ae[2], "Ảnh T(khối)", "rgb(19,121,91)", 0.28),
        ]
        colors = ["#0b5cad", "#c45c26", "#7b2d8e"]
        for i in range(3):
            traces.append(arrow_trace_3d((0, 0, 0), e[i], f"e{i+1}", "#88a"))
            traces.append(arrow_trace_3d((0, 0, 0), Ae[i], f"T(e{i+1})=cột {i+1}", colors[i]))
        fig = {"data": traces, "layout": base_layout_3d("Biến đổi tuyến tính ℝ³", span)}
        scale_note = f"|det A| = {abs(det):g} = hệ số co giãn thể tích"

    result = VizResult(
        success=True, kind="linear_map", title=f"Phép biến đổi tuyến tính (ℝ^{n})",
        plotly_fig=fig, dim=n,
        annotations=[
            f"A ({n}×{n})",
            scale_note,
            "Các cột của A là ảnh của các vector cơ sở chuẩn.",
        ],
        geometric_facts={
            "dim": n, "A": A.tolist(), "det": det,
            "T_basis": [c.tolist() for c in cols],
            "area_or_volume_scale": abs(det),
        },
        solver_hint={"type": "determinant", "matrix": mat_to_text(A)},
    )
    for i in range(n):
        result.add_check(
            f"T(e{i+1}) = cột {i+1} của A",
            np.allclose(cols[i], A[:, i]),
        )
    result.add_check("|det| khớp thể tích/diện tích ảnh", nearly_eq(abs(det), abs(np.linalg.det(A))))
    return result
