"""Tkinter view for Requirement III: Page Replacement Algorithms (FIFO, Optimal, LRU)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import List

from page_replacement import PageReplacementResult, simulate_all_page_replacement
from ui_theme import (
    FONT_BODY,
    FONT_H3,
    FONT_SMALL,
    PALETTE,
    create_treeview,
    make_card,
)


def _parse_reference_string(raw: str) -> List[int]:
    tokens = [tok.strip() for tok in raw.replace(",", " ").split() if tok.strip()]
    if not tokens:
        raise ValueError("Reference string cannot be empty.")
    pages: List[int] = []
    for tok in tokens:
        try:
            pages.append(int(tok))
        except ValueError as exc:
            raise ValueError(f"Invalid page number '{tok}' in reference string.") from exc
    return pages


class PageReplacementView(ttk.Frame):
    """Interactive simulator showing FIFO, Optimal, and LRU results together."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, style="App.TFrame")
        self._build_ui()
        self.load_sample()

    def _build_ui(self) -> None:
        container = ttk.Frame(self, style="App.TFrame")
        container.pack(fill="both", expand=True, padx=16, pady=12)

        # Top Input Card
        input_card = make_card(container, padding=12)
        input_card.pack(fill="x", pady=(0, 10))

        ttk.Label(input_card, text="Page Replacement Input (FIFO, Optimal, LRU)", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=6, sticky="w", pady=(0, 8)
        )

        tk.Label(input_card, text="Frame Size:", bg=PALETTE["surface"], fg=PALETTE["text"], font=FONT_BODY).grid(
            row=1, column=0, sticky="w"
        )
        self.frame_size_var = tk.StringVar(value="3")
        ttk.Spinbox(input_card, from_=1, to=15, textvariable=self.frame_size_var, width=6).grid(
            row=1, column=1, padx=(6, 16), sticky="w"
        )

        tk.Label(
            input_card,
            text="Reference String:",
            bg=PALETTE["surface"],
            fg=PALETTE["text"],
            font=FONT_BODY,
        ).grid(row=1, column=2, sticky="w")
        self.ref_var = tk.StringVar()
        ttk.Entry(input_card, textvariable=self.ref_var, width=50).grid(
            row=1, column=3, padx=(6, 12), sticky="ew"
        )
        input_card.columnconfigure(3, weight=1)

        ttk.Button(input_card, text="Load Sample", style="Secondary.TButton", command=self.load_sample).grid(
            row=1, column=4, padx=(0, 6)
        )
        ttk.Button(
            input_card,
            text="Simulate All (FIFO, Optimal, LRU)",
            style="Primary.TButton",
            command=self.run_simulation,
        ).grid(row=1, column=5)

        # Output Card
        output_card = make_card(container, padding=12)
        output_card.pack(fill="both", expand=True)

        header_bar = tk.Frame(output_card, bg=PALETTE["surface"])
        header_bar.pack(fill="x", pady=(0, 6))
        ttk.Label(
            header_bar,
            text="All Algorithms Results (Computed Together)",
            style="CardTitle.TLabel",
        ).pack(side="left")
        self.subtitle_label = ttk.Label(
            header_bar,
            text="Displays page faults, hit ratio, miss ratio, and frame traces for FIFO, Optimal, and LRU.",
            style="Muted.TLabel",
        )
        self.subtitle_label.pack(side="right")

        # Top split: Summary Table (left) + Bar Chart (right)
        top_split = tk.Frame(output_card, bg=PALETTE["surface"])
        top_split.pack(fill="x", pady=(0, 10))
        top_split.columnconfigure(0, weight=3)
        top_split.columnconfigure(1, weight=2)

        columns = [
            ("algo", "Algorithm", 95),
            ("frames", "Frames", 65),
            ("refs", "References", 85),
            ("faults", "Page Faults", 90),
            ("hits", "Page Hits", 85),
            ("hit_ratio", "Hit Ratio", 125),
            ("miss_ratio", "Miss Ratio", 125),
        ]
        self.summary_box, self.summary_tree = create_treeview(top_split, columns, height=3)
        self.summary_box.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.chart_canvas = tk.Canvas(
            top_split,
            bg="#FFFFFF",
            height=135,
            width=300,
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
        )
        self.chart_canvas.grid(row=0, column=1, sticky="nsew")

        # Bottom: Combined Step-by-Step Frame Trace Canvas for all 3 algorithms
        ttk.Label(
            output_card,
            text="Step-by-Step Frame Trace (FIFO, Optimal, and LRU)",
            style="Section.TLabel",
        ).pack(anchor="w", pady=(2, 4))

        trace_wrap = tk.Frame(
            output_card,
            bg="#FFFFFF",
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
        )
        trace_wrap.pack(fill="both", expand=True)

        self.trace_canvas = tk.Canvas(trace_wrap, bg="#FFFFFF", highlightthickness=0)
        trace_vsb = ttk.Scrollbar(trace_wrap, orient="vertical", command=self.trace_canvas.yview)
        trace_hsb = ttk.Scrollbar(trace_wrap, orient="horizontal", command=self.trace_canvas.xview)
        self.trace_canvas.configure(yscrollcommand=trace_vsb.set, xscrollcommand=trace_hsb.set)

        self.trace_canvas.grid(row=0, column=0, sticky="nsew")
        trace_vsb.grid(row=0, column=1, sticky="ns")
        trace_hsb.grid(row=1, column=0, sticky="ew")
        trace_wrap.rowconfigure(0, weight=1)
        trace_wrap.columnconfigure(0, weight=1)

    def load_sample(self) -> None:
        self.frame_size_var.set("3")
        self.ref_var.set("7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1")
        self.run_simulation()

    def run_simulation(self) -> None:
        try:
            frame_size = int(self.frame_size_var.get().strip())
            refs = _parse_reference_string(self.ref_var.get())
            results = simulate_all_page_replacement(frame_size, refs)
        except ValueError as exc:
            messagebox.showerror("Input Error", str(exc))
            return

        self.subtitle_label.configure(
            text=f"Frame Size = {frame_size} | Reference Length = {len(refs)}"
        )
        self._populate_summary(results)
        self._draw_bar_chart(results)
        self._draw_all_traces(results)

    def _populate_summary(self, results: List[PageReplacementResult]) -> None:
        for item in self.summary_tree.get_children():
            self.summary_tree.delete(item)

        min_faults = min(r.page_faults for r in results)
        for res in results:
            tag = ("best",) if res.page_faults == min_faults else ()
            self.summary_tree.insert(
                "",
                "end",
                values=(
                    res.algorithm,
                    res.frame_size,
                    res.total_references,
                    res.page_faults,
                    res.page_hits,
                    f"{res.hit_ratio:.4f} ({res.hit_ratio * 100:.2f}%)",
                    f"{res.miss_ratio:.4f} ({res.miss_ratio * 100:.2f}%)",
                ),
                tags=tag,
            )
        self.summary_tree.tag_configure("best", background=PALETTE["success_bg"])

    def _draw_bar_chart(self, results: List[PageReplacementResult]) -> None:
        c = self.chart_canvas
        c.delete("all")
        total = max(1, results[0].total_references)

        c.create_text(
            12,
            14,
            text="Faults vs. Hits",
            anchor="w",
            fill=PALETTE["navy"],
            font=FONT_H3,
        )

        # Legend
        c.create_rectangle(195, 8, 207, 18, fill=PALETTE["danger"], outline="")
        c.create_text(211, 13, text="Faults", anchor="w", fill=PALETTE["text"], font=FONT_SMALL)
        c.create_rectangle(252, 8, 264, 18, fill=PALETTE["success"], outline="")
        c.create_text(268, 13, text="Hits", anchor="w", fill=PALETTE["text"], font=FONT_SMALL)

        y = 34
        bar_max_w = 180
        label_x = 12
        bar_x = 80

        for res in results:
            c.create_text(label_x, y + 12, text=res.algorithm, anchor="w", fill=PALETTE["navy"], font=FONT_BODY)
            fault_w = (res.page_faults / total) * bar_max_w
            hit_w = (res.page_hits / total) * bar_max_w

            c.create_rectangle(bar_x, y + 2, bar_x + fault_w, y + 22, fill=PALETTE["danger"], outline="")
            c.create_rectangle(
                bar_x + fault_w,
                y + 2,
                bar_x + fault_w + hit_w,
                y + 22,
                fill=PALETTE["success"],
                outline="",
            )
            c.create_text(
                bar_x + bar_max_w + 8,
                y + 12,
                text=f"{res.page_faults}F / {res.page_hits}H",
                anchor="w",
                fill=PALETTE["muted"],
                font=FONT_SMALL,
            )
            y += 32

    def _draw_all_traces(self, results: List[PageReplacementResult]) -> None:
        c = self.trace_canvas
        c.delete("all")

        cell_w = 38
        cell_h = 24
        label_col_w = 95
        left_pad = 14
        y = 14
        max_x = 700

        for res in results:
            # Section title banner
            banner_text = (
                f"{res.algorithm}  —  Page Faults: {res.page_faults}  |  "
                f"Page Hits: {res.page_hits}  |  "
                f"Hit Ratio: {res.hit_ratio * 100:.2f}%  |  "
                f"Miss Ratio: {res.miss_ratio * 100:.2f}%"
            )
            c.create_text(left_pad, y + 10, text=banner_text, anchor="w", fill=PALETTE["navy"], font=FONT_H3)
            y += 24

            n_steps = len(res.steps)
            grid_w = label_col_w + n_steps * cell_w
            max_x = max(max_x, left_pad + grid_w + 20)

            # Row 0: Reference page header
            c.create_rectangle(
                left_pad, y, left_pad + label_col_w, y + cell_h, fill=PALETTE["navy"], outline="#FFFFFF"
            )
            c.create_text(
                left_pad + label_col_w / 2,
                y + cell_h / 2,
                text="Reference",
                fill="#FFFFFF",
                font=("Helvetica", 9, "bold"),
            )
            for s_idx, step in enumerate(res.steps):
                x1 = left_pad + label_col_w + s_idx * cell_w
                c.create_rectangle(x1, y, x1 + cell_w, y + cell_h, fill=PALETTE["navy_light"], outline="#FFFFFF")
                c.create_text(
                    x1 + cell_w / 2,
                    y + cell_h / 2,
                    text=str(step.page),
                    fill="#FFFFFF",
                    font=("Helvetica", 9, "bold"),
                )
            y += cell_h

            # Frame rows
            for f_idx in range(res.frame_size):
                c.create_rectangle(
                    left_pad,
                    y,
                    left_pad + label_col_w,
                    y + cell_h,
                    fill=PALETTE["surface_alt"],
                    outline=PALETTE["border"],
                )
                c.create_text(
                    left_pad + label_col_w / 2,
                    y + cell_h / 2,
                    text=f"Frame {f_idx + 1}",
                    fill=PALETTE["text"],
                    font=FONT_SMALL,
                )
                for s_idx, step in enumerate(res.steps):
                    x1 = left_pad + label_col_w + s_idx * cell_w
                    val = step.frames[f_idx]
                    val_str = "-" if val is None else str(val)
                    cell_bg = "#FFFFFF" if step.is_hit else "#FFF9F9"
                    c.create_rectangle(
                        x1, y, x1 + cell_w, y + cell_h, fill=cell_bg, outline=PALETTE["border"]
                    )
                    c.create_text(
                        x1 + cell_w / 2,
                        y + cell_h / 2,
                        text=val_str,
                        fill=PALETTE["text"],
                        font=FONT_BODY,
                    )
                y += cell_h

            # Status row (Hit / Fault)
            c.create_rectangle(
                left_pad,
                y,
                left_pad + label_col_w,
                y + cell_h,
                fill=PALETTE["surface_alt"],
                outline=PALETTE["border"],
            )
            c.create_text(
                left_pad + label_col_w / 2,
                y + cell_h / 2,
                text="Status",
                fill=PALETTE["text"],
                font=("Helvetica", 9, "bold"),
            )
            for s_idx, step in enumerate(res.steps):
                x1 = left_pad + label_col_w + s_idx * cell_w
                bg = PALETTE["success_bg"] if step.is_hit else PALETTE["danger_bg"]
                fg = PALETTE["success"] if step.is_hit else PALETTE["danger"]
                mark = "H" if step.is_hit else "F"
                c.create_rectangle(x1, y, x1 + cell_w, y + cell_h, fill=bg, outline=PALETTE["border"])
                c.create_text(
                    x1 + cell_w / 2,
                    y + cell_h / 2,
                    text=mark,
                    fill=fg,
                    font=("Helvetica", 9, "bold"),
                )
            y += cell_h + 18

        c.configure(scrollregion=(0, 0, max_x, y + 10))
