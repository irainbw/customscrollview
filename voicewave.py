import sys
import random
import ctypes
from ctypes.wintypes import MSG
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QScrollArea, QFrame, QSlider,
    QComboBox, QGridLayout, QSizePolicy, QGraphicsDropShadowEffect,
    QSpacerItem, QAbstractScrollArea
)
from PyQt5.QtCore import Qt, QSize, QTimer, QRectF, QPoint
from PyQt5.QtGui import (
    QColor, QPainter, QFont, QIcon, QPixmap, QPen, QBrush,
    QLinearGradient, QRadialGradient, QPainterPath, QFontDatabase,
    QMouseEvent, QPalette, QCursor
)


# ──────────────── Color Tokens ────────────────
BG_DARK = "#13131A"
BG_SIDEBAR = "#191922"
BG_CARD = "#1E1E2A"
BG_PANEL = "#1A1A26"
BG_INPUT = "#252535"
BG_TAG = "#2A2A3A"
BG_TITLE_BAR = "#18181F"
ACCENT_PURPLE = "#7C5CFC"
ACCENT_BLUE = "#5B8DEF"
ACCENT_GRADIENT_START = "#7C5CFC"
ACCENT_GRADIENT_END = "#5B8DEF"
TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#9999AA"
TEXT_MUTED = "#666677"
BORDER_COLOR = "#2A2A3A"
SLIDER_BG = "#2A2A3A"
GREEN_ACCENT = "#4CAF50"
RED_ACCENT = "#FF4465"
PINK_UPGRADE = "#FF4465"


