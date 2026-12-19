import os
import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QStyle

COLORS = {
    "bg_base": "#111827",
    "bg_sidebar": "#0F172A",
    "surface": "#1E293B",
    "surface_alt": "#263449",
    "accent": "#3B82F6",
    "accent_hover": "#2563EB",
    "accent_pressed": "#1D4ED8",
    "accent_teal": "#14B8A6",
    "text_primary": "#F1F5F9",
    "text_secondary": "#94A3B8",
    "border": "#334155",
    "success": "#22C55E",
    "success_dark": "#14532D",
    "danger": "#EF4444",
    "danger_hover": "#DC2626",
    "danger_pressed": "#B91C1C",
    "danger_dark": "#7F1D1D",
    "warning": "#F59E0B",
}

FONT_FAMILY = "Segoe UI"

PALETTE = {
    "@BG_BASE@": COLORS["bg_base"],
    "@BG_SIDEBAR@": COLORS["bg_sidebar"],
    "@SURFACE@": COLORS["surface"],
    "@SURFACE_ALT@": COLORS["surface_alt"],
    "@ACCENT@": COLORS["accent"],
    "@ACCENT_HOVER@": COLORS["accent_hover"],
    "@ACCENT_PRESSED@": COLORS["accent_pressed"],
    "@ACCENT_TEAL@": COLORS["accent_teal"],
    "@TEXT_PRIMARY@": COLORS["text_primary"],
    "@TEXT_SECONDARY@": COLORS["text_secondary"],
    "@BORDER@": COLORS["border"],
    "@SUCCESS@": COLORS["success"],
    "@SUCCESS_DARK@": COLORS["success_dark"],
    "@DANGER@": COLORS["danger"],
    "@DANGER_HOVER@": COLORS["danger_hover"],
    "@DANGER_PRESSED@": COLORS["danger_pressed"],
    "@DANGER_DARK@": COLORS["danger_dark"],
    "@WARNING@": COLORS["warning"],
    "@FONT_UI@": '"Segoe UI", "Arial", sans-serif',
}


def _resource_path(relative):
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, relative)
    return os.path.normpath(os.path.join(os.path.dirname(__file__), "..", relative))


def load_stylesheet():
    path = _resource_path("resources/styles.qss")
    with open(path, encoding="utf-8") as f:
        qss = f.read()
    for token, value in PALETTE.items():
        qss = qss.replace(token, value)
    return qss


def apply_app_theme(app):
    app.setFont(QFont(FONT_FAMILY, 10))
    try:
        app.setStyleSheet(load_stylesheet())
    except FileNotFoundError:
        pass


def standard_icon(name, fallback="SP_FileIcon"):
    enum = getattr(QStyle, name, getattr(QStyle, fallback, QStyle.SP_FileIcon))
    return QApplication.style().standardIcon(enum)
