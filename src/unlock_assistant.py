"""Помощник разблокировки МТС 81231FT.

Программа не вычисляет, не подбирает и не отправляет коды сетевой
разблокировки. Она локально проверяет введённый IMEI и помогает открыть
веб-панель модема, где владелец может ввести законно полученный NCK.
"""

from __future__ import annotations

import http.client
import ipaddress
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk
from urllib.parse import urlsplit

APP_TITLE = "Помощник разблокировки МТС 81231FT"
APP_VERSION = "0.1.0"
DEFAULT_HOST = "192.168.1.1"
CONNECT_TIMEOUT = 2.5


def validate_imei(value: str) -> tuple[bool, str]:
    """Проверить 15-значный IMEI по контрольной цифре алгоритма Луна."""
    if any(ch not in "0123456789 -\t" for ch in value):
        return False, "IMEI должен содержать только цифры; пробелы и дефисы допустимы."
    digits = "".join(ch for ch in value if ch in "0123456789")
    if len(digits) != 15:
        return False, "IMEI должен содержать ровно 15 цифр."

    total = 0
    for index, char in enumerate(reversed(digits)):
        digit = int(char)
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit

    if total % 10 != 0:
        return False, "Контрольная цифра IMEI не совпадает. Проверьте номер на корпусе или в веб-панели."
    return True, "IMEI имеет корректный формат и контрольную цифру."


def normalize_private_device_url(value: str) -> tuple[str | None, str | None]:
    """Принять только локальный IPv4-адрес и необязательный номер порта."""
    raw = value.strip()
    if not raw:
        return None, "Укажите IP-адрес модема."

    candidate = raw if "://" in raw else f"http://{raw}"
    try:
        parsed = urlsplit(candidate)
        if parsed.scheme.lower() != "http":
            return None, "Для локальной панели используется HTTP. HTTPS не поддерживается этой версией."
        if parsed.username or parsed.password or parsed.path not in ("", "/") or parsed.query or parsed.fragment:
            return None, "Укажите только IP-адрес и, при необходимости, порт."
        if not parsed.hostname:
            return None, "Не удалось разобрать IP-адрес."
        address = ipaddress.ip_address(parsed.hostname)
        if not isinstance(address, ipaddress.IPv4Address):
            return None, "В этой версии поддерживаются IPv4-адреса."
        if not (address.is_private or address.is_link_local):
            return None, "Разрешены только локальные IPv4-адреса модема."
        port = parsed.port or 80
        if not 1 <= port <= 65535:
            return None, "Порт должен быть в диапазоне 1–65535."
        suffix = f":{port}" if port != 80 else ""
        return f"http://{address.compressed}{suffix}", None
    except ValueError:
        return None, "Некорректный IP-адрес или порт. Пример: 192.168.1.1"


def check_device(host_value: str, timeout: float = CONNECT_TIMEOUT) -> tuple[bool, str, str | None]:
    """Проверить, отвечает ли HTTP-служба по локальному адресу модема.

    Функция отправляет только GET /. Она не выполняет вход, не отправляет
    формы, не считывает настройки устройства и не передаёт код разблокировки.
    """
    base_url, error = normalize_private_device_url(host_value)
    if error or base_url is None:
        return False, error or "Некорректный адрес.", None

    parsed = urlsplit(base_url)
    assert parsed.hostname is not None
    port = parsed.port or 80
    connection = http.client.HTTPConnection(parsed.hostname, port=port, timeout=timeout)
    try:
        connection.request("GET", "/", headers={"User-Agent": f"MTS81231FT-Assistant/{APP_VERSION}", "Connection": "close"})
        response = connection.getresponse()
        status = response.status
        response.read(1024)
        if 200 <= status < 500:
            return True, f"Устройство отвечает по HTTP (код {status}). Это подтверждает доступность веб-службы, но не статус сетевой блокировки.", base_url
        return False, f"Веб-служба ответила кодом HTTP {status}.", base_url
    except (OSError, http.client.HTTPException) as exc:
        return False, f"Не удалось подключиться: {exc}", base_url
    finally:
        connection.close()


