"""
Ifti PDF Viewer — Standalone Offline Adobe-Style Desktop PDF Viewer & Editor
Runs 100% locally on your computer (Windows / macOS / Linux). No browser or Chrome extension needed.
Powered by PyQt6 and PyMuPDF.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

try:
    import pymupdf
except ImportError:
    try:
        import fitz as pymupdf
    except ImportError:
        print("Error: PyMuPDF is not installed. Run: pip install PyQt6 pymupdf")
        sys.exit(1)

from PyQt6.QtCore import (
    QEvent,
    QPoint,
    QPointF,
    QRectF,
    QSettings,
    QSize,
    Qt,
    QTimer,
    QUrl,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QAction,
    QColor,
    QDesktopServices,
    QFont,
    QIcon,
    QImage,
    QKeySequence,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtPrintSupport import QPrintDialog, QPrinter
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QSplitter,
    QStackedWidget,
    QStatusBar,
    QTabWidget,
    QTextEdit,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

APP_NAME = "Ifti PDF Viewer"
APP_VERSION = "4.0"
RECENT_FILES_PATH = Path.home() / ".ifti_pdf_viewer_recent.json"


# =============================================================================
# Adobe-Inspired Dark Theme Stylesheet
# =============================================================================
DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #1c1c1e;
    color: #e8e8ea;
    font-family: 'Segoe UI', 'Inter', Arial, sans-serif;
    font-size: 13px;
}
QMenuBar {
    background-color: #242426;
    color: #e8e8ea;
    border-bottom: 1px solid #353538;
    padding: 2px 6px;
}
QMenuBar::item {
    padding: 5px 10px;
    border-radius: 4px;
}
QMenuBar::item:selected {
    background-color: #3a3a3d;
}
QMenu {
    background-color: #28282b;
    color: #f0f0f2;
    border: 1px solid #444448;
    padding: 4px;
}
QMenu::item {
    padding: 6px 24px 6px 14px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #c62828;
    color: #ffffff;
}
QMenu::separator {
    height: 1px;
    background: #3d3d42;
    margin: 4px 8px;
}
QToolBar {
    background-color: #262629;
    border-bottom: 1px solid #38383c;
    spacing: 5px;
    padding: 4px 8px;
}
QToolButton, QPushButton {
    background-color: #323236;
    color: #f0f0f2;
    border: 1px solid #45454a;
    border-radius: 5px;
    padding: 5px 10px;
}
QToolButton:hover, QPushButton:hover {
    background-color: #424248;
    border-color: #5a5a60;
}
QToolButton:checked, QPushButton:checked {
    background-color: #b71c1c;
    border-color: #e53935;
    color: #ffffff;
    font-weight: 600;
}
QToolButton:pressed, QPushButton:pressed {
    background-color: #9a1515;
}
QPushButton#primaryBtn {
    background-color: #d32f2f;
    border-color: #e53935;
    color: #ffffff;
    font-weight: 600;
    padding: 7px 16px;
}
QPushButton#primaryBtn:hover {
    background-color: #e53935;
}
QLineEdit, QSpinBox, QComboBox, QTextEdit {
    background-color: #161618;
    color: #ffffff;
    border: 1px solid #45454a;
    border-radius: 5px;
    padding: 4px 8px;
}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QTextEdit:focus {
    border-color: #e53935;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QTabWidget::pane {
    border: none;
    background-color: #18181a;
}
QTabBar::tab {
    background-color: #252528;
    color: #b8b8be;
    border: 1px solid #35353a;
    border-bottom: none;
    padding: 7px 14px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    min-width: 115px;
}
QTabBar::tab:selected {
    background-color: #1c1c1e;
    color: #ffffff;
    border-top: 2px solid #e53935;
    font-weight: 600;
}
QTabBar::tab:hover:!selected {
    background-color: #303034;
    color: #e8e8ea;
}
QListWidget, QTreeWidget {
    background-color: #222225;
    border: none;
    outline: none;
    color: #dcdce0;
}
QListWidget::item, QTreeWidget::item {
    padding: 6px;
    border-radius: 4px;
}
QListWidget::item:selected, QTreeWidget::item:selected {
    background-color: #3d1e1e;
    border: 1px solid #e53935;
    color: #ffffff;
}
QScrollArea {
    background-color: #121214;
    border: none;
}
QScrollBar:vertical {
    background: #1c1c1e;
    width: 11px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #44444a;
    min-height: 28px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #5c5c64;
}
QScrollBar:horizontal {
    background: #1c1c1e;
    height: 11px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background: #44444a;
    min-width: 28px;
    border-radius: 5px;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0;
    height: 0;
}
QStatusBar {
    background-color: #242426;
    border-top: 1px solid #36363a;
    color: #a8a8b0;
}
QSplitter::handle {
    background-color: #323236;
    width: 2px;
}
"""


# =============================================================================
# Resource & Icon Helpers
# =============================================================================
def resource_path(filename: str) -> str:
    """Resolve bundled asset paths for both source execution and PyInstaller .exe builds."""
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, filename)


