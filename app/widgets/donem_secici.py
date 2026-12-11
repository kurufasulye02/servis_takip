# app/widgets/donem_secici.py
# Modern ay/yıl seçici ve isteğe bağlı tarih aralığı seçici.
# Başka sayfalarda da (Öğrenci Yoklama vb.) aynen kullanılabilir.

import datetime
from PySide6.QtWidgets import (
    QFrame, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout, QToolButton, QPushButton,
    QLabel, QMenu, QWidgetAction, QDateEdit, QButtonGroup
)
from PySide6.QtCore import Qt, Signal, QDate, QLocale
from app.theme import COLORS

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
         "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
AY_KISA = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
TR = QLocale(QLocale.Turkish, QLocale.Turkey)

_P, _A = COLORS["primary"], COLORS["accent"]

SECICI_QSS = f"""
QFrame#DonemKutu {{ background: white; border: 1px solid #CBD5E0; border-radius: 19px; }}
QFrame#DonemKutu QToolButton {{ border: none; background: transparent; color: {_P};
    font-size: 16px; font-weight: 700; padding: 5px 10px; border-radius: 15px; }}
QFrame#DonemKutu QToolButton:hover {{ background: #EDF2F7; }}
QFrame#DonemKutu QToolButton#AyEtiket {{ font-size: 14px; min-width: 132px; }}
QFrame#DonemKutu QToolButton::menu-indicator {{ image: none; width: 0; }}
"""

POPUP_QSS = f"""
QWidget#AyPopup {{ background: white; }}
QWidget#AyPopup QLabel {{ font-size: 15px; font-weight: 800; color: {_P}; }}
QWidget#AyPopup QToolButton {{ border: none; font-size: 18px; font-weight: 700; color: {_P};
    padding: 2px 10px; border-radius: 12px; }}
QWidget#AyPopup QToolButton:hover {{ background: #EDF2F7; }}
QWidget#AyPopup QPushButton {{ border: 1px solid #E2E8F0; border-radius: 8px; padding: 8px 0;
    min-width: 58px; background: #F8FAFC; color: #1F2937; font-weight: 600; }}
QWidget#AyPopup QPushButton:hover {{ background: #E6FAFA; border-color: {_A}; }}
QWidget#AyPopup QPushButton:checked {{ background: {_P}; color: white; border-color: {_P}; }}
"""

ARALIK_QSS = f"""
QPushButton#AralikButon {{ background: white; border: 1px solid #CBD5E0; border-radius: 17px;
    padding: 7px 14px; color: #4A5568; font-weight: 600; }}
QPushButton#AralikButon:hover {{ border-color: {_A}; }}
QPushButton#AralikButon:checked {{ background: #E6FAFA; border-color: {_A}; color: {COLORS['primary_dark']}; }}
QDateEdit {{ background: white; border: 1px solid #CBD5E0; border-radius: 8px; padding: 6px 8px;
    min-width: 108px; font-weight: 600; color: {_P}; }}
QDateEdit:focus {{ border-color: {_A}; }}
QDateEdit::drop-down {{ border: none; width: 22px; }}
QLabel#DonemBilgi {{ color: {COLORS['muted']}; font-size: 12px; }}
QCalendarWidget QToolButton {{ color: {_P}; font-weight: 700; font-size: 14px; }}
QCalendarWidget QWidget#qt_calendar_navigationbar {{ background: #F8FAFC; }}
QCalendarWidget QAbstractItemView:enabled {{ selection-background-color: {_P}; selection-color: white; }}
"""


