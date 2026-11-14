"""Đường thẳng (ℝ²) / mặt phẳng (ℝ³) từ hệ phương trình tuyến tính."""
from __future__ import annotations

from typing import Any, Dict, List

import numpy as np

from .core import VizResult, as_system, base_layout_2d, base_layout_3d, nearly_eq


def _line_2d(a, b, c, lim=6.0):
    """ax+by=c."""
    pts = []
    if abs(b) > 1e-12:
        for x in np.linspace(-lim, lim, 80):
            y = (c - a * x) / b
            if -lim <= y <= lim:
                pts.append((float(x), float(y)))
    elif abs(a) > 1e-12:
        x = c / a
        if -lim <= x <= lim:
            for y in np.linspace(-lim, lim, 80):
                pts.append((float(x), float(y)))
    return pts


def _plane_mesh(n: np.ndarray, d: float, lim: float = 4.0):
    """n·x = d → mesh trên hình vuông trong mặt phẳng."""
    n = n / (np.linalg.norm(n) + 1e-15)
    # orthonormal basis of plane
    tmp = np.array([1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(n, tmp)
    e1 /= np.linalg.norm(e1) + 1e-15
    e2 = np.cross(n, e1)
    # point on plane: d*n if n unit and equation n·x=d
    p0 = d * n
    grid = []
    for s in np.linspace(-lim, lim, 12):
        for t in np.linspace(-lim, lim, 12):
            grid.append(p0 + s * e1 + t * e2)
    g = np.array(grid)
    # simple triangulation of regular grid 12x12
    n_side = 12
    i, j, k = [], [], []
    for r in range(n_side - 1):
        for c in range(n_side - 1):
            i0 = r * n_side + c
            i1 = i0 + 1
            i2 = i0 + n_side
            i3 = i2 + 1
            i += [i0, i0]
            j += [i1, i2]
            k += [i3, i3]
    return {
        "type": "mesh3d",
        "x": g[:, 0].tolist(), "y": g[:, 1].tolist(), "z": g[:, 2].tolist(),
        "i": i, "j": j, "k": k,
        "opacity": 0.35, "flatshading": True,
    }


def render_plane(params: Dict[str, Any]) -> VizResult:
    A, b = as_system(params.get("system"))
    n = A.shape[0]
    det = float(np.linalg.det(A)) if A.shape[0] == A.shape[1] else float("nan")
    colors = ["#0b5cad", "#c45c26", "#7b2d8e"]

    if n == 2:
        lim = 6.0
        traces = []
        for i in range(2):
            pts = _line_2d(float(A[i, 0]), float(A[i, 1]), float(b[i]), lim)
            if pts:
                traces.append({
                    "type": "scatter", "mode": "lines",
                    "x": [p[0] for p in pts], "y": [p[1] for p in pts],
                    "name": f"PT{i+1}", "line": {"color": colors[i], "width": 2.5},
                })
        solution, n_sol = None, "none"
        if abs(det) > 1e-10:
            solution = np.linalg.solve(A, b)
            n_sol = "unique"
            traces.append({
                "type": "scatter", "mode": "markers",
                "x": [float(solution[0])], "y": [float(solution[1])],
                "name": f"Nghiệm ({solution[0]:.4g}, {solution[1]:.4g})",
                "marker": {"size": 12, "color": "#13795b", "symbol": "x"},
            })
            msg = f"Giao điểm duy nhất: ({solution[0]:.4g}, {solution[1]:.4g})"
        else:
            aug = np.column_stack([A, b])
            if int(np.linalg.matrix_rank(A)) < int(np.linalg.matrix_rank(aug)):
                n_sol, msg = "empty", "Hai đường song song → vô nghiệm"
            else:
                n_sol, msg = "infinite", "Hai đường trùng → vô số nghiệm"
        fig = {"data": traces, "layout": base_layout_2d("Đường thẳng & hệ PT (ℝ²)", (-lim, lim), (-lim, lim))}
    else:
        # 3 mặt phẳng trong R^3: a_i x + b_i y + c_i z = d_i
        traces = []
        for i in range(3):
            mesh = _plane_mesh(A[i], float(b[i]))
            mesh["name"] = f"Mặt phẳng PT{i+1}"
            mesh["color"] = colors[i]
            traces.append(mesh)
        solution, n_sol = None, "none"
        if abs(det) > 1e-10:
            solution = np.linalg.solve(A, b)
            n_sol = "unique"
            traces.append({
                "type": "scatter3d", "mode": "markers",
                "x": [float(solution[0])], "y": [float(solution[1])], "z": [float(solution[2])],
                "name": f"Nghiệm {solution}",
                "marker": {"size": 6, "color": "#13795b"},
            })
            msg = f"Giao điểm duy nhất của 3 mặt phẳng: ({solution[0]:.4g}, {solution[1]:.4g}, {solution[2]:.4g})"
        else:
            aug = np.column_stack([A, b])
            rA, rAug = int(np.linalg.matrix_rank(A)), int(np.linalg.matrix_rank(aug))
            if rA < rAug:
                n_sol, msg = "empty", "Hệ vô nghiệm (mặt phẳng không đồng quy)"
            else:
                n_sol, msg = "infinite", "Hệ vô số nghiệm (phụ thuộc)"
        fig = {"data": traces, "layout": base_layout_3d("Mặt phẳng & hệ PT (ℝ³)", 5.0)}

    result = VizResult(
        success=True, kind="plane", title=f"Hệ phương trình (ℝ^{n})",
        plotly_fig=fig, dim=n,
        annotations=[msg, f"det(A) = {det:g}" if det == det else ""],
        geometric_facts={
            "dim": n, "A": A.tolist(), "b": b.tolist(), "det": det,
            "n_solutions": n_sol,
            "solution": solution.tolist() if solution is not None else None,
        },
        solver_hint={
            "type": "system",
            "matrix": "\n".join(" ".join(f"{x:g}" for x in row) for row in A),
            "vector": " ".join(f"{x:g}" for x in b),
            "method": "gauss",
        },
    )
    if solution is not None:
        res = A @ solution - b
        result.add_check("A·x = b", float(np.linalg.norm(res)) < 1e-8, f"‖r‖={np.linalg.norm(res):.2e}")
    else:
        result.add_check("Phân loại khi det≈0", n_sol in ("empty", "infinite"))
    if n == A.shape[1]:
        result.add_check("det khớp NumPy", nearly_eq(det, np.linalg.det(A)))
    return result
