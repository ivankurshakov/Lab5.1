import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import csv
import external_sort


class CarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Внешняя сортировка автомобилей")
        self.root.geometry("1000x700")

        nb = ttk.Notebook(root)
        nb.pack(fill="both", expand=True, padx=6, pady=6)

        self.tab_gen = tk.Frame(nb)
        self.tab_sort = tk.Frame(nb)
        nb.add(self.tab_gen, text="  Генерация  ")
        nb.add(self.tab_sort, text="  Сортировка  ")

        gen = tk.Frame(self.tab_gen, pady=20)
        gen.pack()
        tk.Button(gen, text="Сгенерировать данные", width=22, command=self.gen).grid(row=0, column=0, columnspan=2, pady=10)
        tk.Label(gen, text="Размер (ГБ):").grid(row=1, column=0, sticky="e", padx=5)
        self.size_choice = ttk.Combobox(
            gen,
            values=["0.1", "0.5", "1.0", "1.1", "2.0", "5.0"],
            state="readonly",
            width=8,
        )
        self.size_choice.current(3)
        self.size_choice.grid(row=1, column=1, sticky="w", padx=5)

        srt = tk.Frame(self.tab_sort, pady=15)
        srt.pack()
        tk.Label(srt, text="Сортировать по:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.col_choice = ttk.Combobox(
            srt,
            values=["ID", "Марка", "Модель", "Год", "Цена", "Пробег", "Цвет", "Топливо"],
            state="readonly",
            width=18,
        )
        self.col_choice.current(4)
        self.col_choice.grid(row=0, column=1, sticky="w", pady=5)

        tk.Label(srt, text="Порядок:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        order_f = tk.Frame(srt)
        order_f.grid(row=1, column=1, sticky="w", pady=5)
        self.order_var = tk.StringVar(value="asc")
        tk.Radiobutton(order_f, text="По возрастанию", variable=self.order_var, value="asc").pack(side="left", padx=5)
        tk.Radiobutton(order_f, text="По убыванию", variable=self.order_var, value="desc").pack(side="left", padx=5)

        btn_f = tk.Frame(srt, pady=10)
        btn_f.grid(row=2, column=0, columnspan=2)
        tk.Button(btn_f, text="Сортировка Python", width=18, command=self.run_py).pack(side="left", padx=8)
        tk.Button(btn_f, text="Сортировка C++", width=18, command=self.run_cpp).pack(side="left", padx=8)

        table_f = tk.Frame(root)
        table_f.pack(fill="both", expand=True, padx=10, pady=5)

        cols = ("id", "brand", "model", "year", "price", "mileage", "color", "fuel")
        self.tree = ttk.Treeview(table_f, columns=cols, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("brand", text="Марка")
        self.tree.heading("model", text="Модель")
        self.tree.heading("year", text="Год")
        self.tree.heading("price", text="Цена")
        self.tree.heading("mileage", text="Пробег")
        self.tree.heading("color", text="Цвет")
        self.tree.heading("fuel", text="Топливо")
        for c in cols:
            self.tree.column(c, width=120, anchor="center")

        vsb = ttk.Scrollbar(table_f, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.time_label = tk.Label(root, text="Время выполнения: ожидает запуска", font=("Arial", 10))
        self.time_label.pack(pady=5)

        self.status = tk.Label(root, text="Статус: Ожидание", fg="black", font=("Arial", 10, "bold"))
        self.status.pack(pady=5)

    def _is_desc(self):
        return self.order_var.get() == "desc"

    def gen(self):
        try:
            size_gb = float(self.size_choice.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Выберите размер файла")
            return
        self.status.config(text="Статус: Генерация...")
        self.root.update()
        import generator
        generator.generate_data(size_gb)
        self.load_table("data.csv")
        self.status.config(text="Статус: Файл готов")

    def load_table(self, filename):
        for i in self.tree.get_children():
            self.tree.delete(i)
        with open(filename, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)
            for i, row in enumerate(reader):
                if i >= 1000:
                    break
                self.tree.insert("", "end", values=row)

    def run_py(self):
        idx = self.col_choice.current()
        desc = self._is_desc()
        self.status.config(text="Статус: Python сортирует...")
        self.root.update()
        s_t, m_t = external_sort.external_sort_csv(
            "data.csv", "sorted_python.txt", idx, reverse=desc
        )
        self.load_table("sorted_python.txt")
        order = "убыванию" if desc else "возрастанию"
        self.time_label.config(
            text=f"Python ({order}) | Разбиение: {s_t:.2f} сек | Слияние: {m_t:.2f} сек"
        )
        self.status.config(text="Статус: Готово")

    def run_cpp(self):
        idx = self.col_choice.current()
        desc = "1" if self._is_desc() else "0"
        if not os.path.exists("sort.exe"):
            messagebox.showerror("Ошибка", "Скомпилируйте sort.exe: g++ external_sort.cpp -o sort.exe")
            return
        self.status.config(text="Статус: C++ сортирует...")
        self.root.update()
        res = subprocess.run(["sort.exe", str(idx), desc], capture_output=True, text=True)
        self.load_table("sorted_cpp.txt")
        t_data = res.stdout.strip().split("\n")
        order = "убыванию" if desc == "1" else "возрастанию"
        self.time_label.config(
            text=f"C++ ({order}) | Разбиение: {float(t_data[0]):.2f} сек | Слияние: {float(t_data[1]):.2f} сек"
        )
        self.status.config(text="Статус: Готово")


if __name__ == "__main__":
    root = tk.Tk()
    app = CarApp(root)
    root.mainloop()
