"""Span và độc lập tuyến tính trong ℝ² hoặc ℝ³."""
from __future__ import annotations

from typing import Any, Dict, List

import numpy as np

from .core import (
    VizResult,
    arrow_trace_2d,
    arrow_trace_3d,
    auto_range_2d,
    auto_span_3d,
    as_vec,
    base_layout_2d,
    base_layout_3d,
    detect_dim,
    fmt_vec,
    nearly_eq,
    parallelepiped_mesh,
    polygon_trace_2d,
)


def render_span(params: Dict[str, Any]) -> VizResult:
    raw_u, raw_v, raw_w = params.get("u"), params.get("v"), params.get("w")
    u0, v0 = as_vec(raw_u, "u"), as_vec(raw_v, "v")
    has_w = raw_w is not None and str(raw_w).strip() not in ("", "None")
    dim = detect_dim(u0, v0, as_vec(raw_w, "w") if has_w else u0)
    u, v = as_vec(raw_u, "u", dim), as_vec(raw_v, "v", dim)
    w = as_vec(raw_w, "w", dim) if has_w else None

    cols: List[np.ndarray] = [u, v] + ([w] if w is not None else [])
    M = np.column_stack(cols)
    rank = int(np.linalg.matrix_rank(M, tol=1e-10))
    independent = rank == len(cols)

    colors = ["#0b5cad", "#c45c26", "#7b2d8e"]

    if dim == 2:
        xr, yr = auto_range_2d(*cols, u + v)
        traces = [arrow_trace_2d((0, 0), cols[i], f"v{i+1}", colors[i]) for i in range(len(cols))]
        if independent and len(cols) == 2:
            traces.append(polygon_trace_2d([(0, 0), u, u + v, v], "Ô cơ sở Span", "rgb(19,121,91)", 0.2))
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if i == 0 and j == 0:
                        continue
                    p = i * u + j * v
                    traces.append({
                        "type": "scatter", "mode": "markers",
                        "x": [float(p[0])], "y": [float(p[1])],
                        "marker": {"size": 5, "color": "#88a"}, "showlegend": False,
                        "hovertemplate": f"{i}u+{j}v<extra></extra>",
                    })
        elif not independent:
            direction = u if np.linalg.norm(u) > 1e-12 else v
            if np.linalg.norm(direction) > 1e-12:
                t = np.linspace(-3, 3, 50)
                line = np.outer(t, direction / np.linalg.norm(direction) * max(np.linalg.norm(u), np.linalg.norm(v), 1))
                traces.append({
                    "type": "scatter", "mode": "lines",
                    "x": line[:, 0].tolist(), "y": line[:, 1].tolist(),
                    "name": "Span (đường thẳng)", "line": {"color": "#b42318", "width": 2, "dash": "dash"},
                })
        fig = {"data": traces, "layout": base_layout_2d("Span & độc lập tuyến tính (ℝ²)", xr, yr)}
    else:
        span = auto_span_3d(*cols)
        traces = [arrow_trace_3d((0, 0, 0), cols[i], f"v{i+1}", colors[i]) for i in range(len(cols))]
        if independent and len(cols) == 3:
            traces.append(parallelepiped_mesh(u, v, w, "Ô cơ sở Span{u,v,w}", "rgb(19,121,91)", 0.22))
        elif independent and len(cols) == 2:
            # mặt phẳng: vẽ lưới trên span
            for i in range(-2, 3):
                for j in range(-2, 3):
                    p = i * u + j * v
                    traces.append({
                        "type": "scatter3d", "mode": "markers",
                        "x": [float(p[0])], "y": [float(p[1])], "z": [float(p[2])],
                        "marker": {"size": 3, "color": "#88a"}, "showlegend": False,
                    })
            traces.append({
                "type": "mesh3d",
                "x": [0, float(u[0]), float((u+v)[0]), float(v[0])],
                "y": [0, float(u[1]), float((u+v)[1]), float(v[1])],
                "z": [0, float(u[2]), float((u+v)[2]), float(v[2])],
                "i": [0, 0], "j": [1, 2], "k": [2, 3],
                "color": "rgb(19,121,91)", "opacity": 0.25, "name": "Span (mặt phẳng)",
            })
        fig = {"data": traces, "layout": base_layout_3d("Span & độc lập tuyến tính (ℝ³)", span)}

    status = (
        f"Các vector **độc lập tuyến tính** (rank={rank}) → dim Span = {rank}"
        if independent else
        f"Các vector **phụ thuộc tuyến tính** (rank={rank} < {len(cols)}) → dim Span = {rank}"
    )
    result = VizResult(
        success=True, kind="span", title=f"Không gian sinh (ℝ^{dim})",
        plotly_fig=fig, dim=dim,
        annotations=[status, f"rank = {rank}, số vector = {len(cols)}"],
        geometric_facts={
            "dim": dim, "rank": rank, "independent": independent,
            "vectors": [c.tolist() for c in cols], "span_dim": rank,
        },
        solver_hint={
            "type": "independence",
            "vectors": "\n".join(" ".join(f"{x:g}" for x in c) for c in cols),
        },
    )
    result.add_check("rank khớp NumPy", rank == int(np.linalg.matrix_rank(M)))
    result.add_check("độc lập ⇔ rank = số vector", independent == (rank == len(cols)))
    return result