# ──────────────── SVG Icon Helpers ────────────────
def create_icon_pixmap(icon_char, size=20, color=TEXT_SECONDARY):
    """Create a simple colored circle/icon placeholder."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(color))
    font = painter.font()
    font.setPixelSize(int(size * 0.7))
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(pixmap.rect(), Qt.AlignCenter, icon_char)
    painter.end()
    return pixmap


def draw_microphone_icon(painter, rect, color="#7C5CFC"):
    """Draw a microphone icon."""
    painter.setRenderHint(QPainter.Antialiasing)
    pen = QPen(QColor(color), 2)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)

    cx, cy = rect.center().x(), rect.center().y()
    w, h = rect.width(), rect.height()
    mic_w = w * 0.25
    mic_h = h * 0.35

    # Mic body
    mic_rect = QRectF(cx - mic_w, cy - mic_h, mic_w * 2, mic_h * 2)
    painter.drawRoundedRect(mic_rect, mic_w, mic_w)

    # Arc
    arc_rect = QRectF(cx - mic_w * 1.5, cy - mic_h * 0.5, mic_w * 3, mic_h * 2.5)
    painter.drawArc(arc_rect, 0, 180 * 16)

    # Stand
    painter.drawLine(int(cx), int(cy + mic_h * 1.2), int(cx), int(cy + mic_h * 1.6))
    painter.drawLine(int(cx - mic_w * 0.8), int(cy + mic_h * 1.6), int(cx + mic_w * 0.8), int(cy + mic_h * 1.6))


# ──────────────── Custom Widgets ────────────────

class SidebarButton(QPushButton):
    """Sidebar icon button."""

    def __init__(self, icon_text, is_active=False, parent=None):
        super().__init__(parent)
        self.icon_text = icon_text
        self.is_active = is_active
        self.setFixedSize(48, 48)
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setStyleSheet("background: transparent; border: none;")

    def set_active(self, active):
        self.is_active = active
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        if self.is_active:
            # Active indicator bar on left
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(ACCENT_PURPLE))
            painter.drawRoundedRect(0, 8, 3, 32, 1, 1)

            # Active background
            gradient = QLinearGradient(0, 0, 48, 0)
            gradient.setColorAt(0, QColor(ACCENT_PURPLE + "30"))
            gradient.setColorAt(1, QColor(ACCENT_PURPLE + "00"))
            painter.setBrush(gradient)
            painter.drawRoundedRect(4, 4, 40, 40, 8, 8)

        if self.underMouse() and not self.is_active:
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(255, 255, 255, 15))
            painter.drawRoundedRect(4, 4, 40, 40, 8, 8)

        color = ACCENT_PURPLE if self.is_active else TEXT_SECONDARY
        font = painter.font()
        font.setPixelSize(18)
        painter.setFont(font)
        painter.setPen(QColor(color))
        painter.drawText(self.rect(), Qt.AlignCenter, self.icon_text)
        painter.end()


class VoiceCard(QWidget):
    """Voice character card with avatar and name."""

    def __init__(self, name, subtitle, hue=200, parent=None):
        super().__init__(parent)
        self.name = name
        self.subtitle = subtitle
        self.hue = hue
        self.setFixedSize(110, 162)
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self._hover = False

    def enterEvent(self, event):
        self._hover = True
        self.update()

    def leaveEvent(self, event):
        self._hover = False
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Avatar circle
        avatar_size = 80
        avatar_x = (110 - avatar_size) // 2
        avatar_y = 8

        if self._hover:
            # Glow effect
            glow = QRadialGradient(55, avatar_y + avatar_size // 2, avatar_size)
            glow.setColorAt(0, QColor(self.hue, 100, 255, 40))
            glow.setColorAt(1, QColor(self.hue, 100, 255, 0))
            painter.setPen(Qt.NoPen)
            painter.setBrush(glow)
            painter.drawEllipse(avatar_x - 10, avatar_y - 10, avatar_size + 20, avatar_size + 20)

        # Avatar background
        gradient = QRadialGradient(55, avatar_y + avatar_size // 2, avatar_size // 2)
        gradient.setColorAt(0, QColor.fromHsl(self.hue % 360, 120, 80))
        gradient.setColorAt(1, QColor.fromHsl((self.hue + 40) % 360, 100, 50))
        painter.setPen(Qt.NoPen)
        painter.setBrush(gradient)
        painter.drawEllipse(avatar_x, avatar_y, avatar_size, avatar_size)

        # Inner avatar detail
        inner_size = 50
        inner_x = (110 - inner_size) // 2
        inner_y = avatar_y + (avatar_size - inner_size) // 2
        painter.setBrush(QColor.fromHsl((self.hue + 60) % 360, 80, 60, 180))
        painter.drawEllipse(inner_x, inner_y, inner_size, inner_size)

        # Name
        font = painter.font()
        font.setPixelSize(13)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(TEXT_PRIMARY))
        name_rect = QRectF(0, avatar_y + avatar_size + 12, 110, 20)
        painter.drawText(name_rect, Qt.AlignCenter, self.name)

        # Subtitle
        font.setPixelSize(11)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor(TEXT_SECONDARY))
        sub_rect = QRectF(0, avatar_y + avatar_size + 30, 110, 18)
        painter.drawText(sub_rect, Qt.AlignCenter, self.subtitle)

        painter.end()


class VirtualCardRow(QWidget):
    """Renders only visible voice cards via QPainter — supports thousands of items."""

    CARD_W = 110
    CARD_H = 162
    CARD_GAP = 36
    DRAW_PADDING = 24

    def __init__(self, voices, parent=None):
        super().__init__(parent)
        self._voices = voices  # [(name, subtitle, hue), ...]
        self._hover_idx = -1
        self.setMouseTracking(True)
        self.setCursor(QCursor(Qt.PointingHandCursor))
        step = self.CARD_W + self.CARD_GAP
        total_w = max(1, len(voices) * step - self.CARD_GAP) if voices else 1
        self.setFixedSize(total_w, self.CARD_H)

    def _idx_at_x(self, x):
        step = self.CARD_W + self.CARD_GAP
        idx = int(x // step)
        if 0 <= idx < len(self._voices) and (x - idx * step) <= self.CARD_W:
            return idx
        return -1

    def mouseMoveEvent(self, event):
        idx = self._idx_at_x(event.x())
        if idx != self._hover_idx:
            old = self._hover_idx
            self._hover_idx = idx
            step = self.CARD_W + self.CARD_GAP
            for i in (old, idx):
                if 0 <= i < len(self._voices):
                    self.update(i * step - 10, 0, self.CARD_W + 20, self.CARD_H)

    def leaveEvent(self, event):
        self._hover_idx = -1
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        clip = event.rect().adjusted(-self.DRAW_PADDING, 0, self.DRAW_PADDING, 0)
        painter.setClipRect(clip)
        step = self.CARD_W + self.CARD_GAP
        first = max(0, clip.left() // step - 1)
        last = min(len(self._voices) - 1, clip.right() // step + 1)
        for i in range(first, last + 1):
            self._draw_card(painter, i * step, 0, i)
        painter.end()

    def _draw_card(self, painter, x, y, idx):
        name, subtitle, hue = self._voices[idx]
        hover = (idx == self._hover_idx)
        avatar_size = 80
        ax = x + (self.CARD_W - avatar_size) // 2
        ay = y + 8
        cx = x + self.CARD_W // 2

        if hover:
            glow = QRadialGradient(cx, ay + avatar_size // 2, avatar_size)
            glow.setColorAt(0, QColor(hue % 256, 100, 255, 40))
            glow.setColorAt(1, QColor(hue % 256, 100, 255, 0))
            painter.setPen(Qt.NoPen)
            painter.setBrush(glow)
            painter.drawEllipse(ax - 10, ay - 10, avatar_size + 20, avatar_size + 20)

        grad = QRadialGradient(cx, ay + avatar_size // 2, avatar_size // 2)
        grad.setColorAt(0, QColor.fromHsl(hue % 360, 120, 80))
        grad.setColorAt(1, QColor.fromHsl((hue + 40) % 360, 100, 50))
        painter.setPen(Qt.NoPen)
        painter.setBrush(grad)
        painter.drawEllipse(ax, ay, avatar_size, avatar_size)

        inner = 50
        painter.setBrush(QColor.fromHsl((hue + 60) % 360, 80, 60, 180))
        painter.drawEllipse(
            x + (self.CARD_W - inner) // 2,
            ay + (avatar_size - inner) // 2,
            inner, inner,
        )

        font = painter.font()
        font.setPixelSize(13)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(TEXT_PRIMARY))
        painter.drawText(
            QRectF(x, ay + avatar_size + 12, self.CARD_W, 20),
            Qt.AlignCenter, name,
        )

        font.setPixelSize(11)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor(TEXT_SECONDARY))
        painter.drawText(
            QRectF(x, ay + avatar_size + 30, self.CARD_W, 18),
            Qt.AlignCenter, subtitle,
        )


class TagChip(QPushButton):
    """Tag filter chip button."""

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(28)
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {BG_TAG};
                color: {TEXT_SECONDARY};
                border: none;
                border-radius: 14px;
                padding: 4px 16px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: #353548;
                color: {TEXT_PRIMARY};
            }}
        """)


