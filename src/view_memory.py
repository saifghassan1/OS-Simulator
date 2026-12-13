"""Tkinter view for Requirement II: Contiguous Memory Allocation."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import List

from memory_allocation import (
    MemoryAllocationResult,
    MemoryProcessInput,
    simulate_all_memory_strategies,
    simulate_memory_allocation,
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


def _parse_int_list(raw: str, field_name: str) -> List[int]:
    tokens = [tok.strip() for tok in raw.replace(",", " ").split() if tok.strip()]
    if not tokens:
        raise ValueError(f"{field_name} cannot be empty.")
    values: List[int] = []
    for tok in tokens:
        try:
            values.append(int(tok))
        except ValueError as exc:
            raise ValueError(f"Invalid integer '{tok}' in {field_name}.") from exc
    return values


class MemoryAllocationView(ttk.Frame):
    """Interactive simulator for First Fit, Best Fit, and Worst Fit memory allocation."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, style="App.TFrame")
        self._build_ui()
        self.load_sample()

    def _build_ui(self) -> None:
        container = ttk.Frame(self, style="App.TFrame")
        container.pack(fill="both", expand=True, padx=16, pady=12)
        container.columnconfigure(0, weight=0)
        container.columnconfigure(1, weight=1)
        container.rowconfigure(0, weight=1)

        # Left Pane: Inputs
        input_card = make_card(container, padding=14)
        input_card.grid(row=0, column=0, sticky="ns", padx=(0, 12))

        ttk.Label(input_card, text="Memory Allocation Input", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 10)
        )

        ttk.Label(
            input_card,
            text="Free Memory Blocks (KB, comma or space separated):",
            style="Section.TLabel",
        ).pack(anchor="w")
        self.blocks_var = tk.StringVar()
        ttk.Entry(input_card, textvariable=self.blocks_var, width=34).pack(fill="x", pady=(4, 10))

        ttk.Label(
            input_card,
            text="Process Memory Requests (KB, comma or space separated):",
            style="Section.TLabel",
        ).pack(anchor="w")
        self.procs_var = tk.StringVar()
        ttk.Entry(input_card, textvariable=self.procs_var, width=34).pack(fill="x", pady=(4, 4))
        ttk.Label(
            input_card,
            text="Processes are automatically labeled P1, P2, P3...",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(0, 10))

        self.split_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            input_card,
            text="Split free block after allocation (Variable Partition)",
            variable=self.split_var,
        ).pack(anchor="w", pady=(0, 10))

        preset_row = tk.Frame(input_card, bg=PALETTE["surface"])
        preset_row.pack(fill="x", pady=(0, 12))
        ttk.Button(preset_row, text="Load Sample", style="Secondary.TButton", command=self.load_sample).pack(
            side="left", expand=True, fill="x", padx=(0, 4)
        )
        ttk.Button(preset_row, text="Clear", style="Secondary.TButton", command=self._clear_inputs).pack(
            side="left", expand=True, fill="x", padx=(4, 0)
        )

        ttk.Label(input_card, text="Allocation Technique", style="Section.TLabel").pack(
            anchor="w", pady=(2, 6)
        )
        for label, strategy in [
            ("1. Worst Fit", "Worst Fit"),
            ("2. Best Fit", "Best Fit"),
            ("3. First Fit", "First Fit"),
        ]:
            ttk.Button(
                input_card,
                text=label,
                style="Secondary.TButton",
                command=lambda s=strategy: self.run_single(s),
            ).pack(fill="x", pady=3)

        ttk.Button(
            input_card,
            text="Compare All 3 Techniques",
            style="Primary.TButton",
            command=self.run_all,
        ).pack(fill="x", pady=(8, 0))

        # Right Pane: Results
        output_card = make_card(container, padding=14)
        output_card.grid(row=0, column=1, sticky="nsew")

        header_bar = tk.Frame(output_card, bg=PALETTE["surface"])
        header_bar.pack(fill="x", pady=(0, 8))
        ttk.Label(header_bar, text="Memory Allocation Output", style="CardTitle.TLabel").pack(side="left")
        self.subtitle_label = ttk.Label(
            header_bar,
            text="Select Worst Fit, Best Fit, First Fit, or Compare All.",
            style="Muted.TLabel",
        )
        self.subtitle_label.pack(side="right")

        self.result_host = tk.Frame(output_card, bg=PALETTE["surface"])
        self.result_host.pack(fill="both", expand=True)

    def load_sample(self) -> None:
        self.blocks_var.set("100, 500, 200, 300, 600")
        self.procs_var.set("212, 417, 112, 426")
        self.split_var.set(True)
        self.run_all()

    def _clear_inputs(self) -> None:
        self.blocks_var.set("")
        self.procs_var.set("")

    def _read_inputs(self) -> tuple[List[int], List[MemoryProcessInput], bool]:
        blocks = _parse_int_list(self.blocks_var.get(), "Free Memory Blocks")
        proc_sizes = _parse_int_list(self.procs_var.get(), "Process Memory Requests")
        processes = [MemoryProcessInput(pid=f"P{i + 1}", size=sz) for i, sz in enumerate(proc_sizes)]
        return blocks, processes, self.split_var.get()

    def _clear_result_host(self) -> None:
        for child in self.result_host.winfo_children():
            child.destroy()

    def run_single(self, strategy: str) -> None:
        try:
            blocks, processes, allow_split = self._read_inputs()
            result = simulate_memory_allocation(blocks, processes, strategy, allow_splitting=allow_split)
        except ValueError as exc:
            messagebox.showerror("Input Error", str(exc))
            return

        self._clear_result_host()
        mode_text = "Variable Partition (Split)" if allow_split else "Fixed Partition"
        self.subtitle_label.configure(text=f"{strategy} — {mode_text}")
        self._render_single_result(self.result_host, result)

    def run_all(self) -> None:
        try:
            blocks, processes, allow_split = self._read_inputs()
            results = simulate_all_memory_strategies(blocks, processes, allow_splitting=allow_split)
        except ValueError as exc:
            messagebox.showerror("Input Error", str(exc))
            return

        self._clear_result_host()
        mode_text = "Variable Partition (Split)" if allow_split else "Fixed Partition"
        self.subtitle_label.configure(text=f"Comparing First Fit, Best Fit, and Worst Fit ({mode_text})")

        notebook = ttk.Notebook(self.result_host)
        notebook.pack(fill="both", expand=True)

        # Order: Worst Fit, Best Fit, First Fit, plus Comparison Summary
        by_name = {r.strategy: r for r in results}
        for name in ("First Fit", "Best Fit", "Worst Fit"):
            tab = ttk.Frame(notebook, style="Card.TFrame")
            notebook.add(tab, text=name)
            self._render_single_result(tab, by_name[name])

        comp_tab = ttk.Frame(notebook, style="Card.TFrame")
        notebook.add(comp_tab, text="Comparison Summary")
        self._render_comparison(comp_tab, [by_name["Worst Fit"], by_name["Best Fit"], by_name["First Fit"]])

    def _render_single_result(self, parent: tk.Misc, result: MemoryAllocationResult) -> None:
        kpi_row = tk.Frame(parent, bg=PALETTE["surface"])
        kpi_row.pack(fill="x", pady=(8, 10))

        utilization = (result.allocated_memory / result.total_memory * 100) if result.total_memory else 0.0
        kpis = [
            ("Total Memory", f"{result.total_memory} KB", PALETTE["navy"]),
            ("Allocated", f"{result.allocated_memory} KB ({utilization:.1f}%)", PALETTE["accent"]),
            ("Free Remaining", f"{result.free_memory} KB", PALETTE["success"]),
            (
                "Processes Fitted",
                f"{result.allocated_count} / {len(result.allocations)}",
                PALETTE["success"] if result.unallocated_count == 0 else PALETTE["danger"],
            ),
        ]
        for idx, (label, val, col) in enumerate(kpis):
            box = tk.Frame(
                kpi_row,
                bg=PALETTE["surface_alt"],
                highlightbackground=PALETTE["border"],
                highlightthickness=1,
                padx=10,
                pady=8,
            )
            box.pack(side="left", fill="x", expand=True, padx=(0 if idx == 0 else 5, 0 if idx == 3 else 5))
            tk.Label(box, text=label, bg=PALETTE["surface_alt"], fg=PALETTE["muted"], font=FONT_SMALL).pack(
                anchor="w"
            )
            tk.Label(box, text=val, bg=PALETTE["surface_alt"], fg=col, font=("Helvetica", 11, "bold")).pack(
                anchor="w", pady=(2, 0)
            )

        ttk.Label(parent, text="Process Allocation Table", style="Section.TLabel").pack(
            anchor="w", pady=(2, 4)
        )
        columns = [
            ("pid", "Process", 80),
            ("psize", "Size (KB)", 90),
            ("status", "Status", 110),
            ("block", "Assigned Block", 115),
            ("addr", "Start Addr", 95),
            ("bsize", "Block Size", 95),
            ("rem", "Remaining / Frag", 125),
        ]
        table_box, tree = create_treeview(parent, columns, height=min(7, len(result.allocations) + 1))
        table_box.pack(fill="x", pady=(0, 12))

        for alloc in result.allocations:
            status = "Allocated" if alloc.allocated else "Not Allocated"
            addr = str(alloc.start_address) if alloc.start_address is not None else "-"
            bsize = f"{alloc.block_size_before} KB" if alloc.block_size_before is not None else "-"
            rem = f"{alloc.remaining_in_block} KB" if alloc.remaining_in_block is not None else "-"
            tag = ("ok",) if alloc.allocated else ("fail",)
            tree.insert(
                "",
                "end",
                values=(
                    alloc.pid,
                    f"{alloc.process_size} KB",
                    status,
                    alloc.block_label,
                    addr,
                    bsize,
                    rem,
                ),
                tags=tag,
            )
        tree.tag_configure("ok", background="#FFFFFF")
        tree.tag_configure("fail", background=PALETTE["danger_bg"], foreground=PALETTE["danger"])

        ttk.Label(parent, text="Contiguous Memory Block Layout", style="Section.TLabel").pack(
            anchor="w", pady=(2, 4)
        )
        self._draw_memory_map(parent, result)

    def _draw_memory_map(self, parent: tk.Misc, result: MemoryAllocationResult, height: int = 125) -> None:
        canvas = tk.Canvas(
            parent,
            bg="#FFFFFF",
            height=height,
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
        )
        canvas.pack(fill="both", expand=True)

        pid_order = [a.pid for a in result.allocations]
        total = max(1, result.total_memory)
        left_pad = 20
        draw_w = 650
        bar_y = 28
        bar_h = 54

        for seg in result.memory_segments:
            x1 = left_pad + (seg.start_address / total) * draw_w
            x2 = left_pad + ((seg.start_address + seg.size) / total) * draw_w
            if seg.is_free:
                fill = PALETTE["idle_bg"]
                fg = PALETTE["idle_fg"]
                text = f"FREE\n{seg.size}"
            else:
                fill = color_for_pid(seg.pid or "P", pid_order)
                fg = "#FFFFFF"
                text = f"{seg.pid}\n({seg.size})"

            canvas.create_rectangle(x1, bar_y, x2, bar_y + bar_h, fill=fill, outline=PALETTE["navy"], width=1.5)
            if x2 - x1 >= 34:
                canvas.create_text(
                    (x1 + x2) / 2,
                    bar_y + bar_h / 2,
                    text=text,
                    fill=fg,
                    font=("Helvetica", 8, "bold"),
                    justify="center",
                )
            elif x2 - x1 >= 18:
                canvas.create_text(
                    (x1 + x2) / 2,
                    bar_y + bar_h / 2,
                    text=seg.pid or "F",
                    fill=fg,
                    font=("Helvetica", 8, "bold"),
                )

            canvas.create_text(
                x1,
                bar_y + bar_h + 14,
                text=str(seg.start_address),
                fill=PALETTE["muted"],
                font=FONT_SMALL,
            )

        # End address & legend
        canvas.create_text(
            left_pad + draw_w,
            bar_y + bar_h + 14,
            text=str(result.total_memory),
            fill=PALETTE["muted"],
            font=FONT_SMALL,
        )
        canvas.create_text(
            left_pad,
            12,
            text="Memory Address Space (KB) — Shaded = Allocated Process, Gray = Free Space",
            anchor="w",
            fill=PALETTE["muted"],
            font=FONT_SMALL,
        )

    def _render_comparison(self, parent: tk.Misc, results: List[MemoryAllocationResult]) -> None:
        ttk.Label(parent, text="Strategy Comparison Summary", style="Section.TLabel").pack(
            anchor="w", pady=(8, 6)
        )
        columns = [
            ("strategy", "Strategy", 135),
            ("fitted", "Processes Allocated", 145),
            ("alloc_mem", "Allocated Memory", 140),
            ("free_mem", "Free Remaining", 130),
            ("util", "Memory Utilization", 140),
        ]
        table_box, tree = create_treeview(parent, columns, height=4)
        table_box.pack(fill="x", pady=(0, 10))

        best_alloc = max(r.allocated_memory for r in results)
        for res in results:
            util = (res.allocated_memory / res.total_memory * 100) if res.total_memory else 0.0
            tag = ("best",) if res.allocated_memory == best_alloc else ()
            tree.insert(
                "",
                "end",
                values=(
                    res.strategy,
                    f"{res.allocated_count} / {len(res.allocations)}",
                    f"{res.allocated_memory} KB",
                    f"{res.free_memory} KB",
                    f"{util:.2f}%",
                ),
                tags=tag,
            )
        tree.tag_configure("best", background=PALETTE["success_bg"])

        ttk.Label(parent, text="Side-by-Side Memory Layout Maps", style="Section.TLabel").pack(
            anchor="w", pady=(4, 4)
        )
        canvas = tk.Canvas(
            parent,
            bg="#FFFFFF",
            height=240,
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
        )
        canvas.pack(fill="both", expand=True)

        pid_order = [a.pid for a in results[0].allocations]
        total = max(1, results[0].total_memory)
        left_label_w = 110
        draw_w = 550
        y = 22

        for res in results:
            canvas.create_text(14, y + 22, text=res.strategy, anchor="w", fill=PALETTE["navy"], font=FONT_H3)
            for seg in res.memory_segments:
                x1 = left_label_w + (seg.start_address / total) * draw_w
                x2 = left_label_w + ((seg.start_address + seg.size) / total) * draw_w
                fill = PALETTE["idle_bg"] if seg.is_free else color_for_pid(seg.pid or "P", pid_order)
                fg = PALETTE["idle_fg"] if seg.is_free else "#FFFFFF"
                canvas.create_rectangle(x1, y + 4, x2, y + 42, fill=fill, outline=PALETTE["navy"], width=1)
                if x2 - x1 >= 34:
                    txt = f"FREE ({seg.size})" if seg.is_free else f"{seg.pid} ({seg.size})"
                    canvas.create_text((x1 + x2) / 2, y + 23, text=txt, fill=fg, font=("Helvetica", 8, "bold"))
            y += 72
