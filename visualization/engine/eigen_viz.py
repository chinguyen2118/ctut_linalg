"""Trị riêng / vector riêng 2×2 hoặc 3×3."""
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
)


def render_eigen(params: Dict[str, Any]) -> VizResult:
    A = as_mat(params.get("A"), "Ma trận A", square=True)
    n = A.shape[0]
    vals, vecs = np.linalg.eig(A)

    real_pairs: List[tuple] = []
    for i in range(n):
        lam, v = vals[i], vecs[:, i]
        if abs(lam.imag) < 1e-8 and np.max(np.abs(v.imag)) < 1e-8:
            lam_r = float(lam.real)
            v_r = np.real(v)
            norm = np.linalg.norm(v_r)
            if norm > 1e-12:
                v_r = v_r / norm
            real_pairs.append((lam_r, v_r))

    colors = ["#0b5cad", "#c45c26", "#7b2d8e"]
    traces = []
    pts: List = []

    if n == 2:
        for idx, (lam, v) in enumerate(real_pairs):
            Av = A @ v
            pts.extend([v, Av, -v])
            traces.append(arrow_trace_2d((0, 0), v, f"v{idx+1}", colors[idx]))
            traces.append(arrow_trace_2d((0, 0), Av, f"A·v{idx+1}", colors[idx]))
            t = np.linspace(-3, 3, 40)
            line = np.outer(t, v)
            traces.append({
                "type": "scatter", "mode": "lines",
                "x": line[:, 0].tolist(), "y": line[:, 1].tolist(),
                "name": f"Phương λ={lam:.4g}",
                "line": {"color": colors[idx], "width": 1, "dash": "dot"},
            })
        theta = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        circle = np.stack([np.cos(theta), np.sin(theta)], axis=1)
        image = (A @ circle.T).T
        traces += [
            {"type": "scatter", "mode": "lines",
             "x": circle[:, 0].tolist() + [circle[0, 0]],
             "y": circle[:, 1].tolist() + [circle[0, 1]],
             "name": "Đường tròn đơn vị", "line": {"color": "#8899aa", "width": 1}},
            {"type": "scatter", "mode": "lines",
             "x": image[:, 0].tolist() + [image[0, 0]],
             "y": image[:, 1].tolist() + [image[0, 1]],
             "name": "Ảnh A·(đường tròn)", "line": {"color": "#13795b", "width": 2}},
        ]
        pts.extend(list(image))
        xr, yr = auto_range_2d(*pts) if pts else ((-4, 4), (-4, 4))
        fig = {"data": traces, "layout": base_layout_2d("Trị riêng (ℝ²)", xr, yr)}
    else:
        for idx, (lam, v) in enumerate(real_pairs):
            Av = A @ v
            pts.extend([v, Av])
            traces.append(arrow_trace_3d((0, 0, 0), v, f"v{idx+1}", colors[idx % 3]))
            traces.append(arrow_trace_3d((0, 0, 0), Av, f"A·v{idx+1}", colors[idx % 3]))
            t = np.linspace(-2.5, 2.5, 30)
            line = np.outer(t, v)
            traces.append({
                "type": "scatter3d", "mode": "lines",
                "x": line[:, 0].tolist(), "y": line[:, 1].tolist(), "z": line[:, 2].tolist(),
                "name": f"Phương λ={lam:.4g}",
                "line": {"color": colors[idx % 3], "width": 3, "dash": "dot"},
            })
        # sphere sample → image
        phi = np.linspace(0, np.pi, 16)
        th = np.linspace(0, 2 * np.pi, 24)
        xs, ys, zs = [], [], []
        ixs, iys, izs = [], [], []
        for p in phi:
            for t in th:
                vec = np.array([np.sin(p) * np.cos(t), np.sin(p) * np.sin(t), np.cos(p)])
                iv = A @ vec
                xs.append(float(vec[0])); ys.append(float(vec[1])); zs.append(float(vec[2]))
                ixs.append(float(iv[0])); iys.append(float(iv[1])); izs.append(float(iv[2]))
                pts.append(iv)
        traces.append({
            "type": "scatter3d", "mode": "markers",
            "x": xs, "y": ys, "z": zs,
            "name": "Mặt cầu đơn vị (mẫu)",
            "marker": {"size": 2, "color": "#8899aa", "opacity": 0.5},
        })
        traces.append({
            "type": "scatter3d", "mode": "markers",
            "x": ixs, "y": iys, "z": izs,
            "name": "Ảnh A·(mặt cầu)",
            "marker": {"size": 2, "color": "#13795b"},
        })
        span = auto_span_3d(*pts) if pts else 4.0
        fig = {"data": traces, "layout": base_layout_3d("Trị riêng (ℝ³)", span)}

    annotations = [f"A ({n}×{n})"]
    for i, (lam, v) in enumerate(real_pairs):
        annotations.append(f"λ{i+1}={lam:.6g}, v{i+1}≈({', '.join(f'{x:.4g}' for x in v)})")
    if not real_pairs:
        annotations.append("Không có trị riêng thực (trên ℝ).")

    result = VizResult(
        success=True, kind="eigen", title=f"Trị riêng / vector riêng (ℝ^{n})",
        plotly_fig=fig, dim=n, annotations=annotations,
        geometric_facts={
            "dim": n, "A": A.tolist(),
            "eigenvalues": [
                {"re": float(v.real), "im": float(v.imag)} if abs(v.imag) > 1e-8 else float(v.real)
                for v in vals
            ],
            "real_eigenpairs": [{"lambda": lam, "v": v.tolist()} for lam, v in real_pairs],
            "n_real": len(real_pairs),
        },
        solver_hint={"type": "eigen", "matrix": mat_to_text(A)},
    )
    for i, (lam, v) in enumerate(real_pairs):
        Av = A @ v
        result.add_check(
            f"A·v{i+1} = λ{i+1}·v{i+1}",
            np.allclose(Av, lam * v, atol=1e-6),
            f"‖A·v−λv‖={np.linalg.norm(Av - lam * v):.2e}",
        )
    result.add_check(
        "trace(A) ≈ tổng trị riêng",
        nearly_eq(np.trace(A), sum(np.real(vals)), tol=1e-6),
    )
    return result
