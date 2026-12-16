"""Victor PDF Tools — interface v2.

Same tools as ``qt_app.VictorPdfToolsQt``. This module only replaces the
window chrome: sidebar navigation, calmer styling, and a tools form that
shows the fields for the selected operation.
"""

from __future__ import annotations

import sys

from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPalette, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QBoxLayout,
    QButtonGroup,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QLineEdit,
    QListWidget,
    QMenu,
    QColorDialog,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QToolButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from flow_layout import FlowLayout
from pdf_core import CALLOUT_KINDS, MARKUP_COLOR_PRESETS
from qt_app import (
    BATCHABLE_OPERATIONS,
    FOLDER_REVEAL_OPERATIONS,
    PDF_OUTPUT_OPERATIONS,
    TOOL_OPERATIONS,
    PageGrid,
    VictorPdfToolsQt,
)


APP_STYLESHEET = """
QMainWindow {
    background: #f3f4f6;
    color: #18181b;
    font-size: 10pt;
}
QWidget#shell { background: #f3f4f6; }
QWidget#topBar {
    background: #ffffff;
    border-bottom: 1px solid #e6e6ea;
}
QWidget#sideBar {
    background: #ffffff;
    border-right: 1px solid #e6e6ea;
}
QFrame#panel {
    background: #ffffff;
    border: 1px solid #e6e6ea;
    border-radius: 12px;
}
QLabel#pageTitle {
    font-size: 16pt;
    font-weight: 700;
    color: #18181b;
    background: transparent;
}
QLabel#brandTitle {
    font-size: 13pt;
    font-weight: 700;
    color: #18181b;
    background: transparent;
}
QLabel#muted { color: #71717a; background: transparent; }
QLabel#navSection {
    color: #71717a;
    font-size: 9pt;
    font-weight: 600;
    padding: 14px 14px 2px 14px;
    background: transparent;
}
QPushButton {
    min-height: 30px;
    padding: 4px 12px;
    border: 1px solid #e4e4e7;
    border-radius: 8px;
    background: #ffffff;
    color: #18181b;
}
QPushButton:hover { background: #fafafa; border-color: #a1a1aa; }
QPushButton:pressed { background: #f4f4f5; }
QPushButton:checked {
    background: #0f766e;
    color: #ffffff;
    border-color: #0f766e;
}
QPushButton#primary {
    background: #0f766e;
    color: #ffffff;
    border: none;
    font-weight: 600;
}
QPushButton#primary:hover { background: #0d6b64; }
QPushButton#primary:pressed { background: #115e59; }
QPushButton#danger {
    color: #b42318;
    background: #ffffff;
    border-color: #f0d0cc;
}
QPushButton#danger:hover { background: #fef2f2; border-color: #e8b4ae; }
QPushButton#navButton {
    text-align: left;
    padding: 8px 12px;
    border: none;
    border-radius: 8px;
    background: transparent;
    min-height: 34px;
    color: #3f3f46;
    font-weight: 500;
}
QPushButton#navButton:hover { background: #f4f4f5; color: #18181b; }
QPushButton#navButton:checked {
    background: #e7f4f1;
    color: #0f5c56;
    font-weight: 700;
}
QPushButton#toolbar, QPushButton#toolbarDanger {
    border: none;
    background: transparent;
    border-radius: 6px;
    padding: 4px 8px;
    min-height: 28px;
    color: #3f3f46;
    font-weight: 500;
}
QPushButton#toolbar:hover { background: #ececef; }
QPushButton#toolbar:pressed { background: #e4e4e7; }
QPushButton#toolbarDanger { color: #b42318; }
QPushButton#toolbarDanger:hover { background: #fef2f2; }
QPushButton#quiet, QPushButton#quietDanger {
    background: transparent;
    border: none;
    border-radius: 8px;
    text-align: left;
    padding: 6px 10px;
    min-height: 32px;
    color: #27272a;
    font-weight: 500;
}
QPushButton#quiet:hover { background: #f4f4f5; }
QPushButton#quietDanger { color: #b42318; }
QPushButton#quietDanger:hover { background: #fef2f2; }
QFrame#segmentBar {
    background: #ececef;
    border: none;
    border-radius: 9px;
}
QPushButton#segment {
    border: none;
    background: transparent;
    border-radius: 7px;
    padding: 4px 12px;
    min-height: 26px;
    color: #52525b;
    font-weight: 500;
}
QPushButton#segment:hover { background: #fafafa; color: #18181b; }
QPushButton#segment:checked {
    background: #ffffff;
    color: #0f5c56;
    font-weight: 700;
}
QLabel#inspectorLabel {
    color: #71717a;
    font-size: 9pt;
    font-weight: 600;
    background: transparent;
    padding-top: 8px;
}
QScrollArea#commandScroll { background: transparent; border: none; }
QLineEdit, QComboBox, QTextEdit, QPlainTextEdit {
    min-height: 30px;
    padding: 2px 8px;
    border: 1px solid #e4e4e7;
    border-radius: 8px;
    background: #ffffff;
    selection-background-color: #ccebe4;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #0f766e;
}
QComboBox { combobox-popup: 0; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView {
    background: #ffffff;
    border: 1px solid #e4e4e7;
    selection-background-color: #e7f4f1;
    selection-color: #134e4a;
    outline: none;
    padding: 4px;
}
QCheckBox { spacing: 8px; background: transparent; }
QListWidget, QTreeWidget {
    background: #ffffff;
    border: 1px solid #e6e6ea;
    border-radius: 10px;
    padding: 4px;
    outline: none;
}
QListWidget::item, QTreeWidget::item {
    border-radius: 6px;
    padding: 6px 8px;
    margin: 1px 0;
}
QListWidget::item:hover, QTreeWidget::item:hover { background: #f4f4f5; }
QListWidget::item:selected, QTreeWidget::item:selected {
    background: #e7f4f1;
    color: #134e4a;
}
QTabWidget::pane { border: none; background: transparent; }
QTabWidget#documentTabs::pane {
    border: 1px solid #e6e6ea;
    border-radius: 10px;
    background: #fafafa;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: #52525b;
    border: none;
    border-bottom: 2px solid transparent;
    min-height: 28px;
    padding: 6px 12px;
    margin-right: 2px;
}
QTabBar::tab:selected {
    color: #0f5c56;
    font-weight: 700;
    border-bottom: 2px solid #0f766e;
}
QTabBar::tab:hover { color: #18181b; }
QTabWidget#documentTabs QTabBar::tab {
    background: #f4f4f5;
    border: 1px solid #e6e6ea;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    min-width: 72px;
    max-width: 180px;
}
QTabWidget#documentTabs QTabBar::tab:selected {
    background: #ffffff;
    color: #0f5c56;
    border-color: #e6e6ea;
    border-bottom: none;
}
QScrollArea { border: none; background: transparent; }
QSplitter::handle { background: #e6e6ea; }
QSplitter::handle:hover { background: #0f766e; }
QSplitter::handle:horizontal { width: 6px; }
QSplitter::handle:vertical { height: 6px; }
QScrollBar:vertical {
    width: 10px;
    background: transparent;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #d4d4d8;
    border-radius: 5px;
    min-height: 28px;
}
QScrollBar:horizontal {
    height: 10px;
    background: transparent;
    margin: 2px;
}
QScrollBar::handle:horizontal {
    background: #d4d4d8;
    border-radius: 5px;
    min-width: 28px;
}
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QMenuBar {
    background: #ffffff;
    border-bottom: 1px solid #e6e6ea;
    padding: 2px 8px;
}
QMenuBar::item {
    padding: 6px 10px;
    border-radius: 6px;
    background: transparent;
}
QMenuBar::item:selected { background: #f4f4f5; }
QMenu {
    background: #ffffff;
    border: 1px solid #e4e4e7;
    padding: 6px;
}
QMenu::item { padding: 6px 16px; border-radius: 6px; }
QMenu::item:selected { background: #e7f4f1; color: #134e4a; }
QStatusBar {
    background: #ffffff;
    color: #71717a;
    border-top: 1px solid #e6e6ea;
}
QProgressBar {
    color: transparent;
    background: #f4f4f5;
    border: none;
    border-radius: 5px;
    min-height: 8px;
    max-height: 8px;
    text-align: center;
}
QProgressBar::chunk { background: #0f766e; border-radius: 5px; }
"""

PAGE_GRID_QSS = """
QListWidget {
    border: 1px solid #e6e6ea;
    border-radius: 12px;
    background: #fafafa;
    padding: 16px;
}
QListWidget::item {
    background: #ffffff;
    border: 1px solid #e6e6ea;
    border-radius: 10px;
    padding: 8px;
    margin: 4px;
    color: #18181b;
}
QListWidget::item:selected {
    background: #e7f4f1;
    border: 2px solid #0f766e;
    color: #134e4a;
}
"""

THUMB_LIST_QSS = """
QListWidget {
    background: #fafafa;
    border: none;
    padding: 6px;
}
QListWidget::item {
    background: #ffffff;
    border: 1px solid #e6e6ea;
    border-radius: 10px;
    padding: 6px;
    margin: 4px 2px;
    color: #18181b;
}
QListWidget::item:selected {
    background: #e7f4f1;
    border: 2px solid #0f766e;
    color: #134e4a;
}
"""

PREVIEW_QSS = "background: #f4f4f5; border: 1px solid #e6e6ea; border-radius: 8px;"

# Sidebar entries: (tab index, label). Sections are visual groups only.
NAV_SECTIONS: list[tuple[str, list[tuple[int, str]]]] = [
    ("文件", [(0, "組織"), (1, "工作台")]),
    ("轉換", [(3, "Office 轉 PDF"), (4, "PDF 轉 Office")]),
    ("工具", [(2, "常用工具"), (5, "進階")]),
]

PAGE_COPY = {
    0: ("組織", "每個 PDF 一個分頁。拖曳縮圖可重排，雙擊可預覽。"),
    1: ("工作台", "打開一份 PDF，閱讀、註解、改字、裁切或蓋章。"),
    2: ("常用工具", "選一種處理方式，右側只留下這個工具要用的欄位。"),
    3: ("Office 轉 PDF", "Word、Excel、PowerPoint 在本機轉成 PDF。"),
    4: ("PDF 轉 Office", "把 PDF 轉成 Word、Excel 或 PowerPoint。"),
    5: ("進階", "標註、螢光、裁切、橡皮擦、書籤和文字編輯。"),
}

TOOL_GROUPS: list[tuple[str, list[str]]] = [
    ("合併與拆分", ["merge", "split", "split_advanced", "split_bookmarks", "split_by_size", "extract", "delete", "insert_pages", "replace_pages"]),
    ("頁面", ["rotate", "add_page_numbers", "watermark", "bates", "remove_blank_pages", "stamp_image", "text_stamp"]),
    ("安全", ["encrypt", "encrypt_permissions", "decrypt", "sanitize_external", "secure_redact", "clean_metadata", "verify_signatures"]),
    ("壓縮與轉檔", ["compress", "compress_advanced", "compress_to_size", "images_to_pdf", "pdf_to_images", "extract_text", "extract_attachments"]),
    ("掃描與比對", ["ocr_text", "ocr_searchable_pdf", "scan_cleanup", "compare_text", "compare_visual", "info", "flatten_forms", "flatten_annots", "search_markup"]),
]

TOOL_FIELDS: dict[str, set[str]] = {
    "merge": {"password"},
    "split": {"password"},
    "split_advanced": {"password", "split"},
    "extract": {"password", "pages"},
    "delete": {"password", "pages"},
    "rotate": {"password", "pages", "angle"},
    "encrypt": {"password", "new_password"},
    "encrypt_permissions": {"password", "new_password", "perms"},
    "bates": {"password", "bates"},
    "decrypt": {"password"},
    "compress": {"password"},
    "extract_text": {"password"},
    "ocr_text": {"password", "pages", "ocr", "dpi"},
    "ocr_searchable_pdf": {"password", "pages", "ocr", "dpi"},
    "images_to_pdf": set(),
    "pdf_to_images": {"password", "pages", "image", "dpi"},
    "info": {"password"},
    "add_page_numbers": {"password", "text"},
    "watermark": {"password", "pages", "text", "watermark"},
    "remove_blank_pages": {"password", "blank"},
    "clean_metadata": {"password"},
    "insert_pages": {"password", "pages", "split"},
    "replace_pages": {"password", "pages", "split"},
    "compress_advanced": {"password", "dpi"},
    "compare_text": {"password"},
    "compare_visual": {"password"},
    "split_bookmarks": {"password"},
    "stamp_image": {"password", "pages"},
    "text_stamp": {"password", "pages", "text"},
    "flatten_forms": {"password"},
    "search_markup": {"password", "text"},
    "secure_redact": {"password", "text"},
    "scan_cleanup": {"password", "pages", "ocr", "dpi"},
    "compress_to_size": {"password", "size"},
    "sanitize_external": {"password"},
    "flatten_annots": {"password", "annots"},
    "verify_signatures": {"password"},
    "extract_attachments": {"password"},
    "split_by_size": {"password", "size"},
}

