"""Hàm dựng dữ liệu Plotly 2D dùng chung: đường, đa giác, mũi tên, khung nhìn. Mọi giá trị là JSON thuần (không NaN)."""
from __future__ import annotations

import math
from typing import List, Optional, Sequence

BLUE, RED, GREEN, ORANGE, GRAY, PURPLE = "#1f77b4", "#d62728", "#2ca02c", "#ff7f0e", "#8a94a6", "#7b4fbf"
_NICE = [3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200, 300, 500, 800, 1000, 2000, 5000]


def r6(x: float) -> float:
    """Làm tròn để giảm kích thước JSON và loại -0.0."""
    v = round(float(x), 6)
    return 0.0 if v == 0 else v


def nice_half(points: Sequence[Sequence[float]], min_half: float = 3.0, pad: float = 1.25) -> float:
    """Nửa độ rộng khung nhìn vuông, bội 'đẹp', chứa mọi điểm (có đệm)."""
    m = max([abs(c) for p in points for c in p] + [0.0]) * pad
    m = max(m, min_half)
    for n in _NICE:
        if n >= m:
            return float(n)
    return float(math.ceil(m))


def line(xs: List[float], ys: List[float], color: str, name: str, width: float = 2, dash: Optional[str] = None,
         legend: bool = True, mode: str = "lines", opacity: float = 1.0, hover: Optional[str] = None) -> dict:
    t = {"type": "scatter", "mode": mode, "x": [None if v is None else r6(v) for v in xs], "y": [None if v is None else r6(v) for v in ys],
         "name": name, "showlegend": legend, "opacity": opacity, "line": {"color": color, "width": width}, "connectgaps": False}
    if dash:
        t["line"]["dash"] = dash
    if hover is None:
        t["hoverinfo"] = "skip"
    else:
        t["hovertemplate"] = hover + "<extra></extra>"
    return t


def polygon(points: List[Sequence[float]], color: str, name: str, alpha: float = 0.22, width: float = 2, dash: Optional[str] = None,
            legend: bool = True) -> dict:
    pts = list(points) + [points[0]]
    t = line([p[0] for p in pts], [p[1] for p in pts], color, name, width, dash, legend)
    t["fill"] = "toself"
    t["fillcolor"] = _rgba(color, alpha)
    return t


def points(xs: List[float], ys: List[float], color: str, name: str, size: float = 7, legend: bool = True, symbol: str = "circle") -> dict:
    return {"type": "scatter", "mode": "markers", "x": [r6(v) for v in xs], "y": [r6(v) for v in ys], "name": name, "showlegend": legend,
            "marker": {"color": color, "size": size, "symbol": symbol}, "hoverinfo": "skip"}


def arrow(tail: Sequence[float], tip: Sequence[float], color: str, name: str, width: float = 3, dash: Optional[str] = None,
          legend: bool = True, head: float = 0.2, max_head: float = 0.35) -> List[dict]:
    """Mũi tên = đoạn thẳng + tam giác đầu mũi (tính theo đơn vị dữ liệu; khung nhìn tỉ lệ 1:1 nên hình đúng).
    Luôn trả về đúng 2 trace để thứ tự trace ổn định khi tạo khung hoạt hình."""
    dx, dy = tip[0] - tail[0], tip[1] - tail[1]
    L = math.hypot(dx, dy)
    shaft = line([tail[0], tip[0]], [tail[1], tip[1]], color, name, width, dash, legend,
                 hover=f"{name}: ({r6(tip[0])}, {r6(tip[1])})" if name else None)
    if L < 1e-9:
        tri = polygon([tip, tip, tip], color, name, 1.0, 1, None, False)
        return [shaft, tri]
    h = min(head * L, max_head)
    ux, uy = dx / L, dy / L
    bx, by = tip[0] - h * ux, tip[1] - h * uy
    w = 0.45 * h
    tri = polygon([tip, (bx - w * uy, by + w * ux), (bx + w * uy, by - w * ux)], color, name, 1.0, 1, None, False)
    return [shaft, tri]


def layout2d(half: float, title: Optional[str] = None, extra: Optional[dict] = None) -> dict:
    lay = {
        "xaxis": {"range": [-half, half], "zeroline": True, "zerolinewidth": 1.5, "showgrid": True, "constrain": "domain", "title": {"text": "x"}},
        "yaxis": {"range": [-half, half], "zeroline": True, "zerolinewidth": 1.5, "showgrid": True, "scaleanchor": "x", "scaleratio": 1, "title": {"text": "y"}},
        "margin": {"l": 48, "r": 16, "t": 36 if title else 16, "b": 48},
        "legend": {"orientation": "h", "y": -0.18},
        "hovermode": "closest",
        "uirevision": "viz",
    }
    if title:
        lay["title"] = {"text": title, "font": {"size": 14}}
    if extra:
        lay.update(extra)
    return lay


def animation_controls(frame_names: List[str], labels: List[str], active: int, prefix: str, duration: int = 90) -> dict:
    """Thanh trượt + nút chạy/dừng của Plotly; hoạt hình chạy hoàn toàn ở trình duyệt từ dữ liệu `frames`."""
    steps = [{"label": lab, "method": "animate",
              "args": [[nm], {"mode": "immediate", "frame": {"duration": 0, "redraw": True}, "transition": {"duration": 0}}]}
             for nm, lab in zip(frame_names, labels)]
    return {
        "sliders": [{"active": active, "pad": {"t": 46, "b": 4}, "len": 0.78, "x": 0.2, "currentvalue": {"prefix": prefix, "font": {"size": 13}},
                     "steps": steps, "ticklen": 0}],
        "updatemenus": [{"type": "buttons", "direction": "left", "showactive": False, "x": 0.0, "y": -0.28, "xanchor": "left", "yanchor": "top",
                         "buttons": [
                             {"label": "▶ Chạy", "method": "animate",
                              "args": [None, {"frame": {"duration": duration, "redraw": True}, "fromcurrent": True, "transition": {"duration": 0}}]},
                             {"label": "⏸ Dừng", "method": "animate",
                              "args": [[None], {"mode": "immediate", "frame": {"duration": 0, "redraw": False}, "transition": {"duration": 0}}]}]}],
    }


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    if len(h) == 3:  # #rgb → #rrggbb
        h = "".join(ch * 2 for ch in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"
