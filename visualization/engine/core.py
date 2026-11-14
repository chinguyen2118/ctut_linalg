"""Cấu trúc dữ liệu chung cho Module 2 – Trực quan hóa (2D và 3D).

Engine KHÔNG phụ thuộc Django. Hỗ trợ vector/ma trận kích thước 2 hoặc 3
(hình học trực quan có ý nghĩa sư phạm). Đầu ra: Plotly JSON + geometric_facts.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np

MAX_VIZ_DIM = 3  # trực quan hình học: 2D hoặc 3D



def json_safe(obj: Any) -> Any:
    """Chuyển NumPy / complex / bool_ sang kiểu JSON thuần (tránh lỗi JsonResponse)."""
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, complex):
        if abs(obj.imag) < 1e-12:
            return float(obj.real)
        return {"re": float(obj.real), "im": float(obj.imag)}
    # NumPy scalar types
    if isinstance(obj, np.generic):
        if isinstance(obj, np.complexfloating):
            c = complex(obj)
            if abs(c.imag) < 1e-12:
                return float(c.real)
            return {"re": float(c.real), "im": float(c.imag)}
        if isinstance(obj, np.bool_):
            return bool(obj)
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            val = float(obj)
            if val != val:  # NaN
                return None
            return val
        return obj.item()
    if isinstance(obj, np.ndarray):
        return json_safe(obj.tolist())
    if isinstance(obj, dict):
        return {str(k): json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]
    # dataclass Check etc. already handled via asdict
    return obj


class VizInputError(ValueError):
    """Tham số không hợp lệ – thông điệp hiển thị cho sinh viên."""


@dataclass
class Check:
    name: str
    passed: bool
    detail: str = ""


@dataclass
class VizResult:
    success: bool
    kind: str
    title: str
    plotly_fig: Dict[str, Any] = field(default_factory=dict)
    annotations: List[str] = field(default_factory=list)
    geometric_facts: Dict[str, Any] = field(default_factory=dict)
    checks: List[Check] = field(default_factory=list)
    error_message: str = ""
    dim: int = 2
    solver_hint: Optional[Dict[str, Any]] = None

    @property
    def verified(self) -> bool:
        return bool(self.checks) and all(c.passed for c in self.checks)

    def add_check(self, name: str, passed: bool, detail: str = "") -> None:
        self.checks.append(Check(name, bool(passed), str(detail) if detail is not None else ""))

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["verified"] = bool(self.verified)
        return json_safe(d)


# ---------------------------------------------------------------------------
# Parse helpers (tái sử dụng parser Module 1 khi đầu vào là chuỗi)
# ---------------------------------------------------------------------------

def _from_string_vector(text: str, name: str) -> np.ndarray:
    from solver.engine.parsing import parse_vector
    v = parse_vector(text, name)
    return np.array([float(v[i]) for i in range(v.rows)], dtype=float)


def _from_string_matrix(text: str, name: str, max_dim: int = MAX_VIZ_DIM) -> np.ndarray:
    from solver.engine.parsing import parse_matrix
    M = parse_matrix(text, name, max_dim=max_dim)
    return np.array(M.tolist(), dtype=float)


def as_vec(data, name: str = "Vector", dim: Optional[int] = None) -> np.ndarray:
    """Chuẩn hóa vector 2D hoặc 3D. Nếu dim cho trước thì pad/cắt cho khớp."""
    if data is None:
        raise VizInputError(f"{name}: chưa có dữ liệu.")
    if isinstance(data, str):
        arr = _from_string_vector(data, name)
    else:
        arr = np.array(data, dtype=float).reshape(-1)
    if arr.size < 2:
        raise VizInputError(f"{name}: cần ít nhất 2 thành phần.")
    if arr.size > MAX_VIZ_DIM:
        raise VizInputError(
            f"{name}: trực quan hóa hỗ trợ tối đa {MAX_VIZ_DIM} chiều (nhận được {arr.size})."
        )
    if dim is not None:
        if arr.size > dim:
            arr = arr[:dim]
        elif arr.size < dim:
            arr = np.pad(arr, (0, dim - arr.size))
    return arr


def as_mat(data, name: str = "Ma trận A", square: bool = True) -> np.ndarray:
    """Chuẩn hóa ma trận vuông 2×2 hoặc 3×3 (hoặc chữ nhật nhỏ cho hệ)."""
    if data is None:
        raise VizInputError(f"{name}: chưa có dữ liệu.")
    if isinstance(data, str):
        arr = _from_string_matrix(data, name)
    else:
        arr = np.array(data, dtype=float)
        if arr.ndim == 1:
            raise VizInputError(f"{name}: cần ma trận 2 chiều.")
    if arr.ndim != 2:
        raise VizInputError(f"{name}: cần ma trận 2 chiều, nhận shape {arr.shape}.")
    r, c = arr.shape
    if max(r, c) > MAX_VIZ_DIM + (0 if square else 1):
        raise VizInputError(
            f"{name}: kích thước {r}×{c} vượt giới hạn trực quan (tối đa {MAX_VIZ_DIM}×{MAX_VIZ_DIM})."
        )
    if square and r != c:
        raise VizInputError(f"{name}: cần ma trận vuông, nhận được {r}×{c}.")
    if square and r not in (2, 3):
        raise VizInputError(f"{name}: chỉ hỗ trợ ma trận 2×2 hoặc 3×3 cho trực quan hóa.")
    return arr


def as_system(data) -> Tuple[np.ndarray, np.ndarray]:
    """Ma trận mở rộng [A|b]: 2×3 hoặc 3×4 → (A, b)."""
    if data is None:
        raise VizInputError("Hệ phương trình: chưa có dữ liệu.")
    if isinstance(data, str):
        arr = _from_string_matrix(data, "Ma trận mở rộng [A|b]", max_dim=4)
    else:
        arr = np.array(data, dtype=float)
    if arr.ndim != 2 or arr.shape[1] != arr.shape[0] + 1:
        raise VizInputError(
            f"Cần ma trận mở rộng n×(n+1) với n=2 hoặc 3 (ví dụ 2×3 hoặc 3×4), nhận {arr.shape}."
        )
    n = arr.shape[0]
    if n not in (2, 3):
        raise VizInputError(f"Hệ trực quan hóa hỗ trợ n=2 hoặc 3 ẩn, nhận n={n}.")
    return arr[:, :n], arr[:, n]


def detect_dim(*arrays: np.ndarray) -> int:
    """Suy ra số chiều chung (2 hoặc 3)."""
    dims = [a.shape[0] if a.ndim == 1 else a.shape[0] for a in arrays if a is not None]
    if not dims:
        return 2
    d = max(dims)
    if d not in (2, 3):
        raise VizInputError(f"Chỉ hỗ trợ không gian 2D hoặc 3D (nhận dim={d}).")
    return d


def nearly_eq(a, b, tol: float = 1e-8) -> bool:
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(a)), abs(float(b)))


def fmt_vec(v: np.ndarray) -> str:
    return "(" + ", ".join(f"{x:g}" for x in v) + ")"


def mat_to_text(A: np.ndarray) -> str:
    return "\n".join(" ".join(f"{x:g}" for x in row) for row in A)


# ---------------------------------------------------------------------------
# Plotly helpers – 2D
# ---------------------------------------------------------------------------

def base_layout_2d(title: str, xrange=(-5, 5), yrange=(-5, 5)) -> Dict[str, Any]:
    return {
        "title": {"text": title, "x": 0.5},
        "xaxis": {"title": "x", "range": list(xrange), "zeroline": True, "scaleanchor": "y", "scaleratio": 1},
        "yaxis": {"title": "y", "range": list(yrange), "zeroline": True},
        "showlegend": True,
        "margin": {"l": 50, "r": 20, "t": 50, "b": 50},
        "plot_bgcolor": "#fafbfc",
        "paper_bgcolor": "#ffffff",
    }


def arrow_trace_2d(origin, vec, name: str, color: str) -> Dict[str, Any]:
    o = np.asarray(origin, dtype=float)[:2]
    v = np.asarray(vec, dtype=float)[:2]
    tip = o + v
    return {
        "type": "scatter",
        "mode": "lines+markers",
        "x": [float(o[0]), float(tip[0])],
        "y": [float(o[1]), float(tip[1])],
        "name": name,
        "line": {"color": color, "width": 3},
        "marker": {"size": [0, 10], "color": color},
        "hovertemplate": f"{name}: (%{{x:.3g}}, %{{y:.3g}})<extra></extra>",
    }


def polygon_trace_2d(points, name: str, color: str, opacity: float = 0.25) -> Dict[str, Any]:
    xs = [float(p[0]) for p in points] + [float(points[0][0])]
    ys = [float(p[1]) for p in points] + [float(points[0][1])]
    fill = color if not color.startswith("rgb(") else color.replace("rgb(", "rgba(").replace(")", f", {opacity})")
    return {
        "type": "scatter",
        "mode": "lines",
        "x": xs,
        "y": ys,
        "name": name,
        "fill": "toself",
        "fillcolor": fill,
        "line": {"color": color, "width": 1.5},
        "hoverinfo": "name",
    }


# ---------------------------------------------------------------------------
# Plotly helpers – 3D
# ---------------------------------------------------------------------------

def base_layout_3d(title: str, span: float = 5.0) -> Dict[str, Any]:
    rng = [-span, span]
    axis = {"range": rng, "zeroline": True, "showbackground": True, "backgroundcolor": "#f7f9fc"}
    return {
        "title": {"text": title, "x": 0.5},
        "scene": {
            "xaxis": {**axis, "title": "x"},
            "yaxis": {**axis, "title": "y"},
            "zaxis": {**axis, "title": "z"},
            "aspectmode": "cube",
        },
        "showlegend": True,
        "margin": {"l": 0, "r": 0, "t": 50, "b": 0},
        "paper_bgcolor": "#ffffff",
    }


def arrow_trace_3d(origin, vec, name: str, color: str) -> Dict[str, Any]:
    o = np.asarray(origin, dtype=float)[:3]
    v = np.asarray(vec, dtype=float)[:3]
    if o.size == 2:
        o = np.append(o, 0.0)
    if v.size == 2:
        v = np.append(v, 0.0)
    tip = o + v
    return {
        "type": "scatter3d",
        "mode": "lines+markers",
        "x": [float(o[0]), float(tip[0])],
        "y": [float(o[1]), float(tip[1])],
        "z": [float(o[2]), float(tip[2])],
        "name": name,
        "line": {"color": color, "width": 8},
        "marker": {"size": [0, 4], "color": color},
        "hovertemplate": f"{name}: (%{{x:.3g}}, %{{y:.3g}}, %{{z:.3g}})<extra></extra>",
    }


def parallelepiped_mesh(c1, c2, c3, name: str, color: str, opacity: float = 0.25) -> Dict[str, Any]:
    """Hình hộp / hình bình hành 3D tạo bởi 3 vector từ gốc."""
    o = np.zeros(3)
    verts = np.array([
        o, c1, c2, c3,
        c1 + c2, c1 + c3, c2 + c3, c1 + c2 + c3,
    ], dtype=float)
    # 12 tam giác (6 mặt × 2)
    i = [0, 0, 0, 0, 0, 0, 7, 7, 7, 7, 7, 7]
    j = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6]
    k = [4, 5, 4, 6, 5, 6, 2, 1, 1, 3, 2, 3]
    # correct faces of parallelepiped:
    faces = [
        (0, 1, 4), (0, 4, 2),  # bottom (c1,c2)
        (0, 1, 5), (0, 5, 3),  # (c1,c3)
        (0, 2, 6), (0, 6, 3),  # (c2,c3)
        (7, 4, 1), (7, 1, 5),
        (7, 4, 2), (7, 2, 6),
        (7, 5, 3), (7, 3, 6),
    ]
    ii, jj, kk = zip(*faces)
    return {
        "type": "mesh3d",
        "x": verts[:, 0].tolist(),
        "y": verts[:, 1].tolist(),
        "z": verts[:, 2].tolist(),
        "i": list(ii),
        "j": list(jj),
        "k": list(kk),
        "color": color,
        "opacity": opacity,
        "name": name,
        "showlegend": True,
        "flatshading": True,
    }


def auto_range_2d(*vectors, margin: float = 1.3, min_span: float = 3.0):
    pts = [np.zeros(2)]
    for v in vectors:
        a = np.asarray(v, dtype=float).reshape(-1)[:2]
        pts.append(a)
    arr = np.vstack(pts)
    lo, hi = arr.min(axis=0), arr.max(axis=0)
    span = np.maximum(hi - lo, min_span)
    center = (lo + hi) / 2
    half = span * margin / 2
    return (float(center[0] - half[0]), float(center[0] + half[0])), (
        float(center[1] - half[1]), float(center[1] + half[1])
    )


def auto_span_3d(*vectors, margin: float = 1.4, min_span: float = 3.0) -> float:
    pts = [np.zeros(3)]
    for v in vectors:
        a = np.asarray(v, dtype=float).reshape(-1)
        if a.size == 2:
            a = np.append(a, 0.0)
        pts.append(a[:3])
    arr = np.vstack(pts)
    m = float(np.max(np.abs(arr)))
    return max(m * margin, min_span)