TOOL_BLURB = {
    "merge": "依左側清單順序合併成一份 PDF。",
    "split": "每個頁面各存一檔，再打包成 ZIP。",
    "split_advanced": "每 N 頁一檔，或依你填的範圍各存一檔。",
    "extract": "抽出指定頁碼，另存成一份 PDF。",
    "delete": "刪掉指定頁碼後另存。",
    "rotate": "把指定頁面轉 90°、180° 或 270°。留空代表全部頁。",
    "encrypt": "用新密碼加密。若檔案已經有密碼，請填原密碼。",
    "encrypt_permissions": "設定開啟密碼，並限制列印、複製或修改。",
    "bates": "在每頁加上前綴和流水號。",
    "decrypt": "用目前密碼解開，另存成沒有密碼的 PDF。",
    "compress": "做一次基本壓縮。",
    "extract_text": "把 PDF 文字層抽成文字檔。掃描件請改用 OCR。",
    "ocr_text": "用本機 OCR 把掃描件轉成文字檔。",
    "ocr_searchable_pdf": "保留原畫面，另外加上可搜尋的文字層。",
    "images_to_pdf": "依清單順序把圖片合成一份 PDF。",
    "pdf_to_images": "把指定頁面輸出成 PNG、JPG 或 WEBP。",
    "info": "輸出頁數和文件資訊。",
    "add_page_numbers": "在頁面加上頁碼。模板可用 {page} 和 {total}。",
    "watermark": "自訂文字、位置、角度、大小和透明度。",
    "remove_blank_pages": "依靈敏度找出近乎空白的頁面並刪除。",
    "clean_metadata": "清除標題、作者、主旨和關鍵字。",
    "insert_pages": "處理時會再選一份 PDF，插入到指定頁之前。",
    "replace_pages": "處理時會再選一份 PDF，從指定頁開始取代。",
    "compress_advanced": "重壓頁面影像。DPI 愈低，檔案愈小。",
    "compare_text": "處理時會再選一份 PDF，輸出文字差異。",
    "compare_visual": "處理時會再選一份 PDF，並排標出畫面差異。",
    "split_bookmarks": "依書籤各存一檔，打包成 ZIP。",
    "stamp_image": "處理時選擇印章圖片，蓋在指定頁。",
    "text_stamp": "把圖章文字蓋在指定頁。",
    "flatten_forms": "把表單欄位的值畫進頁面。",
    "search_markup": "找出關鍵字並加上螢光。",
    "secure_redact": "把關鍵字從內容裡塗銷掉。",
    "scan_cleanup": "轉正、矯正歪斜、去雜訊，再做成可搜尋 PDF。",
    "compress_to_size": "盡量壓到你選的大小上限。",
    "sanitize_external": "移除 JavaScript、附件、註解和 metadata。",
    "flatten_annots": "把註解畫進頁面，或整份清掉。",
    "verify_signatures": "檢查有沒有數位簽章，以及簽完後有沒有被改過。",
    "extract_attachments": "把 PDF 裡嵌的檔案打包成 ZIP。",
    "split_by_size": "拆成每包小於指定大小，方便寄信。",
}

FIELD_ATTRS = {
    "tool_pages_input": "pages",
    "tool_password_input": "password",
    "tool_new_password_input": "new_password",
    "tool_angle_input": "angle",
    "tool_image_format_combo": "image",
    "tool_image_dpi_combo": "dpi",
    "tool_images_zip_checkbox": "image",
    "tool_ocr_language_combo": "ocr",
    "tool_batch_text_input": "text",
    "tool_watermark_position_combo": "watermark",
    "tool_watermark_x_input": "watermark",
    "tool_watermark_y_input": "watermark",
    "tool_watermark_rotation_combo": "watermark",
    "tool_watermark_size_combo": "watermark",
    "tool_watermark_opacity_combo": "watermark",
    "tool_watermark_color_combo": "watermark",
    "tool_blank_threshold_combo": "blank",
    "tool_split_mode_combo": "split",
    "tool_split_value_input": "split",
    "tool_bates_prefix_input": "bates",
    "tool_bates_start_input": "bates",
    "tool_bates_digits_combo": "bates",
    "tool_bates_position_combo": "bates",
    "tool_perm_print_checkbox": "perms",
    "tool_perm_copy_checkbox": "perms",
    "tool_perm_modify_checkbox": "perms",
    "tool_size_combo": "size",
    "tool_size_custom_input": "size",
    "tool_annot_action_combo": "annots",
    "tool_open_pdf_tab_checkbox": "out_pdf",
    "tool_open_output_folder_checkbox": "out_folder",
    "tool_batch_checkbox": "batch",
}

LABEL_GROUPS = {
    "頁碼 / 範圍": "pages",
    "原 PDF 密碼（如適用）": "password",
    "新密碼（加密用）": "new_password",
    "旋轉角度": "angle",
    "圖片格式（PDF 轉圖片）": "image",
    "圖片解析度 DPI": "dpi",
    "OCR 語言": "ocr",
    "文字 / 模板": "text",
    "浮水印位置": "watermark",
    "空白頁靈敏度": "blank",
    "進階拆分方式": "split",
    "Bates 編號（前綴 / 起始 / 位數）": "bates",
    "權限控制（加密 + 權限控制）": "perms",
    "目標大小（壓縮到指定大小／依檔案大小拆分）": "size",
    "註解處理（註解壓平／清除）": "annots",
}


def _known_slugs() -> set[str]:
    return {slug for slug, _title in TOOL_OPERATIONS}