class NavTab(QPushButton):
    """Navigation tab button."""

    def __init__(self, icon_char, text, is_active=False, parent=None):
        super().__init__(parent)
        self.icon_char = icon_char
        self.tab_text = text
        self.is_active = is_active
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setFixedHeight(40)
        self._update_style()

    def set_active(self, active):
        self.is_active = active
        self._update_style()
        self.update()

    def _update_style(self):
        color = ACCENT_PURPLE if self.is_active else TEXT_SECONDARY
        bg = f"{ACCENT_PURPLE}18" if self.is_active else "transparent"
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {color};
                border: none;
                border-radius: 8px;
                padding: 6px 16px;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: {ACCENT_PURPLE}25;
            }}
        """)
        self.setText(f"{self.icon_char}  {self.tab_text}")


class AccentSlider(QWidget):
    """Custom styled slider with label and value."""

    def __init__(self, label, value=50, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.label = QLabel(label)
        self.label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 12px;")
        self.label.setFixedWidth(80)

        self.value_label = QLabel(f"{value}%")
        self.value_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 12px;")
        self.value_label.setFixedWidth(32)
        self.value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.setValue(value)
        self.slider.setStyleSheet(f"""
            QSlider::groove:horizontal {{
                background: {SLIDER_BG};
                height: 4px;
                border-radius: 2px;
            }}
            QSlider::handle:horizontal {{
                background: {TEXT_PRIMARY};
                width: 14px;
                height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }}
            QSlider::sub-page:horizontal {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {ACCENT_PURPLE}, stop:1 {ACCENT_BLUE});
                height: 4px;
                border-radius: 2px;
            }}
        """)
        self.slider.valueChanged.connect(lambda v: self.value_label.setText(f"{v}%"))

        layout.addWidget(self.label)
        layout.addWidget(self.slider, 1)
        layout.addWidget(self.value_label)


class BannerWidget(QWidget):
    """Hero banner with three promotional panels."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(140)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()

        total_w = w
        gap = 12
        side_w = int((total_w - gap * 2) * 0.26)
        center_w = total_w - side_w * 2 - gap * 2

        # Left panel
        self._draw_panel(painter, 0, 0, side_w, h, "#2D1B4E", "#1A0F30")
        # Decorative shapes for left panel
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(200, 100, 50, 100))
        painter.drawEllipse(int(side_w * 0.2), 20, 50, 70)
        painter.setBrush(QColor(100, 200, 150, 80))
        painter.drawEllipse(int(side_w * 0.5), 30, 40, 60)

        # Center panel
        cx = side_w + gap
        self._draw_panel(painter, cx, 0, center_w, h, "#1B2048", "#0F1530")

        # Center panel content - GORILLAZ text
        font = painter.font()
        font.setPixelSize(28)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(TEXT_PRIMARY))
        text_rect = QRectF(cx, 10, center_w, 40)
        painter.drawText(text_rect, Qt.AlignCenter, "GORILLAZ")

        font.setPixelSize(14)
        painter.setFont(font)
        text_rect2 = QRectF(cx, 50, center_w, 24)
        painter.drawText(text_rect2, Qt.AlignCenter, "GORILLAZ VOICE LIVE")

        # Drop In Fortnite button
        btn_w, btn_h = 130, 28
        btn_x = cx + (center_w - btn_w) // 2
        btn_y = 85
        gradient = QLinearGradient(btn_x, btn_y, btn_x + btn_w, btn_y)
        gradient.setColorAt(0, QColor("#4CAF50"))
        gradient.setColorAt(1, QColor("#2E7D32"))
        painter.setPen(Qt.NoPen)
        painter.setBrush(gradient)
        path = QPainterPath()
        path.addRoundedRect(QRectF(btn_x, btn_y, btn_w, btn_h), 4, 4)
        painter.drawPath(path)

        font.setPixelSize(11)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(TEXT_PRIMARY))
        painter.drawText(QRectF(btn_x, btn_y, btn_w, btn_h), Qt.AlignCenter, "Drop In Fortnite")

        # Decorative figures on center panel
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(100, 60, 180, 120))
        painter.drawEllipse(cx + 30, 30, 50, 80)
        painter.setBrush(QColor(60, 100, 200, 100))
        painter.drawEllipse(cx + center_w - 80, 25, 55, 85)

        # Right panel
        rx = cx + center_w + gap
        self._draw_panel(painter, rx, 0, side_w, h, "#2B1540", "#180D28")
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(180, 80, 200, 100))
        painter.drawEllipse(rx + 20, 15, 55, 80)
        painter.setBrush(QColor(60, 120, 200, 80))
        painter.drawEllipse(rx + int(side_w * 0.5), 25, 45, 65)

        painter.end()

    def _draw_panel(self, painter, x, y, w, h, color1, color2):
        gradient = QLinearGradient(x, y, x + w, y + h)
        gradient.setColorAt(0, QColor(color1))
        gradient.setColorAt(1, QColor(color2))
        painter.setPen(Qt.NoPen)
        painter.setBrush(gradient)
        path = QPainterPath()
        path.addRoundedRect(QRectF(x, y, w, h), 12, 12)
        painter.drawPath(path)


