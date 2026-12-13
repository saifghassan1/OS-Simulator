"""Tkinter view for Requirement I: CPU Scheduling Algorithms."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import List

from cpu_scheduling import (
    ProcessInput,
    SchedulingResult,
    simulate_all_cpu_algorithms,
    simulate_fcfs,
    simulate_round_robin,
    simulate_sjf_non_preemptive,
    simulate_sjf_preemptive,
)
from ui_theme import (
    FONT_BODY,
    FONT_H3,
    FONT_SMALL,
    PALETTE,
    color_for_pid,
    create_treeview,
    make_card,
)


class CPUSchedulingView(ttk.Frame):
    """Interactive simulator for FCFS, SJF (NP & P), and Round Robin."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, style="App.TFrame")
        self._row_vars: List[tuple[tk.StringVar, tk.StringVar, tk.StringVar]] = []
        self._build_ui()
        self.load_sample()

    def _build_ui(self) -> None:
        # Left pane: Inputs
        container = ttk.Frame(self, style="App.TFrame")
        container.pack(fill="both", expand=True, padx=16, pady=12)
        container.columnconfigure(0, weight=0)
        container.columnconfigure(1, weight=1)
        container.rowconfigure(0, weight=1)

        input_card = make_card(container, padding=14)
        input_card.grid(row=0, column=0, sticky="ns", padx=(0, 12))

        ttk.Label(input_card, text="CPU Scheduling Input", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        # Process count & quantum controls
        ctrl_frame = tk.Frame(input_card, bg=PALETTE["surface"])
        ctrl_frame.pack(fill="x", pady=(0, 8))

        tk.Label(ctrl_frame, text="Processes:", bg=PALETTE["surface"], fg=PALETTE["text"], font=FONT_BODY).grid(
            row=0, column=0, sticky="w"
        )
        self.count_var = tk.StringVar(value="4")
        count_spin = ttk.Spinbox(ctrl_frame, from_=1, to=20, textvariable=self.count_var, width=5)
        count_spin.grid(row=0, column=1, padx=(6, 6))
        ttk.Button(ctrl_frame, text="Apply", style="Secondary.TButton", command=self._apply_row_count).grid(
            row=0, column=2, padx=(0, 10)
        )

        tk.Label(ctrl_frame, text="RR Quantum:", bg=PALETTE["surface"], fg=PALETTE["text"], font=FONT_BODY).grid(
            row=0, column=3, sticky="w"
        )
        self.quantum_var = tk.StringVar(value="2")
        ttk.Entry(ctrl_frame, textvariable=self.quantum_var, width=5).grid(row=0, column=4, padx=(6, 0))

        # Scrollable process entry table
        table_header = tk.Frame(input_card, bg=PALETTE["navy"])
        table_header.pack(fill="x", pady=(4, 0))
        for col_idx, (title, width) in enumerate([("PID", 7), ("Arrival*", 9), ("Burst", 9)]):
            tk.Label(
                table_header,
                text=title,
                bg=PALETTE["navy"],
                fg="#FFFFFF",
                font=("Helvetica", 9, "bold"),
                width=width,
                pady=5,
            ).grid(row=0, column=col_idx, padx=2)

        rows_outer = tk.Frame(
            input_card,
            bg=PALETTE["surface"],
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
        )
        rows_outer.pack(fill="both", expand=True)

        self._rows_canvas = tk.Canvas(
            rows_outer, bg=PALETTE["surface"], highlightthickness=0, width=255, height=230
        )
        rows_vsb = ttk.Scrollbar(rows_outer, orient="vertical", command=self._rows_canvas.yview)
        self._rows_inner = tk.Frame(self._rows_canvas, bg=PALETTE["surface"])
        self._rows_inner.bind(
            "<Configure>",
            lambda _e: self._rows_canvas.configure(scrollregion=self._rows_canvas.bbox("all")),
        )
        self._rows_canvas.create_window((0, 0), window=self._rows_inner, anchor="nw")
        self._rows_canvas.configure(yscrollcommand=rows_vsb.set)
        self._rows_canvas.pack(side="left", fill="both", expand=True)
        rows_vsb.pack(side="right", fill="y")

        ttk.Label(
            input_card,
            text="* Blank arrival time defaults to 0.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(6, 8))

        # Preset / Clear buttons
        preset_row = tk.Frame(input_card, bg=PALETTE["surface"])
        preset_row.pack(fill="x", pady=(0, 10))
        ttk.Button(preset_row, text="Load Sample", style="Secondary.TButton", command=self.load_sample).pack(
            side="left", expand=True, fill="x", padx=(0, 4)
        )
        ttk.Button(preset_row, text="Clear", style="Secondary.TButton", command=self._clear_inputs).pack(
            side="left", expand=True, fill="x", padx=(4, 0)
        )

        # Algorithm Action Buttons
        ttk.Label(input_card, text="Select Algorithm to Simulate", style="Section.TLabel").pack(
            anchor="w", pady=(2, 6)
        )
        actions = [
            ("Run FCFS", lambda: self.run_single("FCFS"), "Secondary.TButton"),
            ("Run SJF (Non-Preemptive)", lambda: self.run_single("SJF_NP"), "Secondary.TButton"),
            ("Run SJF (Preemptive / SRTF)", lambda: self.run_single("SJF_P"), "Secondary.TButton"),
            ("Run Round Robin (RR)", lambda: self.run_single("RR"), "Secondary.TButton"),
            ("Run & Compare All 4", self.run_all, "Primary.TButton"),
        ]
        for label, cmd, style_name in actions:
            ttk.Button(input_card, text=label, style=style_name, command=cmd).pack(
                fill="x", pady=3
            )

        # Right pane: Output (Summary + Notebook/Result)
        output_card = make_card(container, padding=14)
        output_card.grid(row=0, column=1, sticky="nsew")

        header_bar = tk.Frame(output_card, bg=PALETTE["surface"])
        header_bar.pack(fill="x", pady=(0, 8))
        ttk.Label(header_bar, text="Simulation Output", style="CardTitle.TLabel").pack(side="left")
        self.subtitle_label = ttk.Label(
            header_bar,
            text="Configure processes and choose an algorithm to view tables and Gantt charts.",
            style="Muted.TLabel",
        )
        self.subtitle_label.pack(side="right")

        self.result_host = tk.Frame(output_card, bg=PALETTE["surface"])
        self.result_host.pack(fill="both", expand=True)

    def _rebuild_rows(self, rows_data: List[tuple[str, str, str]]) -> None:
        for widget in self._rows_inner.winfo_children():
            widget.destroy()
        self._row_vars.clear()

        for r_idx, (pid, at, bt) in enumerate(rows_data):
            pid_var = tk.StringVar(value=pid)
            at_var = tk.StringVar(value=at)
            bt_var = tk.StringVar(value=bt)
            self._row_vars.append((pid_var, at_var, bt_var))

            bg = "#FFFFFF" if r_idx % 2 == 0 else PALETTE["surface_alt"]
            row_frame = tk.Frame(self._rows_inner, bg=bg, pady=3)
            row_frame.pack(fill="x")

            ttk.Entry(row_frame, textvariable=pid_var, width=7, justify="center").pack(side="left", padx=3)
            ttk.Entry(row_frame, textvariable=at_var, width=9, justify="center").pack(side="left", padx=3)
            ttk.Entry(row_frame, textvariable=bt_var, width=9, justify="center").pack(side="left", padx=3)

        self.count_var.set(str(len(rows_data)))

    def _apply_row_count(self) -> None:
        try:
            target = int(self.count_var.get().strip())
            if target < 1 or target > 30:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Count", "Number of processes must be an integer between 1 and 30.")
            return

        current = [(p.get(), a.get(), b.get()) for p, a, b in self._row_vars]
        if target <= len(current):
            self._rebuild_rows(current[:target])
        else:
            extended = list(current)
            for idx in range(len(current), target):
                extended.append((f"P{idx + 1}", "0", ""))
            self._rebuild_rows(extended)

    def load_sample(self) -> None:
        sample = [
            ("P1", "0", "8"),
            ("P2", "1", "4"),
            ("P3", "2", "9"),
            ("P4", "3", "5"),
        ]
        self.quantum_var.set("3")
        self._rebuild_rows(sample)
        self.run_all()

    def _clear_inputs(self) -> None:
        n = max(1, len(self._row_vars))
        self._rebuild_rows([(f"P{i + 1}", "", "") for i in range(n)])

    def _read_inputs(self) -> tuple[List[ProcessInput], int]:
        processes: List[ProcessInput] = []
        for idx, (pid_var, at_var, bt_var) in enumerate(self._row_vars):
            pid = pid_var.get().strip() or f"P{idx + 1}"
            at_raw = at_var.get().strip()
            bt_raw = bt_var.get().strip()

            # Requirement C.I.2: 0 will be considered for not given arrival time.
            try:
                arrival = 0 if at_raw == "" else int(at_raw)
            except ValueError as exc:
                raise ValueError(f"Arrival time for {pid} must be an integer (or blank for 0).") from exc

            try:
                burst = int(bt_raw)
            except ValueError as exc:
                raise ValueError(f"Burst time for {pid} must be a positive integer.") from exc

            processes.append(ProcessInput(pid=pid, arrival_time=arrival, burst_time=burst))

        try:
            quantum = int(self.quantum_var.get().strip())
        except ValueError as exc:
            raise ValueError("Round Robin quantum must be a positive integer.") from exc

        return processes, quantum

    def _clear_result_host(self) -> None:
        for child in self.result_host.winfo_children():
            child.destroy()

    def run_single(self, algo_key: str) -> None:
        try:
            processes, quantum = self._read_inputs()
            if algo_key == "FCFS":
                result = simulate_fcfs(processes)
            elif algo_key == "SJF_NP":
                result = simulate_sjf_non_preemptive(processes)
            elif algo_key == "SJF_P":
                result = simulate_sjf_preemptive(processes)
            elif algo_key == "RR":
                result = simulate_round_robin(processes, quantum)
            else:
                raise ValueError(f"Unknown algorithm key: {algo_key}")
        except ValueError as exc:
            messagebox.showerror("Input Error", str(exc))
            return

        self._clear_result_host()
        self.subtitle_label.configure(text=result.algorithm)
        self._render_single_result(self.result_host, result)

    def run_all(self) -> None:
        try:
            processes, quantum = self._read_inputs()
            results = simulate_all_cpu_algorithms(processes, quantum)
        except ValueError as exc:
            messagebox.showerror("Input Error", str(exc))
            return

        self._clear_result_host()
        self.subtitle_label.configure(text=f"Comparing All 4 Algorithms (RR Quantum = {quantum})")

        notebook = ttk.Notebook(self.result_host)
        notebook.pack(fill="both", expand=True)

        tab_names = ["FCFS", "SJF (Non-Preemptive)", "SJF (Preemptive)", f"Round Robin (q={quantum})"]
        for title, res in zip(tab_names, results):
            tab = ttk.Frame(notebook, style="Card.TFrame")
            notebook.add(tab, text=title)
            self._render_single_result(tab, res)

        summary_tab = ttk.Frame(notebook, style="Card.TFrame")
        notebook.add(summary_tab, text="Comparison Summary")
        self._render_comparison_tab(summary_tab, results)

    def _render_single_result(self, parent: tk.Misc, result: SchedulingResult) -> None:
        # KPI Strip for Averages
        kpi_frame = tk.Frame(parent, bg=PALETTE["surface"])
        kpi_frame.pack(fill="x", pady=(8, 10))

        self._make_kpi(
            kpi_frame,
            "Algorithm",
            result.algorithm,
            PALETTE["navy"],
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._make_kpi(
            kpi_frame,
            "Average Waiting Time",
            f"{result.average_waiting_time:.2f}",
            PALETTE["accent"],
        ).pack(side="left", fill="x", expand=True, padx=6)
        self._make_kpi(
            kpi_frame,
            "Average Turnaround Time",
            f"{result.average_turnaround_time:.2f}",
            PALETTE["success"],
        ).pack(side="left", fill="x", expand=True, padx=(6, 0))

        # Tabulated Process Metrics
        ttk.Label(parent, text="Process Scheduling Table", style="Section.TLabel").pack(
            anchor="w", pady=(2, 4)
        )
        columns = [
            ("pid", "Process ID", 95),
            ("at", "Arrival Time", 105),
            ("bt", "Burst Time", 100),
            ("ct", "Completion Time", 125),
            ("wt", "Waiting Time", 110),
            ("tat", "Turnaround Time", 125),
        ]
        table_box, tree = create_treeview(parent, columns, height=min(8, len(result.process_results) + 1))
        table_box.pack(fill="x", pady=(0, 12))

        for row in result.process_results:
            tree.insert(
                "",
                "end",
                values=(
                    row.pid,
                    row.arrival_time,
                    row.burst_time,
                    row.completion_time,
                    row.waiting_time,
                    row.turnaround_time,
                ),
            )
        tree.insert(
            "",
            "end",
            values=(
                "AVERAGE",
                "-",
                "-",
                "-",
                f"{result.average_waiting_time:.2f}",
                f"{result.average_turnaround_time:.2f}",
            ),
            tags=("avg",),
        )
        tree.tag_configure("avg", background=PALETTE["surface_alt"], font=("Helvetica", 10, "bold"))

        # Gantt Chart Section
        ttk.Label(parent, text="Gantt Chart", style="Section.TLabel").pack(anchor="w", pady=(2, 4))
        self._draw_gantt_chart(parent, result)

    def _make_kpi(self, parent: tk.Misc, label: str, value: str, color: str) -> tk.Frame:
        box = tk.Frame(
            parent,
            bg=PALETTE["surface_alt"],
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
            padx=10,
            pady=8,
        )
        tk.Label(box, text=label, bg=PALETTE["surface_alt"], fg=PALETTE["muted"], font=FONT_SMALL).pack(
            anchor="w"
        )
        tk.Label(box, text=value, bg=PALETTE["surface_alt"], fg=color, font=("Helvetica", 12, "bold")).pack(
            anchor="w", pady=(2, 0)
        )
        return box

    def _draw_gantt_chart(self, parent: tk.Misc, result: SchedulingResult) -> None:
        gantt_wrap = tk.Frame(
            parent,
            bg="#FFFFFF",
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
            padx=6,
            pady=6,
        )
        gantt_wrap.pack(fill="both", expand=True)

        canvas = tk.Canvas(gantt_wrap, bg="#FFFFFF", height=130, highlightthickness=0)
        hsb = ttk.Scrollbar(gantt_wrap, orient="horizontal", command=canvas.xview)
        canvas.configure(xscrollcommand=hsb.set)
        canvas.pack(fill="x", expand=True)
        hsb.pack(fill="x", pady=(4, 0))

        blocks = result.gantt_chart
        pid_order = [r.pid for r in result.process_results]

        left_pad = 24
        right_pad = 28
        top_y = 24
        bar_h = 52
        min_block_w = 54
        px_per_unit = 26

        widths = [max(min_block_w, (b.end - b.start) * px_per_unit) for b in blocks]

        # Scale the chart down so the whole timeline fits the visible width.
        gantt_wrap.update_idletasks()
        available_w = max(gantt_wrap.winfo_width() - 14, 600)
        drawable_w = available_w - left_pad - right_pad
        if widths and sum(widths) > drawable_w:
            scale = drawable_w / sum(widths)
            widths = [w * scale for w in widths]
        total_w = left_pad + sum(widths) + right_pad

        x = left_pad
        for blk, w in zip(blocks, widths):
            if blk.is_idle:
                fill = PALETTE["idle_bg"]
                fg = PALETTE["idle_fg"]
                outline = "#94A3B8"
            else:
                fill = color_for_pid(blk.pid, pid_order)
                fg = "#FFFFFF"
                outline = PALETTE["navy"]

            canvas.create_rectangle(x, top_y, x + w, top_y + bar_h, fill=fill, outline=outline, width=1.5)
            duration = blk.end - blk.start
            label = f"{blk.pid}\n({duration})" if w >= 58 else blk.pid
            canvas.create_text(
                x + w / 2,
                top_y + bar_h / 2,
                text=label,
                fill=fg,
                font=("Helvetica", 9, "bold"),
                justify="center",
            )

            # Start timestamp tick
            canvas.create_line(x, top_y + bar_h, x, top_y + bar_h + 7, fill=PALETTE["navy"])
            canvas.create_text(
                x,
                top_y + bar_h + 18,
                text=str(blk.start),
                fill=PALETTE["text"],
                font=FONT_SMALL,
            )
            x += w

        # Final end timestamp
        if blocks:
            canvas.create_line(x, top_y + bar_h, x, top_y + bar_h + 7, fill=PALETTE["navy"])
            canvas.create_text(
                x,
                top_y + bar_h + 18,
                text=str(blocks[-1].end),
                fill=PALETTE["text"],
                font=FONT_SMALL,
            )

        canvas.configure(scrollregion=(0, 0, max(total_w, 600), 130))

    def _render_comparison_tab(self, parent: tk.Misc, results: List[SchedulingResult]) -> None:
        ttk.Label(
            parent,
            text="CPU Scheduling Algorithms Comparison",
            style="Section.TLabel",
        ).pack(anchor="w", pady=(8, 6))

        columns = [
            ("algo", "Algorithm", 230),
            ("awt", "Average Waiting Time", 170),
            ("atat", "Average Turnaround Time", 180),
            ("finish", "Total Completion Time", 160),
        ]
        table_box, tree = create_treeview(parent, columns, height=5)
        table_box.pack(fill="x", pady=(0, 12))

        best_wt = min(r.average_waiting_time for r in results)
        for res in results:
            finish = res.gantt_chart[-1].end if res.gantt_chart else 0
            tag = ("best",) if abs(res.average_waiting_time - best_wt) < 1e-9 else ()
            tree.insert(
                "",
                "end",
                values=(
                    res.algorithm,
                    f"{res.average_waiting_time:.2f}",
                    f"{res.average_turnaround_time:.2f}",
                    finish,
                ),
                tags=tag,
            )
        tree.tag_configure("best", background=PALETTE["success_bg"])

        # Stacked mini Gantt previews for visual comparison
        ttk.Label(parent, text="Gantt Chart Comparison", style="Section.TLabel").pack(
            anchor="w", pady=(4, 4)
        )
        canvas = tk.Canvas(
            parent,
            bg="#FFFFFF",
            height=260,
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
        )
        canvas.pack(fill="both", expand=True)

        pid_order = [r.pid for r in results[0].process_results]
        max_end = max((r.gantt_chart[-1].end for r in results if r.gantt_chart), default=1)
        left_label_w = 185
        chart_w = 430
        y = 18

        for res in results:
            short_name = res.algorithm.split("(")[0].strip()
            if res.quantum is not None:
                short_name = f"Round Robin (q={res.quantum})"
            elif "Non-Preemptive" in res.algorithm:
                # Must be checked before "Preemptive", which is a substring of it.
                short_name = "SJF (Non-Preemptive)"
            elif "Preemptive" in res.algorithm:
                short_name = "SJF (Preemptive)"

            canvas.create_text(
                14,
                y + 18,
                text=short_name,
                anchor="w",
                fill=PALETTE["navy"],
                font=FONT_H3,
            )

            for blk in res.gantt_chart:
                x1 = left_label_w + (blk.start / max_end) * chart_w
                x2 = left_label_w + (blk.end / max_end) * chart_w
                fill = PALETTE["idle_bg"] if blk.is_idle else color_for_pid(blk.pid, pid_order)
                fg = PALETTE["idle_fg"] if blk.is_idle else "#FFFFFF"
                canvas.create_rectangle(x1, y + 4, x2, y + 34, fill=fill, outline="#FFFFFF", width=1)
                if x2 - x1 >= 24:
                    canvas.create_text(
                        (x1 + x2) / 2,
                        y + 19,
                        text=blk.pid,
                        fill=fg,
                        font=("Helvetica", 8, "bold"),
                    )
            canvas.create_text(
                left_label_w + chart_w + 10,
                y + 19,
                text=f"AWT={res.average_waiting_time:.2f}",
                anchor="w",
                fill=PALETTE["muted"],
                font=FONT_SMALL,
            )
            y += 58