class VictorPdfToolsModern(VictorPdfToolsQt):
    """v2 window. All PDF actions stay on the original class."""

    def build_ui(self) -> None:
        super().build_ui()
        self.setWindowTitle("Victor PDF Tools · 介面 v2")
        self.main_tabs.tabBar().hide()
        self.main_tabs.setDocumentMode(True)

        old_root = self.centralWidget()
        old_layout = old_root.layout()
        if old_layout is not None:
            old_layout.removeWidget(self.main_tabs)
        self.main_tabs.setParent(None)

        shell = self._build_shell()
        self.setCentralWidget(shell)
        self.setStyleSheet(APP_STYLESHEET)
        self._polish_existing_widgets()
        self._install_modern_commands()
        self._shorten_hints()
        self._regroup_tools()
        self._bind_tool_fields()
        self._install_advanced_picker()
        self.main_tabs.currentChanged.connect(self._sync_nav)
        self._sync_nav(self.main_tabs.currentIndex())
        self.menuBar().hide()

    def eventFilter(self, obj, event) -> bool:
        hint = getattr(obj, "_empty_hint", None)
        if hint is not None and event.type() == QEvent.Resize:
            hint.setGeometry(obj.rect().adjusted(20, 20, -20, -20))
        if event.type() == QEvent.Wheel and obj in getattr(self, "_pass_wheel_to_outer", ()):
            parent = obj.parentWidget()
            while parent is not None and not isinstance(parent, QScrollArea):
                parent = parent.parentWidget()
            if isinstance(parent, QScrollArea):
                QApplication.sendEvent(parent.viewport(), event)
            return True
        return super().eventFilter(obj, event)

    def create_document_tab(self, title: str) -> PageGrid:
        grid = super().create_document_tab(title)
        grid.setStyleSheet(PAGE_GRID_QSS)
        if hasattr(self, "_sync_empty_page_hint"):
            self._sync_empty_page_hint()
        return grid

    def _build_shell(self) -> QWidget:
        shell = QWidget()
        shell.setObjectName("shell")
        shell.setAttribute(Qt.WA_StyledBackground, True)
        outer = QVBoxLayout(shell)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(self._build_top_bar())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._build_sidebar())

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 16, 20, 16)
        content_layout.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(16)
        titles = QVBoxLayout()
        titles.setSpacing(2)
        self._page_title = QLabel("組織")
        self._page_title.setObjectName("pageTitle")
        self._page_blurb = QLabel("")
        self._page_blurb.setObjectName("muted")
        self._page_blurb.setWordWrap(True)
        titles.addWidget(self._page_title)
        titles.addWidget(self._page_blurb)
        header.addLayout(titles, 1)

        self._advanced_picker = QComboBox()
        self._advanced_picker.setMinimumWidth(220)
        self._advanced_picker.setVisible(False)
        header.addWidget(self._advanced_picker, 0, Qt.AlignTop)
        content_layout.addLayout(header)
        content_layout.addWidget(self.main_tabs, 1)
        body.addWidget(content, 1)
        outer.addLayout(body, 1)
        return shell

    def _build_top_bar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("topBar")
        bar.setAttribute(Qt.WA_StyledBackground, True)
        bar.setFixedHeight(60)
        row = QHBoxLayout(bar)
        row.setContentsMargins(16, 8, 18, 8)
        row.setSpacing(12)

        mark = QLabel("V")
        mark.setAlignment(Qt.AlignCenter)
        mark.setFixedSize(34, 34)
        mark.setStyleSheet(
            "background: #0f766e; color: white; border-radius: 9px; font-weight: 700; font-size: 14pt;"
        )
        row.addWidget(mark)

        titles = QVBoxLayout()
        titles.setSpacing(0)
        name = QLabel("Victor PDF Tools")
        name.setObjectName("brandTitle")
        caption = QLabel("本機處理，文件不會上傳")
        caption.setObjectName("muted")
        titles.addWidget(name)
        titles.addWidget(caption)
        row.addLayout(titles, 1)

        pill = QLabel("介面 v2")
        pill.setStyleSheet(
            "background: #e7f4f1; color: #0f5c56; border-radius: 8px; padding: 3px 10px; font-weight: 700;"
        )
        row.addWidget(pill)
        return bar

    def _build_sidebar(self) -> QWidget:
        side = QWidget()
        side.setObjectName("sideBar")
        side.setAttribute(Qt.WA_StyledBackground, True)
        side.setFixedWidth(212)
        layout = QVBoxLayout(side)
        layout.setContentsMargins(10, 8, 10, 12)
        layout.setSpacing(2)

        self._nav_buttons: dict[int, QPushButton] = {}
        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        for section, items in NAV_SECTIONS:
            label = QLabel(section)
            label.setObjectName("navSection")
            layout.addWidget(label)
            for index, title in items:
                button = QPushButton(title)
                button.setObjectName("navButton")
                button.setCheckable(True)
                button.setCursor(Qt.PointingHandCursor)
                button.clicked.connect(lambda _checked=False, tab_index=index: self._go_to_tab(tab_index))
                self._nav_group.addButton(button)
                self._nav_buttons[index] = button
                layout.addWidget(button)
        layout.addStretch(1)
        return side

    def _go_to_tab(self, index: int) -> None:
        if self.main_tabs.currentIndex() != index:
            self.main_tabs.setCurrentIndex(index)
        self._sync_nav(index)

    def _sync_nav(self, index: int) -> None:
        button = self._nav_buttons.get(index)
        if button is not None and not button.isChecked():
            button.setChecked(True)
        title, blurb = PAGE_COPY.get(index, ("Victor PDF Tools", ""))
        self._page_title.setText(title)
        self._page_blurb.setText(blurb)
        if hasattr(self, "_advanced_picker"):
            self._advanced_picker.setVisible(index == self.main_tabs.indexOf(self._advanced_tab))

    def _install_advanced_picker(self) -> None:
        self._advanced_picker.blockSignals(True)
        for index in range(self.advanced_tabs.count()):
            self._advanced_picker.addItem(self.advanced_tabs.tabText(index), index)
        self._advanced_picker.setCurrentIndex(self.advanced_tabs.currentIndex())
        self._advanced_picker.blockSignals(False)
        self.advanced_tabs.tabBar().hide()
        self._advanced_picker.currentIndexChanged.connect(self._on_advanced_picked)
        self.advanced_tabs.currentChanged.connect(self._on_advanced_tab_changed)

    def _on_advanced_picked(self, index: int) -> None:
        if self.advanced_tabs.currentIndex() != index:
            self.advanced_tabs.setCurrentIndex(index)

    def _on_advanced_tab_changed(self, index: int) -> None:
        if self._advanced_picker.currentIndex() != index:
            self._advanced_picker.blockSignals(True)
            self._advanced_picker.setCurrentIndex(index)
            self._advanced_picker.blockSignals(False)

    def _polish_existing_widgets(self) -> None:
        for button in self.findChildren(QPushButton):
            if button.objectName() == "navButton":
                continue
            if button.styleSheet().startswith("QPushButton:checked"):
                button.setStyleSheet("")
        for widget in (
            getattr(self, "advanced_page_list", None),
            getattr(self.document_workspace, "thumb_list", None),
        ):
            if isinstance(widget, QListWidget):
                widget.setStyleSheet(THUMB_LIST_QSS)
        shape_list = getattr(self, "annotation_shape_list", None)
        if isinstance(shape_list, QListWidget):
            shape_list.setStyleSheet(THUMB_LIST_QSS)
        for label in self.findChildren(QLabel):
            css = label.styleSheet()
            if "#f6f8fb" in css or "#f7f6f2" in css:
                label.setStyleSheet(PREVIEW_QSS)
            if label.text() == "Victor PDF Tools" and label.objectName() != "brandTitle":
                label.hide()
        for name in ("office_progress", "pdf_office_progress"):
            bar = getattr(self, name, None)
            if bar is not None:
                bar.setStyleSheet("")
                bar.setTextVisible(False)
        form = self.tool_operation.parentWidget()
        scroll = form.parentWidget().parentWidget() if form.parentWidget() is not None else None
        if scroll is not None and scroll.minimumWidth() > 0:
            form.setMinimumWidth(320)
            form.setMaximumWidth(348)
            scroll.setMinimumWidth(336)
            scroll.setMaximumWidth(360)

    def _reflow_crushed_button_rows(self) -> None:
        """Turn wide single-line button rows into wrapping rows.

        A stylesheet makes Qt willing to squeeze a horizontal row until the
        label is narrower than its own text. Wrapping keeps every label intact.
        """

        rows: list[QHBoxLayout] = []
        for layout in self.findChildren(QHBoxLayout):
            button_count = 0
            for index in range(layout.count()):
                widget = layout.itemAt(index).widget()
                if isinstance(widget, QPushButton):
                    button_count += 1
            if button_count >= 2:
                rows.append(layout)
        rows.sort(key=self._layout_depth, reverse=True)
        for layout in rows:
            self._replace_hbox_with_flow(layout)

    def _layout_depth(self, layout: QLayout) -> int:
        depth = 0
        parent = layout.parent()
        while isinstance(parent, QLayout):
            depth += 1
            parent = parent.parent()
        return depth

    def _replace_hbox_with_flow(self, layout: QHBoxLayout) -> None:
        parent = layout.parent()
        if not isinstance(parent, QBoxLayout):
            return
        index = next((i for i in range(parent.count()) if parent.itemAt(i) is not None and parent.itemAt(i).layout() is layout), None)
        if index is None:
            return
        taken = []
        while layout.count():
            taken.append(layout.takeAt(0))
        parent.takeAt(index)
        layout.deleteLater()

        host = QWidget()
        flow = FlowLayout(host, margin=0, hspacing=6, vspacing=6)
        for item in taken:
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                flow.addWidget(widget)
            elif child_layout is not None:
                holder = QWidget()
                holder.setLayout(child_layout)
                flow.addWidget(holder)
        parent.insertWidget(index, host)

    def _lock_button_text_width(self) -> None:
        for button in self.findChildren(QPushButton):
            if button.objectName() == "navButton":
                continue
            text = button.text().replace("\n", "")
            if not text:
                continue
            needed = button.fontMetrics().horizontalAdvance(text) + 36
            if button.minimumWidth() < needed:
                button.setMinimumWidth(needed)

    def _install_modern_commands(self) -> None:
        """One command line per task, grouped the way current desktop apps do it.

        Frequent actions stay as quiet toolbar items. Rare or destructive ones
        go in a More menu. Mode switches become a single segmented control.
        Side panels keep one filled action and list the rest as text rows.
        """

        self._rebuild_organize_bar()
        self._rebuild_workspace_bar()
        self._split_workspace_pager()
        for host in list(self.findChildren(QWidget)):
            layout = host.layout()
            if isinstance(layout, FlowLayout) and self._count_buttons(layout) >= 2:
                self._rebuild_flow_host(host)
        self._style_loose_buttons()
        self._hoist_advanced_headers()
        self._pair_vertical_moves()
        self._quiet_inspector_buttons()
        self._pin_inspector_actions()
        self._mark_inspector_labels()
        self._cap_long_hints()
        self._install_empty_page_hint()
        self._simplify_crowded_forms()
        self._simplify_organize_side()
        self._simplify_workspace_read()
        for button in self.findChildren(QPushButton):
            if button.parentWidget() is self:
                button.hide()
        self._simplify_organize_side()
        self._simplify_workspace_read()

    def _install_empty_page_hint(self) -> None:
        original = self.update_stats

        def update_stats() -> None:
            original()
            self._sync_empty_page_hint()

        self.update_stats = update_stats  # type: ignore[method-assign]
        self._sync_empty_page_hint()

    def _sync_empty_page_hint(self) -> None:
        grid = self.page_grid
        if grid is None:
            return
        hint = getattr(grid, "_empty_hint", None)
        if hint is None:
            hint = QLabel("把 PDF 拖到這裡，或按「加入 PDF」", grid)
            hint.setAlignment(Qt.AlignCenter)
            hint.setStyleSheet("color: #71717a; background: transparent; font-size: 13pt;")
            hint.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            grid._empty_hint = hint
            grid.installEventFilter(self)
        hint.setGeometry(grid.rect().adjusted(20, 20, -20, -20))
        hint.setVisible(grid.count() == 0)

    def _count_buttons(self, layout: QLayout) -> int:
        total = 0
        for index in range(layout.count()):
            item = layout.itemAt(index)
            if item is None:
                continue
            widget = item.widget()
            if isinstance(widget, QPushButton):
                total += 1
            elif item.layout() is not None:
                total += self._count_buttons(item.layout())
        return total

    def _take_widgets(self, layout: QLayout) -> list[QWidget]:
        widgets: list[QWidget] = []
        while layout.count():
            item = layout.takeAt(0)
            if item is None:
                break
            widget = item.widget()
            if widget is not None:
                widgets.append(widget)
            elif item.layout() is not None:
                widgets.extend(self._take_widgets(item.layout()))
        return widgets

    def _detach_layout(self, widget: QWidget) -> None:
        old = widget.layout()
        if old is not None:
            QWidget().setLayout(old)

    def _divider(self) -> QFrame:
        line = QFrame()
        line.setFixedSize(1, 16)
        line.setStyleSheet("background: #e4e4e7; border: none;")
        return line

    def _mark_toolbar(self, button: QPushButton) -> None:
        name = button.objectName()
        if name == "primary" or button.text() in {"加入 PDF", "載入 PDF"}:
            role = "primary"
        elif name == "danger" or button.text().startswith(("刪除", "移除", "清空")):
            role = "toolbarDanger"
        else:
            role = "toolbar"
        button.setObjectName(role)
        button.setCursor(Qt.PointingHandCursor)
        button.setFixedHeight(32)
        button.setMinimumWidth(button.fontMetrics().horizontalAdvance(button.text()) + 20)
        button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        if role == "primary":
            button.setStyleSheet(
                "QPushButton { color: white; background: #0f766e; border: none; border-radius: 8px; padding: 4px 12px; font-weight: 600; }"
                "QPushButton:hover { background: #0d6b64; }"
            )
        elif role == "toolbarDanger":
            button.setStyleSheet(
                "QPushButton { color: #9f1239; background: #fff1f2; border: none; border-radius: 6px; padding: 4px 8px; }"
                "QPushButton:hover { background: #ffe4e6; }"
            )
        elif role == "toolbar":
            button.setStyleSheet(
                "QPushButton { color: #3f3f46; background: transparent; border: none; border-radius: 6px; padding: 4px 8px; }"
                "QPushButton:hover { background: #ececef; }"
            )

    def _more_button(self, buttons: list[QPushButton]) -> QPushButton:
        more = QPushButton("更多")
        more.setObjectName("toolbar")
        more.setCursor(Qt.PointingHandCursor)
        more.setFixedHeight(32)
        more.setMinimumWidth(more.fontMetrics().horizontalAdvance("更多") + 28)
        menu = QMenu(more)
        for button in buttons:
            menu.addAction(button.text(), button.click)
            button.setParent(more)
            button.hide()
        more.setMenu(menu)
        return more

    def _segment_frame(self, buttons: list[QPushButton]) -> QFrame:
        frame = QFrame()
        frame.setObjectName("segmentBar")
        row = QHBoxLayout(frame)
        row.setContentsMargins(3, 3, 3, 3)
        row.setSpacing(2)
        for button in buttons:
            button.setObjectName("segment")
            button.setCursor(Qt.PointingHandCursor)
            button.setFixedHeight(28)
            button.setMinimumWidth(button.fontMetrics().horizontalAdvance(button.text()) + 22)
            button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            button.show()
            row.addWidget(button)
        return frame

    def _fill_command_row(self, row: QHBoxLayout, widgets: list[QWidget]) -> None:
        buttons = [widget for widget in widgets if isinstance(widget, QPushButton)]
        labels = [widget for widget in widgets if isinstance(widget, QLabel) and widget.text()]
        others = [
            widget
            for widget in widgets
            if widget not in buttons and widget not in labels and not isinstance(widget, QLabel)
        ]
        checkable = sum(1 for button in buttons if button.isCheckable())
        if buttons and checkable >= max(2, len(buttons) - 1):
            for label in labels:
                label.hide()
            row.addWidget(self._segment_frame(buttons))
            row.addStretch(1)
            return
        overflow: list[QPushButton] = []
        visible: list[QPushButton] = []
        for button in buttons:
            if button.text().startswith(("清空", "移除")):
                overflow.append(button)
            else:
                visible.append(button)
        promoted = False
        for button in visible:
            if (
                not promoted
                and button.objectName() != "primary"
                and button.text().startswith(("加入", "開啟", "載入"))
            ):
                button.setObjectName("primary")
                promoted = True
            self._mark_toolbar(button)
            row.addWidget(button)
        if overflow:
            row.addWidget(self._more_button(overflow))
        for widget in others:
            row.addWidget(widget)
        row.addStretch(1)
        for label in labels:
            if "Victor PDF" in label.text():
                label.hide()
                continue
            row.addWidget(label)

    def _wrap_host_in_scroll(self, host: QWidget) -> None:
        parent = host.parentWidget()
        layout = parent.layout() if parent is not None else None
        if layout is None:
            return
        index = layout.indexOf(host)
        if index < 0:
            return
        host.adjustSize()
        width = 0
        bar_layout = host.layout()
        if bar_layout is not None:
            margins = bar_layout.contentsMargins()
            width = margins.left() + margins.right()
            for index in range(bar_layout.count()):
                item = bar_layout.itemAt(index)
                widget = item.widget() if item is not None else None
                if widget is None:
                    width += 12
                    continue
                width += max(widget.minimumWidth(), widget.sizeHint().width(), widget.width()) + bar_layout.spacing()
        host.setMinimumWidth(max(width, host.sizeHint().width(), 1))
        host.setFixedHeight(40)
        layout.removeWidget(host)
        scroll = QScrollArea()
        scroll.setObjectName("commandScroll")
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setFixedHeight(44)
        scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        scroll.setMinimumWidth(0)
        scroll.setWidget(host)
        layout.insertWidget(index, scroll)

    def _replace_host_layout(self, host: QWidget, widgets: list[QWidget]) -> None:
        self._detach_layout(host)
        row = QHBoxLayout(host)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        self._fill_command_row(row, widgets)
        host.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def _rebuild_organize_bar(self) -> None:
        host = getattr(self, "organize_toolbar", None)
        layout = host.layout() if host is not None else None
        if layout is None:
            return
        widgets = self._take_widgets(layout)
        by_text = {widget.text(): widget for widget in widgets if isinstance(widget, QPushButton)}
        labels = [widget for widget in widgets if isinstance(widget, QLabel)]

        def rename(old: str, new: str) -> QPushButton | None:
            button = by_text.get(old)
            if button is not None:
                button.setText(new)
            return button

        groups = [
            [rename("加入 PDF", "加入 PDF")],
            [rename("在工作台開啟", "到工作台")],
            [rename("複製頁", "複製"), rename("剪下頁", "剪下"), rename("貼上頁", "貼上"), rename("復原", "復原")],
            [rename("選取左轉", "左轉"), rename("選取右轉", "右轉")],
            [rename("刪除頁", "刪除")],
        ]
        clear_button = by_text.get("清空目前 Tab")
        self._detach_layout(host)
        row = QHBoxLayout(host)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2)
        first = True
        for group in groups:
            buttons = [button for button in group if button is not None]
            if not buttons:
                continue
            if not first:
                row.addSpacing(6)
                row.addWidget(self._divider())
                row.addSpacing(6)
            first = False
            for button in buttons:
                if button.text() == "加入 PDF":
                    button.setObjectName("primary")
                self._mark_toolbar(button)
                row.addWidget(button)
        if clear_button is not None:
            row.addSpacing(6)
            row.addWidget(self._more_button([clear_button]))
        row.addStretch(1)
        host.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        parent_layout = host.parentWidget().layout() if host.parentWidget() is not None else None
        insert_at = parent_layout.indexOf(host) + 1 if parent_layout is not None else -1
        for label in labels:
            if parent_layout is not None and insert_at >= 0:
                parent_layout.insertWidget(insert_at, label)
                insert_at += 1
            else:
                row.addWidget(label)

    def _rebuild_workspace_bar(self) -> None:
        workspace = getattr(self, "document_workspace", None)
        if workspace is None:
            return
        host = None
        for widget in workspace.findChildren(QWidget):
            layout = widget.layout()
            if isinstance(layout, FlowLayout) and any(
                isinstance(layout.itemAt(index).widget(), QPushButton) and layout.itemAt(index).widget().text().startswith("開啟")
                for index in range(layout.count())
                if layout.itemAt(index) is not None and layout.itemAt(index).widget() is not None
            ):
                host = widget
                break
        if host is None or host.layout() is None:
            return
        widgets = self._take_widgets(host.layout())
        by_text = {widget.text(): widget for widget in widgets if isinstance(widget, QPushButton)}
        modes = sorted(workspace.mode_group.buttons(), key=workspace.mode_group.id)
        self._detach_layout(host)
        row = QHBoxLayout(host)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2)
        renamed = {
            "開啟 PDF...": "開啟",
            "儲存": "儲存",
            "另存副本...": "另存",
            "復原": "復原",
        }
        for old, new in renamed.items():
            button = by_text.get(old)
            if button is None:
                continue
            button.setText(new)
            if old == "儲存":
                button.setObjectName("primary")
            self._mark_toolbar(button)
            row.addWidget(button)
        row.addSpacing(8)
        row.addWidget(self._divider())
        row.addSpacing(8)
        row.addWidget(self._segment_frame(list(modes)))
        row.addStretch(1)
        path = getattr(workspace, "path_label", None)
        if isinstance(path, QLabel):
            path.setMaximumWidth(280)
            row.addWidget(path)
        host.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def _rebuild_flow_host(self, host: QWidget) -> None:
        layout = host.layout()
        if not isinstance(layout, FlowLayout):
            return
        widgets = self._take_widgets(layout)
        self._replace_host_layout(host, widgets)

    def _pack_mixed_row(self, layout: QHBoxLayout) -> None:
        parent = layout.parent()
        if not isinstance(parent, QBoxLayout):
            return
        index = next(
            (
                item_index
                for item_index in range(parent.count())
                if parent.itemAt(item_index) is not None and parent.itemAt(item_index).layout() is layout
            ),
            None,
        )
        if index is None:
            return
        widgets = self._take_widgets(layout)
        parent.takeAt(index)
        layout.deleteLater()
        host = QWidget()
        row = QHBoxLayout(host)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        promoted = False
        for widget in widgets:
            if isinstance(widget, QPushButton):
                if (
                    not promoted
                    and widget.objectName() != "primary"
                    and widget.text().startswith(("加入", "開啟", "載入"))
                ):
                    widget.setObjectName("primary")
                    promoted = True
                self._mark_toolbar(widget)
            row.addWidget(widget)
        row.addStretch(1)
        host.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        parent.insertWidget(index, host)

    def _layout_contains(self, layout: QLayout, widget: QWidget) -> bool:
        for index in range(layout.count()):
            item = layout.itemAt(index)
            if item is None:
                continue
            if item.widget() is widget:
                return True
            child = item.layout()
            if child is not None and self._layout_contains(child, widget):
                return True
        return False

    def _split_workspace_pager(self) -> None:
        workspace = getattr(self, "document_workspace", None)
        page_input = getattr(workspace, "page_input", None) if workspace is not None else None
        if page_input is None or page_input.parentWidget() is None:
            return
        outer = page_input.parentWidget().layout()
        layout = None
        if isinstance(outer, QLayout):
            for index in range(outer.count()):
                item = outer.itemAt(index)
                child = item.layout() if item is not None else None
                if child is not None and self._layout_contains(child, page_input):
                    layout = child
                    break
        if not isinstance(layout, QHBoxLayout):
            return
        parent = layout.parent()
        if not isinstance(parent, QBoxLayout):
            return
        index = next(
            (
                item_index
                for item_index in range(parent.count())
                if parent.itemAt(item_index) is not None and parent.itemAt(item_index).layout() is layout
            ),
            None,
        )
        if index is None:
            return
        widgets = self._take_widgets(layout)
        parent.takeAt(index)
        layout.deleteLater()
        zoom_started = False
        row_a: list[QWidget] = []
        row_b: list[QWidget] = []
        for widget in widgets:
            if isinstance(widget, QPushButton) and widget.text() in {"−", "+", "適合頁面", "重新整理"}:
                zoom_started = True
            if isinstance(widget, QLabel) and widget.text().endswith("%"):
                zoom_started = True
            (row_b if zoom_started else row_a).append(widget)
        host = QWidget()
        column = QVBoxLayout(host)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(4)
        for group in (row_a, row_b):
            if not group:
                continue
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(4)
            for widget in group:
                if isinstance(widget, QPushButton):
                    self._mark_toolbar(widget)
                row.addWidget(widget)
            row.addStretch(1)
            column.addLayout(row)
        host.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        parent.insertWidget(index, host)

    def _style_loose_buttons(self) -> None:
        reserved = {"navButton", "segment", "primary", "toolbar", "toolbarDanger", "quiet", "quietDanger"}
        for button in self.findChildren(QPushButton):
            if button.objectName() in reserved or not button.text():
                continue
            parent_layout = button.parentWidget().layout() if button.parentWidget() is not None else None
            if isinstance(parent_layout, QVBoxLayout):
                continue
            self._mark_toolbar(button)

    def _hoist_advanced_headers(self) -> None:
        tabs = getattr(self, "advanced_tabs", None)
        if tabs is None:
            return
        for index in range(tabs.count()):
            tab = tabs.widget(index)
            if tab is not None:
                self._hoist_one_tab(tab)

    def _button_blob(self, layout: QLayout) -> str:
        texts: list[str] = []
        for index in range(layout.count()):
            item = layout.itemAt(index)
            if item is None:
                continue
            widget = item.widget()
            if isinstance(widget, QPushButton):
                texts.append(widget.text())
            elif isinstance(widget, QFrame) and widget.objectName() == "segmentBar":
                texts.append("segment")
        return " ".join(texts)

    def _is_header_piece(self, widget: QWidget) -> bool:
        if widget.objectName() in {"panel", "shell", "sideBar", "topBar"}:
            return False
        if widget.objectName() == "segmentBar":
            return True
        layout = widget.layout()
        if not isinstance(layout, QHBoxLayout):
            return False
        blob = self._button_blob(layout)
        return any(token in blob for token in ("載入", "上一頁", "更新預覽", "縮小", "segment"))

    def _hoist_one_tab(self, tab: QWidget) -> None:
        layout = tab.layout()
        if not isinstance(layout, QHBoxLayout):
            return
        found: list[tuple[QBoxLayout, QWidget]] = []

        def walk(current: QLayout) -> None:
            if not isinstance(current, QBoxLayout):
                return
            for item_index in range(current.count() - 1, -1, -1):
                item = current.itemAt(item_index)
                if item is None:
                    continue
                widget = item.widget()
                child = item.layout()
                if isinstance(child, QHBoxLayout) and any(
                    token in self._button_blob(child) for token in ("載入", "上一頁", "更新預覽", "縮小")
                ):
                    holder = QWidget()
                    current.takeAt(item_index)
                    child.setParent(None)
                    holder.setLayout(child)
                    found.append((current, holder))
                elif widget is not None and self._is_header_piece(widget):
                    found.append((current, widget))
                elif child is not None:
                    walk(child)

        walk(layout)
        if not found:
            return
        for owner, widget in found:
            if widget.parentWidget() is not None and owner.indexOf(widget) >= 0:
                owner.removeWidget(widget)
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(layout.spacing())
        while layout.count():
            item = layout.takeAt(0)
            if item is None:
                break
            widget = item.widget()
            child = item.layout()
            if widget is not None:
                body_layout.addWidget(widget)
            elif child is not None:
                holder = QWidget()
                holder.setLayout(child)
                body_layout.addWidget(holder, 1)
        self._detach_layout(tab)
        column = QVBoxLayout(tab)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(6)
        pieces: dict[str, list[QWidget]] = {}
        for _owner, widget in reversed(found):
            blob = ""
            layout = widget.layout()
            if layout is not None:
                blob = self._button_blob(layout)
            children: list[QWidget] = []
            if layout is not None:
                while layout.count():
                    item = layout.takeAt(0)
                    child_widget = item.widget()
                    if child_widget is not None:
                        children.append(child_widget)
            if any(token in blob for token in ("載入", "上一頁", "更新預覽", "縮小")):
                pieces.setdefault("file", []).extend(children)
            else:
                pieces.setdefault("modes", []).append(widget)
        ribbon_grid = QGridLayout()
        ribbon_grid.setContentsMargins(0, 0, 0, 0)
        ribbon_grid.setHorizontalSpacing(10)
        ribbon_grid.setVerticalSpacing(4)
        column.addLayout(ribbon_grid)
        column.addWidget(body, 1)
        tab._ribbon_row = ribbon_grid
        tab._ribbon_pieces = pieces

    def _layout_holding(self, widget: QWidget) -> QLayout | None:
        parent = widget.parentWidget()
        layout = parent.layout() if parent is not None else None
        if layout is None:
            return None

        def walk(current: QLayout) -> QLayout | None:
            for index in range(current.count()):
                item = current.itemAt(index)
                if item is None:
                    continue
                if item.widget() is widget:
                    return current
                child = item.layout()
                if child is not None:
                    found = walk(child)
                    if found is not None:
                        return found
            return None

        return walk(layout)

    def _pin_inspector_actions(self) -> None:
        pinned_prefixes = ("處理並另存", "轉換並另存", "儲存目前", "套用並另存", "套用書籤", "更新並儲存")
        for frame in list(self.findChildren(QFrame)):
            if frame.objectName() != "panel":
                continue
            layout = frame.layout()
            if not isinstance(layout, QVBoxLayout):
                continue
            primary = None
            for button in frame.findChildren(QPushButton):
                if button.text().startswith(pinned_prefixes):
                    primary = button
                    break
            if primary is None:
                continue
            companions = [
                button
                for button in frame.findChildren(QPushButton)
                if button is not primary and button.text() in {"復原", "刪除選取", "清空"}
            ]
            for button in companions:
                parent_layout = button.parentWidget().layout() if button.parentWidget() is not None else None
                if parent_layout is not None and parent_layout.indexOf(button) >= 0:
                    parent_layout.removeWidget(button)
            if layout.indexOf(primary) >= 0:
                layout.removeWidget(primary)
            if primary.text().startswith("儲存目前"):
                primary.setObjectName("quiet")
                primary.setStyleSheet(
                    "QPushButton { color: #0f5c56; background: transparent; border: none; border-radius: 6px; "
                    "padding: 4px 2px; text-align: left; font-weight: 600; }"
                    "QPushButton:hover { background: #f0fdfa; }"
                )
            else:
                primary.setObjectName("primary")
                self._mark_toolbar(primary)
            primary.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            primary.setMinimumWidth(0)
            scroll = frame.parentWidget()
            while scroll is not None and not isinstance(scroll, QScrollArea):
                scroll = scroll.parentWidget()
            outer = self._layout_holding(scroll) if isinstance(scroll, QScrollArea) else None
            footer = QFrame()
            footer.setObjectName("panel")
            footer_layout = QVBoxLayout(footer)
            footer_layout.setContentsMargins(12, 8, 12, 12)
            footer_layout.setSpacing(6)
            if companions:
                row = QHBoxLayout()
                row.setSpacing(4)
                for button in companions:
                    self._mark_toolbar(button)
                    row.addWidget(button)
                row.addStretch(1)
                footer_layout.addLayout(row)
            footer_layout.addWidget(primary)
            if outer is None:
                layout.addWidget(footer)
                continue
            index = outer.indexOf(scroll)
            outer.removeWidget(scroll)
            column = QWidget()
            column_layout = QVBoxLayout(column)
            column_layout.setContentsMargins(0, 0, 0, 0)
            column_layout.setSpacing(8)
            column_layout.addWidget(scroll, 1)
            column_layout.addWidget(footer)
            outer.insertWidget(index, column)

    def _row_widgets(self, widget: QWidget) -> list[QWidget]:
        parent = widget.parentWidget()
        layout = parent.layout() if parent is not None else None
        if layout is None:
            return [widget]
        for index in range(layout.count()):
            item = layout.itemAt(index)
            if item is None:
                continue
            if item.widget() is widget:
                return [widget]
            child = item.layout()
            if child is not None and self._layout_contains(child, widget):
                found: list[QWidget] = []
                for child_index in range(child.count()):
                    child_item = child.itemAt(child_index)
                    child_widget = child_item.widget() if child_item is not None else None
                    if child_widget is not None:
                        found.append(child_widget)
                return found or [widget]
        return [widget]

    def _choice_icon(self, icon: QIcon, tip: str) -> QPushButton:
        button = QPushButton()
        button.setIcon(icon)
        button.setIconSize(QSize(28, 18))
        button.setToolTip(tip)
        button.setFixedSize(34, 30)
        button.setCheckable(True)
        button.setCursor(Qt.PointingHandCursor)
        button.setStyleSheet(
            "QPushButton { background: white; border: 1px solid #e4e4e7; border-radius: 6px; padding: 1px; }"
            "QPushButton:hover { border-color: #0f766e; }"
            "QPushButton:checked { background: #e7f4f1; border: 2px solid #0f766e; }"
        )
        return button

    def _combo_button(self, names: dict, icon_for, current_tip: str, callback) -> QPushButton:
        button = QPushButton()
        button.setFixedHeight(32)
        button.setCursor(Qt.PointingHandCursor)
        button.setStyleSheet(
            "QPushButton { background: white; border: 1px solid #e4e4e7; border-radius: 6px; padding: 2px 8px; text-align: left; }"
            "QPushButton:hover { border-color: #0f766e; }"
        )
        menu = QMenu(button)
        for key, label in names.items():
            menu.addAction(icon_for(key), label, lambda _checked=False, item=key: callback(item))
        button.setMenu(menu)
        button._combo_icon_for = icon_for
        button._combo_names = names
        button.setIcon(icon_for(next(iter(names))))
        button.setIconSize(QSize(26, 16))
        button.setToolTip(current_tip)
        return button

    def _sync_combo(self, button: QPushButton, key: str) -> None:
        icon_for = getattr(button, "_combo_icon_for", None)
        names = getattr(button, "_combo_names", {})
        if icon_for is None or key not in names:
            return
        button.setIcon(icon_for(key))
        button.setToolTip(names[key])

    def _color_swatch(self, color: QColor, tip: str) -> QPushButton:
        button = QPushButton()
        button.setFixedSize(22, 22)
        button.setToolTip(tip)
        button.setCheckable(True)
        button.setCursor(Qt.PointingHandCursor)
        button.setStyleSheet(
            "QPushButton {"
            f"background: {color.name()}; border: 1px solid #b0b0b0; border-radius: 2px; padding: 0;"
            "}"
            "QPushButton:hover { border: 1px solid #0f766e; }"
            "QPushButton:checked { border: 2px solid #0f766e; }"
        )
        return button

    def _office_text_button(self, text: str, icon: QIcon | None = None) -> QPushButton:
        button = QPushButton(text)
        font = QFont()
        font.setFamilies(["Microsoft JhengHei UI", "Microsoft JhengHei", "Segoe UI"])
        font.setPointSize(11)
        button.setFont(font)
        if icon is not None and not icon.isNull():
            button.setIcon(icon)
            button.setIconSize(QSize(22, 22))
        button.setCheckable(True)
        button.setCursor(Qt.PointingHandCursor)
        button.setMinimumHeight(40)
        button.setMinimumWidth(button.fontMetrics().horizontalAdvance(text) + 46)
        button.setStyleSheet(
            "QPushButton { text-align: left; padding: 4px 12px; font-size: 11pt; color: #18181b; "
            "background: white; border: 1px solid #e4e4e7; border-radius: 8px; }"
            "QPushButton:hover { border-color: #0f766e; }"
            "QPushButton:checked { background: #e7f4f1; border: 2px solid #0f766e; color: #0f5c56; font-weight: 600; }"
        )
        return button

    def _office_button_grid(self, buttons: list[QPushButton], columns: int = 3) -> QWidget:
        host = QWidget()
        column = QVBoxLayout(host)
        column.setContentsMargins(0, 6, 0, 6)
        column.setSpacing(6)
        for start in range(0, len(buttons), columns):
            row = QHBoxLayout()
            row.setSpacing(8)
            for button in buttons[start : start + 3]:
                row.addWidget(button)
            row.addStretch(1)
            column.addLayout(row)
        return host

    def _insert_under_canvas_modes(self, gallery: QWidget) -> None:
        group = getattr(self, "annotation_canvas_tool_group", None)
        button = group.button(0) if group is not None else None
        segment = button.parentWidget() if button is not None else None
        ribbon = None
        tabs = getattr(self, "advanced_tabs", None)
        tab = tabs.currentWidget() if tabs is not None else getattr(self, "_advanced_tab", None)
        if tab is not None:
            ribbon = getattr(tab, "_ribbon_row", None)
        if ribbon is None:
            node = button
            while node is not None:
                row = getattr(node, "_ribbon_row", None)
                if row is not None:
                    ribbon = row
                    break
                node = node.parentWidget()
        if ribbon is not None and segment is not None:
            pieces = getattr(tab, "_ribbon_pieces", {}) if tab is not None else {}
            file_host = QWidget()
            file_row = QHBoxLayout(file_host)
            file_row.setContentsMargins(0, 0, 0, 0)
            file_row.setSpacing(6)
            self._compact_file_bar(file_row, pieces.get("file", []))
            file_row.addStretch(1)
            ribbon.addWidget(file_host, 0, 0, 1, 2)
            tools_host = QWidget()
            tools_row = QHBoxLayout(tools_host)
            tools_row.setContentsMargins(0, 0, 0, 0)
            tools_row.setSpacing(6)
            group = getattr(self, "annotation_canvas_tool_group", None)
            if group is not None:
                for button in sorted(group.buttons(), key=group.id):
                    button.setParent(tools_host)
                    button.setObjectName("toolbar")
                    button.setStyleSheet(
                        "QPushButton { background: white; border: 1px solid #e4e4e7; border-radius: 8px; padding: 5px 12px; }"
                        "QPushButton:hover { border-color: #0f766e; }"
                        "QPushButton:checked { background: #e7f4f1; border: 2px solid #0f766e; color: #0f5c56; font-weight: 600; }"
                    )
                    button.setMinimumHeight(34)
                    button.setMinimumWidth(button.fontMetrics().horizontalAdvance(button.text()) + 28)
                    button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
                    tools_row.addWidget(button)
            segment.hide()
            segment.setParent(None)
            ribbon.addWidget(tools_host, 1, 0)
            ribbon.setRowMinimumHeight(1, 52)
            ribbon.addWidget(gallery, 2, 0, 1, 2, alignment=Qt.AlignTop)
            gallery.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            tallest = 40
            for index in range(gallery.count()):
                page = gallery.widget(index)
                if page is not None:
                    tallest = max(tallest, page.sizeHint().height())
            gallery.setFixedHeight(tallest + 4)
            ribbon.setRowMinimumHeight(2, tallest + 8)
            ribbon.setColumnStretch(0, 0)
            ribbon.setColumnStretch(1, 1)
            return
        node = button
        while node is not None:
            parent = node.parentWidget()
            layout = parent.layout() if parent is not None else None
            if isinstance(layout, QVBoxLayout) and layout.indexOf(node) >= 0:
                layout.insertWidget(layout.indexOf(node) + 1, gallery)
                return
            node = parent

    def _compact_file_bar(self, row: QHBoxLayout, widgets: list[QWidget]) -> None:
        """Office-style file row: one button, then small prev/next and zoom icons."""

        by_text: dict[str, QWidget] = {}
        for widget in widgets:
            if isinstance(widget, QPushButton):
                by_text[widget.text()] = widget
            elif isinstance(widget, QLabel):
                by_text[f"label:{widget.text()}"] = widget
            else:
                by_text[f"widget:{id(widget)}"] = widget

        load = by_text.get("載入 PDF")
        if load is not None:
            row.addWidget(load)
        page_label = by_text.get("label:頁碼")
        if page_label is not None:
            page_label.hide()
        for widget in widgets:
            if isinstance(widget, QLineEdit):
                widget.setFixedWidth(56)
                row.addWidget(widget)
        for text, tip, fallback in (
            ("上一頁", "上一頁", "‹"),
            ("下一頁", "下一頁", "›"),
        ):
            button = by_text.get(text)
            if button is not None and isinstance(button, QPushButton):
                button.setText(fallback)
                button.setToolTip(tip)
                button.setFixedSize(30, 30)
                button.setMinimumWidth(30)
                self._mark_toolbar(button)
                row.addWidget(button)
        row.addSpacing(10)
        for text, tip, glyph in (("縮小", "縮小", "−"), ("放大", "放大", "+")):
            button = by_text.get(text)
            if button is not None and isinstance(button, QPushButton):
                button.setText(glyph)
                button.setToolTip(tip)
                button.setFixedSize(30, 30)
                button.setMinimumWidth(30)
                self._mark_toolbar(button)
                row.addWidget(button)
        for widget in widgets:
            if isinstance(widget, QLabel) and widget.text().endswith("%"):
                widget.setStyleSheet("color: #3f3f46; padding: 0 4px;")
                row.addWidget(widget)
        refresh = by_text.get("更新預覽")
        if refresh is not None and isinstance(refresh, QPushButton):
            refresh.setToolTip("更新預覽")
            refresh.setText("重新整理")
            self._mark_toolbar(refresh)
            row.addWidget(refresh)

    def _show_canvas_gallery(self, button_id: int = 0) -> None:
        stack = getattr(self, "_canvas_gallery", None)
        group = getattr(self, "annotation_canvas_tool_group", None)
        if stack is None or group is None:
            return
        button = group.button(button_id)
        tool = str(button.property("canvas_tool") or "text") if button is not None else "text"
        if tool == "text":
            stack.setCurrentIndex(0)
        elif tool == "cover":
            stack.setCurrentIndex(2)
        else:
            stack.setCurrentIndex(1)
        self._sync_pen_shapes()
        self._sync_markup_controls()
        page = stack.currentWidget()
        if page is not None:
            stack.setFixedHeight(max(page.sizeHint().height(), 44))
        stack.setVisible(True)

    def _apply_markup_qcolor(self, color: QColor) -> None:
        self.markup_color_rgb = (color.redF(), color.greenF(), color.blueF())
        combo = getattr(self, "markup_color_combo", None)
        if combo is not None:
            combo.blockSignals(True)
            matched = "custom"
            for key, rgb in MARKUP_COLOR_PRESETS.items():
                if all(abs(channel - target) < 0.03 for channel, target in zip(rgb, self.markup_color_rgb)):
                    matched = key
                    break
            index = combo.findData(matched)
            if index >= 0:
                combo.setCurrentIndex(index)
            combo.blockSignals(False)
        if hasattr(self, "update_annotation_preview_display"):
            self.update_annotation_preview_display()

    def _line_format_icon(self, stroke: str) -> QIcon:
        pixmap = QPixmap(32, 16)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("#18181b"))
        pen.setWidth(3 if stroke == "thick" else 2)
        if stroke == "dashed":
            pen.setDashPattern([4, 2])
        elif stroke == "dotted":
            pen.setDashPattern([1, 2])
        painter.setPen(pen)
        if stroke == "double":
            painter.drawLine(2, 5, 30, 5)
            painter.drawLine(2, 11, 30, 11)
        elif stroke == "wavy":
            last = (2, 8)
            for x in range(6, 32, 4):
                point = (x, 4 if ((x // 4) % 2) else 12)
                painter.drawLine(*last, *point)
                last = point
        else:
            painter.drawLine(2, 8, 30, 8)
        painter.end()
        return QIcon(pixmap)

    def _choose_line_format(self, stroke: str) -> None:
        self._markup_stroke = stroke
        self._sync_line_formats()
        pick = getattr(self, "_line_format_pick", None)
        if pick is not None:
            self._sync_combo(pick, stroke)
        names = {
            "solid": "單線",
            "thick": "粗線",
            "double": "雙線",
            "dashed": "虛線",
            "dotted": "點線",
            "wavy": "波浪線",
        }
        self.set_status(f"已選{names.get(stroke, stroke)}。在頁面上拖一下就畫上去。")

    def _sync_line_formats(self) -> None:
        host = getattr(self, "_line_format_host", None)
        current_tool = getattr(self, "annotation_canvas_tool", "highlight")
        show = current_tool in {"underline", "strikeout", "line", "arrow", "rect", "ellipse"}
        if host is not None:
            host.setVisible(show)
        pick = getattr(self, "_line_format_pick", None)
        if pick is not None:
            pick.setVisible(show)
        if current_tool not in {"underline", "strikeout"} and getattr(self, "_markup_stroke", "solid") in {"double", "wavy"}:
            self._markup_stroke = "solid"
        current = getattr(self, "_markup_stroke", "solid")
        for stroke, button in getattr(self, "_line_format_buttons", {}).items():
            button.blockSignals(True)
            button.setChecked(stroke == current)
            button.blockSignals(False)
            if current_tool not in {"underline", "strikeout"} and stroke in {"double", "wavy"}:
                button.setVisible(False)
            else:
                button.setVisible(True)

    def _pen_shape_icon(self, kind: str) -> QIcon:
        pixmap = QPixmap(32, 20)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("#18181b"))
        pen.setWidth(2)
        painter.setPen(pen)
        if kind == "highlight":
            painter.fillRect(2, 5, 28, 10, QColor("#FFE566"))
        elif kind == "underline":
            painter.drawLine(3, 15, 29, 15)
        elif kind == "strikeout":
            painter.drawLine(3, 10, 29, 10)
        elif kind == "rect":
            painter.drawRect(4, 3, 24, 14)
        elif kind == "ellipse":
            painter.drawEllipse(4, 3, 24, 14)
        elif kind == "line":
            painter.drawLine(4, 16, 28, 4)
        elif kind == "arrow":
            painter.drawLine(4, 16, 26, 5)
            painter.drawLine(26, 5, 18, 6)
            painter.drawLine(26, 5, 24, 13)
        painter.end()
        return QIcon(pixmap)

    def _choose_highlight_opacity(self) -> None:
        combo = getattr(self, "_highlight_opacity_combo", None)
        if combo is not None:
            self._markup_opacity = float(combo.currentData())
            self.set_status(f"螢光濃淡：{combo.currentText()}。在頁面上拖一下就畫上去。")

    def _sync_markup_controls(self) -> None:
        tool = getattr(self, "annotation_canvas_tool", "highlight")
        combo = getattr(self, "_highlight_opacity_combo", None)
        if combo is not None:
            combo.setVisible(tool == "highlight")
        self._sync_line_formats()

    def _choose_pen_shape(self, kind: str) -> None:
        self.annotation_canvas_tool = kind
        self._sync_pen_shapes()
        self._sync_markup_controls()
        pick = getattr(self, "_pen_shape_pick", None)
        if pick is not None:
            self._sync_combo(pick, kind)
        if hasattr(self, "update_annotation_preview_display"):
            self.update_annotation_preview_display()
        names = {
            "highlight": "螢光筆",
            "underline": "底線",
            "strikeout": "刪除線",
            "rect": "矩形",
            "ellipse": "橢圓",
            "line": "直線",
            "arrow": "箭頭",
        }
        self.set_status(f"已選{names.get(kind, kind)}。在頁面上拖一下就畫上去。")

    def _sync_pen_shapes(self) -> None:
        current = getattr(self, "annotation_canvas_tool", "highlight")
        for kind, button in getattr(self, "_pen_shape_buttons", {}).items():
            button.blockSignals(True)
            button.setChecked(kind == current)
            button.blockSignals(False)

    def _choose_office_swatch(self, key: str, color: QColor) -> None:
        self._apply_markup_qcolor(color)
        swatch = getattr(self, "_custom_markup_swatch", None)
        if swatch is not None:
            swatch.setChecked(False)
        for name, button in getattr(self, "_markup_color_buttons", {}).items():
            button.blockSignals(True)
            button.setChecked(name == key)
            button.blockSignals(False)

    def _choose_markup_color(self, key: str) -> None:
        rgb = MARKUP_COLOR_PRESETS.get(key)
        if rgb is None:
            return
        self._apply_markup_qcolor(QColor.fromRgbF(*rgb))
        swatch = getattr(self, "_custom_markup_swatch", None)
        if swatch is not None:
            swatch.setChecked(False)
        for name, button in getattr(self, "_markup_color_buttons", {}).items():
            button.blockSignals(True)
            button.setChecked(name == key)
            button.blockSignals(False)

    def _pick_more_markup_color(self) -> None:
        current = QColor.fromRgbF(*self.markup_color_rgb)
        chosen = QColorDialog.getColor(current, self, "其他顏色")
        if not chosen.isValid():
            return
        self._apply_markup_qcolor(chosen)
        swatch = getattr(self, "_custom_markup_swatch", None)
        if swatch is not None:
            swatch.setStyleSheet(self._color_swatch(chosen, "自訂").styleSheet())
            swatch.setToolTip(f"自訂 #{chosen.red():02X}{chosen.green():02X}{chosen.blue():02X}")
            swatch.setVisible(True)
            swatch.setChecked(True)
        for button in getattr(self, "_markup_color_buttons", {}).values():
            button.setChecked(False)
        self.set_status(f"已選自訂顏色 #{chosen.red():02X}{chosen.green():02X}{chosen.blue():02X}。")

    def _pick_more_text_color(self) -> None:
        combo = getattr(self, "annotation_color_combo", None)
        if combo is not None:
            combo.blockSignals(True)
        self.choose_annotation_color()
        if combo is not None:
            combo.blockSignals(False)
        color = QColor.fromRgbF(*self.annotation_color_rgb)
        button = getattr(self, "annotation_color_button", None)
        if button is not None:
            pixmap = QPixmap(16, 16)
            pixmap.fill(color)
            button.setIcon(QIcon(pixmap))
            button.setIconSize(QSize(16, 16))
            button.setText("其他顏色")

    def _install_office_design_bar(self, footer_layout: QVBoxLayout, save_button: QPushButton) -> None:
        """Shape designs sit in one icon row, the way Office keeps a style gallery at hand."""

        shape_list = getattr(self, "annotation_shape_list", None)
        if shape_list is None or shape_list.count() <= 0:
            return
        shape_list.hide()
        panel = shape_list.parentWidget()
        if panel is not None:
            for label in panel.findChildren(QLabel):
                if label.text() == "文字外框":
                    label.hide()
        self._shape_icon_buttons = {}
        shape_buttons: list[QPushButton] = []
        for index in range(shape_list.count()):
            item = shape_list.item(index)
            if item is None:
                continue
            button = QPushButton()
            button.setIcon(item.icon())
            button.setIconSize(QSize(36, 24))
            button.setToolTip(item.text())
            button.setFixedSize(44, 36)
            button.setCheckable(True)
            button.setCursor(Qt.PointingHandCursor)
            button.setStyleSheet(
                "QPushButton { background: white; border: 1px solid #e4e4e7; border-radius: 6px; padding: 2px; }"
                "QPushButton:hover { border-color: #0f766e; }"
                "QPushButton:checked { background: #e7f4f1; border: 2px solid #0f766e; }"
            )
            button.clicked.connect(lambda _checked=False, row_index=index: self._choose_shape_icon(row_index))
            self._shape_icon_buttons[index] = button
            shape_buttons.append(button)
        office_colors = (
            ("#C00000", "深紅"),
            ("#FF0000", "紅色"),
            ("#FFC000", "橙色"),
            ("#FFFF00", "黃色"),
            ("#92D050", "淺綠"),
            ("#00B050", "綠色"),
            ("#00B0F0", "淺藍"),
            ("#0070C0", "藍色"),
            ("#002060", "深藍"),
            ("#7030A0", "紫色"),
        )
        self._markup_color_buttons = {}
        color_page = QWidget()
        color_row = QHBoxLayout(color_page)
        color_row.setContentsMargins(0, 4, 0, 4)
        color_row.setSpacing(6)

        pen_items = (
            ("highlight", "螢光筆"),
            ("underline", "底線"),
            ("strikeout", "刪除線"),
            ("rect", "矩形"),
            ("ellipse", "橢圓"),
            ("line", "直線"),
            ("arrow", "箭頭"),
        )
        self._pen_shape_buttons = {}
        pen_names = {kind: tip for kind, tip in pen_items}
        for kind, tip in pen_items:
            button = self._choice_icon(self._pen_shape_icon(kind), tip)
            button.clicked.connect(lambda _checked=False, pen=kind: self._choose_pen_shape(pen))
            self._pen_shape_buttons[kind] = button
        pen_pick = self._combo_button(pen_names, self._pen_shape_icon, "螢光筆", self._choose_pen_shape)
        pen_pick.setFixedSize(104, 32)
        self._pen_shape_pick = pen_pick
        color_row.addWidget(pen_pick)

        format_items = (
            ("solid", "單線"),
            ("thick", "粗線"),
            ("double", "雙線"),
            ("dashed", "虛線"),
            ("dotted", "點線"),
            ("wavy", "波浪線"),
        )
        self._line_format_buttons = {}
        self._line_format_host = QWidget()
        format_host_layout = QHBoxLayout(self._line_format_host)
        format_host_layout.setContentsMargins(0, 0, 0, 0)
        format_host_layout.setSpacing(6)
        for stroke, tip in format_items:
            button = self._choice_icon(self._line_format_icon(stroke), tip)
            button.clicked.connect(lambda _checked=False, style=stroke: self._choose_line_format(style))
            self._line_format_buttons[stroke] = button
            format_host_layout.addWidget(button)
        format_host_layout.addStretch(1)
        format_names = {stroke: tip for stroke, tip in format_items}
        format_pick = self._combo_button(format_names, self._line_format_icon, "單線", self._choose_line_format)
        format_pick.setFixedSize(88, 32)
        self._line_format_pick = format_pick
        self._line_format_host.setVisible(False)
        color_row.addWidget(format_pick)
        color_row.addSpacing(8)
        color_row.setSpacing(4)
        for hex_color, label in office_colors:
            color = QColor(hex_color)
            button = self._color_swatch(color, label)
            button.clicked.connect(
                lambda _checked=False, chosen=QColor(hex_color), color_key=hex_color: self._choose_office_swatch(color_key, chosen)
            )
            self._markup_color_buttons[hex_color] = button
            color_row.addWidget(button)
        custom = self._color_swatch(QColor("#ffffff"), "自訂")
        custom.setVisible(False)
        self._custom_markup_swatch = custom
        color_row.addWidget(custom)
        more = QPushButton("▾")
        more.setFixedSize(22, 22)
        more.setToolTip("其他顏色")
        more.setCursor(Qt.PointingHandCursor)
        more.setStyleSheet(
            "QPushButton { background: white; border: 1px solid #d0d0d0; border-radius: 2px; color: #3f3f46; padding: 0; }"
            "QPushButton:hover { border-color: #0f766e; }"
        )
        more.clicked.connect(self._pick_more_markup_color)
        color_row.addWidget(more)
        color_row.addSpacing(8)
        self._highlight_opacity_combo = QComboBox()
        self._highlight_opacity_combo.setFixedHeight(30)
        for label, value in (("淡", 0.2), ("中", 0.35), ("深", 0.6), ("實", 1.0)):
            self._highlight_opacity_combo.addItem(label, value)
        self._highlight_opacity_combo.setCurrentIndex(1)
        self._highlight_opacity_combo.setToolTip("螢光濃淡")
        self._highlight_opacity_combo.currentIndexChanged.connect(self._choose_highlight_opacity)
        color_row.addWidget(self._highlight_opacity_combo)
        color_row.addStretch(1)
        stack = QStackedWidget()
        shape_row = QWidget()
        shape_layout = QHBoxLayout(shape_row)
        shape_layout.setContentsMargins(0, 4, 0, 4)
        shape_layout.setSpacing(6)
        for button in shape_buttons:
            shape_layout.addWidget(button)
        shape_layout.addStretch(1)
        stack.addWidget(shape_row)
        stack.addWidget(color_page)
        cover = QLabel("在頁面上拖一個範圍，就會用白底蓋住。")
        cover.setObjectName("muted")
        cover_host = QWidget()
        cover_layout = QVBoxLayout(cover_host)
        cover_layout.setContentsMargins(4, 8, 4, 8)
        cover_layout.addWidget(cover)
        stack.addWidget(cover_host)
        self._canvas_gallery = stack
        self._insert_under_canvas_modes(stack)
        self._choose_highlight_opacity()
        self._sync_markup_controls()
        if shape_list.currentRowChanged is not None:
            try:
                shape_list.currentRowChanged.connect(self._sync_shape_icons)
            except RuntimeError:
                pass
        self._sync_shape_icons(shape_list.currentRow())
        self._choose_office_swatch("#FFFF00", QColor("#FFFF00"))
        text_color = getattr(self, "annotation_color_button", None)
        if text_color is not None:
            try:
                text_color.clicked.disconnect()
            except RuntimeError:
                pass
            text_color.setText("其他顏色")
            text_color.setMinimumWidth(text_color.fontMetrics().horizontalAdvance("其他顏色") + 36)
            text_color.clicked.connect(self._pick_more_text_color)
        if getattr(self, "annotation_canvas_tool_group", None) is not None:
            self.annotation_canvas_tool_group.idClicked.connect(self._show_canvas_gallery)
        self._show_canvas_gallery(0)
        self._lift_annotation_writing(footer_layout)

    def _lift_annotation_writing(self, footer_layout: QVBoxLayout) -> None:
        """Keep text, font, and the design icons in one column. No second scrollbar."""

        panel = self.annotation_text_input.parentWidget()
        if panel is None:
            return

        def label_named(text: str) -> QLabel | None:
            for label in panel.findChildren(QLabel):
                if label.text() == text:
                    return label
            return None

        ordered = [
            self.annotation_repeat_checkbox,
            label_named("標註文字"),
            self.annotation_text_input,
            self.annotation_cover_checkbox,
            label_named("字體"),
            self.annotation_font_combo,
        ]
        for widget in reversed([item for item in ordered if item is not None]):
            widget.setParent(None)
            footer_layout.insertWidget(0, widget)
        scroll = panel.parentWidget()
        while scroll is not None and not isinstance(scroll, QScrollArea):
            scroll = scroll.parentWidget()
        if isinstance(scroll, QScrollArea):
            holder = self._layout_holding(scroll)
            if holder is not None:
                holder.removeWidget(scroll)
            scroll.hide()

    def _choose_shape_icon(self, index: int) -> None:
        shape_list = self.annotation_shape_list
        item = shape_list.item(index)
        already = shape_list.currentRow() == index
        shape_list.setCurrentRow(index)
        self._sync_shape_icons(index)
        if already and item is not None and str(item.data(Qt.UserRole) or "") in CALLOUT_KINDS:
            self._annotation_place_armed = True
            self.set_status("已選這個外框。箭咀會跟著滑鼠走，在頁面上點一下就放下。")

    def _sync_shape_icons(self, row: int) -> None:
        for index, button in getattr(self, "_shape_icon_buttons", {}).items():
            button.blockSignals(True)
            button.setChecked(index == row)
            button.blockSignals(False)

    def _simplify_workspace_read(self) -> None:
        """Reading keeps search as the one action; redact and password stay out of the way."""

        workspace = getattr(self, "document_workspace", None)
        if workspace is None:
            return
        search = getattr(workspace, "read_search_input", None)
        panel = search.parentWidget() if search is not None else None
        if panel is None:
            return
        for button in panel.findChildren(QPushButton):
            if button.text() == "搜尋並螢光標註":
                button.setObjectName("primary")
                self._mark_toolbar(button)
                button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                button.setMinimumWidth(0)
            elif button.text() == "安全塗銷關鍵字":
                button.setObjectName("quietDanger")
                button.setStyleSheet(
                    "QPushButton { color: #9f1239; background: transparent; border: none; text-align: left; padding: 4px 2px; }"
                    "QPushButton:hover { background: #fff1f2; }"
                )
        for widget in panel.findChildren(QLabel):
            if widget.text() == "PDF 密碼（如適用）":
                widget.hide()
        password = getattr(workspace, "read_password_input", None)
        if password is not None:
            password.hide()
        for widget in panel.findChildren(QLabel):
            if widget.objectName() == "muted" and len(widget.text()) > 40:
                widget.hide()

    def _simplify_organize_side(self) -> None:
        """Organize keeps one action on the right. Rare fields move to the command bar's More menu."""

        password = getattr(self, "password_input", None)
        panel = password.parentWidget() if password is not None else None
        layout = panel.layout() if panel is not None else None
        if not isinstance(layout, QVBoxLayout):
            return
        candidates = [
            button
            for button in self.findChildren(QPushButton)
            if button.text() == "更多" and button.menu() is not None
        ]
        more = next(
            (
                button
                for button in candidates
                if button.isVisibleTo(self) and any(action.text() == "清空目前 Tab" for action in button.menu().actions())
            ),
            None,
        )
        if more is None:
            more = next((button for button in candidates if button.isVisible()), None)
        if more is not None and more.menu() is not None:
            existing = {action.text() for action in more.menu().actions()}
            for text, callback in (
                ("上移", lambda: self.move_selected_page(-1)),
                ("下移", lambda: self.move_selected_page(1)),
                ("擷取選取 - 合併", self.extract_pages_merged),
                ("擷取選取 - 單獨", self.extract_pages_separate),
                ("合併文件...", self.open_merge_files_dialog),
            ):
                if text not in existing:
                    more.menu().addAction(text, callback)
        hide: list[QWidget] = []
        for label in panel.findChildren(QLabel):
            if label.text() in {"頁面排序", "擷取頁碼範圍", "加密 PDF 密碼"} or label.text().startswith("可輸入"):
                hide.append(label)
        for button in panel.findChildren(QPushButton):
            if button.text() in {"上移", "下移", "擷取選取 - 合併", "擷取選取 - 單獨", "合併文件..."}:
                hide.append(button)
        hide.extend(
            [
                password,
                getattr(self, "range_input", None),
                getattr(self, "open_pdf_after_save_checkbox", None),
                getattr(self, "open_folder_after_export_checkbox", None),
            ]
        )
        for widget in hide:
            if widget is not None:
                widget.hide()
        for label in panel.findChildren(QLabel):
            if label.text().startswith("縮圖可直接拖"):
                label.hide()

    def _simplify_crowded_forms(self) -> None:
        """Keep the everyday controls on screen. Coordinates stay one click away."""

        shape_list = getattr(self, "annotation_shape_list", None)
        if shape_list is not None:
            shape_list.setIconSize(QSize(64, 36))
            shape_list.setGridSize(QSize(132, 74))
            shape_list.setViewMode(QListWidget.IconMode)
            shape_list.setFlow(QListWidget.LeftToRight)
            shape_list.setWrapping(True)
            shape_list.setMovement(QListWidget.Static)
            shape_list.setResizeMode(QListWidget.Fixed)
            shape_list.setSpacing(4)
            shape_list.setFixedHeight(74 * 3 + 18)
            shape_list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            shape_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            shape_list.verticalScrollBar().setEnabled(False)
            shape_list.viewport().installEventFilter(self)
            self._pass_wheel_to_outer = getattr(self, "_pass_wheel_to_outer", set())
            self._pass_wheel_to_outer.add(shape_list.viewport())
        text_box = getattr(self, "annotation_text_input", None)
        if text_box is not None:
            text_box.setFixedHeight(44)
        extras: list[QWidget] = []
        for name in (
            "annotation_xy_label",
            "annotation_x_input",
            "annotation_y_input",
            "annotation_width_input",
            "annotation_height_input",
            "annotation_fill_combo",
            "annotation_fill_button",
            "annotation_password_input",
            "annotation_guide",
        ):
            widget = getattr(self, name, None)
            if widget is not None:
                extras.extend(self._row_widgets(widget))
        text_input = getattr(self, "annotation_text_input", None)
        panel = text_input.parentWidget() if text_input is not None else None
        panel_layout = panel.layout() if panel is not None else None
        if isinstance(panel_layout, QVBoxLayout):
            for index in range(panel_layout.count()):
                item = panel_layout.itemAt(index)
                label = item.widget() if item is not None else None
                if isinstance(label, QLabel) and label.text() in {"覆蓋框 / 文字框寬高", "PDF 密碼（如適用）"}:
                    extras.append(label)
            for button in panel.findChildren(QPushButton):
                if button.text() in {"另存有修改的頁", "另存有附註的頁", "按原來頁碼放回"}:
                    extras.append(button)
            repeat = getattr(self, "annotation_repeat_checkbox", None)
            if repeat is not None:
                extras.append(repeat)
            toggle = QPushButton("座標與進階")
            toggle.setCheckable(True)
            toggle.setCursor(Qt.PointingHandCursor)
            toggle.setStyleSheet(
                "QPushButton { color: #0f5c56; background: transparent; border: none; text-align: left; padding: 4px 2px; }"
                "QPushButton:hover { color: #115e59; }"
            )
            anchor = panel_layout.indexOf(getattr(self, "annotation_xy_label", None))
            if anchor < 0:
                panel_layout.addWidget(toggle)
            else:
                panel_layout.insertWidget(anchor, toggle)

            def show_extras(checked: bool) -> None:
                for widget in extras:
                    widget.setVisible(checked)

            toggle.toggled.connect(show_extras)
            show_extras(False)
            host = self.annotation_text_input
            tabs = getattr(self, "advanced_tabs", None)
            while (
                host is not None
                and host.parentWidget() is not None
                and host.parentWidget().parentWidget() is not tabs
            ):
                host = host.parentWidget()
            save_button = next(
                (
                    button
                    for button in (host.findChildren(QPushButton) if host is not None else [])
                    if button.text() == "套用並另存 PDF"
                ),
                None,
            )
            footer_layout = save_button.parentWidget().layout() if save_button is not None else None
            if isinstance(footer_layout, QVBoxLayout):
                for anchor in (
                    getattr(self, "annotation_color_combo", None),
                    getattr(self, "annotation_font_size_combo", None),
                ):
                    if anchor is None:
                        continue
                    for index in range(panel_layout.count() - 1, -1, -1):
                        item = panel_layout.itemAt(index)
                        child = item.layout() if item is not None else None
                        if child is not None and self._layout_contains(child, anchor):
                            panel_layout.takeAt(index)
                            child.setParent(None)
                            footer_layout.insertLayout(0, child)
                            break
                footer_layout.insertWidget(2, toggle)
                for anchor in (
                    getattr(self, "annotation_font_size_combo", None),
                    getattr(self, "annotation_color_combo", None),
                    toggle,
                ):
                    if anchor is None:
                        continue
                    anchor.setVisible(True)
                    for piece in self._row_widgets(anchor):
                        piece.setVisible(True)
                self._install_office_design_bar(footer_layout, save_button)
        if hasattr(self, "tool_watermark_position_combo"):
            def show_watermark_xy() -> None:
                custom = self.tool_watermark_position_combo.currentData() == "custom"
                for widget in self._row_widgets(self.tool_watermark_x_input):
                    widget.setVisible(custom)

            self.tool_watermark_position_combo.currentIndexChanged.connect(lambda *_args: show_watermark_xy())
            self._sync_watermark_xy = show_watermark_xy
            show_watermark_xy()
        for scroll in self.findChildren(QScrollArea):
            scroll.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            scroll.verticalScrollBar().setValue(0)

    def _cap_long_hints(self) -> None:
        for label in self.findChildren(QLabel):
            if label.objectName() != "muted":
                continue
            text = label.text().strip()
            if len(text) > 110:
                label.setText(text[:96].rstrip("，。； ") + "…")

    def _pair_vertical_moves(self) -> None:
        for layout in list(self.findChildren(QVBoxLayout)):
            index = 0
            while index < layout.count() - 1:
                first = layout.itemAt(index).widget() if layout.itemAt(index) is not None else None
                second = layout.itemAt(index + 1).widget() if layout.itemAt(index + 1) is not None else None
                if (
                    isinstance(first, QPushButton)
                    and isinstance(second, QPushButton)
                    and first.text() == "上移"
                    and second.text() == "下移"
                ):
                    layout.takeAt(index)
                    layout.takeAt(index)
                    host = QWidget()
                    row = QHBoxLayout(host)
                    row.setContentsMargins(0, 0, 0, 0)
                    row.setSpacing(4)
                    for button in (first, second):
                        self._mark_toolbar(button)
                        row.addWidget(button)
                    row.addStretch(1)
                    layout.insertWidget(index, host)
                index += 1

    def _quiet_inspector_buttons(self) -> None:
        reserved = {"primary", "toolbar", "toolbarDanger", "segment", "navButton", "quiet", "quietDanger"}
        for frame in self.findChildren(QFrame):
            if frame.objectName() != "panel":
                continue
            for button in frame.findChildren(QPushButton):
                if button.objectName() in reserved:
                    continue
                if button.text().startswith(("刪除", "移除", "清空")):
                    button.setObjectName("quietDanger")
                else:
                    button.setObjectName("quiet")
                button.setCursor(Qt.PointingHandCursor)
                button.setMinimumWidth(0)
                button.setMinimumHeight(34)
                button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                if button.objectName() == "quietDanger":
                    button.setStyleSheet(
                        "QPushButton { color: #9f1239; background: transparent; border: none; border-radius: 8px; text-align: left; padding: 6px 8px; }"
                        "QPushButton:hover { background: #fff1f2; }"
                    )
                else:
                    button.setStyleSheet(
                        "QPushButton { color: #27272a; background: transparent; border: none; border-radius: 8px; text-align: left; padding: 6px 8px; }"
                        "QPushButton:hover { background: #f4f4f5; }"
                    )

    def _mark_inspector_labels(self) -> None:
        for frame in self.findChildren(QFrame):
            if frame.objectName() != "panel":
                continue
            for label in frame.findChildren(QLabel):
                text = label.text().strip()
                if not text or label.objectName() in {"muted", "inspectorLabel"}:
                    continue
                if len(text) <= 24 and "\n" not in text:
                    label.setObjectName("inspectorLabel")

    def _shorten_hints(self) -> None:
        replacements = (
            ("提示：每個 PDF 會開成上方獨立 Tab", ""),
            ("提示：每個 PDF 會開成獨立 Tab", "縮圖可直接拖到目標位置重排。"),
            ("提示：可把 PDF / 圖片直接拖入左側清單", "把 PDF 或圖片拖進左側清單。右側欄位會跟著所選工具收合。"),
            ("同一份 PDF、同一頁會共用修改", "左側縮圖換頁。標註、裁切、橡皮擦和文字編輯都作用在目前這一頁，改完再另存。"),
        )
        for label in self.findChildren(QLabel):
            text = label.text()
            for prefix, replacement in replacements:
                if text.startswith(prefix):
                    if replacement:
                        label.setText(replacement)
                    else:
                        label.hide()
                    break

    def _regroup_tools(self) -> None:
        titles = {slug: title for slug, title in TOOL_OPERATIONS}
        grouped = [slug for _name, slugs in TOOL_GROUPS for slug in slugs]
        if set(grouped) != _known_slugs():
            missing = _known_slugs() - set(grouped)
            extra = set(grouped) - _known_slugs()
            raise RuntimeError(f"工具分組和現有工具不一致：缺少 {missing}，多出 {extra}")
        self.tool_operation.blockSignals(True)
        self.tool_operation.clear()
        model = self.tool_operation.model()
        first_tool = -1
        for section, slugs in TOOL_GROUPS:
            self.tool_operation.addItem(section)
            header = model.item(self.tool_operation.count() - 1)
            if header is not None:
                header.setEnabled(False)
                header.setData(QColor("#71717a"), Qt.ForegroundRole)
            for slug in slugs:
                self.tool_operation.addItem(titles[slug], slug)
                if first_tool < 0:
                    first_tool = self.tool_operation.count() - 1
        self.tool_operation.setMaxVisibleItems(18)
        self.tool_operation.setCurrentIndex(first_tool)
        self.tool_operation.blockSignals(False)

    def _bind_tool_fields(self) -> None:
        form = self.tool_operation.parentWidget()
        layout = form.layout()
        self._tool_groups: dict[str, list[QWidget]] = {}
        self._pages_label: QLabel | None = None
        self._text_label: QLabel | None = None
        self._split_label: QLabel | None = None
        self._dpi_label: QLabel | None = None
        self._template_hint: QLabel | None = None
        self._tool_summary = QLabel("")
        self._tool_summary.setObjectName("muted")
        self._tool_summary.setWordWrap(True)
        combo_index = layout.indexOf(self.tool_operation)
        layout.insertWidget(combo_index + 1, self._tool_summary)

        def add(group: str, widget: QWidget) -> None:
            bucket = self._tool_groups.setdefault(group, [])
            if widget not in bucket:
                bucket.append(widget)

        def group_for(widget: QWidget) -> str | None:
            for attr, group in FIELD_ATTRS.items():
                if widget is getattr(self, attr, None):
                    return group
            if isinstance(widget, QLabel):
                text = widget.text()
                if text in LABEL_GROUPS:
                    return LABEL_GROUPS[text]
                if text.startswith("頁碼模板可用"):
                    return "text"
                if text.startswith("浮水印類似"):
                    return "watermark"
            return None

        def collect(child_layout) -> list[QWidget]:
            found: list[QWidget] = []
            for index in range(child_layout.count()):
                nested = child_layout.itemAt(index)
                if nested.widget() is not None:
                    found.append(nested.widget())
                elif nested.layout() is not None:
                    found.extend(collect(nested.layout()))
            return found

        for index in range(layout.count()):
            item = layout.itemAt(index)
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                group = group_for(widget)
                if group:
                    add(group, widget)
                if isinstance(widget, QLabel):
                    if widget.text() == "頁碼 / 範圍":
                        self._pages_label = widget
                    elif widget.text() == "文字 / 模板":
                        self._text_label = widget
                    elif widget.text() == "進階拆分方式":
                        self._split_label = widget
                    elif widget.text() == "圖片解析度 DPI":
                        self._dpi_label = widget
                    elif widget.text().startswith("頁碼模板可用"):
                        self._template_hint = widget
            elif child_layout is not None:
                widgets = collect(child_layout)
                group = next((group_for(child) for child in widgets if group_for(child)), None)
                if group:
                    for child in widgets:
                        add(group, child)

        self.tool_operation.currentIndexChanged.connect(self._refresh_tool_fields)
        self._refresh_tool_fields()

    def _refresh_tool_fields(self) -> None:
        operation = self.tool_operation.currentData()
        if not operation:
            return
        visible = set(TOOL_FIELDS.get(str(operation), {"password"}))
        if operation in BATCHABLE_OPERATIONS:
            visible.add("batch")
        if operation in PDF_OUTPUT_OPERATIONS:
            visible.add("out_pdf")
        if operation in FOLDER_REVEAL_OPERATIONS:
            visible.add("out_folder")
        for group, widgets in self._tool_groups.items():
            show = group in visible
            for widget in widgets:
                widget.setVisible(show)
        if "split" in visible:
            self.tool_split_mode_combo.setVisible(operation == "split_advanced")
        if self._template_hint is not None:
            self._template_hint.setVisible(operation == "add_page_numbers")
        self._tool_summary.setText(TOOL_BLURB.get(str(operation), ""))
        self._apply_tool_labels(str(operation))

    def _apply_tool_labels(self, operation: str) -> None:
        pages = {
            "extract": "要抽取的頁碼",
            "delete": "要刪除的頁碼",
            "rotate": "要旋轉的頁碼（留空＝全部）",
            "watermark": "套用頁碼（留空＝全部）",
            "pdf_to_images": "要轉成圖片的頁碼（留空＝全部）",
            "stamp_image": "蓋章頁碼",
            "text_stamp": "蓋章頁碼",
            "insert_pages": "來源檔要插入的頁碼（留空＝全部）",
            "replace_pages": "來源檔要用的頁碼（留空＝全部）",
            "ocr_text": "OCR 頁碼（留空＝全部）",
            "ocr_searchable_pdf": "OCR 頁碼（留空＝全部）",
            "scan_cleanup": "要整理的頁碼（留空＝全部）",
        }
        texts = {
            "watermark": "浮水印文字",
            "add_page_numbers": "頁碼模板",
            "text_stamp": "圖章文字",
            "search_markup": "搜尋關鍵字",
            "secure_redact": "要塗銷的關鍵字",
        }
        splits = {
            "split_advanced": ("拆分方式", "每檔頁數，或範圍如 1-3,4-6"),
            "insert_pages": ("插入到第幾頁之前", "例如 1 表示插在最前面"),
            "replace_pages": ("從第幾頁開始取代", "例如 1 表示從第一頁開始"),
        }
        dpi = {
            "pdf_to_images": "圖片解析度 DPI",
            "compress_advanced": "壓縮影像 DPI",
            "ocr_text": "OCR 解析度 DPI",
            "ocr_searchable_pdf": "OCR 解析度 DPI",
            "scan_cleanup": "OCR 解析度 DPI",
        }
        if self._pages_label is not None:
            self._pages_label.setText(pages.get(operation, "頁碼 / 範圍"))
        if self._text_label is not None:
            self._text_label.setText(texts.get(operation, "文字 / 模板"))
        if operation in splits and self._split_label is not None:
            label, placeholder = splits[operation]
            self._split_label.setText(label)
            self.tool_split_value_input.setPlaceholderText(placeholder)
        if self._dpi_label is not None:
            self._dpi_label.setText(dpi.get(operation, "圖片解析度 DPI"))
        sync_xy = getattr(self, "_sync_watermark_xy", None)
        if sync_xy is not None:
            sync_xy()


def apply_app_theme(app: QApplication) -> None:
    app.setStyle("Fusion")
    font = QFont()
    font.setFamilies(["Segoe UI", "Microsoft JhengHei UI", "Microsoft JhengHei"])
    font.setPointSize(10)
    app.setFont(font)
    palette = app.palette()
    palette.setColor(QPalette.Window, QColor("#f3f4f6"))
    palette.setColor(QPalette.WindowText, QColor("#18181b"))
    palette.setColor(QPalette.Base, QColor("#ffffff"))
    palette.setColor(QPalette.AlternateBase, QColor("#fafafa"))
    palette.setColor(QPalette.Text, QColor("#18181b"))
    palette.setColor(QPalette.Button, QColor("#ffffff"))
    palette.setColor(QPalette.ButtonText, QColor("#18181b"))
    palette.setColor(QPalette.Highlight, QColor("#0f766e"))
    palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    palette.setColor(QPalette.PlaceholderText, QColor("#a1a1aa"))
    app.setPalette(palette)


def main() -> int:
    app = QApplication(sys.argv)
    apply_app_theme(app)
    window = VictorPdfToolsModern()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
