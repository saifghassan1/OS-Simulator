"""Main entry point and navigation shell for the PMU OS Simulator GUI."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Dict

from ui_theme import FONT_BODY, FONT_H2, FONT_SMALL, FONT_TITLE, PALETTE, apply_theme, make_card
from view_cpu import CPUSchedulingView
from view_memory import MemoryAllocationView
from view_paging import PageReplacementView


class MainMenuView(ttk.Frame):
    """Main Menu presenting options 1-4 as required by the project specification."""

    def __init__(self, parent: tk.Misc, on_navigate) -> None:
        super().__init__(parent, style="App.TFrame")
        self._on_navigate = on_navigate
        self._build_ui()

    def _build_ui(self) -> None:
        wrapper = tk.Frame(self, bg=PALETTE["bg"])
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        header_card = make_card(wrapper, padding=22)
        header_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            header_card,
            text="PRINCE MOHAMMAD BIN FAHD UNIVERSITY",
            bg=PALETTE["surface"],
            fg=PALETTE["gold"],
            font=("Helvetica", 11, "bold"),
        ).pack()
        tk.Label(
            header_card,
            text="OS Simulator",
            bg=PALETTE["surface"],
            fg=PALETTE["navy"],
            font=("Helvetica", 24, "bold"),
        ).pack(pady=(4, 2))
        tk.Label(
            header_card,
            text="Principles of Operating Systems Project  |  Fall 2026 (2710)  |  Dr. Rami Mustafa",
            bg=PALETTE["surface"],
            fg=PALETTE["muted"],
            font=FONT_BODY,
        ).pack()

        menu_card = make_card(wrapper, padding=20)
        menu_card.pack(fill="x")

        tk.Label(
            menu_card,
            text="Select a Simulation Module from the Menu:",
            bg=PALETTE["surface"],
            fg=PALETTE["navy"],
            font=FONT_H2,
        ).pack(anchor="w", pady=(0, 12))

        options = [
            (
                "1. CPU Scheduling Algorithms",
                "Simulate FCFS, SJF (Non-Preemptive & Preemptive), and Round Robin with Gantt charts and tabulated metrics.",
                "cpu",
                "Primary.TButton",
            ),
            (
                "2. Contiguous Memory Allocation",
                "Simulate Worst Fit, Best Fit, and First Fit allocation strategies with interactive memory layout maps.",
                "memory",
                "Primary.TButton",
            ),
            (
                "3. Page Replacement Algorithms",
                "Simulate FIFO, Optimal, and LRU together with page faults, hit/miss ratios, and frame trace tables.",
                "paging",
                "Primary.TButton",
            ),
            (
                "4. Exit",
                "Close the OS Simulator application.",
                "exit",
                "Danger.TButton",
            ),
        ]

        for title, desc, target, btn_style in options:
            row = tk.Frame(
                menu_card,
                bg=PALETTE["surface_alt"],
                highlightbackground=PALETTE["border"],
                highlightthickness=1,
                padx=14,
                pady=11,
            )
            row.pack(fill="x", pady=5)

            text_col = tk.Frame(row, bg=PALETTE["surface_alt"])
            text_col.pack(side="left", fill="x", expand=True, padx=(0, 14))
            tk.Label(
                text_col,
                text=title,
                bg=PALETTE["surface_alt"],
                fg=PALETTE["navy"],
                font=("Helvetica", 12, "bold"),
            ).pack(anchor="w")
            tk.Label(
                text_col,
                text=desc,
                bg=PALETTE["surface_alt"],
                fg=PALETTE["muted"],
                font=FONT_SMALL,
                wraplength=500,
                justify="left",
            ).pack(anchor="w", pady=(2, 0))

            btn_text = "Exit" if target == "exit" else "Open"
            ttk.Button(
                row,
                text=btn_text,
                style=btn_style,
                width=10,
                command=lambda t=target: self._on_navigate(t),
            ).pack(side="right")


class OSSimulatorApp(tk.Tk):
    """Top-level Tkinter window hosting the Main Menu and simulation views."""

    def __init__(self) -> None:
        super().__init__()
        self.title("OS Simulator — Principles of Operating Systems (PMU Fall 2026)")
        self.geometry("1180x760")
        self.minsize(1000, 680)
        apply_theme(self)

        self._build_navbar()

        self._stage = ttk.Frame(self, style="App.TFrame")
        self._stage.pack(fill="both", expand=True)

        self._views: Dict[str, ttk.Frame] = {
            "menu": MainMenuView(self._stage, on_navigate=self.navigate),
            "cpu": CPUSchedulingView(self._stage),
            "memory": MemoryAllocationView(self._stage),
            "paging": PageReplacementView(self._stage),
        }
        self._current_key: str | None = None
        self.navigate("menu")

    def _build_navbar(self) -> None:
        nav = tk.Frame(self, bg=PALETTE["navy"], padx=16, pady=10)
        nav.pack(fill="x")

        brand = tk.Frame(nav, bg=PALETTE["navy"])
        brand.pack(side="left")
        tk.Label(
            brand,
            text="OS Simulator",
            bg=PALETTE["navy"],
            fg="#FFFFFF",
            font=("Helvetica", 15, "bold"),
        ).pack(side="left")
        tk.Label(
            brand,
            text="  |  PMU Fall 2026",
            bg=PALETTE["navy"],
            fg="#CBD5E1",
            font=FONT_SMALL,
        ).pack(side="left")

        btn_group = tk.Frame(nav, bg=PALETTE["navy"])
        btn_group.pack(side="right")

        self._nav_buttons: Dict[str, ttk.Button] = {}
        items = [
            ("menu", "Main Menu"),
            ("cpu", "1. CPU Scheduling"),
            ("memory", "2. Memory Allocation"),
            ("paging", "3. Page Replacement"),
        ]
        for key, label in items:
            btn = ttk.Button(
                btn_group,
                text=label,
                style="Nav.TButton",
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(side="left", padx=3)
            self._nav_buttons[key] = btn

        ttk.Button(
            btn_group,
            text="4. Exit",
            style="Danger.TButton",
            command=self.destroy,
        ).pack(side="left", padx=(8, 0))

    def navigate(self, key: str) -> None:
        if key == "exit":
            self.destroy()
            return
        if self._current_key == key:
            return
        if self._current_key is not None:
            self._views[self._current_key].pack_forget()
        self._views[key].pack(fill="both", expand=True)
        self._current_key = key

        for btn_key, btn in self._nav_buttons.items():
            btn.configure(style="NavActive.TButton" if btn_key == key else "Nav.TButton")


def main() -> None:
    app = OSSimulatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
