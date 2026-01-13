import tkinter as tk
from tkinter import ttk

class Point:
    def __init__(self, x, y, z=0):
        self.x = x
        self.y = y
        self.z = z

class Line:
    def __init__(self, start, end):
        self.start = start
        self.end = end

class CohenSutherlandClipper:
    def __init__(self, xmin, ymin, xmax, ymax):
        self.xmin = xmin
        self.ymin = ymin
        self.xmax = xmax
        self.ymax = ymax

        self.INSIDE = 0
        self.LEFT = 1
        self.RIGHT = 2
        self.BOTTOM = 4
        self.TOP = 8

    def compute_code(self, point):
        code = self.INSIDE

        if point.x < self.xmin:
            code |= self.LEFT
        elif point.x > self.xmax:
            code |= self.RIGHT

        if point.y < self.ymin:
            code |= self.BOTTOM
        elif point.y > self.ymax:
            code |= self.TOP

        return code

    def clip_line(self, line):
        start = Point(line.start.x, line.start.y)
        end = Point(line.end.x, line.end.y)

        code1 = self.compute_code(start)
        code2 = self.compute_code(end)
        accept = False

        while True:
            if code1 == 0 and code2 == 0:
                accept = True
                break
            elif (code1 & code2) != 0:
                break
            else:
                code_out = code1 if code1 != 0 else code2
                x, y = 0, 0

                if code_out & self.TOP:
                    x = start.x + (end.x - start.x) * (self.ymax - start.y) / (end.y - start.y)
                    y = self.ymax
                elif code_out & self.BOTTOM:
                    x = start.x + (end.x - start.x) * (self.ymin - start.y) / (end.y - start.y)
                    y = self.ymin
                elif code_out & self.RIGHT:
                    y = start.y + (end.y - start.y) * (self.xmax - start.x) / (end.x - start.x)
                    x = self.xmax
                elif code_out & self.LEFT:
                    y = start.y + (end.y - start.y) * (self.xmin - start.x) / (end.x - start.x)
                    x = self.xmin

                if code_out == code1:
                    start.x = x
                    start.y = y
                    code1 = self.compute_code(start)
                else:
                    end.x = x
                    end.y = y
                    code2 = self.compute_code(end)

        if accept:
            return Line(Point(start.x, start.y), Point(end.x, end.y))
        else:
            return None


class MidpointClipper:
    def __init__(self, xmin, ymin, xmax, ymax):
        self.xmin = xmin
        self.ymin = ymin
        self.xmax = xmax
        self.ymax = ymax

    def compute_code(self, point):
        code = 0

        if point.x < self.xmin:
            code |= 1
        elif point.x > self.xmax:
            code |= 2

        if point.y < self.ymin:
            code |= 4
        elif point.y > self.ymax:
            code |= 8

        return code

    def clip_line(self, line):
        def midpoint(p1, p2):
            return Point((p1.x + p2.x) / 2, (p1.y + p2.y) / 2)

        def is_inside(point):
            return (self.xmin <= point.x <= self.xmax and
                    self.ymin <= point.y <= self.ymax)

        start = Point(line.start.x, line.start.y)
        end = Point(line.end.x, line.end.y)

        start_code = self.compute_code(start)
        end_code = self.compute_code(end)

        if start_code == 0 and end_code == 0:
            return Line(start, end)

        if (start_code & end_code) != 0:
            return None

        max_iterations = 100
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            if (abs(start.x - end.x) < 1e-6 and abs(start.y - end.y) < 1e-6):
                if is_inside(start) and is_inside(end):
                    return Line(start, end)
                else:
                    return None

            if start_code == 0 and end_code != 0:
                temp_start = Point(start.x, start.y)
                temp_end = Point(end.x, end.y)

                for _ in range(20):
                    mid = midpoint(temp_start, temp_end)
                    mid_code = self.compute_code(mid)

                    if mid_code == 0:
                        temp_start = mid  
                    else:
                        temp_end = mid  

                return Line(start, temp_start)

            elif end_code == 0 and start_code != 0:
                temp_start = Point(start.x, start.y)
                temp_end = Point(end.x, end.y)

                for _ in range(20):
                    mid = midpoint(temp_start, temp_end)
                    mid_code = self.compute_code(mid)

                    if mid_code == 0:
                        temp_end = mid  
                    else:
                        temp_start = mid  

                return Line(temp_end, end)

            mid = midpoint(start, end)
            mid_code = self.compute_code(mid)

            if mid_code == 0:
                first_half = self.clip_line(Line(start, mid))
                second_half = self.clip_line(Line(mid, end))

                if first_half and second_half:
                    return Line(first_half.start, second_half.end)
                elif first_half:
                    return first_half
                elif second_half:
                    return second_half
                else:
                    return None
            else:
                if mid_code & start_code:
                    start = mid  
                    start_code = mid_code
                else:
                    end = mid  
                    end_code = mid_code

        return None