class VoiceSection(QWidget):
    """A section with title and horizontally scrollable VirtualCardRow."""

    def __init__(self, title, voices, show_timer=False, show_more=False, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Header row
        header = QHBoxLayout()
        header.setSpacing(12)

        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 15px; font-weight: bold;")
        header.addWidget(title_label)

        count_label = QLabel(f"({len(voices)})")
        count_label.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12px;")
        header.addWidget(count_label)

        if show_timer:
            timer_icon = QLabel("⏱")
            timer_icon.setStyleSheet(f"color: {GREEN_ACCENT}; font-size: 13px;")
            header.addWidget(timer_icon)

            timer_text = QLabel("New daily voices in 19:55:44")
            timer_text.setStyleSheet(f"color: {GREEN_ACCENT}; font-size: 12px;")
            header.addWidget(timer_text)

        header.addStretch()

        if show_more:
            more_btn = QPushButton("More  ›")
            more_btn.setCursor(QCursor(Qt.PointingHandCursor))
            more_btn.setStyleSheet(f"""
                QPushButton {{
                    color: {TEXT_SECONDARY};
                    background: transparent;
                    border: none;
                    font-size: 12px;
                }}
                QPushButton:hover {{
                    color: {TEXT_PRIMARY};
                }}
            """)
            header.addWidget(more_btn)

        layout.addLayout(header)

        # Horizontally scrollable virtual card row
        cards_scroll = QScrollArea()
        cards_scroll.setWidgetResizable(False)
        cards_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        cards_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        cards_scroll.setFixedHeight(172)
        cards_scroll.setStyleSheet(f"""
            QScrollArea {{ border: none; background: transparent; }}
            QScrollBar:horizontal {{
                background: transparent;
                height: 6px;
                margin: 0;
            }}
            QScrollBar::handle:horizontal {{
                background: {BG_TAG};
                border-radius: 3px;
                min-width: 30px;
            }}
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0;
            }}
        """)

        card_row = VirtualCardRow(voices)
        cards_scroll.setWidget(card_row)
        layout.addWidget(cards_scroll)


class VoiceView(QAbstractScrollArea):
    """Virtual-scroll container for 300,000+ voice sections.

    Extends QAbstractScrollArea so the scrollbar range is int-based
    (max ~2 billion), completely avoiding Qt's widget-height limit of
    ~16.7 M pixels.  Sections are children of the *viewport* and
    positioned relative to the current scroll offset.
    """

    _FIRST_NAMES = [
        "Savannah", "Jerome", "Robert", "Gladys", "Colleen", "Theresa",
        "Jacob", "Esther", "Wade", "Emma", "Liam", "Olivia", "Noah",
        "Ava", "Sophia", "Jackson", "Mia", "Lucas", "Harper", "Evelyn",
        "Alexander", "Abigail", "Daniel", "Emily", "Henry", "Ella",
        "Sebastian", "Scarlett", "Jack", "Grace", "Owen", "Chloe",
        "Lily", "Benjamin", "Aria", "James", "Riley", "Zoey", "Leo",
        "Nora", "Carter", "Hazel", "Isaac", "Aurora", "Luke", "Violet",
    ]

    _LAST_NAMES = [
        "Bell", "Fox", "Webb", "Jones", "Howard", "Warren", "Smith",
        "Johnson", "Williams", "Brown", "Davis", "Miller", "Wilson",
        "Moore", "Taylor", "Anderson", "Thomas", "Jackson", "White",
        "Harris", "Martin", "Garcia", "Lee", "Walker", "Hall", "Allen",
        "Young", "King", "Wright", "Lopez", "Hill", "Scott", "Green",
        "Adams", "Baker", "Nelson", "Carter", "Mitchell", "Roberts",
    ]

    _BASE_CATEGORIES = [
        "Daily Free", "VoiceWave Picks", "New Arrivals", "Female", "Male",
        "Anime", "Celebrity", "Funny", "Gaming", "Scary", "Cartoon",
        "Movie Stars", "Singers", "Politicians", "Trending", "Community Picks",
        "Classic", "Robotic", "Whispery", "Deep Voice", "Kids", "Elderly",
        "Fantasy", "Sci-Fi", "Horror", "Comedy", "Drama", "Action",
        "Romance", "Documentary", "News Anchor", "Radio DJ", "Narrator",
        "ASMR", "Sports", "Podcast", "Audio Book", "Voice Over", "Ambient",
        "Lo-Fi", "EDM", "Rock", "Jazz", "Classical", "Country", "R&B",
        "Hip-Hop", "Pop", "Metal", "Folk",
    ]

    SECTION_HEIGHT = 226
    PRELOAD_PX = 600
    RECYCLE_PX = 1500
    VOICES_PER_CAT = 12

    def __init__(self, section_titles=None, header_widget=None, parent=None):
        super().__init__(parent)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.viewport().setStyleSheet(f"background-color: {BG_DARK};")
        self.setStyleSheet(f"""
            QAbstractScrollArea {{ border: none; background-color: {BG_DARK}; }}
            QScrollBar:vertical {{
                background: transparent; width: 8px; margin: 0;
            }}
            QScrollBar::handle:vertical {{
                background: {BG_TAG}; border-radius: 4px; min-height: 40px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
        """)

        # Optional header widget that scrolls with content
        self._header = header_widget
        self._header_h = 0
        if header_widget:
            header_widget.setParent(self.viewport())
            header_widget.adjustSize()
            self._header_h = header_widget.sizeHint().height()
            header_widget.show()

        if section_titles is None:
            section_titles = self._generate_category_names()

        self._titles = section_titles
        self._active = {}
        self._scroll_scale = 1.0
        self._update_scrollbar()
        QTimer.singleShot(0, self._update_visible)

    # ---- scrollbar management --------------------------------------------

    _INT32_MAX = 2_147_483_647

    def _update_scrollbar(self):
        total = self._header_h + len(self._titles) * self.SECTION_HEIGHT
        vp_h = max(1, self.viewport().height())
        max_scroll = max(0, total - vp_h)
        if max_scroll > self._INT32_MAX:
            self._scroll_scale = max_scroll / self._INT32_MAX
            sb_max = self._INT32_MAX
        else:
            self._scroll_scale = 1.0
            sb_max = max_scroll
        self.verticalScrollBar().setRange(0, sb_max)
        step = max(1, int(self.SECTION_HEIGHT // 4 / self._scroll_scale))
        self.verticalScrollBar().setSingleStep(step)
        self.verticalScrollBar().setPageStep(max(1, int(vp_h / self._scroll_scale)))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._header:
            self._header.setFixedWidth(self.viewport().width())
        self._update_scrollbar()
        self._update_visible()

    def scrollContentsBy(self, dx, dy):
        # Do NOT call super — we position children manually
        self._update_visible()

    # ---- lightweight category name generation ----------------------------

    @classmethod
    def _generate_category_names(cls, count=10000000):
        """Generate *count* unique category names — O(count)."""
        base_cats = cls._BASE_CATEGORIES
        nb = len(base_cats)
        if count <= nb:
            return base_cats[:count]
        cats = [None] * count
        for i in range(nb):
            cats[i] = base_cats[i]
        for i in range(count - nb):
            cats[nb + i] = f"{base_cats[i % nb]} #{i + 1}"
        return cats

    # ---- lazy voice data generation per section --------------------------

    def _generate_voices(self, idx):
        """Deterministically generate voices for section *idx* on demand."""
        rng = random.Random(idx * 7919)
        voices = []
        for _ in range(self.VOICES_PER_CAT):
            first = rng.choice(self._FIRST_NAMES)
            last = rng.choice(self._LAST_NAMES)
            sub_first = rng.choice(self._FIRST_NAMES)
            sub_last = rng.choice(self._LAST_NAMES)
            hue = rng.randint(0, 359)
            voices.append((f"{first} {last[0]}.", f"{sub_last} {sub_first}", hue))
        return voices

    # ---- virtual scroll --------------------------------------------------

    def _update_visible(self):
        """Materialise / reposition / recycle sections for current scroll."""
        scroll_y = int(self.verticalScrollBar().value() * self._scroll_scale)
        vp_h = self.viewport().height()
        vp_w = self.viewport().width()

        # Clamp helper — Qt setGeometry uses C int (32-bit)
        _CLAMP_LO = -2_000_000_000
        _CLAMP_HI = 2_000_000_000

        # Position the header widget (scrolls with content)
        if self._header:
            hy = -scroll_y
            if hy < _CLAMP_LO:
                self._header.setVisible(False)
            else:
                self._header.setGeometry(0, hy, vp_w, self._header_h)
                self._header.setVisible(True)

        offset = self._header_h  # sections start after header
        n = len(self._titles)
        if n == 0 or vp_h <= 0:
            return

        first = max(0, (scroll_y - offset - self.PRELOAD_PX) // self.SECTION_HEIGHT)
        last = min(n - 1, (scroll_y - offset + vp_h + self.PRELOAD_PX) // self.SECTION_HEIGHT)

        for idx in range(first, last + 1):
            if idx not in self._active:
                self._materialize(idx)

        # Reposition all active sections relative to viewport
        for idx, section in self._active.items():
            y = offset + idx * self.SECTION_HEIGHT - scroll_y
            y = max(_CLAMP_LO, min(_CLAMP_HI, y))
            section.setGeometry(0, y, vp_w, self.SECTION_HEIGHT)

        # Recycle far-away sections
        rfirst = max(0, (scroll_y - offset - self.RECYCLE_PX) // self.SECTION_HEIGHT)
        rlast = min(n - 1, (scroll_y - offset + vp_h + self.RECYCLE_PX) // self.SECTION_HEIGHT)
        for idx in list(self._active):
            if idx < rfirst or idx > rlast:
                self._active[idx].deleteLater()
                del self._active[idx]

    def _materialize(self, idx):
        """Create a VoiceSection and parent it to the viewport."""
        voices = self._generate_voices(idx)
        section = VoiceSection(
            self._titles[idx],
            voices,
            show_timer=(idx == 0),
            show_more=(idx > 0),
            parent=self.viewport(),
        )
        section.show()
        self._active[idx] = section


class RightPanel(QWidget):
    """Right side voice control panel."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(300)
        self.setStyleSheet(f"background-color: {BG_PANEL};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        # Avatar circle with microphone icon
        avatar_container = QWidget()
        avatar_container.setFixedSize(138, 138)
        avatar_layout = QVBoxLayout(avatar_container)
        avatar_layout.setContentsMargins(0, 0, 0, 0)

        self.avatar = AvatarWidget()
        self.avatar.setFixedSize(138, 138)
        avatar_layout.addWidget(self.avatar)

        avatar_h = QHBoxLayout()
        avatar_h.addStretch()
        avatar_h.addWidget(avatar_container)
        avatar_h.addStretch()
        layout.addLayout(avatar_h)

        layout.addSpacing(8)

        # Name
        name_label = QLabel("Turner")
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 18px; font-weight: bold;")
        layout.addWidget(name_label)

        # By author
        by_layout = QHBoxLayout()
        by_layout.setAlignment(Qt.AlignCenter)
        by_label = QLabel("By")
        by_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 12px;")
        author_label = QLabel("  Fülöp Kata")
        author_label.setStyleSheet(f"color: {ACCENT_PURPLE}; font-size: 12px;")
        by_layout.addWidget(by_label)
        by_layout.addWidget(author_label)
        layout.addLayout(by_layout)

        layout.addSpacing(4)

        # Description
        desc = QLabel("Yo Reddit! What's a small thing that anyone can do at nearly anytime to improve their mood and make")
        desc.setWordWrap(True)
        desc.setAlignment(Qt.AlignCenter)
        desc.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 11px; line-height: 16px;")
        layout.addWidget(desc)

        layout.addSpacing(8)

        # Add keybind button
        keybind_btn = QPushButton("⌨  Add keybind")
        keybind_btn.setCursor(QCursor(Qt.PointingHandCursor))
        keybind_btn.setFixedHeight(36)
        keybind_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BG_TAG};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER_COLOR};
                border-radius: 8px;
                font-size: 13px;
                padding: 0 24px;
            }}
            QPushButton:hover {{
                border-color: {ACCENT_PURPLE};
                background-color: #303045;
            }}
        """)
        btn_h = QHBoxLayout()
        btn_h.addStretch()
        btn_h.addWidget(keybind_btn)
        btn_h.addStretch()
        layout.addLayout(btn_h)

        layout.addSpacing(12)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color: {BORDER_COLOR};")
        layout.addWidget(sep)

        layout.addSpacing(8)

        # Sliders
        layout.addWidget(AccentSlider("Volume", 50))
        layout.addSpacing(8)

        # Pitch with info icon
        pitch_widget = AccentSlider("Pitch  ⓘ", 50)
        layout.addWidget(pitch_widget)
        layout.addSpacing(8)

        layout.addWidget(AccentSlider("Timbre", 50))

        layout.addSpacing(16)

        # Add sound effects
        effects_label = QLabel("Add sound effects")
        effects_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 12px;")
        layout.addWidget(effects_label)

        effects_combo = QComboBox()
        effects_combo.addItems(["None", "Echo", "Reverb", "Chorus"])
        effects_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {BG_INPUT};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER_COLOR};
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 24px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {BG_CARD};
                color: {TEXT_PRIMARY};
                selection-background-color: {ACCENT_PURPLE};
                border: 1px solid {BORDER_COLOR};
            }}
        """)
        layout.addWidget(effects_combo)

        layout.addSpacing(8)

        layout.addWidget(AccentSlider("Sound volume", 50))

        layout.addStretch()


class AvatarWidget(QWidget):
    """Large microphone avatar for the right panel."""

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        size = min(self.width(), self.height())
        x = (self.width() - size) // 2
        y = (self.height() - size) // 2

        # Outer ring
        gradient = QLinearGradient(x, y, x + size, y + size)
        gradient.setColorAt(0, QColor("#3A3A5C"))
        gradient.setColorAt(1, QColor("#252540"))
        painter.setPen(QPen(QColor("#3A3A5C"), 2))
        painter.setBrush(gradient)
        painter.drawEllipse(x, y, size, size)

        # Inner dark circle
        inner_margin = 8
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#1A1A2A"))
        painter.drawEllipse(x + inner_margin, y + inner_margin, size - inner_margin * 2, size - inner_margin * 2)

        # Microphone icon
        mic_rect = QRectF(x + size * 0.25, y + size * 0.2, size * 0.5, size * 0.6)
        draw_microphone_icon(painter, mic_rect, ACCENT_BLUE)

        painter.end()


class BottomControlBar(QWidget):
    """Bottom audio control bar with play/pause and icons."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(56)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(16)

        # Control icons
        icons = ["🔊", "🎤", "⭐", "🔈"]
        for icon in icons:
            btn = QPushButton(icon)
            btn.setFixedSize(36, 36)
            btn.setCursor(QCursor(Qt.PointingHandCursor))
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {BG_TAG};
                    border: none;
                    border-radius: 18px;
                    font-size: 16px;
                }}
                QPushButton:hover {{
                    background-color: #353548;
                }}
            """)
            layout.addWidget(btn)

        layout.addStretch()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Gradient overlay from transparent to dark at bottom
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor(19, 19, 26, 0))
        gradient.setColorAt(0.3, QColor(19, 19, 26, 180))
        gradient.setColorAt(1, QColor(19, 19, 26, 240))
        painter.setPen(Qt.NoPen)
        painter.setBrush(gradient)
        painter.drawRect(self.rect())
        painter.end()

        super().paintEvent(event)


class TitleBar(QWidget):
    """Custom title bar with logo, search, and window controls."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.setFixedHeight(48)
        self._drag_pos = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 8, 8)
        layout.setSpacing(12)

        # Logo
        logo_label = QLabel("🎙")
        logo_label.setFixedSize(32, 32)
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setStyleSheet("font-size: 20px;")
        layout.addWidget(logo_label)

        # App name
        app_name = QLabel("VoiceWave")
        app_name.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 15px; font-weight: bold;")
        layout.addWidget(app_name)

        layout.addSpacing(24)

        # Search bar
        search_container = QWidget()
        search_container.setFixedSize(424, 32)
        search_container.setStyleSheet(f"""
            background-color: {BG_INPUT};
            border-radius: 16px;
        """)
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(12, 0, 12, 0)
        search_layout.setSpacing(8)

        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("font-size: 13px; background: transparent;")
        search_layout.addWidget(search_icon)

        search_input = QLineEdit()
        search_input.setPlaceholderText("Search name or tags")
        search_input.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                border: none;
                color: {TEXT_SECONDARY};
                font-size: 13px;
            }}
        """)
        search_layout.addWidget(search_input)

        layout.addWidget(search_container)

        layout.addStretch()

        # Upgrade button
        upgrade_btn = QPushButton("❤  Upgrade")
        upgrade_btn.setCursor(QCursor(Qt.PointingHandCursor))
        upgrade_btn.setFixedHeight(30)
        upgrade_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {PINK_UPGRADE};
                color: {TEXT_PRIMARY};
                border: none;
                border-radius: 15px;
                padding: 0 16px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #FF5577;
            }}
        """)
        layout.addWidget(upgrade_btn)

        layout.addSpacing(8)

        # User icon
        user_btn = QPushButton("👤")
        user_btn.setFixedSize(30, 30)
        user_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BG_TAG};
                border: none;
                border-radius: 15px;
                font-size: 14px;
            }}
            QPushButton:hover {{ background-color: #353548; }}
        """)
        layout.addWidget(user_btn)

        # Feedback icon
        feedback_btn = QPushButton("📝")
        feedback_btn.setFixedSize(30, 30)
        feedback_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                font-size: 14px;
            }}
            QPushButton:hover {{ background-color: #353548; border-radius: 15px; }}
        """)
        layout.addWidget(feedback_btn)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setFixedSize(1, 24)
        sep.setStyleSheet(f"color: {BORDER_COLOR};")
        layout.addWidget(sep)

        # Window control buttons
        for symbol, action, hover_color in [
            ("☰", None, "#353548"),
            ("─", "minimize", "#353548"),
            ("□", "maximize", "#353548"),
            ("✕", "close", RED_ACCENT),
        ]:
            btn = QPushButton(symbol)
            btn.setFixedSize(30, 30)
            btn.setCursor(QCursor(Qt.PointingHandCursor))
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {TEXT_SECONDARY};
                    border: none;
                    border-radius: 4px;
                    font-size: 13px;
                }}
                QPushButton:hover {{
                    background-color: {hover_color};
                    color: {TEXT_PRIMARY};
                }}
            """)
            if action == "minimize":
                btn.clicked.connect(self._minimize)
            elif action == "maximize":
                btn.clicked.connect(self._maximize)
            elif action == "close":
                btn.clicked.connect(self._close)
            layout.addWidget(btn)

    def _minimize(self):
        if self.parent_window:
            self.parent_window.showMinimized()

    def _maximize(self):
        if self.parent_window:
            if self.parent_window.isMaximized():
                self.parent_window.showNormal()
            else:
                self.parent_window.showMaximized()

    def _close(self):
        if self.parent_window:
            self.parent_window.close()

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.parent_window.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._drag_pos is not None and event.buttons() == Qt.LeftButton:
            self.parent_window.move(event.globalPos() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._drag_pos = None

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        self._maximize()


class Sidebar(QWidget):
    """Left sidebar with icon buttons."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(64)
        self.setStyleSheet(f"background-color: {BG_SIDEBAR};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 24, 8, 24)
        layout.setSpacing(12)

        # Top icon buttons
        top_icons = [("🎙", True), ("🎵", False), ("📢", False)]
        self.buttons = []

        for icon, active in top_icons:
            btn = SidebarButton(icon, active)
            btn.clicked.connect(lambda checked, b=btn: self._on_click(b))
            self.buttons.append(btn)
            layout.addWidget(btn)

        layout.addSpacing(40)

        # Middle icons
        mid_icons = ["👥", "🎭", "🎪", "🎨", "📻", "⚙"]
        for icon in mid_icons:
            btn = SidebarButton(icon)
            btn.clicked.connect(lambda checked, b=btn: self._on_click(b))
            self.buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: {BORDER_COLOR};")
        layout.addWidget(sep)

        layout.addSpacing(4)

        # Bottom icons
        bottom_icons = ["📋", "📎"]
        for icon in bottom_icons:
            btn = SidebarButton(icon)
            btn.clicked.connect(lambda checked, b=btn: self._on_click(b))
            self.buttons.append(btn)
            layout.addWidget(btn)

    def _on_click(self, clicked_btn):
        for btn in self.buttons:
            btn.set_active(btn == clicked_btn)


class MainContent(QWidget):
    """Main content area — everything scrolls together in one VoiceView."""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ---- Build header widget (banner + tabs + tags) ----
        header = QWidget()
        header.setStyleSheet(f"background-color: {BG_DARK};")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(24, 16, 24, 8)
        header_layout.setSpacing(12)

        # Banner
        banner = BannerWidget()
        header_layout.addWidget(banner)

        # Navigation tabs
        tabs_layout = QHBoxLayout()
        tabs_layout.setSpacing(8)
        tabs_layout.setContentsMargins(0, 8, 0, 0)

        tab_data = [
            ("🌟", "Featured", True),
            ("🔲", "All Voices", False),
            ("❤", "Favorites", False),
            ("⚙", "Customization", False),
        ]
        self.tabs = []
        for icon, text, active in tab_data:
            tab = NavTab(icon, text, active)
            tab.clicked.connect(lambda checked, t=tab: self._on_tab_click(t))
            self.tabs.append(tab)
            tabs_layout.addWidget(tab)

        tabs_layout.addStretch()
        header_layout.addLayout(tabs_layout)

        # Tag chips
        tags_layout = QHBoxLayout()
        tags_layout.setSpacing(8)
        tags_layout.setContentsMargins(0, 4, 0, 4)

        tags = ["Male", "Wu Kong", "Prank", "Limited time", "Female",
                "Varolantt", "Floyd Miles", "Albert", "Jerome", "Darlene R."]
        for tag in tags:
            chip = TagChip(tag)
            tags_layout.addWidget(chip)
        tags_layout.addStretch()
        header_layout.addLayout(tags_layout)

        # ---- VoiceView with header inside the scroll ----
        self.voice_view = VoiceView(header_widget=header)
        layout.addWidget(self.voice_view, 1)

    def _on_tab_click(self, clicked_tab):
        for tab in self.tabs:
            tab.set_active(tab == clicked_tab)


class VoiceWaveApp(QMainWindow):
    """Main VoiceWave application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("VoiceWave")
        self.setMinimumSize(1200, 700)
        self.resize(1422, 800)

        # Frameless window
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self._resize_border = 8
        self._title_bar_height = 48

        # Central widget
        central = QWidget()
        central.setStyleSheet(f"background-color: {BG_DARK};")
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Title bar
        title_bar = TitleBar(self)
        title_bar.setStyleSheet(f"background-color: {BG_TITLE_BAR};")
        main_layout.addWidget(title_bar)

        # Body (sidebar + content + right panel)
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        # Sidebar
        sidebar = Sidebar()
        body.addWidget(sidebar)

        # Main content
        content = MainContent()
        body.addWidget(content, 1)

        # Right panel
        right_panel = RightPanel()
        body.addWidget(right_panel)

        main_layout.addLayout(body, 1)

    def nativeEvent(self, eventType, message):
        # Windows frameless window: enable edge/corner resize and title-bar drag
        if sys.platform != "win32":
            return super().nativeEvent(eventType, message)

        WM_NCHITTEST = 0x0084
        HTLEFT = 10
        HTRIGHT = 11
        HTTOP = 12
        HTTOPLEFT = 13
        HTTOPRIGHT = 14
        HTBOTTOM = 15
        HTBOTTOMLEFT = 16
        HTBOTTOMRIGHT = 17
        HTCAPTION = 2
        HTCLIENT = 1

        msg = MSG.from_address(int(message))
        if msg.message != WM_NCHITTEST:
            return super().nativeEvent(eventType, message)

        if self.isMaximized():
            return True, HTCLIENT

        # Decode signed screen coordinates from lParam
        x = ctypes.c_short(msg.lParam & 0xFFFF).value
        y = ctypes.c_short((msg.lParam >> 16) & 0xFFFF).value
        pos = self.mapFromGlobal(QPoint(x, y))

        w = self.width()
        h = self.height()
        b = self._resize_border

        left = pos.x() <= b
        right = pos.x() >= w - b
        top = pos.y() <= b
        bottom = pos.y() >= h - b

        if top and left:
            return True, HTTOPLEFT
        if top and right:
            return True, HTTOPRIGHT
        if bottom and left:
            return True, HTBOTTOMLEFT
        if bottom and right:
            return True, HTBOTTOMRIGHT
        if left:
            return True, HTLEFT
        if right:
            return True, HTRIGHT
        if top:
            return True, HTTOP
        if bottom:
            return True, HTBOTTOM

        # Allow Aero Snap / system drag behavior in title bar area
        if 0 <= pos.y() <= self._title_bar_height:
            return True, HTCAPTION

        return True, HTCLIENT


def main():
    app = QApplication(sys.argv)

    # Set application-wide dark palette
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(BG_DARK))
    palette.setColor(QPalette.WindowText, QColor(TEXT_PRIMARY))
    palette.setColor(QPalette.Base, QColor(BG_INPUT))
    palette.setColor(QPalette.AlternateBase, QColor(BG_CARD))
    palette.setColor(QPalette.Text, QColor(TEXT_PRIMARY))
    palette.setColor(QPalette.Button, QColor(BG_TAG))
    palette.setColor(QPalette.ButtonText, QColor(TEXT_PRIMARY))
    palette.setColor(QPalette.Highlight, QColor(ACCENT_PURPLE))
    palette.setColor(QPalette.HighlightedText, QColor(TEXT_PRIMARY))
    app.setPalette(palette)

    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = VoiceWaveApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
