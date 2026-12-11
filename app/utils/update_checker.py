# app/utils/update_checker.py

import requests
import urllib3
from PySide6.QtCore import QThread, Signal

# SSL doğrulaması yapılamadığında konsola düşen gereksiz uyarıları kapatıyoruz
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class UpdateCheckerWorker(QThread):
    update_checked = Signal(bool, str, str, str)
    error_occurred = Signal(str)

    def __init__(self, current_version: str, repo: str):
        super().__init__()
        self.current_version = current_version
        self.repo = repo

    def run(self):
        try:
            url = f"https://api.github.com/repos/{self.repo}/releases/latest"
            
            # KRİTİK DÜZELTME: verify=False eklendi
            response = requests.get(url, timeout=10, verify=False)
            
            if response.status_code == 404:
                self.error_occurred.emit("GitHub deposunda henüz bir Release bulunamadı.")
                return
                
            response.raise_for_status()
            data = response.json()
            
            latest_version = data.get("tag_name", "").lstrip("v")
            html_url = data.get("html_url", "")
            body = data.get("body", "")

            if not latest_version:
                self.error_occurred.emit("Sürüm bilgisi okunamadı.")
                return

            is_newer = self._is_newer_version(self.current_version, latest_version)
            
            self.update_checked.emit(is_newer, latest_version, html_url, body)

        except requests.RequestException as e:
            # Ağ hatası durumunda hatayı ilet
            self.error_occurred.emit(f"Ağ hatası: {str(e)}")
        except Exception as e:
            self.error_occurred.emit(f"Bilinmeyen hata: {str(e)}")

    def _is_newer_version(self, current: str, latest: str) -> bool:
        try:
            c_parts = [int(x) for x in current.split(".")]
            l_parts = [int(x) for x in latest.split(".")]
            return l_parts > c_parts
        except ValueError:
            return latest != current