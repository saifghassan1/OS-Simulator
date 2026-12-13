"""Shared UI theme, styling helpers, and reusable widgets for the OS Simulator."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Sequence

PALETTE = {
    "bg": "#F3F6FA",
    "surface": "#FFFFFF",
    "surface_alt": "#EEF2F8",
    "navy": "#0F294D",
    "navy_light": "#1B3E70",
    "accent": "#1E60D5",
    "accent_hover": "#154BB0",
    "gold": "#C8922B",
    "border": "#D4DCE8",
    "text": "#162033",
    "muted": "#5A677D",
    "success": "#108A5E",
    "success_bg": "#E7F7F0",
    "danger": "#C93B3B",
    "danger_bg": "#FCECEC",
    "idle_bg": "#DCE3EE",
    "idle_fg": "#516079",
}

PROCESS_COLORS = [
    "#2563EB",  # Blue
    "#0D9488",  # Teal
    "#D97706",  # Amber
    "#7C3AED",  # Violet
    "#DB2777",  # Pink
    "#059669",  # Emerald
    "#DC2626",  # Red
    "#4F46E5",  # Indigo
    "#0284C7",  # Sky
    "#EA580C",  # Orange
]

FONT_TITLE = ("Helvetica", 20, "bold")
FONT_H2 = ("Helvetica", 13, "bold")
FONT_H3 = ("Helvetica", 11, "bold")
FONT_BODY = ("Helvetica", 10)
FONT_SMALL = ("Helvetica", 9)
FONT_MONO = ("Courier", 10)


def apply_theme(root: tk.Misc) -> ttk.Style:
    """Configure a clean cross-platform ttk theme using 'clam'."""
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    root.configure(bg=PALETTE["bg"])

    style.configure("App.TFrame", background=PALETTE["bg"])
    style.configure("Card.TFrame", background=PALETTE["surface"], relief="flat")
    style.configure("Nav.TFrame", background=PALETTE["navy"])

    style.configure(
        "Title.TLabel",
        background=PALETTE["bg"],
        foreground=PALETTE["navy"],
        font=FONT_TITLE,
    )
    style.configure(
        "CardTitle.TLabel",
        background=PALETTE["surface"],
        foreground=PALETTE["navy"],
        font=FONT_H2,
    )
    style.configure(
        "Section.TLabel",
        background=PALETTE["surface"],
        foreground=PALETTE["text"],
        font=FONT_H3,
    )
    style.configure(
        "Body.TLabel",
        background=PALETTE["surface"],
        foreground=PALETTE["text"],
        font=FONT_BODY,
    )
    style.configure(
        "Muted.TLabel",
        background=PALETTE["surface"],
        foreground=PALETTE["muted"],
        font=FONT_SMALL,
    )
    style.configure(
        "AppMuted.TLabel",
        background=PALETTE["bg"],
        foreground=PALETTE["muted"],
        font=FONT_BODY,
    )

    style.configure(
        "Primary.TButton",
        background=PALETTE["accent"],
        foreground="#FFFFFF",
        font=("Helvetica", 10, "bold"),
        padding=(12, 7),
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[("active", PALETTE["accent_hover"]), ("pressed", PALETTE["navy"])],
        foreground=[("disabled", "#CBD5E1")],
    )

    style.configure(
        "Secondary.TButton",
        background=PALETTE["surface_alt"],
        foreground=PALETTE["navy"],
        font=("Helvetica", 10),
        padding=(10, 6),
        borderwidth=1,
        bordercolor=PALETTE["border"],
    )
    style.map(
        "Secondary.TButton",
        background=[("active", "#E1E8F2")],
    )

    style.configure(
        "Nav.TButton",
        background=PALETTE["navy_light"],
        foreground="#FFFFFF",
        font=("Helvetica", 10, "bold"),
        padding=(12, 6),
        borderwidth=0,
    )
    style.map(
        "Nav.TButton",
        background=[("active", PALETTE["accent"])],
    )

    style.configure(
        "NavActive.TButton",
        background=PALETTE["gold"],
        foreground="#FFFFFF",
        font=("Helvetica", 10, "bold"),
        padding=(12, 6),
        borderwidth=0,
    )

    style.configure(
        "Danger.TButton",
        background=PALETTE["danger"],
        foreground="#FFFFFF",
        font=("Helvetica", 10, "bold"),
        padding=(10, 6),
        borderwidth=0,
    )

    style.configure(
        "Treeview",
        background="#FFFFFF",
        fieldbackground="#FFFFFF",
        foreground=PALETTE["text"],
        rowheight=26,
        font=FONT_BODY,
        borderwidth=1,
        bordercolor=PALETTE["border"],
    )
    style.configure(
        "Treeview.Heading",
        background=PALETTE["navy"],
        foreground="#FFFFFF",
        font=("Helvetica", 10, "bold"),
        padding=(6, 6),
        borderwidth=0,
    )
    # Keep headings navy/white when hovered (clam's default turns them pale gray).
    style.map(
        "Treeview.Heading",
        background=[("active", PALETTE["navy_light"]), ("pressed", PALETTE["navy_light"])],
        foreground=[("active", "#FFFFFF"), ("pressed", "#FFFFFF")],
    )
    style.map(
        "Treeview",
        background=[("selected", "#DCE8FC")],
        foreground=[("selected", PALETTE["navy"])],
    )

    style.configure("TNotebook", background=PALETTE["surface"], borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=PALETTE["surface_alt"],
        foreground=PALETTE["navy"],
        padding=(12, 6),
        font=("Helvetica", 10, "bold"),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", PALETTE["navy"])],
        foreground=[("selected", "#FFFFFF")],
    )

    return style


def make_card(parent: tk.Misc, padding: int = 14) -> tk.Frame:
    """Create a bordered card container."""
    outer = tk.Frame(
        parent,
        bg=PALETTE["surface"],
        highlightbackground=PALETTE["border"],
        highlightthickness=1,
        padx=padding,
        pady=padding,
    )
    return outer


def color_for_pid(pid: str, pid_order: Sequence[str] | None = None) -> str:
    """Return a consistent color for a given process ID."""
    if pid_order and pid in pid_order:
        idx = list(pid_order).index(pid)
    else:
        idx = sum(ord(ch) for ch in pid)
    return PROCESS_COLORS[idx % len(PROCESS_COLORS)]


def create_treeview(
    parent: tk.Misc,
    columns: Sequence[tuple[str, str, int]],
    height: int = 6,
) -> tuple[ttk.Frame, ttk.Treeview]:
    """Create a Treeview with a vertical scrollbar inside a container frame."""
    container = ttk.Frame(parent, style="Card.TFrame")
    col_ids = [c[0] for c in columns]
    tree = ttk.Treeview(container, columns=col_ids, show="headings", height=height)
    for col_id, heading, width in columns:
        tree.heading(col_id, text=heading)
        tree.column(col_id, width=width, anchor="center", stretch=True)

    vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    return container, tree
