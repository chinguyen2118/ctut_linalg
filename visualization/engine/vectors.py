"""Vector 2D/3D: u, v, (w), tổ hợp tuyến tính, hình bình hành / hộp."""
from __future__ import annotations

from typing import Any, Dict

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


def render_vectors(params: Dict[str, Any]) -> VizResult:
    # Hỗ trợ 2 hoặc 3 vector; chiều suy từ dữ liệu
    raw_u = params.get("u")
    raw_v = params.get("v")
    raw_w = params.get("w")  # optional (3D)

    u0 = as_vec(raw_u, "Vector u")
    v0 = as_vec(raw_v, "Vector v")
    dim = detect_dim(u0, v0)
    if raw_w is not None and str(raw_w).strip() not in ("", "None"):
        w0 = as_vec(raw_w, "Vector w")
        dim = max(dim, detect_dim(w0))
    else:
        w0 = None
        if dim == 3 and params.get("force_3d"):
            pass

    u = as_vec(raw_u, "Vector u", dim=dim)
    v = as_vec(raw_v, "Vector v", dim=dim)
    w = as_vec(raw_w, "Vector w", dim=dim) if w0 is not None else None

    a = float(params.get("a", 1))
    b = float(params.get("b", 1))
    c = float(params.get("c", 1)) if w is not None else 0.0

    au, bv = a * u, b * v
    comb = au + bv + (c * w if w is not None else 0)

    colors = {"u": "#0b5cad", "v": "#c45c26", "w": "#7b2d8e", "comb": "#13795b"}

    if dim == 2:
        xr, yr = auto_range_2d(u, v, au, bv, comb)
        traces = [
            arrow_trace_2d((0, 0), u, "u", colors["u"]),
            arrow_trace_2d((0, 0), v, "v", colors["v"]),
            arrow_trace_2d((0, 0), au, f"a·u (a={a:g})", "#3d8bfd"),
            arrow_trace_2d((0, 0), bv, f"b·v (b={b:g})", "#e8913a"),
            arrow_trace_2d((0, 0), comb, "a·u+b·v", colors["comb"]),
            {
                "type": "scatter", "mode": "lines",
                "x": [float(au[0]), float(comb[0]), float(bv[0])],
                "y": [float(au[1]), float(comb[1]), float(bv[1])],
                "name": "Hình bình hành",
                "line": {"color": "#8899aa", "width": 1, "dash": "dot"},
                "hoverinfo": "skip",
            },
        ]
        cross = float(u[0] * v[1] - u[1] * v[0])
        measure = abs(cross)
        measure_name = "diện tích hình bình hành |u×v|"
        fig = {"data": traces, "layout": base_layout_2d("Vector 2D – tổ hợp tuyến tính", xr, yr)}
    else:
        span = auto_span_3d(u, v, w if w is not None else np.zeros(3), au, bv, comb)
        traces = [
            arrow_trace_3d((0, 0, 0), u, "u", colors["u"]),
            arrow_trace_3d((0, 0, 0), v, "v", colors["v"]),
        ]
        if w is not None:
            traces.append(arrow_trace_3d((0, 0, 0), w, "w", colors["w"]))
            traces.append(parallelepiped_mesh(u, v, w, "Hộp u,v,w", "rgb(19,121,91)", 0.2))
            vol = float(np.dot(u, np.cross(v, w)))
            measure = abs(vol)
            measure_name = "thể tích |[u,v,w]| = |det|"
        else:
            # chỉ 2 vector trong R^3: hình bình hành
            traces.append(parallelepiped_mesh(u, v, np.zeros(3), "H.bình hành u,v", "rgb(19,121,91)", 0.2))
            measure = float(np.linalg.norm(np.cross(u, v)))
            measure_name = "diện tích |u×v|"
        traces.append(arrow_trace_3d((0, 0, 0), comb, "tổ hợp tuyến tính", colors["comb"]))
        fig = {"data": traces, "layout": base_layout_3d("Vector 3D – tổ hợp tuyến tính", span)}

    facts = {
        "dim": dim,
        "u": u.tolist(), "v": v.tolist(),
        "a": a, "b": b,
        "combination": np.asarray(comb).tolist(),
        "measure": measure,
        "measure_name": measure_name,
    }
    if w is not None:
        facts["w"] = w.tolist()
        facts["c"] = c

    annotations = [
        f"Không gian ℝ^{dim}",
        f"u = {fmt_vec(u)}, v = {fmt_vec(v)}" + (f", w = {fmt_vec(w)}" if w is not None else ""),
        f"Tổ hợp = {fmt_vec(np.asarray(comb))}",
        f"{measure_name} = {measure:g}",
    ]
    hint_vecs = "\n".join(
        " ".join(f"{x:g}" for x in vec)
        for vec in ([u, v] + ([w] if w is not None else []))
    )

    result = VizResult(
        success=True, kind="vector", title=f"Vector và phép toán (ℝ^{dim})",
        plotly_fig=fig, annotations=annotations, geometric_facts=facts, dim=dim,
        solver_hint={"type": "independence", "vectors": hint_vecs},
    )
    result.add_check(
        "Tổ hợp tuyến tính khớp số học",
        nearly_eq(comb[0], (a * u + b * v + (c * w if w is not None else 0))[0]),
    )
    if dim == 2:
        result.add_check(
            "Diện tích = |det[u v]|",
            nearly_eq(measure, abs(np.linalg.det(np.column_stack([u, v])))),
        )
    elif w is not None:
        result.add_check(
            "Thể tích = |det[u v w]|",
            nearly_eq(measure, abs(np.linalg.det(np.column_stack([u, v, w])))),
        )
    return result
