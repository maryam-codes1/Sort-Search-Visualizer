"""
Sort & Search Visualizer
CISC 121 - Individual Project

Run with:  python main.py
"""

import random
import tkinter as tk
from tkinter import ttk, messagebox

from algorithms import ALGORITHMS, SORTING, SEARCHING, run_to_end

# ---------------------------- settings ----------------------------------
CANVAS_W = 720
CANVAS_H = 300
MIN_VALUE = 5
MAX_VALUE = 100
FONT = "Segoe UI"

BG = "#f4f6fb"
PANEL = "#ffffff"
COLORS = {
    "default": "#8ab4f8",   # blue   - normal bar
    "compare": "#f9c74f",   # yellow - being compared / checked
    "swap":    "#f94144",   # red    - being swapped / written
    "sorted":  "#43aa8b",   # green  - in final position / found
    "pivot":   "#9b5de5",   # purple - pivot or current smallest
    "pick":    "#f8961e",   # orange - item being inserted
    "faded":   "#dcdfe6",   # grey   - outside the active range
}
LEGEND = [
    ("Normal", "default"), ("Comparing", "compare"), ("Swap / write", "swap"),
    ("Sorted / found", "sorted"), ("Pivot / smallest", "pivot"), ("Inserting", "pick"),
]


class VisualizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sort & Search Visualizer")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.data = []          # the list that is being drawn
        self.original = []      # copy used by Reset
        self.gen = None         # the running algorithm (a generator)
        self.running = False
        self.finished = False
        self.after_id = None
        self.target = None

        self.build_ui()
        self.clear_marks()
        self.on_algorithm_change()
        self.new_array()
        self.bind_keys()

    # ======================== building the window ========================
    def build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=(FONT, 10), padding=5)
        style.configure("Accent.TButton", font=(FONT, 10, "bold"),
                        background="#4361ee", foreground="white")
        style.map("Accent.TButton", background=[("active", "#3a0ca3")])

        title = tk.Label(self.root, text="Sort & Search Visualizer",
                         font=(FONT, 18, "bold"), bg=BG, fg="#22223b")
        title.grid(row=0, column=0, columnspan=2, pady=(12, 0))
        subtitle = tk.Label(self.root, bg=BG, fg="#555",
                            text="Watch algorithms work step by step  ·  Space = start/pause  ·  → = step  ·  R = reset",
                            font=(FONT, 10))
        subtitle.grid(row=1, column=0, columnspan=2, pady=(0, 8))

        # ---------- left side: bars, message, stats ----------
        left = tk.Frame(self.root, bg=BG)
        left.grid(row=2, column=0, padx=(14, 8), pady=4, sticky="n")

        self.canvas = tk.Canvas(left, width=CANVAS_W, height=CANVAS_H, bg=PANEL,
                                highlightthickness=1, highlightbackground="#ccc")
        self.canvas.pack()

        self.message = tk.StringVar(value="Pick an algorithm and press Start.")
        self.msg_label = tk.Label(left, textvariable=self.message, font=(FONT, 12),
                                  bg="#e9ecf5", fg="#22223b", anchor="w",
                                  padx=10, pady=8, width=74)
        self.msg_label.pack(fill="x", pady=(8, 4))

        stats = tk.Frame(left, bg=BG)
        stats.pack(fill="x")
        self.comp_var = tk.StringVar()
        self.swap_var = tk.StringVar()
        self.step_var = tk.StringVar()
        for var in (self.comp_var, self.swap_var, self.step_var):
            tk.Label(stats, textvariable=var, font=(FONT, 11, "bold"), bg=PANEL,
                     fg="#4361ee", padx=12, pady=6, width=21).pack(side="left", padx=(0, 6))

        legend = tk.Frame(left, bg=BG)
        legend.pack(fill="x", pady=(8, 0))
        for text, key in LEGEND:
            tk.Label(legend, bg=COLORS[key], width=2).pack(side="left", padx=(0, 3))
            tk.Label(legend, text=text, bg=BG, font=(FONT, 9)).pack(side="left", padx=(0, 12))

        # ---------- right side: controls ----------
        right = tk.Frame(self.root, bg=PANEL, padx=12, pady=10,
                         highlightthickness=1, highlightbackground="#ccc")
        right.grid(row=2, column=1, padx=(0, 14), pady=4, sticky="n")

        tk.Label(right, text="Algorithm", font=(FONT, 10, "bold"), bg=PANEL).pack(anchor="w")
        self.algo_var = tk.StringVar(value=SORTING[0])
        algo_box = ttk.Combobox(right, textvariable=self.algo_var, state="readonly",
                                values=SORTING + SEARCHING, width=28)
        algo_box.pack(fill="x", pady=(2, 6))
        algo_box.bind("<<ComboboxSelected>>", lambda e: self.on_algorithm_change())

        self.bigo_label = tk.Label(right, font=(FONT, 9), bg=PANEL, fg="#4361ee",
                                   justify="left")
        self.bigo_label.pack(anchor="w")
        self.about_label = tk.Label(right, font=(FONT, 9), bg=PANEL, fg="#444",
                                    wraplength=240, justify="left")
        self.about_label.pack(anchor="w", pady=(2, 6))

        # search target (only used by search algorithms)
        self.target_frame = tk.Frame(right, bg=PANEL)
        tk.Label(self.target_frame, text="Target to find:", bg=PANEL,
                 font=(FONT, 10)).pack(side="left")
        self.target_entry = ttk.Entry(self.target_frame, width=8)
        self.target_entry.pack(side="left", padx=6)
        self.target_frame.pack(anchor="w", pady=(0, 6))

        tk.Label(right, text="Array size", font=(FONT, 10, "bold"), bg=PANEL).pack(anchor="w")
        self.size_var = tk.IntVar(value=20)
        tk.Scale(right, from_=5, to=60, orient="horizontal", variable=self.size_var,
                 bg=PANEL, highlightthickness=0, length=240,
                 command=lambda v: self.new_array()).pack()

        tk.Label(right, text="Speed", font=(FONT, 10, "bold"), bg=PANEL).pack(anchor="w")
        self.speed_var = tk.IntVar(value=50)
        tk.Scale(right, from_=1, to=100, orient="horizontal", variable=self.speed_var,
                 bg=PANEL, highlightthickness=0, length=240).pack()

        buttons = tk.Frame(right, bg=PANEL)
        buttons.pack(fill="x", pady=6)
        self.start_btn = ttk.Button(buttons, text="▶ Start", style="Accent.TButton",
                                    command=self.start_pause)
        self.start_btn.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        ttk.Button(buttons, text="⏭ Step", command=self.step_once).grid(
            row=0, column=1, sticky="ew", padx=2, pady=2)
        ttk.Button(buttons, text="↺ Reset", command=self.reset).grid(
            row=1, column=0, sticky="ew", padx=2, pady=2)
        ttk.Button(buttons, text="🎲 New array", command=self.new_array).grid(
            row=1, column=1, sticky="ew", padx=2, pady=2)
        ttk.Button(buttons, text="📊 Compare all sorts", command=self.compare_all).grid(
            row=2, column=0, columnspan=2, sticky="ew", padx=2, pady=2)
        buttons.columnconfigure(0, weight=1)
        buttons.columnconfigure(1, weight=1)

        tk.Label(right, text="Your own list (comma separated)", font=(FONT, 10, "bold"),
                 bg=PANEL).pack(anchor="w", pady=(4, 0))
        custom = tk.Frame(right, bg=PANEL)
        custom.pack(fill="x")
        self.custom_entry = ttk.Entry(custom, width=22)
        self.custom_entry.insert(0, "38, 7, 91, 15, 62, 3, 50")
        self.custom_entry.pack(side="left", pady=2)
        ttk.Button(custom, text="Load", command=self.load_custom).pack(side="left", padx=4)

        presets = tk.Frame(right, bg=PANEL)
        presets.pack(fill="x", pady=(4, 0))
        tk.Label(presets, text="Try:", bg=PANEL, font=(FONT, 9)).pack(side="left")
        ttk.Button(presets, text="Sorted", width=7,
                   command=lambda: self.preset("sorted")).pack(side="left", padx=1)
        ttk.Button(presets, text="Reversed", width=8,
                   command=lambda: self.preset("reversed")).pack(side="left", padx=1)
        ttk.Button(presets, text="Nearly", width=7,
                   command=lambda: self.preset("nearly")).pack(side="left", padx=1)

        tk.Label(left, text="Pseudocode", font=(FONT, 10, "bold"),
                 bg=BG).pack(anchor="w", pady=(8, 0))
        self.code_box = tk.Listbox(left, font=("Consolas", 10), height=7, width=60,
                                   activestyle="none", bg="#fafafa",
                                   selectbackground="#fafafa", selectforeground="black")
        self.code_box.pack(anchor="w", pady=(0, 10))

    def bind_keys(self):
        self.root.bind("<space>", lambda e: self.key_action(e, self.start_pause))
        self.root.bind("<Right>", lambda e: self.key_action(e, self.step_once))
        self.root.bind("r", lambda e: self.key_action(e, self.reset))

    def key_action(self, event, action):
        # don't trigger shortcuts while the user is typing in a text box
        if isinstance(event.widget, (tk.Entry, ttk.Entry)):
            return
        action()

    # ========================= the data =========================
    def set_data(self, values):
        self.stop()
        values = list(values)   # values might be a generator, which can only be read once
        self.data = list(values)
        self.original = list(values)
        self.clear_marks()
        self.draw()

    def new_array(self):
        n = self.size_var.get()
        self.set_data(random.randint(MIN_VALUE, MAX_VALUE) for _ in range(n))
        self.message.set(f"New random list of {n} numbers. Press Start!")

    def preset(self, kind):
        n = self.size_var.get()
        values = sorted(random.randint(MIN_VALUE, MAX_VALUE) for _ in range(n))
        if kind == "reversed":
            values.reverse()
        elif kind == "nearly":
            # swap a couple of random neighbours
            for _ in range(max(1, n // 10)):
                i = random.randint(0, n - 2)
                values[i], values[i + 1] = values[i + 1], values[i]
        self.set_data(values)
        self.message.set(f"Loaded a {kind} list. See how each algorithm handles it!")

    def load_custom(self):
        text = self.custom_entry.get()
        try:
            values = [int(part) for part in text.replace(" ", "").split(",") if part != ""]
        except ValueError:
            messagebox.showerror("Invalid list", "Please type whole numbers separated by commas,\n"
                                                 "for example: 5, 12, 3, 40")
            return
        if len(values) < 2 or len(values) > 60:
            messagebox.showerror("Invalid list", "Please enter between 2 and 60 numbers.")
            return
        if min(values) < 1 or max(values) > 999:
            messagebox.showerror("Invalid list", "Numbers must be between 1 and 999.")
            return
        self.set_data(values)
        self.message.set(f"Loaded your list of {len(values)} numbers.")

    # ========================= drawing =========================
    def clear_marks(self):
        self.highlight = {}       # index -> color, only for the current step
        self.sorted_idx = set()   # indices that are in their final place
        self.active_range = None  # (low, high) or None
        self.pivot_idx = None
        self.comparisons = 0
        self.swaps = 0
        self.steps = 0
        self.update_stats()
        self.highlight_line(-1)

    def bar_color(self, i):
        if i in self.highlight:
            return self.highlight[i]
        if i in self.sorted_idx:
            return COLORS["sorted"]
        if i == self.pivot_idx:
            return COLORS["pivot"]
        if self.active_range is not None:
            low, high = self.active_range
            if i < low or i > high:
                return COLORS["faded"]
        return COLORS["default"]

    def draw(self):
        c = self.canvas
        c.delete("all")
        n = len(self.data)
        if n == 0:
            return
        bar_w = CANVAS_W / n
        top = max(self.data)
        if self.target is not None and self.is_search():
            top = max(top, self.target)
        gap = 2 if n < 40 else 1

        for i, value in enumerate(self.data):
            x0 = i * bar_w + gap
            x1 = (i + 1) * bar_w - gap
            height = value / top * (CANVAS_H - 40)
            y0 = CANVAS_H - height
            c.create_rectangle(x0, y0, x1, CANVAS_H, fill=self.bar_color(i), outline="")
            if n <= 30:
                c.create_text((x0 + x1) / 2, y0 - 9, text=str(value), font=(FONT, 9))

        # dashed line showing the target for search algorithms
        if self.is_search() and self.target is not None:
            y = CANVAS_H - self.target / top * (CANVAS_H - 40)
            c.create_line(0, y, CANVAS_W, y, dash=(6, 4), fill="#e63946", width=2)
            c.create_text(CANVAS_W - 6, y - 10, text=f"target = {self.target}",
                          anchor="e", fill="#e63946", font=(FONT, 10, "bold"))

    def update_stats(self):
        self.comp_var.set(f"Comparisons: {self.comparisons}")
        self.swap_var.set(f"Swaps / writes: {self.swaps}")
        self.step_var.set(f"Steps: {self.steps}")

    def highlight_line(self, line):
        for i in range(self.code_box.size()):
            if i == line:
                self.code_box.itemconfig(i, bg="#ffe8a3")
            else:
                self.code_box.itemconfig(i, bg="#fafafa")

    # ===================== algorithm selection =====================
    def is_search(self):
        return ALGORITHMS[self.algo_var.get()]["type"] == "search"

    def on_algorithm_change(self):
        self.reset()
        info = ALGORITHMS[self.algo_var.get()]
        best, avg, worst = info["big_o"]
        self.bigo_label.config(text=f"Best {best}   ·   Average {avg}   ·   Worst {worst}")
        self.about_label.config(text=info["about"])
        self.code_box.delete(0, "end")
        for line in info["code"]:
            self.code_box.insert("end", " " + line)
        self.target = None
        # show the target box only for searching
        if info["type"] == "search":
            self.target_frame.pack(anchor="w", pady=(0, 6), after=self.about_label)
        else:
            self.target_frame.pack_forget()
        self.draw()

    def read_target(self):
        text = self.target_entry.get().strip()
        if text == "":
            # no target typed, so pick a random one from the list
            value = random.choice(self.data)
            self.target_entry.insert(0, str(value))
            return value
        try:
            return int(text)
        except ValueError:
            messagebox.showerror("Invalid target", "The target must be a whole number.")
            return None

    def prepare_run(self):
        """Create the generator for the selected algorithm. Returns False if it can't start."""
        name = self.algo_var.get()
        info = ALGORITHMS[name]
        self.clear_marks()
        self.finished = False

        if info["type"] == "search":
            target = self.read_target()
            if target is None:
                return False
            self.target = target
            if name == "Binary Search" and self.data != sorted(self.data):
                self.data.sort()
                self.original = list(self.data)
                messagebox.showinfo("Binary Search",
                                    "Binary search only works on a sorted list,\n"
                                    "so the list has been sorted first.")
            self.gen = info["func"](self.data, target)
        else:
            self.gen = info["func"](self.data)
        return True

    # ======================= running the steps =======================
    def delay(self):
        # speed 1 -> 500 ms per step, speed 100 -> 5 ms per step
        return 505 - self.speed_var.get() * 5

    def start_pause(self):
        if self.running:
            self.stop()
            self.message.set("Paused. Press Start to continue or Step to go one step.")
            return
        if self.finished:
            self.reset()
        if self.gen is None and not self.prepare_run():
            return
        self.running = True
        self.start_btn.config(text="⏸ Pause")
        self.loop()

    def stop(self):
        self.running = False
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.start_btn.config(text="▶ Start")

    def step_once(self):
        self.stop()
        if self.finished:
            self.reset()
        if self.gen is None and not self.prepare_run():
            return
        self.next_step()

    def loop(self):
        if not self.running:
            return
        if self.next_step():
            self.after_id = self.root.after(self.delay(), self.loop)

    def next_step(self):
        """Run one step of the algorithm. Returns True if there are more steps."""
        try:
            s = next(self.gen)
        except StopIteration:
            self.finish("done")
            return False
        self.apply_step(s)
        if s["kind"] in ("done", "found", "notfound"):
            self.finish(s["kind"])
            return False
        return True

    def apply_step(self, s):
        kind = s["kind"]
        idx = s["indices"]
        self.highlight = {}
        self.steps += 1

        if kind in ("compare", "check"):
            self.comparisons += 1
            for i in idx:
                self.highlight[i] = COLORS["compare"]
        elif kind in ("swap", "write"):
            self.swaps += 1
            for i in idx:
                self.highlight[i] = COLORS["swap"]
        elif kind == "sorted":
            self.sorted_idx.update(idx)
            if self.pivot_idx is not None:
                self.pivot_idx = None
        elif kind == "pivot":
            self.pivot_idx = idx[0]
        elif kind == "newmin":
            self.pivot_idx = idx[0]
        elif kind == "pick":
            self.highlight[idx[0]] = COLORS["pick"]
        elif kind == "range":
            self.active_range = idx
        elif kind == "found":
            self.active_range = None
            self.highlight[idx[0]] = COLORS["sorted"]

        self.message.set(s["msg"])
        self.highlight_line(s["line"])
        self.update_stats()
        self.draw()

    def finish(self, kind):
        self.stop()
        self.gen = None
        self.finished = True
        self.pivot_idx = None
        if kind == "notfound":
            self.active_range = None
            self.msg_label.config(bg="#ffd6d6")
            self.draw()
        elif kind == "found":
            self.msg_label.config(bg="#d4f5e9")
        else:
            # sorted: sweep green from left to right as a little celebration
            self.active_range = None
            self.highlight = {}
            self.msg_label.config(bg="#d4f5e9")
            self.message.set(f"Sorted! {self.comparisons} comparisons and "
                             f"{self.swaps} swaps/writes in {self.steps} steps.")
            self.sweep(0)

    def sweep(self, i):
        if i >= len(self.data) or not self.finished:
            return
        self.sorted_idx.add(i)
        self.draw()
        self.after_id = self.root.after(15, lambda: self.sweep(i + 1))

    def reset(self):
        self.stop()
        self.gen = None
        self.finished = False
        self.data = list(self.original)
        self.clear_marks()
        self.msg_label.config(bg="#e9ecf5")
        self.message.set("Reset to the starting list. Press Start!")
        self.draw()

    # ======================= compare all sorts =======================
    def compare_all(self):
        self.stop()
        start = list(self.original)
        results = []
        for name in SORTING:
            copy = list(start)
            stats = run_to_end(ALGORITHMS[name]["func"], copy)
            ok = copy == sorted(start)
            results.append((name, stats["comparisons"], stats["swaps"], stats["steps"], ok))

        win = tk.Toplevel(self.root)
        win.title("Compare all sorting algorithms")
        win.configure(bg=PANEL, padx=14, pady=12)
        tk.Label(win, text=f"Same list of {len(start)} numbers, every sorting algorithm",
                 font=(FONT, 12, "bold"), bg=PANEL).pack(anchor="w")

        table = ttk.Treeview(win, columns=("comp", "swap", "steps", "ok"),
                             height=len(results))
        table.heading("#0", text="Algorithm")
        table.heading("comp", text="Comparisons")
        table.heading("swap", text="Swaps / writes")
        table.heading("steps", text="Total steps")
        table.heading("ok", text="Correct?")
        table.column("#0", width=140)
        for col in ("comp", "swap", "steps", "ok"):
            table.column(col, width=110, anchor="center")
        for name, comp, swaps, steps, ok in results:
            table.insert("", "end", text=name,
                         values=(comp, swaps, steps, "✔" if ok else "✘"))
        table.pack(pady=8)

        # simple horizontal bar chart of total work (comparisons + swaps)
        chart = tk.Canvas(win, width=580, height=40 * len(results) + 10,
                          bg=PANEL, highlightthickness=0)
        chart.pack()
        most = max(comp + swaps for _, comp, swaps, _, _ in results) or 1
        best = min(results, key=lambda r: r[1] + r[2])
        for row, (name, comp, swaps, _, _) in enumerate(results):
            y = 10 + row * 40
            total = comp + swaps
            length = total / most * 400
            color = COLORS["sorted"] if name == best[0] else COLORS["default"]
            chart.create_text(130, y + 14, text=name, anchor="e", font=(FONT, 10))
            chart.create_rectangle(140, y, 140 + length, y + 28, fill=color, outline="")
            chart.create_text(146 + length, y + 14, text=str(total), anchor="w",
                              font=(FONT, 9))

        tk.Label(win, bg=PANEL, font=(FONT, 10), fg="#22223b", justify="left",
                 text=f"Least total work on this list: {best[0]}.\n"
                      "Tip: try the Sorted / Reversed / Nearly buttons and compare again!"
                 ).pack(anchor="w", pady=(6, 0))


def main():
    root = tk.Tk()
    VisualizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
