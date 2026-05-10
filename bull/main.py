import tkinter as tk
from tkinter import filedialog, messagebox
import os
import image_processing
import solver

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    USE_DND = True
except ImportError:
    USE_DND = False
    print("tkinterdnd2 未安装，拖放功能已禁用")


class App:
    def __init__(self, root):
        self.root = root
        self.root.title('找牛 - Find Cows')
        self.root.geometry('900x800')
        self.root.minsize(900, 800)

        # 顶部区域：拖放标签 + 按钮
        top_frame = tk.Frame(self.root)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        self.label = tk.Label(top_frame, text='请将网格图片拖放到此处',
                             width=80, height=2, bg='white', relief=tk.SUNKEN,
                             font=('微软雅黑', 12))
        self.label.pack(pady=5)

        if USE_DND:
            self.label.drop_target_register(DND_FILES)
            self.label.dnd_bind('<<Drop>>', self.on_drop)

        btn_frame = tk.Frame(top_frame)
        btn_frame.pack(pady=3)

        test_btn = tk.Button(btn_frame, text='测试网格', command=self.test_grid,
                            font=('微软雅黑', 10))
        test_btn.pack(side=tk.LEFT, padx=5)

        open_btn = tk.Button(btn_frame, text='打开图片', command=self.open_image,
                            font=('微软雅黑', 10))
        open_btn.pack(side=tk.LEFT, padx=5)

        # 结果显示区域（可滚动）
        canvas_frame = tk.Frame(self.root)
        canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.canvas = tk.Canvas(canvas_frame)
        self.scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 鼠标滚轮滚动功能
        self.canvas.bind('<MouseWheel>', self.on_mousewheel)
        self.scrollable_frame.bind('<MouseWheel>', self.on_mousewheel)
        # 鼠标进入画布区域时绑定滚轮事件
        self.canvas.bind('<Enter>', lambda e: self.canvas.bind_all('<MouseWheel>', self.on_mousewheel))
        self.canvas.bind('<Leave>', lambda e: self.canvas.unbind_all('<MouseWheel>'))

        self.grid_frame = self.scrollable_frame

        # 坐标显示标签
        self.coord_label = tk.Label(self.root, text='', font=('微软雅黑', 12, 'bold'),
                                   fg='red', wraplength=850)
        self.coord_label.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)

    def on_mousewheel(self, event):
        """鼠标滚轮滚动"""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def test_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        self.coord_label.config(text='测试模式 - 无坐标数据')

        test_grid = []
        for i in range(12):
            row = []
            for j in range(12):
                r = (i * 12 + j) * 3 % 256
                g = (i * 8 + j * 5) * 2 % 256
                b = (i * 5 + j * 11) % 256
                row.append(f'#{r:02x}{g:02x}{b:02x}')
            test_grid.append(row)
        self.display_grid(test_grid, '测试颜色网格：', row_labels=True)

    def open_image(self):
        file_path = filedialog.askopenfilename(
            title='选择图片文件',
            filetypes=[('图片文件', '*.png *.jpg *.jpeg *.bmp *.gif *.tiff')]
        )
        if file_path:
            self.process_image(file_path)

    def on_drop(self, event):
        file_path = event.data

        # 处理 tkinterdnd2 返回的不同路径格式
        if file_path.startswith('{') and file_path.endswith('}'):
            file_path = file_path[1:-1]
        if file_path.startswith('file:///'):
            file_path = file_path[8:]
        if '/' in file_path and '\\' not in file_path:
            from urllib.parse import unquote
            file_path = unquote(file_path).replace('/', '\\')

        file_path = file_path.strip()

        if file_path:
            self.process_image(file_path)

    def process_image(self, file_path):
        try:
            color_distribution = image_processing.extract_color_distribution(file_path)
            grid, coordinates = solver.find_cows(color_distribution)

            for widget in self.grid_frame.winfo_children():
                widget.destroy()

            if grid is None:
                self.coord_label.config(text='未找到解决方案！')
                messagebox.showinfo('结果', '无法找到符合条件的牛的位置。')
                return

            self.display_grid(color_distribution, '颜色分布：', row_labels=True)
            self.display_grid(grid, '牛的位置：', row_labels=True, highlight_cows=True)

            # 按横坐标（列）从1到12排序，方便查阅
            sorted_coords = sorted(coordinates, key=lambda x: x[0])
            coord_str = '牛的坐标（按列排序）：\n' + '、'.join(
                f'({col},{row})' for col, row in sorted_coords
            )
            self.coord_label.config(text=coord_str)

            self.label.config(text=f'文件：{os.path.basename(file_path)}')
        except Exception as e:
            import traceback
            messagebox.showerror('错误', f'处理图片失败：\n{e}\n\n路径：{file_path}')

    def display_grid(self, grid, title, row_labels=False, highlight_cows=False):
        grid_frame = tk.Frame(self.grid_frame, pady=10)
        grid_frame.pack(fill=tk.BOTH, expand=True)

        title_label = tk.Label(grid_frame, text=title, font=('微软雅黑', 14, 'bold'))
        title_label.grid(row=0, column=0, columnspan=14, pady=5)

        grid_size = len(grid) if grid else 0
        col_count = len(grid[0]) if grid and grid_size > 0 else 0

        if grid_size > 0 and col_count > 0:
            if row_labels:
                # 左上角空白
                col_header_label = tk.Label(grid_frame, text='', width=3)
                col_header_label.grid(row=1, column=0)

                # 列标签 (1-12) 显示在底部
                for j in range(col_count):
                    col_label = tk.Label(grid_frame, text=str(j + 1), width=4,
                                        font=('微软雅黑', 9, 'bold'))
                    col_label.grid(row=grid_size + 2, column=j + 1)

            for i in range(grid_size):
                # 行标签（左侧，从12到1）
                if row_labels:
                    game_row = grid_size - i
                    row_label = tk.Label(grid_frame, text=str(game_row), width=3,
                                        font=('微软雅黑', 9, 'bold'))
                    row_label.grid(row=i + 2, column=0)

                for j in range(col_count):
                    cell_value = grid[i][j] if grid[i][j] else ''
                    is_cow = highlight_cows and grid[i][j] is not None

                    cell_label = tk.Label(grid_frame,
                                         text='牛' if is_cow else str(cell_value) if cell_value else '',
                                         width=4, height=1,
                                         relief=tk.RIDGE, borderwidth=1,
                                         font=('微软雅黑', 8, 'bold') if is_cow else ('微软雅黑', 7))

                    if isinstance(cell_value, str) and cell_value.startswith('#'):
                        try:
                            cell_label.config(bg=cell_value,
                                             fg='black' if int(cell_value[1:], 16) > 0x7fffff else 'white')
                        except ValueError:
                            cell_label.config(bg='lightgray', fg='black')

                    if is_cow:
                        cell_label.config(bg=grid[i][j], fg='yellow',
                                         relief=tk.RAISED, borderwidth=3)

                    cell_label.grid(row=i + 2, column=j + 1 if row_labels else j,
                                   padx=1, pady=1)

if __name__ == '__main__':
    if USE_DND:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()

    app = App(root)
    root.mainloop()