class ThreeDClipper:
    def __init__(self, xmin, ymin, zmin, xmax, ymax, zmax):
        self.xmin = xmin
        self.ymin = ymin
        self.zmin = zmin
        self.xmax = xmax
        self.ymax = ymax
        self.zmax = zmax

    def compute_code_3d(self, point):
        code = 0

        if point.x < self.xmin:
            code |= 1
        elif point.x > self.xmax:
            code |= 2

        if point.y < self.ymin:
            code |= 4
        elif point.y > self.ymax:
            code |= 8

        if point.z < self.zmin:
            code |= 16
        elif point.z > self.zmax:
            code |= 32

        return code

    def clip_line_3d(self, line):
        start = Point(line.start.x, line.start.y, line.start.z)
        end = Point(line.end.x, line.end.y, line.end.z)

        code1 = self.compute_code_3d(start)
        code2 = self.compute_code_3d(end)
        accept = False

        while True:
            if code1 == 0 and code2 == 0:
                accept = True
                break
            elif (code1 & code2) != 0:
                break
            else:
                code_out = code1 if code1 != 0 else code2
                x, y, z = 0, 0, 0

                if code_out & 32:
                    t = (self.zmax - start.z) / (end.z - start.z)
                    x = start.x + t * (end.x - start.x)
                    y = start.y + t * (end.y - start.y)
                    z = self.zmax
                elif code_out & 16:
                    t = (self.zmin - start.z) / (end.z - start.z)
                    x = start.x + t * (end.x - start.x)
                    y = start.y + t * (end.y - start.y)
                    z = self.zmin
                elif code_out & 8:
                    t = (self.ymax - start.y) / (end.y - start.y)
                    x = start.x + t * (end.x - start.x)
                    y = self.ymax
                    z = start.z + t * (end.z - start.z)
                elif code_out & 4:
                    t = (self.ymin - start.y) / (end.y - start.y)
                    x = start.x + t * (end.x - start.x)
                    y = self.ymin
                    z = start.z + t * (end.z - start.z)
                elif code_out & 2:
                    t = (self.xmax - start.x) / (end.x - start.x)
                    x = self.xmax
                    y = start.y + t * (end.y - start.y)
                    z = start.z + t * (end.z - start.z)
                elif code_out & 1:
                    t = (self.xmin - start.x) / (end.x - start.x)
                    x = self.xmin
                    y = start.y + t * (end.y - start.y)
                    z = start.z + t * (end.z - start.z)

                if code_out == code1:
                    start.x, start.y, start.z = x, y, z
                    code1 = self.compute_code_3d(start)
                else:
                    end.x, end.y, end.z = x, y, z
                    code2 = self.compute_code_3d(end)

        if accept:
            return Line(Point(start.x, start.y, start.z), Point(end.x, end.y, end.z))
        else:
            return None

class LineClippingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Отсечение отрезков")
        self.root.geometry("800x700")
        self.root.configure(bg='#f0f0f0')

        self.lines = []
        self.clipped_lines = []
        self.window = None
        self.is_drawing_window = False
        self.temp_window_points = []
        self.current_algorithm = "Сазерленд-Коэн"
        self.is_3d_mode = False
        self.z_range = 100

        self.create_widgets()

        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<Motion>", self.on_canvas_motion)
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)

    def create_widgets(self):
        # Верхняя панель управления
        top_frame = tk.Frame(self.root, bg='#e0e0e0', padx=10, pady=10)
        top_frame.pack(fill=tk.X)

        # Выбор алгоритма
        tk.Label(top_frame, text="Алгоритм:", bg='#e0e0e0').pack(side=tk.LEFT, padx=5)
        self.algo_var = tk.StringVar(value="Сазерленд-Коэн")
        algorithms = ["Сазерленд-Коэн", "Разбиение средней точкой", "Трехмерное отсечение"]
        algo_combo = ttk.Combobox(top_frame, textvariable=self.algo_var, values=algorithms, 
                                 width=20, state="readonly")
        algo_combo.pack(side=tk.LEFT, padx=5)
        algo_combo.bind("<<ComboboxSelected>>", self.on_algorithm_change)

        # Кнопки управления
        button_frame = tk.Frame(top_frame, bg='#e0e0e0')
        button_frame.pack(side=tk.LEFT, padx=20)

        self.window_btn = tk.Button(button_frame, text="Окно", command=self.set_window_mode, 
                                   width=10, bg='#4CAF50', fg='white')
        self.window_btn.pack(side=tk.LEFT, padx=2)
        
        self.line_btn = tk.Button(button_frame, text="Отрезок", command=self.set_line_mode,
                                 width=10, bg='#2196F3', fg='white')
        self.line_btn.pack(side=tk.LEFT, padx=2)
        
        self.clip_btn = tk.Button(button_frame, text="Отсечь", command=self.perform_clipping,
                                 width=10, bg='#FF9800', fg='white')
        self.clip_btn.pack(side=tk.LEFT, padx=2)
        
        self.clear_btn = tk.Button(button_frame, text="Очистить", command=self.clear_all,
                                  width=10, bg='#f44336', fg='white')
        self.clear_btn.pack(side=tk.LEFT, padx=2)

        # Статусная строка
        self.status_frame = tk.Frame(self.root, bg='#d0d0d0', height=30)
        self.status_frame.pack(fill=tk.X)
        self.status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(self.status_frame, text="Готов к работе", bg='#d0d0d0')
        self.status_label.pack(side=tk.LEFT, padx=10)

        # Холст для рисования
        canvas_frame = tk.Frame(self.root, bg='white')
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=1, 
                               highlightbackground="#cccccc")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Панель статистики
        stats_frame = tk.Frame(self.root, bg='#e0e0e0', padx=10, pady=5)
        stats_frame.pack(fill=tk.X)
        
        self.stats_label = tk.Label(stats_frame, text="Всего: 0 | Видимых: 0 | Отсечено: 0", 
                                   bg='#e0e0e0', font=("Arial", 9))
        self.stats_label.pack(side=tk.LEFT)
        
        self.algo_label = tk.Label(stats_frame, text="Алгоритм: Сазерленд-Коэн", 
                                  bg='#e0e0e0', font=("Arial", 9))
        self.algo_label.pack(side=tk.RIGHT)

    def on_algorithm_change(self, event):
        self.current_algorithm = self.algo_var.get()
        self.is_3d_mode = (self.current_algorithm == "Трехмерное отсечение")
        self.algo_label.config(text=f"Алгоритм: {self.current_algorithm}")

        if self.is_3d_mode:
            self.status_label.config(text="3D режим: используйте колесо мыши для изменения Z")
        else:
            self.status_label.config(text="2D режим: кликните для добавления отрезков")

        self.redraw_canvas()

    def set_window_mode(self):
        self.is_drawing_window = True
        self.temp_window_points = []
        self.window_btn.config(bg='#45a049', relief=tk.SUNKEN)
        self.line_btn.config(bg='#2196F3', relief=tk.RAISED)
        
        if self.is_3d_mode:
            self.status_label.config(text="Кликните дважды для создания окна в XY-плоскости")
        else:
            self.status_label.config(text="Кликните дважды для создания окна отсечения")

    def set_line_mode(self):
        self.is_drawing_window = False
        self.line_btn.config(bg='#1976D2', relief=tk.SUNKEN)
        self.window_btn.config(bg='#4CAF50', relief=tk.RAISED)
        
        if self.is_3d_mode:
            self.status_label.config(text="Кликните дважды для создания отрезка (колесо мыши - Z)")
        else:
            self.status_label.config(text="Кликните дважды для создания отрезка")

    def on_canvas_click(self, event):
        if self.is_drawing_window:
            z = getattr(self, 'current_z', 0)
            self.temp_window_points.append(Point(event.x, event.y, z))

            if len(self.temp_window_points) == 2:
                x1, y1 = self.temp_window_points[0].x, self.temp_window_points[0].y
                x2, y2 = self.temp_window_points[1].x, self.temp_window_points[1].y

                self.window = {
                    'xmin': min(x1, x2),
                    'ymin': min(y1, y2),
                    'xmax': max(x1, x2),
                    'ymax': max(y1, y2),
                    'zmin': -self.z_range,
                    'zmax': self.z_range
                }

                self.redraw_canvas()
                self.status_label.config(text=f"Окно создано: [{x1:.0f},{y1:.0f}] - [{x2:.0f},{y2:.0f}]")
                self.is_drawing_window = False
                self.window_btn.config(bg='#4CAF50', relief=tk.RAISED)
        else:
            if not hasattr(self, 'temp_line_points'):
                self.temp_line_points = []

            z = getattr(self, 'current_z', 0)
            self.temp_line_points.append(Point(event.x, event.y, z))

            if len(self.temp_line_points) == 2:
                self.lines.append(Line(self.temp_line_points[0], self.temp_line_points[1]))
                self.temp_line_points = []
                self.redraw_canvas()
                self.status_label.config(text=f"Добавлен отрезок. Всего: {len(self.lines)}")

    def on_canvas_motion(self, event):
        if self.is_drawing_window and self.temp_window_points:
            self.redraw_canvas()
            points = self.temp_window_points + [Point(event.x, event.y, 0)]
            if len(points) >= 1:
                x1, y1 = points[0].x, points[0].y
                x2, y2 = event.x, event.y
                self.canvas.create_rectangle(x1, y1, x2, y2, outline="blue", width=2, dash=(4, 2))
        elif hasattr(self, 'temp_line_points') and self.temp_line_points:
            self.redraw_canvas()
            start = self.temp_line_points[0]
            self.canvas.create_line(start.x, start.y, event.x, event.y, fill="red", width=2, dash=(4, 2))

    def on_mouse_wheel(self, event):
        if self.is_3d_mode:
            delta = 1 if event.delta > 0 else -1
            if not hasattr(self, 'current_z'):
                self.current_z = 0
            self.current_z = max(-self.z_range, min(self.z_range, self.current_z + delta * 5))
            self.status_label.config(text=f"Текущая Z-координата = {self.current_z:.1f}")

    def perform_clipping(self):
        if not self.window:
            self.status_label.config(text="Сначала создайте окно отсечения!")
            return

        if not self.lines:
            self.status_label.config(text="Нет отрезков для отсечения!")
            return

        self.clipped_lines = []

        if self.current_algorithm == "Сазерленд-Коэн":
            clipper = CohenSutherlandClipper(
                self.window['xmin'], self.window['ymin'],
                self.window['xmax'], self.window['ymax']
            )
            for line in self.lines:
                clipped_line = clipper.clip_line(line)
                if clipped_line:
                    self.clipped_lines.append(clipped_line)

        elif self.current_algorithm == "Разбиение средней точкой":
            clipper = MidpointClipper(
                self.window['xmin'], self.window['ymin'],
                self.window['xmax'], self.window['ymax']
            )
            for line in self.lines:
                clipped_line = clipper.clip_line(line)
                if clipped_line:
                    self.clipped_lines.append(clipped_line)

        elif self.current_algorithm == "Трехмерное отсечение":
            clipper = ThreeDClipper(
                self.window['xmin'], self.window['ymin'], self.window['zmin'],
                self.window['xmax'], self.window['ymax'], self.window['zmax']
            )
            for line in self.lines:
                clipped_line = clipper.clip_line_3d(line)
                if clipped_line:
                    self.clipped_lines.append(self.project_3d_to_2d(clipped_line))

        self.redraw_canvas()
        self.update_stats()

    def project_3d_to_2d(self, line_3d):
        return Line(
            Point(line_3d.start.x, line_3d.start.y),
            Point(line_3d.end.x, line_3d.end.y)
        )

    def redraw_canvas(self):
        self.canvas.delete("all")

        if self.window:
            self.canvas.create_rectangle(
                self.window['xmin'], self.window['ymin'],
                self.window['xmax'], self.window['ymax'],
                outline="blue", width=3
            )

        for i, line in enumerate(self.lines):
            color = "gray"
            width = 2
            dash = (2, 2)

            self.canvas.create_line(
                line.start.x, line.start.y,
                line.end.x, line.end.y,
                fill=color, width=width, dash=dash
            )

        for line in self.clipped_lines:
            self.canvas.create_line(
                line.start.x, line.start.y,
                line.end.x, line.end.y,
                fill="red", width=3
            )

    def update_stats(self):
        total_lines = len(self.lines)
        visible_lines = len(self.clipped_lines)
        clipped_lines = total_lines - visible_lines

        stats_text = f"Всего: {total_lines} | Видимых: {visible_lines} | Отсечено: {clipped_lines}"
        self.stats_label.config(text=stats_text)
        self.status_label.config(text=f"Отсечение выполнено. Видимых отрезков: {visible_lines}")

    def clear_all(self):
        self.lines = []
        self.clipped_lines = []
        self.window = None
        self.is_drawing_window = False
        self.temp_window_points = []
        if hasattr(self, 'temp_line_points'):
            self.temp_line_points = []
        if hasattr(self, 'current_z'):
            self.current_z = 0

        self.canvas.delete("all")
        self.stats_label.config(text="Всего: 0 | Видимых: 0 | Отсечено: 0")
        self.status_label.config(text="Готов к работе")
        self.window_btn.config(bg='#4CAF50', relief=tk.RAISED)
        self.line_btn.config(bg='#2196F3', relief=tk.RAISED)

def main():
    root = tk.Tk()
    app = LineClippingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()