class UnlockAssistant(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(f"{APP_TITLE} · {APP_VERSION}")
        self.geometry("660x540")
        self.minsize(600, 500)
        self.configure(padx=18, pady=16)

        self.host_var = tk.StringVar(value=DEFAULT_HOST)
        self.imei_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Готово. Подключите модем и откройте его локальную Wi-Fi/USB-сеть.")
        self._build_ui()

    def _build_ui(self) -> None:
        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure("Title.TLabel", font=("Segoe UI", 17, "bold"))
        style.configure("Section.TLabelframe.Label", font=("Segoe UI", 10, "bold"))

        ttk.Label(self, text=APP_TITLE, style="Title.TLabel").pack(anchor="w")
        ttk.Label(self, text="Помощник для штатной разблокировки модема МТС 81231FT / F232E", foreground="#555555").pack(anchor="w", pady=(2, 14))

        device = ttk.LabelFrame(self, text="1. Проверка соединения", style="Section.TLabelframe", padding=12)
        device.pack(fill="x", pady=(0, 12))
        ttk.Label(device, text="IP-адрес веб-панели:").grid(row=0, column=0, sticky="w")
        ttk.Entry(device, textvariable=self.host_var, width=28).grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Button(device, text="Проверить", command=self.on_check).grid(row=0, column=2, sticky="ew")
        ttk.Button(device, text="Открыть панель", command=self.on_open).grid(row=1, column=1, sticky="ew", padx=8, pady=(10, 0))
        device.columnconfigure(1, weight=1)

        imei = ttk.LabelFrame(self, text="2. Проверка IMEI", style="Section.TLabelframe", padding=12)
        imei.pack(fill="x", pady=(0, 12))
        ttk.Label(imei, text="IMEI (15 цифр):").grid(row=0, column=0, sticky="w")
        ttk.Entry(imei, textvariable=self.imei_var, width=28).grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Button(imei, text="Проверить IMEI", command=self.on_validate_imei).grid(row=0, column=2, sticky="ew")
        ttk.Button(imei, text="Копировать IMEI", command=self.on_copy_imei).grid(row=1, column=1, sticky="ew", padx=8, pady=(10, 0))
        imei.columnconfigure(1, weight=1)

        steps = ttk.LabelFrame(self, text="3. Штатная разблокировка", style="Section.TLabelframe", padding=12)
        steps.pack(fill="both", expand=True, pady=(0, 12))
        instructions = (
            "1) Убедитесь, что модем действительно запрашивает NCK — индивидуальный код сетевой разблокировки.\n"
            "2) Получите код NCK для IMEI именно этого устройства.\n"
            "3) Вставьте SIM-карту другого оператора и откройте веб-панель модема.\n"
            "4) Введите NCK непосредственно в штатное поле модема.\n"
            "5) После разблокировки при необходимости настройте APN — точку доступа нового оператора."
        )
        ttk.Label(steps, text=instructions, justify="left", wraplength=590).pack(anchor="w")
        ttk.Separator(steps).pack(fill="x", pady=10)
        warning = (
            "Важно: приложение не генерирует NCK, не перебирает варианты и не отправляет код. "
            "У модема ограничено число попыток ввода; неверные коды могут привести к блокировке. "
            "Не вводите код, если не уверены, что он предназначен для IMEI вашего модема."
        )
        ttk.Label(steps, text=warning, foreground="#9b2c2c", wraplength=590, justify="left").pack(anchor="w")

        status_frame = ttk.Frame(self)
        status_frame.pack(fill="x")
        ttk.Label(status_frame, textvariable=self.status_var, wraplength=600, justify="left").pack(anchor="w")
        ttk.Label(self, text="IMEI и другие данные не сохраняются и не отправляются в интернет.", foreground="#666666").pack(anchor="w", pady=(8, 0))

    def on_check(self) -> None:
        self.status_var.set("Проверка локальной веб-панели…")
        self.update_idletasks()
        ok, message, _ = check_device(self.host_var.get())
        self.status_var.set(message)
        if ok:
            messagebox.showinfo("Проверка соединения", message)
        else:
            messagebox.showwarning("Нет соединения", message)

    def on_open(self) -> None:
        base_url, error = normalize_private_device_url(self.host_var.get())
        if error or base_url is None:
            messagebox.showerror("Адрес модема", error or "Некорректный адрес.")
            return
        webbrowser.open(base_url, new=2)
        self.status_var.set(f"Открыта локальная панель: {base_url}")

    def on_validate_imei(self) -> None:
        valid, message = validate_imei(self.imei_var.get())
        self.status_var.set(message)
        if valid:
            messagebox.showinfo("Проверка IMEI", message)
        else:
            messagebox.showwarning("Проверка IMEI", message)

    def on_copy_imei(self) -> None:
        valid, message = validate_imei(self.imei_var.get())
        if not valid:
            messagebox.showwarning("IMEI", message)
            return
        self.clipboard_clear()
        self.clipboard_append("".join(ch for ch in self.imei_var.get() if ch in "0123456789"))
        self.status_var.set("IMEI скопирован в буфер обмена.")


def main() -> None:
    app = UnlockAssistant()
    app.mainloop()


if __name__ == "__main__":
    main()
