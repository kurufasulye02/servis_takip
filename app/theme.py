# app/theme.py

COLORS = {
    "primary":       "#12385A",   # lacivert
    "primary_hover": "#1B4A72",
    "primary_dark":  "#0C2740",
    "accent":        "#00D2D3",   # turkuaz
    "accent_hover":  "#00E5E6",
    "accent_dark":   "#00A8A9",
    "bg":            "#F4F7FA",
    "surface":       "#FFFFFF",
    "border":        "#E2E8F0",
    "text":          "#1F2937",
    "muted":         "#6B7280",
    "success":       "#16A34A",
    "warning":       "#F59E0B",
    "danger":        "#DC2626",
    "danger_hover":  "#E53E3E",
    "orange":        "#ED8936",
    "orange_hover":  "#DD6B20",
    "gray":          "#F8FAFC",
    "gray_hover":    "#EDF2F7",
}

QSS = f"""
* {{
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    font-size: 14px;
    color: {COLORS['text']};
}}

QWidget#Root {{
    background-color: {COLORS['bg']};
}}

/* ---------- Sidebar ---------- */
QFrame#Sidebar {{
    background-color: {COLORS['primary']};
    border: none;
}}
QLabel#BrandTitle {{
    color: white;
    font-size: 18px;
    font-weight: 800;
    letter-spacing: 0.5px;
}}
QLabel#BrandSub {{
    color: {COLORS['muted']};
    font-size: 11px;
    font-weight: 500;
}}
QPushButton#NavButton {{
    background-color: transparent;
    color: #CBD5E0;
    text-align: left;
    padding: 12px 16px;
    border: none;
    border-left: 4px solid transparent;
    font-size: 14px;
    font-weight: 500;
}}
QPushButton#NavButton:hover {{
    background-color: {COLORS['primary_hover']};
    color: white;
}}
QPushButton#NavButton:checked {{
    background-color: {COLORS['primary_hover']};
    color: white;
    border-left: 4px solid {COLORS['accent']};
    font-weight: 600;
}}

QPushButton#NavGroup {{
    background-color: transparent;
    color: #CBD5E0;
    text-align: left;
    padding: 12px 16px;
    border: none;
    border-left: 4px solid transparent;
    font-size: 14px;
    font-weight: 500;
}}
QPushButton#NavGroup:hover {{
    background-color: {COLORS['primary_hover']};
    color: white;
}}
QPushButton#NavGroup[aktif="true"] {{
    color: white;
    font-weight: 600;
    border-left: 4px solid {COLORS['accent']};
}}
QWidget#NavSubBox {{
    background-color: {COLORS['primary_dark']};
}}
QPushButton#SubNavButton {{
    background-color: transparent;
    color: #A9B8C9;
    text-align: left;
    padding: 10px 16px 10px 40px;
    border: none;
    border-left: 4px solid transparent;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#SubNavButton:hover {{
    background-color: {COLORS['primary_hover']};
    color: white;
}}
QPushButton#SubNavButton:checked {{
    background-color: {COLORS['primary_hover']};
    color: white;
    border-left: 4px solid {COLORS['accent']};
    font-weight: 600;
}}

/* ---------- Header ---------- */
QWidget#Header {{
    background-color: {COLORS['surface']};
    border-bottom: 1px solid {COLORS['border']};
}}
QLabel#PageTitle {{
    font-size: 22px;
    font-weight: 800;
    color: {COLORS['primary']};
}}
QLabel#PageSub {{
    font-size: 12px;
    color: {COLORS['muted']};
}}
QLabel#HeaderInfo {{
    font-size: 13px;
    color: {COLORS['muted']};
    font-weight: 600;
}}

/* ---------- Kartlar ---------- */
QFrame#Card {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
}}
QLabel#CardTitle {{
    font-size: 11px;
    color: {COLORS['muted']};
    font-weight: 700;
    letter-spacing: 0.5px;
}}
QLabel#CardValue {{
    font-size: 28px;
    font-weight: 800;
    color: {COLORS['primary']};
}}
QLabel#CardHint {{
    font-size: 11px;
    color: {COLORS['muted']};
}}

/* ---------- Status bar ---------- */
QStatusBar {{
    background-color: {COLORS['surface']};
    border-top: 1px solid {COLORS['border']};
    color: {COLORS['muted']};
    font-size: 12px;
}}
"""

def btn_style(bg_color, hover_color, fg_color="white", font_weight="bold", border="none"):
    return f"""
        QPushButton {{
            background-color: {bg_color};
            color: {fg_color};
            font-weight: {font_weight};
            padding: 8px 15px;
            border-radius: 4px;
            border: {border};
        }}
        QPushButton:hover {{
            background-color: {hover_color};
        }}
        QPushButton:pressed {{
            background-color: {bg_color};
        }}
    """

BTN_PRIMARY = btn_style(COLORS['primary'], COLORS['primary_hover'])
BTN_ACCENT = btn_style(COLORS['accent'], COLORS['accent_dark'], COLORS['primary_dark'])
BTN_DANGER = btn_style(COLORS['danger'], COLORS['danger_hover'])
BTN_ORANGE = btn_style(COLORS['orange'], COLORS['orange_hover'])
BTN_GRAY = btn_style(COLORS['gray'], COLORS['gray_hover'], COLORS['text'], "normal", "1px solid #CBD5E0")