class AyYilSecici(QFrame):
    """[‹]  📅 Aralık 2026 ▾  [›]  — ortadaki etikete tıklanınca ay ızgarası açılır."""
    degisti = Signal(int, int)   # ay, yil

    def __init__(self, ay=None, yil=None, parent=None):
        super().__init__(parent)
        bugun = QDate.currentDate()
        self._ay, self._yil = ay or bugun.month(), yil or bugun.year()
        self._popup_yil = self._yil

        self.setObjectName("DonemKutu")
        self.setStyleSheet(SECICI_QSS)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(3, 2, 3, 2)
        lay.setSpacing(0)

        self.btn_geri = QToolButton(text="‹")
        self.btn_geri.setToolTip("Önceki ay")
        self.btn_geri.clicked.connect(lambda: self._kaydir(-1))
        self.btn_ileri = QToolButton(text="›")
        self.btn_ileri.setToolTip("Sonraki ay")
        self.btn_ileri.clicked.connect(lambda: self._kaydir(1))

        self.btn_ay = QToolButton()
        self.btn_ay.setObjectName("AyEtiket")
        self.btn_ay.setPopupMode(QToolButton.InstantPopup)
        self.btn_ay.setCursor(Qt.PointingHandCursor)
        self.menu = QMenu(self)
        self.menu.setStyleSheet("QMenu { background: white; border: 1px solid #CBD5E0; border-radius: 10px; padding: 6px; }")
        eylem = QWidgetAction(self.menu)
        eylem.setDefaultWidget(self._popup_olustur())
        self.menu.addAction(eylem)
        self.menu.aboutToShow.connect(self._popup_hazirla)
        self.btn_ay.setMenu(self.menu)

        for b in (self.btn_geri, self.btn_ay, self.btn_ileri):
            b.setCursor(Qt.PointingHandCursor)
            lay.addWidget(b)
        self._etiket_guncelle()

    # --- dışarıya açık ---
    def ay(self):
        return self._ay

    def yil(self):
        return self._yil

    def ay_adi(self):
        return AYLAR[self._ay - 1]

    def ayarla(self, ay, yil, sinyal=True):
        if (ay, yil) == (self._ay, self._yil):
            return
        self._ay, self._yil = ay, yil
        self._etiket_guncelle()
        if sinyal:
            self.degisti.emit(ay, yil)

    # --- iç ---
    def _kaydir(self, adim):
        toplam = self._yil * 12 + (self._ay - 1) + adim
        self.ayarla(toplam % 12 + 1, toplam // 12)

    def _etiket_guncelle(self):
        self.btn_ay.setText(f"📅  {AYLAR[self._ay - 1]} {self._yil}  ▾")

    def _popup_olustur(self):
        w = QWidget()
        w.setObjectName("AyPopup")
        w.setStyleSheet(POPUP_QSS)
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 6, 8, 8)
        v.setSpacing(8)

        ust = QHBoxLayout()
        geri = QToolButton(text="‹")
        geri.clicked.connect(lambda: self._popup_yil_degistir(-1))
        ileri = QToolButton(text="›")
        ileri.clicked.connect(lambda: self._popup_yil_degistir(1))
        self.lbl_popup_yil = QLabel()
        self.lbl_popup_yil.setAlignment(Qt.AlignCenter)
        ust.addWidget(geri)
        ust.addWidget(self.lbl_popup_yil, 1)
        ust.addWidget(ileri)
        v.addLayout(ust)

        izgara = QGridLayout()
        izgara.setSpacing(6)
        self.ay_grubu = QButtonGroup(w)
        self.ay_grubu.setExclusive(True)
        for i, ad in enumerate(AY_KISA):
            b = QPushButton(ad)
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, a=i + 1: self._popup_ay_secildi(a))
            self.ay_grubu.addButton(b, i + 1)
            izgara.addWidget(b, i // 3, i % 3)
        v.addLayout(izgara)
        return w

    def _popup_hazirla(self):
        self._popup_yil = self._yil
        self._popup_yenile()

    def _popup_yil_degistir(self, adim):
        self._popup_yil += adim
        self._popup_yenile()

    def _popup_yenile(self):
        self.lbl_popup_yil.setText(str(self._popup_yil))
        secili = self._ay if self._popup_yil == self._yil else None
        self.ay_grubu.setExclusive(False)
        for b in self.ay_grubu.buttons():
            b.setChecked(self.ay_grubu.id(b) == secili)
        self.ay_grubu.setExclusive(True)

    def _popup_ay_secildi(self, ay):
        self.menu.close()
        self.ayarla(ay, self._popup_yil)


class TarihAraligi(QWidget):
    """'📅 Tarih aralığı' düğmesi açıkken başlangıç–bitiş tarihi seçilir; kapalıyken tüm ay kullanılır."""
    degisti = Signal()
    EN_FAZLA_GUN = 31

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(ARALIK_QSS)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self.btn = QPushButton("🗓️  Tarih aralığı")
        self.btn.setObjectName("AralikButon")
        self.btn.setCheckable(True)
        self.btn.setCursor(Qt.PointingHandCursor)
        self.btn.setToolTip("Kapalıyken seçili ayın tamamı kullanılır")
        self.btn.toggled.connect(self._acik_kapali)
        lay.addWidget(self.btn)

        self.bas = self._tarih_kutusu()
        self.tire = QLabel("–")
        self.bit = self._tarih_kutusu()
        for w in (self.bas, self.tire, self.bit):
            lay.addWidget(w)
        self.bas.dateChanged.connect(self._bas_degisti)
        self.bit.dateChanged.connect(lambda _: self.degisti.emit())

        self.lbl_bilgi = QLabel()
        self.lbl_bilgi.setObjectName("DonemBilgi")
        lay.addWidget(self.lbl_bilgi)
        self._acik_kapali(False)

    def _tarih_kutusu(self):
        d = QDateEdit()
        d.setCalendarPopup(True)
        d.setDisplayFormat("dd.MM.yyyy")
        d.setLocale(TR)
        d.calendarWidget().setLocale(TR)
        d.calendarWidget().setFirstDayOfWeek(Qt.Monday)
        d.calendarWidget().setGridVisible(True)
        return d

    # --- dışarıya açık ---
    def ay_ayarla(self, ay, yil):
        """Seçili ay değişince tarihleri o ayın ilk ve son gününe çeker."""
        ilk = QDate(yil, ay, 1)
        for d in (self.bas, self.bit):
            d.blockSignals(True)
        self.bit.setDateRange(QDate(1900, 1, 1), QDate(2100, 1, 1))
        self.bas.setDate(ilk)
        self.bit.setDate(ilk.addDays(ilk.daysInMonth() - 1))
        self._sinirla()
        for d in (self.bas, self.bit):
            d.blockSignals(False)
        self._bilgi_guncelle()

    def aralik(self):
        """(başlangıç, bitiş) datetime.date ikilisi; düğme kapalıysa None."""
        if not self.btn.isChecked():
            return None
        return self.bas.date().toPython(), self.bit.date().toPython()

    # --- iç ---
    def _acik_kapali(self, acik):
        for w in (self.bas, self.tire, self.bit):
            w.setVisible(acik)
        self._bilgi_guncelle()
        self.degisti.emit()

    def _sinirla(self):
        # Bitiş, başlangıçtan önce olamaz ve en fazla 31 gün (föyde 31 satır var)
        b = self.bas.date()
        self.bit.setDateRange(b, b.addDays(self.EN_FAZLA_GUN - 1))

    def _bas_degisti(self, _):
        self.bit.blockSignals(True)
        self._sinirla()          # bitiş aralık dışındaysa Qt onu otomatik sınıra çeker
        self.bit.blockSignals(False)
        self.degisti.emit()

    def _bilgi_guncelle(self):
        if self.btn.isChecked():
            self.lbl_bilgi.setText("")
        else:
            self.lbl_bilgi.setText("Tüm ay")
