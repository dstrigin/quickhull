import tkinter as tk
from tkinter import ttk
from typing import List, Tuple
from math import sqrt, atan2

class PointDrawer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QuickHull")
        self.geometry("800x600")

        self.point_size = tk.IntVar(value=4)
        self.point_color = "#2D8031"

        self._make_widgets()
        self._bind_events()

        self.points: List[Tuple[float, float]] = []
        self.hull: List[Tuple[float, float]] = []
        self.leftmost_point: Tuple[float, float] = None
        self.rightmost_point: Tuple[float, float] = None

    def _make_widgets(self):
        ctrl = ttk.Frame(self)
        ctrl.pack(fill='x', padx=8, pady=6)

        ttk.Label(ctrl, text="Размер:").pack(side='left')
        self.size_spin = ttk.Spinbox(ctrl, from_=1, to=50, textvariable=self.point_size, width=5)
        self.size_spin.pack(side='left', padx=(2, 8))

        quickhull_btn = ttk.Button(ctrl, text="QuickHull", command=self.quickhull)
        quickhull_btn.pack(side='left', padx=8)

        clear_btn = ttk.Button(ctrl, text="Очистить", command=self.clear_canvas)
        clear_btn.pack(side='left', padx=8)

        self.canvas = tk.Canvas(self, bg='white', highlightthickness=1, relief='sunken')
        self.canvas.pack(fill='both', expand=True, padx=8, pady=(0,8))

        self.status = ttk.Label(self, text="Рисуйте точки на холсте", anchor='w')
        self.status.pack(fill='x', padx=8, pady=(0,8))

    def _bind_events(self):
        self.canvas.bind('<Button-1>', self.on_click)

    def on_click(self, event):
        r = int(self.point_size.get())
        x, y = event.x, event.y
        self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=self.point_color, outline='')
        self.points.append(tuple([x, y]))
        if (self.leftmost_point == None) or (x < self.leftmost_point[0]):
            self.leftmost_point = (x, y)
        if (self.rightmost_point == None) or (x > self.rightmost_point[0]):
            self.rightmost_point = (x, y)

    def clear_canvas(self):
        self.canvas.delete('all')
        self.points.clear()
        self.hull.clear()
        self.leftmost_point = None
        self.rightmost_point = None
        self.status.config(text='Холст очищен')
    
    def _dist(self, A: Tuple[float, float], B: Tuple[float, float], P: Tuple[float, float]) -> float:
        return abs((B[0] - A[0]) * (A[1] - P[1]) - (A[0] - P[0]) * (B[1] - A[1])) / sqrt((B[0] - A[0]) ** 2 + (B[1] - A[1]) ** 2)
    
    def _cross(self, A: Tuple[float, float], B: Tuple[float, float], P: Tuple[float, float]) -> float:
        return (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0])
    
    def quickhull(self):
        if len(self.points) < 3:
            self.status.config(text="Нужно хотя бы 3 точки")
            return

        self.hull.clear()

        A = self.leftmost_point
        B = self.rightmost_point

        upper = []
        lower = []

        for p in self.points:
            if p == A or p == B:
                continue
            cross = self._cross(A, B, p)
            if cross > 0:
                upper.append(p)
            elif cross < 0:
                lower.append(p)

        self.hull.append(A)
        self._process_points(A, B, upper)
        self.hull.append(B)
        self._process_points(B, A, lower)

        self._draw_hull()
        self.status.config(text=f"Найдено {len(self.hull)} вершин оболочки")

    def _process_points(self, A: Tuple[float, float], B: Tuple[float, float], points: List[Tuple[float, float]]):
        if not points:
            return

        max_point = max(points, key=lambda p: self._dist(A, B, p))
        self.hull.append(max_point)

        left_set_1 = []
        left_set_2 = []

        for p in points:
            if p == max_point:
                continue
            if self._cross(A, max_point, p) > 0:
                left_set_1.append(p)
            elif self._cross(max_point, B, p) > 0:
                left_set_2.append(p)

        self._process_points(A, max_point, left_set_1)
        self._process_points(max_point, B, left_set_2)

    def _draw_hull(self):
        self.canvas.delete('hull')

        self.hull = list(set(self.hull))

        if len(self.hull) < 2:
            return
        
        cx = sum(x for x, _ in self.hull) / len(self.hull)
        cy = sum(y for _, y in self.hull) / len(self.hull)

        self.hull.sort(key=lambda p: atan2(p[1] - cy, p[0] - cx))
        
        for i in range(len(self.hull) - 1):
            self.canvas.create_line(self.hull[i], self.hull[i + 1], fill="red", width=2, tags='hull')

        self.canvas.create_line(self.hull[-1], self.hull[0], fill="red", width=2, tags='hull')

if __name__ == '__main__':
    app = PointDrawer()
    app.mainloop()