def build_fallback_pdf_pixmap(size: int = 128) -> QPixmap:
    """Programmatic vector fallback for the red PDF swoosh icon."""
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    pad = size * 0.03
    radius = size * 0.09
    painter.setBrush(QColor("#e00c0c"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(QRectF(pad, pad, size - 2 * pad, size - 2 * pad), radius, radius)

    # Upper swoosh
    upper = QPainterPath()
    upper.moveTo(size * 0.14, size * 0.43)
    upper.cubicTo(size * 0.34, size * 0.12, size * 0.72, size * 0.08, size * 0.89, size * 0.31)
    upper.cubicTo(size * 0.69, size * 0.22, size * 0.37, size * 0.24, size * 0.14, size * 0.43)
    painter.setBrush(QColor("#ffffff"))
    painter.drawPath(upper)

    # Lower swoosh
    lower = QPainterPath()
    lower.moveTo(size * 0.86, size * 0.57)
    lower.cubicTo(size * 0.66, size * 0.88, size * 0.28, size * 0.92, size * 0.11, size * 0.69)
    lower.cubicTo(size * 0.31, size * 0.78, size * 0.63, size * 0.76, size * 0.86, size * 0.57)
    painter.drawPath(lower)

    # Bold "PDF" text
    font = QFont("Segoe UI", max(6, int(size * 0.28)), QFont.Weight.Bold)
    painter.setFont(font)
    painter.setPen(QColor("#ffffff"))
    painter.drawText(QRectF(0, 0, size, size), Qt.AlignmentFlag.AlignCenter, "PDF")
    painter.end()
    return pix


def load_app_pixmap(size: int = 64) -> QPixmap:
    for fname in ("app_icon.png", "app_icon.ico"):
        p = resource_path(fname)
        if os.path.isfile(p):
            pm = QPixmap(p)
            if not pm.isNull():
                return pm.scaled(
                    size,
                    size,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
    return build_fallback_pdf_pixmap(size)


def load_app_icon() -> QIcon:
    icon = QIcon()
    ico_path = resource_path("app_icon.ico")
    png_path = resource_path("app_icon.png")
    if os.path.isfile(ico_path):
        icon.addFile(ico_path)
    if os.path.isfile(png_path):
        icon.addFile(png_path)
    if icon.isNull():
        for sz in (16, 24, 32, 48, 64, 128):
            icon.addPixmap(build_fallback_pdf_pixmap(sz))
    return icon


# =============================================================================
# Utility Functions
# =============================================================================
def parse_page_ranges(range_str: str, total_pages: int) -> list[int]:
    """Parse human page ranges like '1-3, 5, 8-10' into sorted unique 0-based page indices."""
    pages = set()
    cleaned = range_str.strip()
    if not cleaned:
        raise ValueError("Page range cannot be empty.")

    for part in cleaned.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            pieces = part.split("-")
            if len(pieces) != 2:
                raise ValueError(f"Invalid range '{part}'. Use format like 1-5.")
            start = int(pieces[0].strip())
            end = int(pieces[1].strip())
            if start < 1 or end > total_pages or start > end:
                raise ValueError(
                    f"Range '{part}' is out of bounds (1 to {total_pages})."
                )
            for p in range(start, end + 1):
                pages.add(p - 1)
        else:
            p = int(part)
            if p < 1 or p > total_pages:
                raise ValueError(f"Page {p} is out of bounds (1 to {total_pages}).")
            pages.add(p - 1)

    if not pages:
        raise ValueError("No valid pages specified.")
    return sorted(pages)


def load_recent_files() -> list[str]:
    try:
        if RECENT_FILES_PATH.exists():
            data = json.loads(RECENT_FILES_PATH.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return [p for p in data if isinstance(p, str) and os.path.isfile(p)][:15]
    except Exception:
        pass
    return []


def save_recent_file(path: str) -> list[str]:
    abs_path = os.path.abspath(path)
    recent = load_recent_files()
    if abs_path in recent:
        recent.remove(abs_path)
    recent.insert(0, abs_path)
    recent = recent[:15]
    try:
        RECENT_FILES_PATH.write_text(json.dumps(recent, indent=2), encoding="utf-8")
    except Exception:
        pass
    return recent


def make_color_icon(rgb_tuple: tuple[float, float, float], size: int = 16) -> QIcon:
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    c = QColor(
        int(rgb_tuple[0] * 255),
        int(rgb_tuple[1] * 255),
        int(rgb_tuple[2] * 255),
    )
    painter.setBrush(c)
    painter.setPen(QColor("#ffffff"))
    painter.drawRoundedRect(1, 1, size - 2, size - 2, 3, 3)
    painter.end()
    return QIcon(pix)


def format_file_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} TB"


# =============================================================================
# Annotation Color Presets
# =============================================================================
ANNOT_COLORS = {
    "Yellow": (1.0, 0.92, 0.23),
    "Green": (0.40, 0.88, 0.45),
    "Cyan": (0.25, 0.80, 0.98),
    "Pink": (1.0, 0.45, 0.72),
    "Orange": (1.0, 0.62, 0.15),
    "Red": (0.90, 0.18, 0.18),
    "Blue": (0.15, 0.45, 0.95),
    "Black": (0.08, 0.08, 0.08),
}


# =============================================================================
# Dialogs: Sticky Note, Merge PDFs, Protect PDF
# =============================================================================
class NoteDialog(QDialog):
    def __init__(self, initial_text: str = "", title: str = "Sticky Note", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(360, 220)
        layout = QVBoxLayout(self)

        self.editor = QTextEdit()
        self.editor.setPlaceholderText("Write your comment or note here...")
        self.editor.setPlainText(initial_text)
        layout.addWidget(self.editor)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_text(self) -> str:
        return self.editor.toPlainText().strip()


class MergePDFDialog(QDialog):
    def __init__(self, pdf_icon: QIcon, parent=None):
        super().__init__(parent)
        self.pdf_icon = pdf_icon
        self.setWindowTitle("Merge PDF Files")
        self.resize(540, 380)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Add PDF files in the order you want them combined:"))

        self.list_widget = QListWidget()
        self.list_widget.setIconSize(QSize(20, 20))
        layout.addWidget(self.list_widget)

        btn_row = QHBoxLayout()
        btn_add = QPushButton("+ Add PDFs")
        btn_add.clicked.connect(self._add_files)
        btn_up = QPushButton("Move Up")
        btn_up.clicked.connect(self._move_up)
        btn_down = QPushButton("Move Down")
        btn_down.clicked.connect(self._move_down)
        btn_remove = QPushButton("Remove")
        btn_remove.clicked.connect(self._remove_selected)

        btn_row.addWidget(btn_add)
        btn_row.addWidget(btn_up)
        btn_row.addWidget(btn_down)
        btn_row.addWidget(btn_remove)
        layout.addLayout(btn_row)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Merge & Save...")
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _add_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Select PDF Files to Merge", "", "PDF Files (*.pdf)"
        )
        for p in paths:
            item = QListWidgetItem(self.pdf_icon, os.path.basename(p))
            item.setToolTip(p)
            item.setData(Qt.ItemDataRole.UserRole, p)
            self.list_widget.addItem(item)

    def _move_up(self):
        row = self.list_widget.currentRow()
        if row > 0:
            item = self.list_widget.takeItem(row)
            self.list_widget.insertItem(row - 1, item)
            self.list_widget.setCurrentRow(row - 1)

    def _move_down(self):
        row = self.list_widget.currentRow()
        if 0 <= row < self.list_widget.count() - 1:
            item = self.list_widget.takeItem(row)
            self.list_widget.insertItem(row + 1, item)
            self.list_widget.setCurrentRow(row + 1)

    def _remove_selected(self):
        row = self.list_widget.currentRow()
        if row >= 0:
            self.list_widget.takeItem(row)

    def _on_accept(self):
        if self.list_widget.count() < 2:
            QMessageBox.warning(self, "Merge PDFs", "Please add at least 2 PDF files.")
            return
        self.accept()

    def get_files(self) -> list[str]:
        return [
            self.list_widget.item(i).data(Qt.ItemDataRole.UserRole)
            for i in range(self.list_widget.count())
        ]


class ProtectPDFDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Password Protect PDF (AES-256)")
        self.resize(380, 180)
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.user_pw = QLineEdit()
        self.user_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.user_pw.setPlaceholderText("Password required to open the PDF")
        form.addRow("Open Password:", self.user_pw)

        self.confirm_pw = QLineEdit()
        self.confirm_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pw.setPlaceholderText("Re-enter password")
        form.addRow("Confirm Password:", self.confirm_pw)

        self.owner_pw = QLineEdit()
        self.owner_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.owner_pw.setPlaceholderText("Optional owner/permissions password")
        form.addRow("Owner Password:", self.owner_pw)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _validate(self):
        pw = self.user_pw.text()
        if not pw:
            QMessageBox.warning(self, "Password Required", "Please enter an open password.")
            return
        if pw != self.confirm_pw.text():
            QMessageBox.warning(self, "Mismatch", "Passwords do not match.")
            return
        if len(pw) > 40:
            QMessageBox.warning(self, "Too Long", "Password must be 40 characters or fewer.")
            return
        self.accept()

    def get_passwords(self) -> tuple[str, str]:
        user_pw = self.user_pw.text()
        owner_pw = self.owner_pw.text() or user_pw
        return user_pw, owner_pw


# =============================================================================
# Interactive PDF Canvas Widget
# =============================================================================
class PDFCanvas(QWidget):
    """Renders a single PDF page with crisp HiDPI output and full interactive tools."""

    documentModified = pyqtSignal()
    statusMessage = pyqtSignal(str)
    navigateToPage = pyqtSignal(int)

    TOOL_HAND = "hand"
    TOOL_SELECT = "select"
    TOOL_HIGHLIGHT = "highlight"
    TOOL_UNDERLINE = "underline"
    TOOL_STRIKEOUT = "strikeout"
    TOOL_NOTE = "note"
    TOOL_DRAW = "draw"
    TOOL_TEXT = "text"
    TOOL_ERASER = "eraser"

    THEME_NORMAL = "normal"
    THEME_SEPIA = "sepia"
    THEME_NIGHT = "night"

    def __init__(self, scroll_area: QScrollArea, parent=None):
        super().__init__(parent)
        self.scroll_area = scroll_area
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.doc = None
        self.page_index = 0
        self.zoom = 1.25
        self.theme = self.THEME_NORMAL
        self.tool = self.TOOL_SELECT
        self.annot_color = ANNOT_COLORS["Yellow"]
        self.pen_width = 3.0

        self.pixmap = QPixmap()
        self.display_size = QSize(600, 800)

        self.search_rects = []

        self._dragging = False
        self._pan_start = QPoint()
        self._pan_h_val = 0
        self._pan_v_val = 0

        self._drag_start_pt = QPointF()
        self._drag_curr_pt = QPointF()
        self._selected_word_rects = []
        self._selected_text = ""

        self._ink_points = []
        self._page_links = []

    def set_document_page(self, doc, page_index: int):
        self.doc = doc
        self.page_index = page_index
        self.clear_selection()
        self.render_page()

    def set_tool(self, tool: str):
        self.tool = tool
        if tool != self.TOOL_SELECT:
            self.clear_selection()
        self._update_cursor()
        self.update()

    def set_annot_color(self, rgb_tuple: tuple[float, float, float]):
        self.annot_color = rgb_tuple

    def set_pen_width(self, width: float):
        self.pen_width = max(1.0, min(12.0, float(width)))

    def set_theme(self, theme: str):
        self.theme = theme
        self.render_page()

    def set_search_rects(self, rects):
        self.search_rects = rects or []
        self.update()

    def clear_selection(self):
        self._selected_word_rects = []
        self._selected_text = ""
        self.update()

    def _current_page(self):
        if not self.doc or not (0 <= self.page_index < len(self.doc)):
            return None
        return self.doc[self.page_index]

    def _update_cursor(self):
        cursors = {
            self.TOOL_HAND: Qt.CursorShape.OpenHandCursor,
            self.TOOL_SELECT: Qt.CursorShape.IBeamCursor,
            self.TOOL_HIGHLIGHT: Qt.CursorShape.CrossCursor,
            self.TOOL_UNDERLINE: Qt.CursorShape.CrossCursor,
            self.TOOL_STRIKEOUT: Qt.CursorShape.CrossCursor,
            self.TOOL_NOTE: Qt.CursorShape.PointingHandCursor,
            self.TOOL_DRAW: Qt.CursorShape.CrossCursor,
            self.TOOL_TEXT: Qt.CursorShape.IBeamCursor,
            self.TOOL_ERASER: Qt.CursorShape.ForbiddenCursor,
        }
        self.setCursor(cursors.get(self.tool, Qt.CursorShape.ArrowCursor))

    def widget_pt_to_pdf(self, pt: QPointF) -> pymupdf.Point:
        page = self._current_page()
        if page is None:
            return pymupdf.Point(0, 0)
        disp_pt = pymupdf.Point(pt.x() / self.zoom, pt.y() / self.zoom)
        return disp_pt * page.derotation_matrix

    def widget_rect_to_pdf(self, p1: QPointF, p2: QPointF) -> pymupdf.Rect:
        page = self._current_page()
        if page is None:
            return pymupdf.Rect()
        x0 = min(p1.x(), p2.x()) / self.zoom
        y0 = min(p1.y(), p2.y()) / self.zoom
        x1 = max(p1.x(), p2.x()) / self.zoom
        y1 = max(p1.y(), p2.y()) / self.zoom
        disp_rect = pymupdf.Rect(x0, y0, x1, y1)
        return disp_rect * page.derotation_matrix

    def pdf_rect_to_widget(self, rect: pymupdf.Rect) -> QRectF:
        page = self._current_page()
        if page is None:
            return QRectF()
        disp = rect * page.rotation_matrix
        return QRectF(
            disp.x0 * self.zoom,
            disp.y0 * self.zoom,
            disp.width * self.zoom,
            disp.height * self.zoom,
        )

    def render_page(self):
        page = self._current_page()
        if page is None:
            self.pixmap = QPixmap()
            self.update()
            return

        dpr = self.devicePixelRatioF()
        scale = self.zoom * dpr
        mat = pymupdf.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=mat, alpha=False)

        img = QImage(
            pix.samples,
            pix.width,
            pix.height,
            pix.stride,
            QImage.Format.Format_RGB888,
        ).copy()

        if self.theme == self.THEME_NIGHT:
            img.invertPixels(QImage.InvertMode.InvertRgb)

        pm = QPixmap.fromImage(img)
        if self.theme == self.THEME_SEPIA:
            painter = QPainter(pm)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Multiply)
            painter.fillRect(pm.rect(), QColor(246, 236, 214))
            painter.end()

        pm.setDevicePixelRatio(dpr)
        self.pixmap = pm

        logical_w = max(1, int(round(pix.width / dpr)))
        logical_h = max(1, int(round(pix.height / dpr)))
        self.display_size = QSize(logical_w, logical_h)
        self.setFixedSize(self.display_size)

        try:
            self._page_links = page.get_links()
        except Exception:
            self._page_links = []

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self.pixmap.isNull():
            painter.fillRect(self.rect(), QColor("#18181a"))
            return

        painter.drawPixmap(0, 0, self.pixmap)

        if self.search_rects:
            painter.setBrush(QColor(255, 220, 0, 115))
            painter.setPen(QPen(QColor(255, 150, 0, 220), 1.5))
            for r in self.search_rects:
                painter.drawRect(self.pdf_rect_to_widget(r))

        if self._selected_word_rects:
            painter.setBrush(QColor(40, 130, 255, 85))
            painter.setPen(Qt.PenStyle.NoPen)
            for r in self._selected_word_rects:
                painter.drawRect(self.pdf_rect_to_widget(r))

        if self._dragging and self.tool in (
            self.TOOL_SELECT,
            self.TOOL_HIGHLIGHT,
            self.TOOL_UNDERLINE,
            self.TOOL_STRIKEOUT,
        ):
            drag_qrect = QRectF(self._drag_start_pt, self._drag_curr_pt).normalized()
            if self.tool == self.TOOL_SELECT:
                painter.setBrush(QColor(60, 145, 255, 40))
                painter.setPen(QPen(QColor(60, 145, 255, 200), 1, Qt.PenStyle.DashLine))
            else:
                r, g, b = self.annot_color
                painter.setBrush(QColor(int(r * 255), int(g * 255), int(b * 255), 65))
                painter.setPen(QPen(QColor(int(r * 255), int(g * 255), int(b * 255), 220), 1.5))
            painter.drawRect(drag_qrect)

        if self._dragging and self.tool == self.TOOL_DRAW and len(self._ink_points) > 1:
            r, g, b = self.annot_color
            pen = QPen(
                QColor(int(r * 255), int(g * 255), int(b * 255)),
                self.pen_width * self.zoom,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
            painter.setPen(pen)
            path = QPainterPath()
            path.moveTo(self._ink_points[0])
            for pt in self._ink_points[1:]:
                path.lineTo(pt)
            painter.drawPath(path)

        painter.end()

    def _find_link_at(self, pdf_pt: pymupdf.Point):
        for link in self._page_links:
            rect = link.get("from")
            if rect and pymupdf.Rect(rect).contains(pdf_pt):
                return link
        return None

    def _find_annot_at(self, page, pdf_pt: pymupdf.Point):
        for annot in page.annots() or []:
            r = annot.rect + (-4, -4, 4, 4)
            if r.contains(pdf_pt):
                return annot
        return None

    def mousePressEvent(self, event):
        page = self._current_page()
        if page is None:
            return

        if event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(event.pos())
            return

        if event.button() != Qt.MouseButton.LeftButton:
            return

        pos = event.position()
        pdf_pt = self.widget_pt_to_pdf(pos)

        if self.tool == self.TOOL_HAND:
            link = self._find_link_at(pdf_pt)
            if link:
                self._activate_link(link)
                return
            self._dragging = True
            self._pan_start = event.globalPosition().toPoint()
            self._pan_h_val = self.scroll_area.horizontalScrollBar().value()
            self._pan_v_val = self.scroll_area.verticalScrollBar().value()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return

        if self.tool == self.TOOL_ERASER:
            annot = self._find_annot_at(page, pdf_pt)
            if annot is not None:
                page.delete_annot(annot)
                self.doc.reload_page(page)
                self.render_page()
                self.documentModified.emit()
                self.statusMessage.emit("Deleted annotation")
            else:
                self.statusMessage.emit("No annotation found at click position")
            return

        if self.tool == self.TOOL_NOTE:
            existing = self._find_annot_at(page, pdf_pt)
            if existing is not None and existing.type[0] == pymupdf.PDF_ANNOT_TEXT:
                old_text = existing.info.get("content", "")
                dlg = NoteDialog(old_text, "Edit Sticky Note", self)
                if dlg.exec() == QDialog.DialogCode.Accepted:
                    existing.set_info(content=dlg.get_text())
                    existing.update()
                    self.doc.reload_page(page)
                    self.render_page()
                    self.documentModified.emit()
                    self.statusMessage.emit("Updated sticky note")
                return

            dlg = NoteDialog("", "Add Sticky Note", self)
            if dlg.exec() == QDialog.DialogCode.Accepted:
                note_text = dlg.get_text()
                if note_text:
                    annot = page.add_text_annot(pdf_pt, note_text, icon="Note")
                    annot.set_colors(stroke=self.annot_color)
                    annot.update()
                    self.doc.reload_page(page)
                    self.render_page()
                    self.documentModified.emit()
                    self.statusMessage.emit("Added sticky note")
            return

        if self.tool == self.TOOL_TEXT:
            text, ok = QInputDialog.getMultiLineText(
                self, "Add Text Box", "Enter text to place on page:"
            )
            if ok and text.strip():
                lines = text.strip().splitlines()
                max_len = max(len(line) for line in lines)
                box_w = max(120, min(420, max_len * 7.5 + 20))
                box_h = max(28, len(lines) * 18 + 14)
                rect = pymupdf.Rect(pdf_pt.x, pdf_pt.y, pdf_pt.x + box_w, pdf_pt.y + box_h)
                annot = page.add_freetext_annot(
                    rect,
                    text.strip(),
                    fontsize=12,
                    text_color=self.annot_color,
                    fill_color=(1, 1, 1),
                    border_color=self.annot_color,
                    rotate=page.rotation,
                )
                annot.update()
                self.doc.reload_page(page)
                self.render_page()
                self.documentModified.emit()
                self.statusMessage.emit("Added text box annotation")
            return

        if self.tool == self.TOOL_DRAW:
            self._dragging = True
            self._ink_points = [pos]
            self.update()
            return

        if self.tool == self.TOOL_SELECT:
            existing = self._find_annot_at(page, pdf_pt)
            if existing is not None and existing.type[0] == pymupdf.PDF_ANNOT_TEXT:
                content = existing.info.get("content", "")
                dlg = NoteDialog(content, "Sticky Note", self)
                if dlg.exec() == QDialog.DialogCode.Accepted:
                    existing.set_info(content=dlg.get_text())
                    existing.update()
                    self.doc.reload_page(page)
                    self.render_page()
                    self.documentModified.emit()
                return

            link = self._find_link_at(pdf_pt)
            if link:
                self._activate_link(link)
                return

        self._dragging = True
        self._drag_start_pt = pos
        self._drag_curr_pt = pos
        self.clear_selection()

    def mouseMoveEvent(self, event):
        page = self._current_page()
        if page is None:
            return

        pos = event.position()

        if not self._dragging:
            if self.tool in (self.TOOL_HAND, self.TOOL_SELECT):
                pdf_pt = self.widget_pt_to_pdf(pos)
                if self._find_link_at(pdf_pt):
                    self.setCursor(Qt.CursorShape.PointingHandCursor)
                else:
                    self._update_cursor()
            return

        if self.tool == self.TOOL_HAND:
            delta = event.globalPosition().toPoint() - self._pan_start
            self.scroll_area.horizontalScrollBar().setValue(self._pan_h_val - delta.x())
            self.scroll_area.verticalScrollBar().setValue(self._pan_v_val - delta.y())
            return

        if self.tool == self.TOOL_DRAW:
            self._ink_points.append(pos)
            self.update()
            return

        self._drag_curr_pt = pos
        if self.tool == self.TOOL_SELECT:
            self._compute_word_selection()
        self.update()

    def mouseReleaseEvent(self, event):
        page = self._current_page()
        if not self._dragging or page is None:
            return

        self._dragging = False

        if self.tool == self.TOOL_HAND:
            self._update_cursor()
            return

        if self.tool == self.TOOL_DRAW:
            if len(self._ink_points) > 1:
                pdf_stroke = [
                    (pt.x, pt.y)
                    for pt in (self.widget_pt_to_pdf(p) for p in self._ink_points)
                ]
                annot = page.add_ink_annot([pdf_stroke])
                annot.set_colors(stroke=self.annot_color)
                annot.set_border(width=self.pen_width)
                annot.update()
                self.doc.reload_page(page)
                self.render_page()
                self.documentModified.emit()
                self.statusMessage.emit("Added freehand drawing")
            self._ink_points = []
            self.update()
            return

        if self.tool == self.TOOL_SELECT:
            self._compute_word_selection()
            if self._selected_text:
                self.statusMessage.emit(
                    f"Selected {len(self._selected_text)} chars — Press Ctrl+C to copy or right-click to annotate"
                )
            self.update()
            return

        if self.tool in (self.TOOL_HIGHLIGHT, self.TOOL_UNDERLINE, self.TOOL_STRIKEOUT):
            self._compute_word_selection()
            if self._selected_word_rects:
                self._apply_text_markup(self.tool, self._selected_word_rects)
            else:
                drag_pdf_rect = self.widget_rect_to_pdf(self._drag_start_pt, self._drag_curr_pt)
                if drag_pdf_rect.width > 4 and drag_pdf_rect.height > 4:
                    self._apply_text_markup(self.tool, [drag_pdf_rect])
            self.clear_selection()

    def _compute_word_selection(self):
        page = self._current_page()
        if page is None:
            return
        drag_pdf_rect = self.widget_rect_to_pdf(self._drag_start_pt, self._drag_curr_pt)
        if drag_pdf_rect.width < 2 and drag_pdf_rect.height < 2:
            self._selected_word_rects = []
            self._selected_text = ""
            return

        words = page.get_text("words")
        matched = []
        for w in words:
            w_rect = pymupdf.Rect(w[0], w[1], w[2], w[3])
            if w_rect.intersects(drag_pdf_rect):
                matched.append((w[5], w[6], w[7], w_rect, w[4]))

        matched.sort(key=lambda item: (item[0], item[1], item[2]))
        self._selected_word_rects = [item[3] for item in matched]

        lines = []
        curr_key = None
        curr_line = []
        for blk, ln, _, _, txt in matched:
            if curr_key is not None and (blk, ln) != curr_key:
                lines.append(" ".join(curr_line))
                curr_line = []
            curr_key = (blk, ln)
            curr_line.append(txt)
        if curr_line:
            lines.append(" ".join(curr_line))
        self._selected_text = "\n".join(lines)

    def _apply_text_markup(self, mode: str, rects: list[pymupdf.Rect]):
        page = self._current_page()
        if page is None or not rects:
            return

        if mode == self.TOOL_HIGHLIGHT:
            annot = page.add_highlight_annot(rects)
            label = "highlight"
        elif mode == self.TOOL_UNDERLINE:
            annot = page.add_underline_annot(rects)
            label = "underline"
        else:
            annot = page.add_strikeout_annot(rects)
            label = "strikeout"

        annot.set_colors(stroke=self.annot_color)
        annot.update()
        self.doc.reload_page(page)
        self.render_page()
        self.documentModified.emit()
        self.statusMessage.emit(f"Added {label} annotation")

    def copy_selected_text(self):
        if self._selected_text:
            QApplication.clipboard().setText(self._selected_text)
            self.statusMessage.emit(
                f"Copied {len(self._selected_text)} characters to clipboard"
            )

    def _activate_link(self, link: dict):
        kind = link.get("kind")
        if kind == pymupdf.LINK_GOTO and "page" in link:
            target = link["page"]
            if isinstance(target, int) and target >= 0:
                self.navigateToPage.emit(target)
        elif kind == pymupdf.LINK_URI and link.get("uri"):
            uri = link["uri"]
            reply = QMessageBox.question(
                self,
                "Open External Link",
                f"Open link in your default browser?\n\n{uri}",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                QDesktopServices.openUrl(QUrl(uri))

    def _show_context_menu(self, pos: QPoint):
        menu = QMenu(self)
        if self._selected_text:
            act_copy = menu.addAction("Copy Selected Text (Ctrl+C)")
            act_copy.triggered.connect(self.copy_selected_text)
            menu.addSeparator()
            act_hl = menu.addAction("Highlight Selection")
            act_hl.triggered.connect(
                lambda: (
                    self._apply_text_markup(self.TOOL_HIGHLIGHT, self._selected_word_rects),
                    self.clear_selection(),
                )
            )
            act_ul = menu.addAction("Underline Selection")
            act_ul.triggered.connect(
                lambda: (
                    self._apply_text_markup(self.TOOL_UNDERLINE, self._selected_word_rects),
                    self.clear_selection(),
                )
            )
            act_so = menu.addAction("Strikeout Selection")
            act_so.triggered.connect(
                lambda: (
                    self._apply_text_markup(self.TOOL_STRIKEOUT, self._selected_word_rects),
                    self.clear_selection(),
                )
            )
            menu.addSeparator()

        page = self._current_page()
        if page is not None:
            pdf_pt = self.widget_pt_to_pdf(QPointF(pos))
            annot = self._find_annot_at(page, pdf_pt)
            if annot is not None:
                act_del = menu.addAction("Delete Annotation Here")
                act_del.triggered.connect(lambda: self._delete_annot(annot))

            act_copy_all = menu.addAction("Copy All Text on Page")
            act_copy_all.triggered.connect(self._copy_all_page_text)

        if not menu.isEmpty():
            menu.exec(self.mapToGlobal(pos))

    def _delete_annot(self, annot):
        page = self._current_page()
        if page is None:
            return
        page.delete_annot(annot)
        self.doc.reload_page(page)
        self.render_page()
        self.documentModified.emit()
        self.statusMessage.emit("Deleted annotation")

    def _copy_all_page_text(self):
        page = self._current_page()
        if page is None:
            return
        text = page.get_text("text")
        QApplication.clipboard().setText(text)
        self.statusMessage.emit("Copied full page text to clipboard")

    def keyPressEvent(self, event):
        if event.matches(QKeySequence.StandardKey.Copy) and self._selected_text:
            self.copy_selected_text()
            return
        super().keyPressEvent(event)


# =============================================================================
# Document Tab (One Open PDF with Sidebar + Canvas + State)
# =============================================================================
class PDFDocumentTab(QWidget):
    titleChanged = pyqtSignal(str)
    statusChanged = pyqtSignal(str)
    pageChanged = pyqtSignal(int, int)
    zoomChanged = pyqtSignal(float)

    def __init__(self, file_path: str, doc, parent=None):
        super().__init__(parent)
        self.file_path = os.path.abspath(file_path)
        self.doc = doc
        self.current_page = 0
        self.modified = False

        self.search_query = ""
        self.search_pages = []
        self.search_idx = -1

        self.thumb_timer = QTimer(self)
        self.thumb_timer.timeout.connect(self._load_thumb_batch)
        self.thumb_next_idx = 0

        self._build_ui()
        self._populate_sidebar()
        self.go_to_page(0, force=True)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        self.sidebar_tabs = QTabWidget()
        self.sidebar_tabs.setMinimumWidth(200)
        self.sidebar_tabs.setMaximumWidth(320)

        self.thumb_list = QListWidget()
        self.thumb_list.setIconSize(QSize(130, 172))
        self.thumb_list.setSpacing(4)
        self.thumb_list.currentRowChanged.connect(self._on_thumb_row_changed)
        self.thumb_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.thumb_list.customContextMenuRequested.connect(self._on_thumb_context_menu)
        self.sidebar_tabs.addTab(self.thumb_list, "Pages")

        self.toc_tree = QTreeWidget()
        self.toc_tree.setHeaderHidden(True)
        self.toc_tree.itemClicked.connect(self._on_toc_clicked)
        self.sidebar_tabs.addTab(self.toc_tree, "Bookmarks")

        annot_panel = QWidget()
        annot_layout = QVBoxLayout(annot_panel)
        annot_layout.setContentsMargins(6, 6, 6, 6)
        self.annot_list = QListWidget()
        self.annot_list.itemClicked.connect(self._on_annot_clicked)
        annot_layout.addWidget(self.annot_list)
        btn_del_annot = QPushButton("Delete Selected Comment")
        btn_del_annot.clicked.connect(self._delete_selected_sidebar_annot)
        annot_layout.addWidget(btn_del_annot)
        self.sidebar_tabs.addTab(annot_panel, "Comments")

        self.splitter.addWidget(self.sidebar_tabs)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll_area.viewport().installEventFilter(self)

        self.canvas_host = QWidget()
        self.canvas_host.setStyleSheet("background-color: #121214;")
        host_layout = QVBoxLayout(self.canvas_host)
        host_layout.setContentsMargins(28, 28, 28, 28)
        host_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.canvas = PDFCanvas(self.scroll_area)
        self.canvas.documentModified.connect(self._on_document_modified)
        self.canvas.statusMessage.connect(self.statusChanged.emit)
        self.canvas.navigateToPage.connect(self.go_to_page)
        host_layout.addWidget(self.canvas)

        self.scroll_area.setWidget(self.canvas_host)
        self.splitter.addWidget(self.scroll_area)
        self.splitter.setSizes([225, 1055])

        root.addWidget(self.splitter)

    def display_title(self) -> str:
        name = os.path.basename(self.file_path)
        return f"● {name}" if self.modified else name

    def mark_modified(self, flag: bool = True):
        self.modified = flag
        self.titleChanged.emit(self.display_title())

    def _on_document_modified(self):
        self.mark_modified(True)
        self._refresh_single_thumbnail(self.current_page)
        self._populate_annotations_list()

    def _populate_sidebar(self):
        self._rebuild_thumbnails()
        self._populate_toc()
        self._populate_annotations_list()

    def _rebuild_thumbnails(self):
        self.thumb_timer.stop()
        self.thumb_list.blockSignals(True)
        self.thumb_list.clear()
        for idx in range(len(self.doc)):
            item = QListWidgetItem(f"Page {idx + 1}")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.thumb_list.addItem(item)
        if len(self.doc) > 0:
            self.thumb_list.setCurrentRow(min(self.current_page, len(self.doc) - 1))
        self.thumb_list.blockSignals(False)

        self.thumb_next_idx = 0
        self.thumb_timer.start(15)

    def _load_thumb_batch(self):
        if not self.doc:
            self.thumb_timer.stop()
            return
        end = min(self.thumb_next_idx + 8, len(self.doc))
        for idx in range(self.thumb_next_idx, end):
            self._refresh_single_thumbnail(idx)
        self.thumb_next_idx = end
        if self.thumb_next_idx >= len(self.doc):
            self.thumb_timer.stop()

    def _refresh_single_thumbnail(self, idx: int):
        if not self.doc or not (0 <= idx < len(self.doc)):
            return
        page = self.doc[idx]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(0.2, 0.2), alpha=False)
        img = QImage(
            pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888
        ).copy()
        item = self.thumb_list.item(idx)
        if item:
            item.setIcon(QIcon(QPixmap.fromImage(img)))

    def _populate_toc(self):
        self.toc_tree.clear()
        toc = self.doc.get_toc()
        if not toc:
            empty = QTreeWidgetItem(["No bookmarks in this PDF"])
            empty.setFlags(Qt.ItemFlag.NoItemFlags)
            self.toc_tree.addTopLevelItem(empty)
            return

        stack = []
        for level, title, page_num in toc:
            item = QTreeWidgetItem([f"{title}  (p.{page_num})"])
            item.setData(0, Qt.ItemDataRole.UserRole, max(0, page_num - 1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            if stack:
                stack[-1][1].addChild(item)
            else:
                self.toc_tree.addTopLevelItem(item)
            stack.append((level, item))
        self.toc_tree.expandToDepth(1)

    def _populate_annotations_list(self):
        self.annot_list.clear()
        count = 0
        for pno in range(len(self.doc)):
            page = self.doc[pno]
            for annot in page.annots() or []:
                atype = annot.type[1]
                content = (annot.info.get("content") or "").strip()
                preview = f" — {content[:40]}" if content else ""
                item = QListWidgetItem(f"P.{pno + 1} [{atype}]{preview}")
                item.setData(Qt.ItemDataRole.UserRole, (pno, annot.xref))
                self.annot_list.addItem(item)
                count += 1

        if count == 0:
            empty = QListWidgetItem("No annotations or comments yet")
            empty.setFlags(Qt.ItemFlag.NoItemFlags)
            self.annot_list.addItem(empty)

    def _on_thumb_row_changed(self, row: int):
        if row >= 0:
            self.go_to_page(row)

    def _on_toc_clicked(self, item: QTreeWidgetItem, _col: int):
        pno = item.data(0, Qt.ItemDataRole.UserRole)
        if isinstance(pno, int):
            self.go_to_page(pno)

    def _on_annot_clicked(self, item: QListWidgetItem):
        data = item.data(Qt.ItemDataRole.UserRole)
        if isinstance(data, tuple):
            pno, _xref = data
            self.go_to_page(pno)

    def _delete_selected_sidebar_annot(self):
        item = self.annot_list.currentItem()
        if not item:
            return
        data = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(data, tuple):
            return
        pno, xref = data
        page = self.doc[pno]
        for annot in page.annots() or []:
            if annot.xref == xref:
                page.delete_annot(annot)
                self.doc.reload_page(page)
                if pno == self.current_page:
                    self.canvas.render_page()
                self._refresh_single_thumbnail(pno)
                self._populate_annotations_list()
                self.mark_modified(True)
                self.statusChanged.emit(f"Deleted annotation on page {pno + 1}")
                break

    def _on_thumb_context_menu(self, pos: QPoint):
        item = self.thumb_list.itemAt(pos)
        if not item:
            return
        row = self.thumb_list.row(item)
        menu = QMenu(self)
        act_cw = menu.addAction("Rotate Page 90° Right")
        act_ccw = menu.addAction("Rotate Page 90° Left")
        menu.addSeparator()
        act_extract = menu.addAction("Extract This Page to New PDF...")
        act_del = menu.addAction("Delete This Page")

        action = menu.exec(self.thumb_list.mapToGlobal(pos))
        if action == act_cw:
            self.rotate_page(90, row)
        elif action == act_ccw:
            self.rotate_page(-90, row)
        elif action == act_extract:
            self.extract_pages_by_indices([row])
        elif action == act_del:
            self.delete_page(row)

    def go_to_page(self, index: int, force: bool = False):
        if not self.doc or len(self.doc) == 0:
            return
        index = max(0, min(index, len(self.doc) - 1))
        if not force and index == self.current_page:
            return

        self.current_page = index
        self.canvas.set_document_page(self.doc, self.current_page)
        self._update_search_highlights()

        self.thumb_list.blockSignals(True)
        self.thumb_list.setCurrentRow(self.current_page)
        self.thumb_list.blockSignals(False)

        self.scroll_area.verticalScrollBar().setValue(0)
        self.pageChanged.emit(self.current_page + 1, len(self.doc))

    def set_zoom(self, zoom_val: float):
        zoom_val = max(0.25, min(4.0, zoom_val))
        self.canvas.zoom = zoom_val
        self.canvas.render_page()
        self.zoomChanged.emit(zoom_val)

    def zoom_in(self):
        self.set_zoom(self.canvas.zoom * 1.15)

    def zoom_out(self):
        self.set_zoom(self.canvas.zoom / 1.15)

    def fit_width(self):
        if not self.doc or len(self.doc) == 0:
            return
        page_w = self.doc[self.current_page].rect.width
        avail_w = max(220, self.scroll_area.viewport().width() - 64)
        self.set_zoom(avail_w / page_w)

    def fit_page(self):
        if not self.doc or len(self.doc) == 0:
            return
        rect = self.doc[self.current_page].rect
        avail_w = max(220, self.scroll_area.viewport().width() - 64)
        avail_h = max(220, self.scroll_area.viewport().height() - 64)
        self.set_zoom(min(avail_w / rect.width, avail_h / rect.height))

    def toggle_sidebar(self):
        self.sidebar_tabs.setVisible(not self.sidebar_tabs.isVisible())

    def rotate_page(self, degrees: int, pno: int | None = None):
        if not self.doc:
            return
        idx = self.current_page if pno is None else pno
        page = self.doc[idx]
        page.set_rotation((page.rotation + degrees) % 360)
        if idx == self.current_page:
            self.canvas.render_page()
        self._refresh_single_thumbnail(idx)
        self.mark_modified(True)
        self.statusChanged.emit(f"Rotated page {idx + 1}")

    def rotate_all_pages(self, degrees: int):
        if not self.doc:
            return
        for idx in range(len(self.doc)):
            page = self.doc[idx]
            page.set_rotation((page.rotation + degrees) % 360)
        self.canvas.render_page()
        self._rebuild_thumbnails()
        self.mark_modified(True)
        self.statusChanged.emit("Rotated all pages")

    def delete_page(self, pno: int | None = None):
        if not self.doc:
            return
        if len(self.doc) <= 1:
            QMessageBox.warning(self, "Cannot Delete", "A PDF must have at least 1 page.")
            return
        idx = self.current_page if pno is None else pno
        reply = QMessageBox.question(
            self,
            "Delete Page",
            f"Delete page {idx + 1} from this document?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        self.doc.delete_page(idx)
        new_idx = min(self.current_page, len(self.doc) - 1)
        self._rebuild_thumbnails()
        self._populate_annotations_list()
        self.go_to_page(new_idx, force=True)
        self.mark_modified(True)
        self.statusChanged.emit(f"Deleted page {idx + 1}")

    def insert_blank_page(self):
        if not self.doc:
            return
        ref = self.doc[self.current_page].rect
        insert_at = self.current_page + 1
        self.doc.new_page(pno=insert_at, width=ref.width, height=ref.height)
        self._rebuild_thumbnails()
        self.go_to_page(insert_at, force=True)
        self.mark_modified(True)
        self.statusChanged.emit(f"Inserted blank page at page {insert_at + 1}")

    def insert_pdf_pages(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select PDF to Insert", "", "PDF Files (*.pdf)"
        )
        if not path:
            return
        try:
            src = pymupdf.open(path)
            if src.needs_pass:
                pw, ok = QInputDialog.getText(
                    self, "Encrypted PDF", "Enter password:", QLineEdit.EchoMode.Password
                )
                if not ok or not src.authenticate(pw):
                    src.close()
                    QMessageBox.warning(self, "Error", "Incorrect password.")
                    return
            insert_at = self.current_page + 1
            count = len(src)
            self.doc.insert_pdf(src, start_at=insert_at)
            src.close()
            self._rebuild_thumbnails()
            self._populate_annotations_list()
            self.go_to_page(insert_at, force=True)
            self.mark_modified(True)
            self.statusChanged.emit(f"Inserted {count} page(s) from {os.path.basename(path)}")
        except Exception as exc:
            QMessageBox.critical(self, "Insert Error", f"Could not insert PDF:\n{exc}")

    def extract_pages_by_indices(self, indices: list[int]):
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Extracted Pages As", "extracted.pdf", "PDF Files (*.pdf)"
        )
        if not save_path:
            return
        try:
            out = pymupdf.open()
            for idx in indices:
                out.insert_pdf(self.doc, from_page=idx, to_page=idx)
            out.save(save_path, garbage=3, deflate=True)
            out.close()
            self.statusChanged.emit(f"Extracted {len(indices)} page(s) to {save_path}")
            QMessageBox.information(
                self, "Success", f"Saved {len(indices)} page(s) to:\n{save_path}"
            )
        except Exception as exc:
            QMessageBox.critical(self, "Extract Error", f"Failed to extract pages:\n{exc}")

    def search(self, query: str):
        self.search_query = query.strip()
        self.search_pages = []
        self.search_idx = -1

        if not self.search_query:
            self.canvas.set_search_rects([])
            self.statusChanged.emit("Search cleared")
            return

        for idx in range(len(self.doc)):
            if self.doc[idx].search_for(self.search_query):
                self.search_pages.append(idx)

        if self.search_pages:
            self.search_idx = 0
            self.go_to_page(self.search_pages[0], force=True)
            self.statusChanged.emit(
                f"Found '{self.search_query}' on {len(self.search_pages)} page(s)"
            )
        else:
            self.canvas.set_search_rects([])
            self.statusChanged.emit(f"No matches for '{self.search_query}'")

    def search_next(self):
        if not self.search_pages:
            return
        self.search_idx = (self.search_idx + 1) % len(self.search_pages)
        self.go_to_page(self.search_pages[self.search_idx], force=True)
        self.statusChanged.emit(
            f"Match page {self.search_idx + 1} of {len(self.search_pages)}"
        )

    def search_prev(self):
        if not self.search_pages:
            return
        self.search_idx = (self.search_idx - 1) % len(self.search_pages)
        self.go_to_page(self.search_pages[self.search_idx], force=True)
        self.statusChanged.emit(
            f"Match page {self.search_idx + 1} of {len(self.search_pages)}"
        )

    def _update_search_highlights(self):
        if not self.search_query or not self.doc:
            self.canvas.set_search_rects([])
            return
        rects = self.doc[self.current_page].search_for(self.search_query)
        self.canvas.set_search_rects(rects)

    def save(self) -> bool:
        if not self.doc:
            return False
        try:
            if self.doc.can_save_incrementally():
                self.doc.saveIncr()
            else:
                folder = os.path.dirname(self.file_path)
                fd, tmp_path = tempfile.mkstemp(suffix=".pdf", dir=folder)
                os.close(fd)
                try:
                    self.doc.save(tmp_path, garbage=3, deflate=True)
                    saved_page = self.current_page
                    self.doc.close()
                    os.replace(tmp_path, self.file_path)
                    self.doc = pymupdf.open(self.file_path)
                    self.go_to_page(min(saved_page, len(self.doc) - 1), force=True)
                except Exception:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
                    raise
            self.mark_modified(False)
            self.statusChanged.emit(f"Saved: {self.file_path}")
            return True
        except Exception as exc:
            QMessageBox.critical(self, "Save Error", f"Could not save PDF:\n{exc}")
            return False

    def save_as(self) -> bool:
        if not self.doc:
            return False
        new_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF As", self.file_path, "PDF Files (*.pdf)"
        )
        if not new_path:
            return False
        try:
            if os.path.abspath(new_path) == os.path.abspath(self.file_path):
                return self.save()
            self.doc.save(new_path, garbage=3, deflate=True)
            saved_page = self.current_page
            self.doc.close()
            self.file_path = os.path.abspath(new_path)
            self.doc = pymupdf.open(self.file_path)
            self.go_to_page(min(saved_page, len(self.doc) - 1), force=True)
            self.mark_modified(False)
            save_recent_file(self.file_path)
            self.statusChanged.emit(f"Saved copy: {self.file_path}")
            return True
        except Exception as exc:
            QMessageBox.critical(self, "Save As Error", f"Could not save PDF:\n{exc}")
            return False

    def close_document(self):
        self.thumb_timer.stop()
        if self.doc:
            self.doc.close()
            self.doc = None

    def eventFilter(self, source, event):
        if source == self.scroll_area.viewport() and event.type() == QEvent.Type.Wheel:
            if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                if event.angleDelta().y() > 0:
                    self.zoom_in()
                else:
                    self.zoom_out()
                return True
        return super().eventFilter(source, event)


# =============================================================================
# Welcome / Home Screen Widget
# =============================================================================
class HomeScreen(QWidget):
    openRequested = pyqtSignal()
    mergeRequested = pyqtSignal()
    fileSelected = pyqtSignal(str)

    def __init__(self, pdf_icon: QIcon, parent=None):
        super().__init__(parent)
        self.pdf_icon = pdf_icon

        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setFixedWidth(590)
        card.setStyleSheet(
            "QFrame { background-color: #242428; border: 1px solid #38383f; border-radius: 12px; }"
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(32, 30, 32, 30)
        layout.setSpacing(14)

        # Header with Red PDF Swoosh Icon + App Title
        header_row = QHBoxLayout()
        header_row.setSpacing(16)

        logo_lbl = QLabel()
        logo_lbl.setPixmap(load_app_pixmap(64))
        logo_lbl.setFixedSize(64, 64)
        logo_lbl.setStyleSheet("border: none; background: transparent;")
        header_row.addWidget(logo_lbl)

        title_col = QVBoxLayout()
        title_col.setSpacing(3)
        title = QLabel(f"{APP_NAME}")
        title.setStyleSheet("font-size: 26px; font-weight: 700; color: #ffffff; border: none;")
        subtitle = QLabel(
            "100% Offline Desktop PDF Reader, Annotator & Editor — Runs locally on your PC"
        )
        subtitle.setStyleSheet("font-size: 13px; color: #a8a8b2; border: none;")
        subtitle.setWordWrap(True)
        title_col.addWidget(title)
        title_col.addWidget(subtitle)
        header_row.addLayout(title_col, 1)

        layout.addLayout(header_row)

        btn_row = QHBoxLayout()
        btn_open = QPushButton("Open PDF File (Ctrl+O)")
        btn_open.setObjectName("primaryBtn")
        btn_open.clicked.connect(self.openRequested.emit)

        btn_merge = QPushButton("Merge PDFs...")
        btn_merge.clicked.connect(self.mergeRequested.emit)

        btn_row.addWidget(btn_open)
        btn_row.addWidget(btn_merge)
        layout.addLayout(btn_row)

        recent_lbl = QLabel("Recent Files:")
        recent_lbl.setStyleSheet(
            "font-size: 13px; font-weight: 600; color: #d0d0d6; margin-top: 8px; border: none;"
        )
        layout.addWidget(recent_lbl)

        self.recent_list = QListWidget()
        self.recent_list.setIconSize(QSize(22, 22))
        self.recent_list.setSpacing(2)
        self.recent_list.setFixedHeight(230)
        self.recent_list.setStyleSheet(
            "QListWidget { background-color: #1a1a1d; border: 1px solid #35353a; border-radius: 6px; padding: 4px; }"
        )
        self.recent_list.itemDoubleClicked.connect(self._on_recent_clicked)
        layout.addWidget(self.recent_list)

        hint = QLabel("Tip: Drag & drop any PDF file anywhere on this window to open it.")
        hint.setStyleSheet("font-size: 12px; color: #8c8c96; border: none;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

        outer.addWidget(card)
        self.refresh_recent()

    def refresh_recent(self):
        self.recent_list.clear()
        recent = load_recent_files()
        if not recent:
            item = QListWidgetItem("No recent files yet — click Open PDF to start")
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.recent_list.addItem(item)
            return
        for path in recent:
            item = QListWidgetItem(
                self.pdf_icon,
                f" {os.path.basename(path)}   —   {os.path.dirname(path)}",
            )
            item.setToolTip(path)
            item.setData(Qt.ItemDataRole.UserRole, path)
            self.recent_list.addItem(item)

    def _on_recent_clicked(self, item: QListWidgetItem):
        path = item.data(Qt.ItemDataRole.UserRole)
        if path and os.path.isfile(path):
            self.fileSelected.emit(path)


# =============================================================================
# Main Application Window
# =============================================================================
class IftiPDFViewerWindow(QMainWindow):
    def __init__(self, app_icon: QIcon):
        super().__init__()
        self.pdf_icon = app_icon
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(self.pdf_icon)
        self.resize(1360, 860)
        self._settings = QSettings("Ifti", "IftiPDFViewer")
        saved_geo = self._settings.value("window_geometry")
        if saved_geo:
            self.restoreGeometry(saved_geo)
        self.setAcceptDrops(True)
        self.setStyleSheet(DARK_STYLESHEET)

        self.current_tool = PDFCanvas.TOOL_SELECT
        self.current_color = ANNOT_COLORS["Yellow"]
        self.current_theme = PDFCanvas.THEME_NORMAL
        self.current_pen_width = 3.0

        self._build_menu_bar()
        self._build_main_toolbar()
        self._build_annotation_toolbar()
        self._build_central_area()
        self._build_status_bar()
        self._update_controls_state()

    def _build_menu_bar(self):
        mb = self.menuBar()

        file_menu = mb.addMenu("&File")
        self._add_action(file_menu, "Open PDF...", "Ctrl+O", self.open_file_dialog)
        self.recent_menu = file_menu.addMenu("Open Recent")
        self._rebuild_recent_menu()
        file_menu.addSeparator()
        self._add_action(file_menu, "Save", "Ctrl+S", self.save_current)
        self._add_action(file_menu, "Save As...", "Ctrl+Shift+S", self.save_current_as)
        self._add_action(file_menu, "Print...", "Ctrl+P", self.print_current)
        file_menu.addSeparator()
        self._add_action(file_menu, "Document Properties...", "Ctrl+D", self.show_properties)
        self._add_action(file_menu, "Close Tab", "Ctrl+W", self.close_current_tab)
        file_menu.addSeparator()
        self._add_action(file_menu, "Exit", "Alt+F4", self.close)

        edit_menu = mb.addMenu("&Edit")
        self._add_action(edit_menu, "Copy Selected Text", "Ctrl+C", self.copy_selection)
        self._add_action(edit_menu, "Find in Document...", "Ctrl+F", self.focus_search)
        edit_menu.addSeparator()
        self._add_action(edit_menu, "Rotate Current Page 90° Right", "Ctrl+R", lambda: self._call_tab("rotate_page", 90))
        self._add_action(edit_menu, "Rotate Current Page 90° Left", "Ctrl+Shift+R", lambda: self._call_tab("rotate_page", -90))
        self._add_action(edit_menu, "Rotate All Pages 90° Right", None, lambda: self._call_tab("rotate_all_pages", 90))

        view_menu = mb.addMenu("&View")
        self._add_action(view_menu, "Toggle Sidebar", "F9", lambda: self._call_tab("toggle_sidebar"))
        self._add_action(view_menu, "Zoom In", "Ctrl+=", lambda: self._call_tab("zoom_in"))
        self._add_action(view_menu, "Zoom Out", "Ctrl+-", lambda: self._call_tab("zoom_out"))
        self._add_action(view_menu, "Fit Width", "Ctrl+1", lambda: self._call_tab("fit_width"))
        self._add_action(view_menu, "Fit Page", "Ctrl+0", lambda: self._call_tab("fit_page"))
        view_menu.addSeparator()
        self._add_action(view_menu, "Normal Reading Theme", None, lambda: self.set_reading_theme(PDFCanvas.THEME_NORMAL))
        self._add_action(view_menu, "Sepia (Eye-Care) Theme", None, lambda: self.set_reading_theme(PDFCanvas.THEME_SEPIA))
        self._add_action(view_menu, "Night Mode (Dark Invert)", None, lambda: self.set_reading_theme(PDFCanvas.THEME_NIGHT))
        view_menu.addSeparator()
        self._add_action(view_menu, "Fullscreen Mode", "F11", self.toggle_fullscreen)

        tools_menu = mb.addMenu("&Tools")
        self._add_action(tools_menu, "Merge Multiple PDFs...", None, self.merge_pdfs_dialog)
        self._add_action(tools_menu, "Split / Extract Pages...", None, self.split_pdf_dialog)
        tools_menu.addSeparator()
        self._add_action(tools_menu, "Insert Pages from Another PDF...", None, lambda: self._call_tab("insert_pdf_pages"))
        self._add_action(tools_menu, "Insert Blank Page After Current", None, lambda: self._call_tab("insert_blank_page"))
        self._add_action(tools_menu, "Delete Current Page", None, lambda: self._call_tab("delete_page"))
        tools_menu.addSeparator()
        self._add_action(tools_menu, "Export Current Page as PNG...", None, self.export_current_page_png)
        self._add_action(tools_menu, "Export All Pages as PNG...", None, self.export_all_pages_png)
        tools_menu.addSeparator()
        self._add_action(tools_menu, "Protect PDF with Password (AES-256)...", None, self.protect_pdf_dialog)
        if sys.platform == "win32":
            tools_menu.addSeparator()
            self._add_action(tools_menu, "Set as Default PDF App (Windows)...", None, self.open_windows_default_apps)

        help_menu = mb.addMenu("&Help")
        self._add_action(help_menu, f"About {APP_NAME}", None, self.show_about)

    def _add_action(self, menu, label, shortcut, slot):
        act = QAction(label, self)
        if shortcut:
            act.setShortcut(QKeySequence(shortcut))
        act.triggered.connect(slot)
        menu.addAction(act)
        return act

    def _build_main_toolbar(self):
        tb = QToolBar("Primary Toolbar")
        tb.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)

        self.btn_sidebar = QPushButton("☰ Panel")
        self.btn_sidebar.clicked.connect(lambda: self._call_tab("toggle_sidebar"))
        tb.addWidget(self.btn_sidebar)

        self.btn_open = QPushButton("Open PDF")
        self.btn_open.setObjectName("primaryBtn")
        self.btn_open.clicked.connect(self.open_file_dialog)
        tb.addWidget(self.btn_open)

        self.btn_save = QPushButton("Save")
        self.btn_save.setToolTip("Save edits & annotations (Ctrl+S)")
        self.btn_save.clicked.connect(self.save_current)
        tb.addWidget(self.btn_save)

        self.btn_print = QPushButton("Print")
        self.btn_print.clicked.connect(self.print_current)
        tb.addWidget(self.btn_print)

        tb.addSeparator()

        self.btn_prev = QPushButton("◀")
        self.btn_prev.setToolTip("Previous Page")
        self.btn_prev.clicked.connect(self.prev_page)
        tb.addWidget(self.btn_prev)

        self.page_spin = QSpinBox()
        self.page_spin.setMinimum(1)
        self.page_spin.setMaximum(1)
        self.page_spin.setFixedWidth(64)
        self.page_spin.valueChanged.connect(self._on_page_spin_changed)
        tb.addWidget(self.page_spin)

        self.page_total_lbl = QLabel(" / 0")
        self.page_total_lbl.setMinimumWidth(42)
        tb.addWidget(self.page_total_lbl)

        self.btn_next = QPushButton("▶")
        self.btn_next.setToolTip("Next Page")
        self.btn_next.clicked.connect(self.next_page)
        tb.addWidget(self.btn_next)

        tb.addSeparator()

        self.btn_zout = QPushButton("−")
        self.btn_zout.clicked.connect(lambda: self._call_tab("zoom_out"))
        tb.addWidget(self.btn_zout)

        self.zoom_combo = QComboBox()
        self.zoom_combo.setEditable(True)
        self.zoom_combo.setFixedWidth(78)
        self.zoom_combo.addItems(["50%", "75%", "100%", "125%", "150%", "200%", "300%"])
        self.zoom_combo.setCurrentText("125%")
        self.zoom_combo.activated.connect(self._on_zoom_combo_changed)
        self.zoom_combo.lineEdit().returnPressed.connect(self._on_zoom_combo_changed)
        tb.addWidget(self.zoom_combo)

        self.btn_zin = QPushButton("+")
        self.btn_zin.clicked.connect(lambda: self._call_tab("zoom_in"))
        tb.addWidget(self.btn_zin)

        self.btn_fit_w = QPushButton("Fit Width")
        self.btn_fit_w.clicked.connect(lambda: self._call_tab("fit_width"))
        tb.addWidget(self.btn_fit_w)

        self.btn_fit_p = QPushButton("Fit Page")
        self.btn_fit_p.clicked.connect(lambda: self._call_tab("fit_page"))
        tb.addWidget(self.btn_fit_p)

        tb.addSeparator()

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Theme: Light", "Theme: Sepia", "Theme: Night"])
        self.theme_combo.currentIndexChanged.connect(self._on_theme_combo_changed)
        tb.addWidget(self.theme_combo)

        tb.addSeparator()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search text (Ctrl+F)...")
        self.search_input.setFixedWidth(185)
        self.search_input.textChanged.connect(self._on_search_changed)
        self.search_input.returnPressed.connect(lambda: self._call_tab("search_next"))
        tb.addWidget(self.search_input)

        self.btn_find_prev = QPushButton("↑")
        self.btn_find_prev.setToolTip("Previous Match")
        self.btn_find_prev.clicked.connect(lambda: self._call_tab("search_prev"))
        tb.addWidget(self.btn_find_prev)

        self.btn_find_next = QPushButton("↓")
        self.btn_find_next.setToolTip("Next Match")
        self.btn_find_next.clicked.connect(lambda: self._call_tab("search_next"))
        tb.addWidget(self.btn_find_next)

    def _build_annotation_toolbar(self):
        self.addToolBarBreak(Qt.ToolBarArea.TopToolBarArea)
        atb = QToolBar("Annotation & Editing Tools")
        atb.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, atb)

        self.tool_buttons = {}
        tools_spec = [
            (PDFCanvas.TOOL_SELECT, "Select Text (V)", "Select & copy text"),
            (PDFCanvas.TOOL_HAND, "Hand Pan (H)", "Click & drag to scroll page"),
            (PDFCanvas.TOOL_HIGHLIGHT, "Highlight (L)", "Drag over text to highlight"),
            (PDFCanvas.TOOL_UNDERLINE, "Underline (U)", "Drag over text to underline"),
            (PDFCanvas.TOOL_STRIKEOUT, "Strikeout", "Drag over text to strike through"),
            (PDFCanvas.TOOL_NOTE, "Sticky Note (N)", "Click page to place or edit note"),
            (PDFCanvas.TOOL_TEXT, "Text Box (T)", "Click page to type text directly"),
            (PDFCanvas.TOOL_DRAW, "Draw / Sign (D)", "Freehand drawing or signature"),
            (PDFCanvas.TOOL_ERASER, "Eraser (E)", "Click any annotation to delete it"),
        ]

        for tool_id, label, tip in tools_spec:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setToolTip(tip)
            btn.clicked.connect(lambda _checked, tid=tool_id: self.set_active_tool(tid))
            atb.addWidget(btn)
            self.tool_buttons[tool_id] = btn

        self.tool_buttons[PDFCanvas.TOOL_SELECT].setChecked(True)
        atb.addSeparator()

        atb.addWidget(QLabel(" Color: "))
        self.color_combo = QComboBox()
        self.color_combo.setFixedWidth(105)
        for cname, rgb in ANNOT_COLORS.items():
            self.color_combo.addItem(make_color_icon(rgb), cname, rgb)
        self.color_combo.currentIndexChanged.connect(self._on_color_changed)
        atb.addWidget(self.color_combo)

        atb.addWidget(QLabel(" Pen: "))
        self.pen_spin = QSpinBox()
        self.pen_spin.setRange(1, 10)
        self.pen_spin.setValue(3)
        self.pen_spin.setSuffix(" pt")
        self.pen_spin.setFixedWidth(64)
        self.pen_spin.valueChanged.connect(self._on_pen_width_changed)
        atb.addWidget(self.pen_spin)

        atb.addSeparator()

        btn_rot_l = QPushButton("↺ Rotate")
        btn_rot_l.clicked.connect(lambda: self._call_tab("rotate_page", -90))
        atb.addWidget(btn_rot_l)

        btn_rot_r = QPushButton("↻ Rotate")
        btn_rot_r.clicked.connect(lambda: self._call_tab("rotate_page", 90))
        atb.addWidget(btn_rot_r)

        btn_merge_quick = QPushButton("Merge PDFs")
        btn_merge_quick.clicked.connect(self.merge_pdfs_dialog)
        atb.addWidget(btn_merge_quick)

        btn_split_quick = QPushButton("Extract Pages")
        btn_split_quick.clicked.connect(self.split_pdf_dialog)
        atb.addWidget(btn_split_quick)

    def _build_central_area(self):
        self.central_stack = QStackedWidget()

        self.home_screen = HomeScreen(self.pdf_icon)
        self.home_screen.openRequested.connect(self.open_file_dialog)
        self.home_screen.mergeRequested.connect(self.merge_pdfs_dialog)
        self.home_screen.fileSelected.connect(self.open_pdf)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.setIconSize(QSize(16, 16))
        self.tabs.tabCloseRequested.connect(self.close_tab_at)
        self.tabs.currentChanged.connect(self._on_active_tab_changed)

        self.central_stack.addWidget(self.home_screen)
        self.central_stack.addWidget(self.tabs)
        self.central_stack.setCurrentWidget(self.home_screen)
        self.setCentralWidget(self.central_stack)

    def _build_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage(f"{APP_NAME} — 100% offline local PDF desktop app")

    def active_tab(self) -> PDFDocumentTab | None:
        if self.central_stack.currentWidget() is not self.tabs:
            return None
        w = self.tabs.currentWidget()
        return w if isinstance(w, PDFDocumentTab) else None

    def _call_tab(self, method_name: str, *args):
        tab = self.active_tab()
        if tab and hasattr(tab, method_name):
            getattr(tab, method_name)(*args)

    def open_file_dialog(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Open PDF Document(s)", "", "PDF Files (*.pdf)"
        )
        for p in paths:
            self.open_pdf(p)

    def open_pdf(self, path: str):
        abs_path = os.path.abspath(path)
        if not os.path.isfile(abs_path):
            QMessageBox.warning(self, "File Not Found", f"File does not exist:\n{abs_path}")
            return

        for idx in range(self.tabs.count()):
            w = self.tabs.widget(idx)
            if isinstance(w, PDFDocumentTab) and w.file_path == abs_path:
                self.central_stack.setCurrentWidget(self.tabs)
                self.tabs.setCurrentIndex(idx)
                return

        try:
            doc = pymupdf.open(abs_path)
            if doc.needs_pass:
                pw, ok = QInputDialog.getText(
                    self,
                    "Password Protected PDF",
                    f"Enter password for {os.path.basename(abs_path)}:",
                    QLineEdit.EchoMode.Password,
                )
                if not ok or not doc.authenticate(pw):
                    doc.close()
                    QMessageBox.warning(self, "Access Denied", "Incorrect password.")
                    return
        except Exception as exc:
            QMessageBox.critical(self, "Open Error", f"Could not open PDF:\n{exc}")
            return

        self.central_stack.setCurrentWidget(self.tabs)

        tab = PDFDocumentTab(abs_path, doc)
        tab.canvas.set_tool(self.current_tool)
        tab.canvas.set_annot_color(self.current_color)
        tab.canvas.set_pen_width(self.current_pen_width)
        tab.canvas.set_theme(self.current_theme)

        tab.titleChanged.connect(lambda t, w=tab: self._update_tab_title(w, t))
        tab.statusChanged.connect(self.status_bar.showMessage)
        tab.pageChanged.connect(self._on_tab_page_changed)
        tab.zoomChanged.connect(self._on_tab_zoom_changed)

        idx = self.tabs.addTab(tab, self.pdf_icon, tab.display_title())
        self.tabs.setTabToolTip(idx, abs_path)
        self.tabs.setCurrentIndex(idx)

        QTimer.singleShot(30, tab.fit_width)

        save_recent_file(abs_path)
        self._rebuild_recent_menu()
        self._update_controls_state()
        self.status_bar.showMessage(f"Opened {os.path.basename(abs_path)} ({len(doc)} pages)")

    def _update_tab_title(self, tab: PDFDocumentTab, title: str):
        idx = self.tabs.indexOf(tab)
        if idx >= 0:
            self.tabs.setTabText(idx, title)
            if idx == self.tabs.currentIndex():
                self.setWindowTitle(f"{title} — {APP_NAME}")

    def close_current_tab(self):
        if self.central_stack.currentWidget() is self.tabs and self.tabs.currentIndex() >= 0:
            self.close_tab_at(self.tabs.currentIndex())

    def close_tab_at(self, idx: int) -> bool:
        w = self.tabs.widget(idx)
        if isinstance(w, PDFDocumentTab):
            if w.modified:
                reply = QMessageBox.question(
                    self,
                    "Unsaved Changes",
                    f"Save changes to '{os.path.basename(w.file_path)}' before closing?",
                    QMessageBox.StandardButton.Save
                    | QMessageBox.StandardButton.Discard
                    | QMessageBox.StandardButton.Cancel,
                )
                if reply == QMessageBox.StandardButton.Cancel:
                    return False
                if reply == QMessageBox.StandardButton.Save:
                    if not w.save():
                        return False
            w.close_document()
        self.tabs.removeTab(idx)

        if self.tabs.count() == 0:
            self.home_screen.refresh_recent()
            self.central_stack.setCurrentWidget(self.home_screen)
            self.setWindowTitle(APP_NAME)
        self._update_controls_state()
        return True

    def _on_active_tab_changed(self, _idx: int):
        tab = self.active_tab()
        self._update_controls_state()
        if not tab:
            return
        self.setWindowTitle(f"{tab.display_title()} — {APP_NAME}")
        self._on_tab_page_changed(tab.current_page + 1, len(tab.doc))
        self._on_tab_zoom_changed(tab.canvas.zoom)
        self.search_input.blockSignals(True)
        self.search_input.setText(tab.search_query)
        self.search_input.blockSignals(False)

    def _update_controls_state(self):
        has_doc = self.active_tab() is not None
        for widget in (
            self.btn_sidebar,
            self.btn_save,
            self.btn_print,
            self.btn_prev,
            self.page_spin,
            self.btn_next,
            self.btn_zout,
            self.zoom_combo,
            self.btn_zin,
            self.btn_fit_w,
            self.btn_fit_p,
            self.search_input,
            self.btn_find_prev,
            self.btn_find_next,
        ):
            widget.setEnabled(has_doc)
        if not has_doc:
            self.page_total_lbl.setText(" / 0")

    def _rebuild_recent_menu(self):
        self.recent_menu.clear()
        recent = load_recent_files()
        if not recent:
            act = self.recent_menu.addAction("(No recent files)")
            act.setEnabled(False)
            return
        for p in recent:
            act = self.recent_menu.addAction(self.pdf_icon, os.path.basename(p))
            act.setToolTip(p)
            act.triggered.connect(lambda _chk, path=p: self.open_pdf(path))

    def set_active_tool(self, tool_id: str):
        self.current_tool = tool_id
        for tid, btn in self.tool_buttons.items():
            btn.setChecked(tid == tool_id)
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, PDFDocumentTab):
                w.canvas.set_tool(tool_id)
        self.status_bar.showMessage(f"Tool active: {tool_id.capitalize()}")

    def _on_color_changed(self, idx: int):
        rgb = self.color_combo.itemData(idx)
        if rgb:
            self.current_color = rgb
            for i in range(self.tabs.count()):
                w = self.tabs.widget(i)
                if isinstance(w, PDFDocumentTab):
                    w.canvas.set_annot_color(rgb)

    def _on_pen_width_changed(self, val: int):
        self.current_pen_width = float(val)
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, PDFDocumentTab):
                w.canvas.set_pen_width(float(val))

    def _on_theme_combo_changed(self, idx: int):
        themes = [PDFCanvas.THEME_NORMAL, PDFCanvas.THEME_SEPIA, PDFCanvas.THEME_NIGHT]
        self.set_reading_theme(themes[idx])

    def set_reading_theme(self, theme: str):
        self.current_theme = theme
        idx_map = {PDFCanvas.THEME_NORMAL: 0, PDFCanvas.THEME_SEPIA: 1, PDFCanvas.THEME_NIGHT: 2}
        self.theme_combo.blockSignals(True)
        self.theme_combo.setCurrentIndex(idx_map.get(theme, 0))
        self.theme_combo.blockSignals(False)

        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, PDFDocumentTab):
                w.canvas.set_theme(theme)

    def _on_tab_page_changed(self, current: int, total: int):
        self.page_spin.blockSignals(True)
        self.page_spin.setMaximum(max(1, total))
        self.page_spin.setValue(current)
        self.page_spin.blockSignals(False)
        self.page_total_lbl.setText(f" / {total}")

    def _on_tab_zoom_changed(self, zoom: float):
        self.zoom_combo.blockSignals(True)
        self.zoom_combo.setCurrentText(f"{int(round(zoom * 100))}%")
        self.zoom_combo.blockSignals(False)

    def _on_page_spin_changed(self, value: int):
        tab = self.active_tab()
        if tab:
            tab.go_to_page(value - 1)

    def _on_zoom_combo_changed(self):
        tab = self.active_tab()
        if not tab:
            return
        raw = self.zoom_combo.currentText().replace("%", "").strip()
        try:
            pct = float(raw)
            tab.set_zoom(pct / 100.0)
        except ValueError:
            self._on_tab_zoom_changed(tab.canvas.zoom)

    def prev_page(self):
        tab = self.active_tab()
        if tab:
            tab.go_to_page(tab.current_page - 1)

    def next_page(self):
        tab = self.active_tab()
        if tab:
            tab.go_to_page(tab.current_page + 1)

    def focus_search(self):
        self.search_input.setFocus()
        self.search_input.selectAll()

    def _on_search_changed(self, text: str):
        tab = self.active_tab()
        if tab:
            tab.search(text)

    def copy_selection(self):
        tab = self.active_tab()
        if tab:
            tab.canvas.copy_selected_text()

    def save_current(self):
        tab = self.active_tab()
        if tab:
            tab.save()

    def save_current_as(self):
        tab = self.active_tab()
        if tab:
            tab.save_as()

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def open_windows_default_apps(self):
        if sys.platform == "win32":
            QDesktopServices.openUrl(QUrl("ms-settings:defaultapps"))
            QMessageBox.information(
                self,
                "Set as Default PDF App",
                "Windows Default Apps settings opened.\n\n"
                "1. Search for \"Ifti PDF Viewer\" (or \".pdf\") in the list.\n"
                "2. Select Ifti PDF Viewer as your default app for .pdf files.\n\n"
                "Every PDF file on your computer will then show the red PDF icon and open directly in Ifti PDF Viewer.",
            )

    def show_about(self):
        QMessageBox.about(
            self,
            f"About {APP_NAME}",
            f"<h3>{APP_NAME} v{APP_VERSION}</h3>"
            f"<p>100% Offline Desktop PDF Viewer, Annotator &amp; Editor.</p>"
            f"<p>Built with PyQt6 and PyMuPDF — runs locally on your computer with no browser required.</p>",
        )

    def merge_pdfs_dialog(self):
        dlg = MergePDFDialog(self.pdf_icon, self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        files = dlg.get_files()
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Merged PDF", "merged_document.pdf", "PDF Files (*.pdf)"
        )
        if not save_path:
            return
        try:
            merged = pymupdf.open()
            for p in files:
                src = pymupdf.open(p)
                if src.needs_pass:
                    pw, ok = QInputDialog.getText(
                        self,
                        "Encrypted PDF",
                        f"Enter password for {os.path.basename(p)}:",
                        QLineEdit.EchoMode.Password,
                    )
                    if not ok or not src.authenticate(pw):
                        src.close()
                        merged.close()
                        QMessageBox.warning(
                            self, "Merge Cancelled", f"Could not unlock {os.path.basename(p)}."
                        )
                        return
                merged.insert_pdf(src)
                src.close()
            merged.save(save_path, garbage=3, deflate=True)
            merged.close()
            self.status_bar.showMessage(f"Merged {len(files)} PDFs into {save_path}")
            self.open_pdf(save_path)
        except Exception as exc:
            QMessageBox.critical(self, "Merge Error", f"Could not merge PDFs:\n{exc}")

    def split_pdf_dialog(self):
        tab = self.active_tab()
        if not tab or not tab.doc:
            QMessageBox.information(self, "Extract Pages", "Open a PDF document first.")
            return
        total = len(tab.doc)
        text, ok = QInputDialog.getText(
            self,
            "Split / Extract Pages",
            f"Enter pages or ranges to extract (1 to {total}), e.g. 1-3, 5, 8-10:",
            text=f"{tab.current_page + 1}",
        )
        if not ok:
            return
        try:
            indices = parse_page_ranges(text, total)
            tab.extract_pages_by_indices(indices)
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Range", str(exc))

    def export_current_page_png(self):
        tab = self.active_tab()
        if not tab or not tab.doc:
            return
        default_name = f"page_{tab.current_page + 1}.png"
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Export Page as PNG", default_name, "PNG Image (*.png)"
        )
        if not save_path:
            return
        try:
            pix = tab.doc[tab.current_page].get_pixmap(dpi=200)
            pix.save(save_path)
            self.status_bar.showMessage(f"Exported page {tab.current_page + 1} to {save_path}")
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", f"Could not export PNG:\n{exc}")

    def export_all_pages_png(self):
        tab = self.active_tab()
        if not tab or not tab.doc:
            return
        folder = QFileDialog.getExistingDirectory(self, "Select Folder to Export PNG Pages")
        if not folder:
            return
        try:
            base = Path(tab.file_path).stem
            for i in range(len(tab.doc)):
                pix = tab.doc[i].get_pixmap(dpi=200)
                pix.save(os.path.join(folder, f"{base}_page_{i + 1:03d}.png"))
            self.status_bar.showMessage(f"Exported {len(tab.doc)} PNG files to {folder}")
            QMessageBox.information(
                self, "Export Complete", f"Exported {len(tab.doc)} pages to:\n{folder}"
            )
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", f"Could not export PNGs:\n{exc}")

    def protect_pdf_dialog(self):
        tab = self.active_tab()
        if not tab or not tab.doc:
            QMessageBox.information(self, "Protect PDF", "Open a PDF document first.")
            return
        dlg = ProtectPDFDialog(self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        user_pw, owner_pw = dlg.get_passwords()
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Password-Protected PDF",
            f"{Path(tab.file_path).stem}_protected.pdf",
            "PDF Files (*.pdf)",
        )
        if not save_path:
            return
        try:
            tab.doc.save(
                save_path,
                encryption=pymupdf.PDF_ENCRYPT_AES_256,
                user_pw=user_pw,
                owner_pw=owner_pw,
                garbage=3,
                deflate=True,
            )
            QMessageBox.information(
                self,
                "PDF Protected",
                f"Saved AES-256 encrypted PDF to:\n{save_path}",
            )
        except Exception as exc:
            QMessageBox.critical(self, "Encryption Error", f"Failed to encrypt PDF:\n{exc}")

    def show_properties(self):
        tab = self.active_tab()
        if not tab or not tab.doc:
            return
        meta = tab.doc.metadata or {}
        rect = tab.doc[tab.current_page].rect
        w_mm = rect.width * 25.4 / 72.0
        h_mm = rect.height * 25.4 / 72.0
        size_str = (
            format_file_size(os.path.getsize(tab.file_path))
            if os.path.isfile(tab.file_path)
            else "Unknown"
        )
        info = (
            f"<b>File:</b> {os.path.basename(tab.file_path)}<br>"
            f"<b>Location:</b> {os.path.dirname(tab.file_path)}<br>"
            f"<b>File Size:</b> {size_str}<br>"
            f"<b>Pages:</b> {len(tab.doc)}<br>"
            f"<b>Current Page Size:</b> {w_mm:.1f} × {h_mm:.1f} mm "
            f"({rect.width / 72.0:.2f} × {rect.height / 72.0:.2f} in)<br>"
            f"<b>Encrypted:</b> {'Yes' if tab.doc.is_encrypted else 'No'}<br><br>"
            f"<b>Title:</b> {meta.get('title') or '—'}<br>"
            f"<b>Author:</b> {meta.get('author') or '—'}<br>"
            f"<b>Subject:</b> {meta.get('subject') or '—'}<br>"
            f"<b>Creator:</b> {meta.get('creator') or '—'}<br>"
            f"<b>Producer:</b> {meta.get('producer') or '—'}"
        )
        QMessageBox.information(self, "Document Properties", info)

    def print_current(self):
        tab = self.active_tab()
        if not tab or not tab.doc:
            return
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        dlg = QPrintDialog(printer, self)
        if dlg.exec() != QPrintDialog.DialogCode.Accepted:
            return

        start = max(1, printer.fromPage()) if printer.fromPage() > 0 else 1
        end = (
            min(len(tab.doc), printer.toPage())
            if printer.toPage() > 0
            else len(tab.doc)
        )

        painter = QPainter(printer)
        page_rect = printer.pageRect(QPrinter.Unit.DevicePixel)
        for idx in range(start - 1, end):
            if idx > start - 1:
                printer.newPage()
            pix = tab.doc[idx].get_pixmap(dpi=250, alpha=False)
            img = QImage(
                pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888
            ).copy()
            scaled = img.scaled(
                int(page_rect.width()),
                int(page_rect.height()),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            x = int((page_rect.width() - scaled.width()) / 2)
            y = int((page_rect.height() - scaled.height()) / 2)
            painter.drawImage(x, y, scaled)
        painter.end()
        self.status_bar.showMessage("Sent document to printer")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape and self.isFullScreen():
            self.showNormal()
            return

        focus_w = QApplication.focusWidget()
        if not isinstance(focus_w, (QLineEdit, QSpinBox, QTextEdit, QComboBox)):
            key_map = {
                Qt.Key.Key_V: PDFCanvas.TOOL_SELECT,
                Qt.Key.Key_H: PDFCanvas.TOOL_HAND,
                Qt.Key.Key_L: PDFCanvas.TOOL_HIGHLIGHT,
                Qt.Key.Key_U: PDFCanvas.TOOL_UNDERLINE,
                Qt.Key.Key_N: PDFCanvas.TOOL_NOTE,
                Qt.Key.Key_T: PDFCanvas.TOOL_TEXT,
                Qt.Key.Key_D: PDFCanvas.TOOL_DRAW,
                Qt.Key.Key_E: PDFCanvas.TOOL_ERASER,
            }
            if event.modifiers() == Qt.KeyboardModifier.NoModifier:
                if event.key() in key_map:
                    self.set_active_tool(key_map[event.key()])
                    return
                if event.key() in (Qt.Key.Key_Right, Qt.Key.Key_PageDown):
                    self.next_page()
                    return
                if event.key() in (Qt.Key.Key_Left, Qt.Key.Key_PageUp):
                    self.prev_page()
                    return

        super().keyPressEvent(event)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.toLocalFile().lower().endswith(".pdf"):
                    event.acceptProposedAction()
                    return

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith(".pdf"):
                self.open_pdf(path)

    def closeEvent(self, event):
        self._settings.setValue("window_geometry", self.saveGeometry())
        for idx in range(self.tabs.count() - 1, -1, -1):
            if not self.close_tab_at(idx):
                event.ignore()
                return
        event.accept()


def main():
    # Ensure Windows taskbar displays the custom red PDF icon instead of Python's default icon
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "Ifti.PDFViewer.Desktop.3"
            )
        except Exception:
            pass

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app_icon = load_app_icon()
    app.setWindowIcon(app_icon)

    window = IftiPDFViewerWindow(app_icon)
    window.show()

    # Support Windows "Open With" or dragging PDFs onto IftiPDFViewer.exe
    for arg in sys.argv[1:]:
        if os.path.isfile(arg) and arg.lower().endswith(".pdf"):
            window.open_pdf(arg)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
