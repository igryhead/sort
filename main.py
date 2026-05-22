import os
import sys
import time
import subprocess
import threading
import tkinter as tk
from tkinter import ttk


class SortApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Внешняя сортировка 1ГБ+ (C++ & Python)")
        self.root.geometry("800x650")

        self.cols = ['id', 'account_id', 'date', 'time', 'amount', 'type', 'status']
        self.target_file = "data.csv"
        self.output_file = "sorted.txt"
        self.setup_ui()

    def setup_ui(self):
        paddings = {'padx': 10, 'pady': 5}
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill='both', expand=True)

        gen_frame = ttk.LabelFrame(main_frame, text=" 1. Подготовка данных ")
        gen_frame.pack(fill='x', **paddings)
        ttk.Button(gen_frame, text="Сгенерировать data.csv (1 ГБ)", 
                   command=self.run_thread(self.generate)).pack(side='left', **paddings)
        self.status_lbl = ttk.Label(gen_frame, text="Файл не готов")
        self.status_lbl.pack(side='left', **paddings)

        set_frame = ttk.LabelFrame(main_frame, text=" 2. Параметры сортировки ")
        set_frame.pack(fill='x', **paddings)
        ttk.Label(set_frame, text="Ключ:").grid(row=0, column=0, **paddings)
        self.key_cb = ttk.Combobox(set_frame, values=self.cols, state="readonly")
        self.key_cb.current(0)
        self.key_cb.grid(row=0, column=1, **paddings)

        ttk.Label(set_frame, text="Модуль:").grid(row=0, column=2, **paddings)
        self.mod_var = tk.StringVar(value="cpp")
        ttk.Radiobutton(set_frame, text="C++", variable=self.mod_var, value="cpp").grid(row=0, column=3)
        ttk.Radiobutton(set_frame, text="Python", variable=self.mod_var, value="py").grid(row=0, column=4)

        ttk.Button(main_frame, text="ЗАПУСТИТЬ СОРТИРОВКУ", 
                   command=self.run_thread(self.run_sort)).pack(fill='x', **paddings)

        self.log_area = tk.Text(main_frame, height=22, bg="#1e1e1e", fg="#00ff00", font=("Consolas", 10))
        self.log_area.pack(fill='both', expand=True, **paddings)

    def run_thread(self, func):
        def wrapper(): threading.Thread(target=func, daemon=True).start()
        return wrapper

    def log(self, msg):
        self.log_area.insert(tk.END, msg + "\n")
        self.log_area.see(tk.END)
        self.root.update_idletasks()

    def generate(self):
        self.log("Запуск generator.py...")
        self.status_lbl.config(text="Генерация...")
        try:
            proc = subprocess.Popen(["python", "-u", "generator.py"], 
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in proc.stdout:
                self.log(line.strip())
            proc.wait()
            if proc.returncode == 0:
                self.status_lbl.config(text="Файл готов")
                self.log("Генерация завершена.\n")
            else:
                self.status_lbl.config(text="Ошибка")
        except Exception as e:
            self.log(f"Ошибка запуска: {e}")

    def preview_results(self):
        self.log("-" * 60)
        self.log("Первые 10 строк результата:")
        try:
            with open(self.output_file, 'r', encoding='utf-8') as f:
                for _ in range(11):
                    line = f.readline().strip()
                    if line: self.log(line)
        except Exception as e:
            self.log(f"Ошибка чтения: {e}")
        self.log("-" * 60)

    def run_sort(self):
        col_idx = self.key_cb.current()
        key_name = self.cols[col_idx]
        module = self.mod_var.get()

        self.log(f"\nСТАРТ: сортировка по '{key_name}' через {module.upper()}")

        try:
            if module == "cpp":
                cmd = ["sortcpp.exe", str(col_idx)] if os.name == 'nt' else ["./sortcpp", str(col_idx)]
            else:
                cmd = ["python", "-u", "sortpy.py", str(col_idx)]

            result = subprocess.run(cmd, capture_output=True, text=True)

            for line in result.stdout.splitlines():
                line = line.strip()
                if line.startswith("TOTAL_TIME="):
                    self.log(f"Общее время: {line.split('=')[1]} сек")
                elif line.startswith("ERROR="):
                    self.log(f"Ошибка: {line.split('=', 1)[1]}")
                elif line:
                    self.log(line)

            if result.returncode != 0:
                err = result.stderr.strip() if result.stderr else "Код возврата != 0"
                self.log(f"КРИТИЧЕСКАЯ ОШИБКА: {err}")
                return

            self.log("")
            self.preview_results()

        except FileNotFoundError:
            self.log("Ошибка: исполняемый файл не найден.")
        except Exception as e:
            self.log(f"Ошибка: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SortApp(root)
    root.mainloop()