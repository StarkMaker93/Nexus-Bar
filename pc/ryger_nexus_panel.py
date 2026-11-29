# -*- coding: utf-8 -*-
"""RYGER NEXUS PANEL — programma per il computer (Windows 10/11).

RYGER-93 | A Starkmaker Project
Copyright (C) 2026 Starkmaker (RYGER-93)
SPDX-License-Identifier: GPL-3.0-only

This program is free software: you can redistribute it and/or modify it under the terms of the
GNU General Public License version 3. It is distributed WITHOUT ANY WARRANTY; without even the
implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the LICENSE file.

Tutto resta in locale: nessuna telemetria, nessun account, nessun server esterno.
Il telefono/tablet parla solo con questo programma (USB, Wi-Fi o VPN personale).
"""
import ctypes
import json
import os
import platform
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import psutil

try:  # icona nell'area di notifica (accanto all'orologio)
    import pystray
    from PIL import Image
except Exception:
    pystray = None
    Image = None

APP_NAME = "RYGER NEXUS PANEL"
APP_MOBILE = "RYGER NEXUS MOBILE"
TAGLINE = "RYGER-93 | A Starkmaker Project"
COPYRIGHT = "Copyright (C) 2026 Starkmaker (RYGER-93)"
REPO_URL = "https://github.com/Starkmaker/ryger-nexus"
FROZEN = getattr(sys, "frozen", False)
BASE = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.abspath(__file__))
RES = getattr(sys, "_MEIPASS", BASE)


def _read_version():
    """La versione ha un'unica fonte: il file VERSION (incluso nell'exe)."""
    for d in (RES, BASE, os.path.dirname(BASE)):
        try:
            with open(os.path.join(d, "VERSION"), encoding="utf-8") as f:
                return f.read().strip() or "0.0.0-dev"
        except OSError:
            continue
    return "0.0.0-dev"


VERSION = _read_version()
DATA = BASE if os.access(BASE, os.W_OK) else os.path.join(os.environ.get("LOCALAPPDATA", BASE), "RYGERNexus")
os.makedirs(DATA, exist_ok=True)
CFG_PATH = os.path.join(DATA, "config.json")
PANEL = os.path.join(RES, "panel.html")
PACKAGE = "com.ryger.pannello"  # invariato: l'app si aggiorna sopra la vecchia versione
NOWIN = 0x08000000 if os.name == "nt" else 0  # niente finestre nere per i sottoprocessi
DEFAULT_PORT = 38765  # porta HTTP propria: 8765 è usata da PhoneBox e i due programmi si pestavano i piedi
DISC_PORT = 38766  # porta UDP usata dal telefono per trovare il PC da solo
FW_NAME = "RYGER NEXUS PANEL"
HOST = socket.gethostname()

DEFAULT_BUTTONS = [
    {"l": "Blocca PC", "e": "🔒", "t": "lock", "v": ""},
    {"l": "Mostra desktop", "e": "🖥", "t": "keys", "v": "win+d"},
    {"l": "Cambia finestra", "e": "🪟", "t": "keys", "v": "alt+tab"},
    {"l": "Screenshot", "e": "📸", "t": "keys", "v": "win+shift+s"},
    {"l": "Gestione attività", "e": "📊", "t": "keys", "v": "ctrl+shift+esc"},
    {"l": "Esplora file", "e": "📁", "t": "keys", "v": "win+e"},
]
EXTRA_BUTTONS = [
    {"l": "Impostazioni", "e": "⚙", "t": "app", "v": "ms-settings:"},
    {"l": "Claude", "e": "🤖", "t": "url", "v": "https://claude.ai"},
    {"l": "ChatGPT", "e": "💬", "t": "url", "v": "https://chatgpt.com"},
    {"l": "Calcolatrice", "e": "🧮", "t": "app", "v": "calc.exe"},
    {"l": "Wi-Fi", "e": "📶", "t": "app", "v": "ms-settings:network-wifi"},
    {"l": "Pannello di controllo", "e": "🎛", "t": "app", "v": "control.exe"},
]
TAB_KEYS = ["home", "stato", "info", "dash", "finestre", "audio", "media", "mouse", "tasti", "telefono"]
COLOR_KEYS = ["bg", "side", "top", "card", "ac", "ac2", "tx"]
BOARDS = ("home", "stato", "dash", "media")
DEFAULT_UI = {
    "theme": "dark", "glow": True, "scale": "m",
    "tabs": {k: True for k in TAB_KEYS},
    "tab_order": TAB_KEYS[:], "sidebar": True,
    "boards": {k: None for k in BOARDS},     # None = disposizione predefinita
    "info": None,                            # {"mode": "dynamic|static", "page": 0, "pages": [{"name", "layout"}]}
    "dash": {"enabled": True},
    "dock": {"enabled": True, "items": None},  # items None = dock predefinita
    "custom": {"base": "dark"},
}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")

# ------------------------------------------------------------------ codice di accesso
ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # senza 0/O, 1/I/L: facile da digitare


def new_code():
    return "".join(secrets.choice(ALPHA) for _ in range(8))


def norm(s):
    return "".join(ch for ch in str(s) if ch.isalnum()).upper()


def show_code(c):
    n = norm(c)
    return n[:4] + "-" + n[4:] if len(n) == 8 else str(c)


# ------------------------------------------------------------------ configurazione
CFG_LOCK = threading.Lock()


def load_cfg():
    cfg = {"token": new_code(), "porta": DEFAULT_PORT, "rete": True, "remoto": "", "bottoni": DEFAULT_BUTTONS + EXTRA_BUTTONS,
           "ui": {}, "gui_theme": "dark", "close_action": "ask", "bv": 2, "ver": VERSION}
    old = {}
    try:
        with open(CFG_PATH, encoding="utf-8") as f:
            old = json.load(f)
        cfg.update(old)
    except Exception:
        pass
    if old and str(old.get("ver", "1")) < "2":
        # migrazione dalla vecchia versione: codice corto e Wi-Fi attivo
        cfg["token"] = new_code()
        cfg["rete"] = True
    if old and int(old.get("bv", 1)) < 2:
        # una sola volta: aggiunge le nuove scorciatoie consigliate senza toccare le tue
        have = {b.get("l") for b in cfg.get("bottoni", [])}
        cfg["bottoni"] = list(cfg.get("bottoni", [])) + [b for b in EXTRA_BUTTONS if b["l"] not in have]
        cfg["bv"] = 2
    ui = cfg.get("ui") or {}
    if isinstance(ui.get("layout"), list) and not (ui.get("boards") or {}).get("home"):
        ui.setdefault("boards", {})["home"] = ui["layout"]   # vecchia Home: _clean_layout converte (w/h di default)
        cfg["ui"] = ui
    if int(cfg.get("porta") or 0) in (0, 8765, 8766):
        cfg["porta"] = DEFAULT_PORT   # migrazione: 8765 è la porta di PhoneBox (il pulsante «Apri pannello» apriva lui)
    cfg["ver"] = VERSION
    return cfg


def save_cfg():
    with CFG_LOCK:
        with open(CFG_PATH, "w", encoding="utf-8") as f:
            json.dump(CFG, f, ensure_ascii=False, indent=1)


CFG = load_cfg()
save_cfg()
STATE = {"usb": "Cerco il telefono…", "srv": "", "conflict": None}
ACTIONS = []  # richieste dall'icona nell'area di notifica / da un secondo avvio
LAST_CLIENT = [0.0]  # ultimo momento in cui il tablet / il browser ha chiesto qualcosa (con codice valido)


def client_idle(secs=20):
    """True se nessuno sta guardando il pannello: i rilevamenti pesanti rallentano per non appesantire il PC."""
    return time.time() - LAST_CLIENT[0] > secs


def _clean_any(x, depth=0):
    """Ripulisce un valore JSON: solo tipi semplici, lunghezze limitate."""
    if depth > 4:
        return None
    if isinstance(x, bool) or x is None:
        return x
    if isinstance(x, (int, float)):
        return x
    if isinstance(x, str):
        return x[:2000]
    if isinstance(x, list):
        return [_clean_any(v, depth + 1) for v in x[:80]]
    if isinstance(x, dict):
        return {str(k)[:24]: _clean_any(v, depth + 1) for k, v in list(x.items())[:40]}
    return None


def _clean_layout(lst):
    """Elenco di widget: {id, t, w (1-12 colonne), h (1-12 righe), o (opzioni)}."""
    out = []
    for w in (lst or [])[:60]:
        if not isinstance(w, dict):
            continue
        t, wid = str(w.get("t", ""))[:24], str(w.get("id", ""))[:24]
        if not (re.fullmatch(r"[a-z0-9-]+", t) and re.fullmatch(r"[A-Za-z0-9_-]+", wid)):
            continue
        def num(v, d, lo, hi):
            return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi else d
        if "w" not in w:  # vecchio formato
            w = dict(w, w={"S": 3, "M": 6, "L": 12}.get(w.get("s"), 6), h={1: 3, 2: 5, 3: 7}.get(w.get("h"), 3))
        out.append({"id": wid, "t": t, "w": num(w.get("w"), 6, 1, 12), "h": num(w.get("h"), 3, 1, 12),
                    "x": num(w.get("x"), -1, 0, 11), "y": num(w.get("y"), -1, 0, 39),
                    "o": _clean_any(w.get("o") if isinstance(w.get("o"), dict) else {})})
    return out


def _clean_custom(c):
    out = {"base": "light" if c.get("base") == "light" else "dark"}
    for k in COLOR_KEYS:
        if isinstance(c.get(k), str) and HEX.match(c[k]):
            out[k] = c[k].lower()
    return out


def _clean_info(d):
    if not isinstance(d, dict):
        return None
    pages = []
    for pg in (d.get("pages") or [])[:6]:
        if isinstance(pg, dict):
            pages.append({"name": str(pg.get("name", "Pagina"))[:30], "layout": _clean_layout(pg.get("layout"))})
    if not pages:
        return None
    page = d.get("page") if isinstance(d.get("page"), int) and 0 <= d["page"] < len(pages) else 0
    return {"mode": "static" if d.get("mode") == "static" else "dynamic", "page": page, "pages": pages}


def _clean_dock(d):
    if not isinstance(d, dict):
        return {"enabled": True, "items": None}
    items = d.get("items")
    if isinstance(items, list):
        items = [_clean_any(i) for i in items[:10] if isinstance(i, dict)]
    else:
        items = None
    return {"enabled": bool(d.get("enabled", True)), "items": items}


def _apply_ui(cur, d):
    if isinstance(d.get("tab_order"), list):
        order = [k for k in d["tab_order"] if isinstance(k, str) and k in TAB_KEYS]
        cur["tab_order"] = list(dict.fromkeys(order + TAB_KEYS))
    if isinstance(d.get("sidebar"), bool):
        cur["sidebar"] = d["sidebar"]
    if d.get("theme") in ("dark", "light", "auto", "custom"):
        cur["theme"] = d["theme"]
    if isinstance(d.get("glow"), bool):
        cur["glow"] = d["glow"]
    if d.get("scale") in ("s", "m", "l"):
        cur["scale"] = d["scale"]
    for k in TAB_KEYS:
        if isinstance(d.get("tabs", {}).get(k), bool):
            cur["tabs"][k] = d["tabs"][k]
    if isinstance(d.get("boards"), dict):
        for k in BOARDS:
            if k in d["boards"]:
                v = d["boards"][k]
                cur["boards"][k] = _clean_layout(v) if isinstance(v, list) else None
    if "info" in d:
        cur["info"] = _clean_info(d["info"])
    if isinstance(d.get("dash"), dict):
        cur["dash"] = {"enabled": bool(d["dash"].get("enabled", True))}
    if "dock" in d:
        cur["dock"] = _clean_dock(d["dock"])
    if isinstance(d.get("custom"), dict):
        cur["custom"] = _clean_custom(d["custom"])
    return cur


def ui_get():
    return _apply_ui(json.loads(json.dumps(DEFAULT_UI)), CFG.get("ui") or {})


def ui_set(d):
    CFG["ui"] = _apply_ui(ui_get(), d)
    CFG["ui_revision"] = int(CFG.get("ui_revision", 0)) + 1
    save_cfg()


# ------------------------------------------------------------------ tastiera, mouse, finestre
U32 = None
DWM = None
WNDENUMPROC = None
if os.name == "nt":
    from ctypes import wintypes
    U32 = ctypes.windll.user32
    try:
        DWM = ctypes.windll.dwmapi
        H, I = wintypes.HWND, ctypes.c_int
        U32.IsWindowVisible.argtypes = [H]
        U32.IsIconic.argtypes = [H]
        U32.GetWindowTextLengthW.argtypes = [H]
        U32.GetWindowTextW.argtypes = [H, wintypes.LPWSTR, I]
        U32.GetWindowThreadProcessId.argtypes = [H, ctypes.POINTER(wintypes.DWORD)]
        U32.GetWindowLongW.argtypes = [H, I]
        U32.GetWindow.argtypes = [H, wintypes.UINT]
        U32.GetWindow.restype = H
        U32.GetForegroundWindow.restype = H
        U32.ShowWindow.argtypes = [H, I]
        U32.SetForegroundWindow.argtypes = [H]
        U32.BringWindowToTop.argtypes = [H]
        U32.PostMessageW.argtypes = [H, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        DWM.DwmGetWindowAttribute.argtypes = [H, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, H, wintypes.LPARAM)
    except Exception:
        pass

VK = {"ctrl": 0x11, "shift": 0x10, "alt": 0x12, "win": 0x5B, "enter": 0x0D, "esc": 0x1B,
      "tab": 0x09, "space": 0x20, "backspace": 0x08, "delete": 0x2E, "left": 0x25,
      "up": 0x26, "right": 0x27, "down": 0x28, "home": 0x24, "end": 0x23,
      "pageup": 0x21, "pagedown": 0x22, "playpause": 0xB3, "next": 0xB0, "prev": 0xB1,
      "stop": 0xB2, "volup": 0xAF, "voldown": 0xAE, "mute": 0xAD, "printscreen": 0x2C}
for _i in range(1, 13):
    VK["f%d" % _i] = 0x6F + _i
EXT = {0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E, 0x5B}


def vk_of(name):
    n = name.strip().lower()
    if n in VK:
        return VK[n]
    if len(n) == 1:
        r = U32.VkKeyScanW(ord(n))
        return (r & 0xFF) if r != -1 else None
    return None


def press(combo):
    if any(k.strip().lower() in ("volup", "voldown", "mute") for k in combo.split("+")):
        VOL_CACHE["v"] = None  # il volume sta cambiando: la prossima lettura deve essere reale
    keys = [vk_of(k) for k in combo.split("+")]
    if not keys or None in keys:
        raise ValueError("tasto sconosciuto: " + combo)
    for k in keys:
        U32.keybd_event(k, 0, 1 if k in EXT else 0, 0)
    for k in reversed(keys):
        U32.keybd_event(k, 0, (1 if k in EXT else 0) | 2, 0)


def mouse_move(dx, dy):
    U32.mouse_event(0x0001, int(dx), int(dy), 0, 0)


def click(b="l", n=1):
    down, up = (0x0002, 0x0004) if b == "l" else (0x0008, 0x0010)
    for _ in range(n):
        U32.mouse_event(down, 0, 0, 0, 0)
        U32.mouse_event(up, 0, 0, 0, 0)


def drag(state):
    U32.mouse_event(0x0002 if state == "down" else 0x0004, 0, 0, 0, 0)


def scroll(d):
    U32.mouse_event(0x0800, 0, 0, int(d), 0)


VOL_CACHE = {"t": 0.0, "v": None}  # ultima lettura del volume (valida per pochi decimi di secondo)
WIN_CACHE = {"t": 0, "v": [], "fallback_t": 0}
PID_NAMES = {}  # pid -> nome processo (psutil.Process è lento: lo si interroga una volta sola)
WIN_LOCK = threading.Lock()


def _enum_windows():
    """Finestre visibili (come la barra delle applicazioni). Solleva un errore se qualcosa non funziona."""
    if os.name != "nt" or WNDENUMPROC is None:
        raise RuntimeError("API finestre di Windows non disponibili")
    out, errs, names = [], [], {}
    if len(PID_NAMES) > 400:
        PID_NAMES.clear()
    fg = U32.GetForegroundWindow()

    def cb(h, _):
        try:
            if not U32.IsWindowVisible(h):
                return True
            n = U32.GetWindowTextLengthW(h)
            if n <= 0:
                return True
            ex = U32.GetWindowLongW(h, -20)
            app = ex & 0x40000  # WS_EX_APPWINDOW
            if (ex & 0x80) and not app:  # finestre strumento
                return True
            if U32.GetWindow(h, 4) and not app:  # finestre con proprietario
                return True
            try:
                cl = wintypes.DWORD(0)
                DWM.DwmGetWindowAttribute(h, 14, ctypes.byref(cl), 4)  # DWMWA_CLOAKED
                if cl.value:
                    return True
            except Exception:
                pass
            buf = ctypes.create_unicode_buffer(n + 1)
            U32.GetWindowTextW(h, buf, n + 1)
            title = buf.value.strip()
            if not title or title == "Program Manager":
                return True
            pid = wintypes.DWORD(0)
            U32.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if pid.value not in names:
                ent = PID_NAMES.get(pid.value)
                if ent is None or time.monotonic() - ent[1] > 60:  # i PID vengono riutilizzati: ricontrolla ogni minuto
                    try:
                        nm = psutil.Process(pid.value).name().rsplit(".", 1)[0]
                    except Exception:
                        nm = ""
                    ent = PID_NAMES[pid.value] = (nm, time.monotonic())
                names[pid.value] = ent[0]
            pn = names[pid.value]
            if pn.lower() == "applicationframehost":
                pn = ""  # app di Windows (Impostazioni, Calcolatrice…): conta il titolo, non il processo contenitore
            out.append({"h": int(h), "t": title[:120], "p": pn, "min": bool(U32.IsIconic(h)),
                        "fg": bool(fg) and int(fg) == int(h)})
        except Exception as e:
            errs.append(repr(e))
        return True

    U32.EnumWindows(WNDENUMPROC(cb), 0)
    if not out and errs:
        raise RuntimeError(errs[0])
    return out


def _ps_windows():
    """Metodo di riserva: PowerShell (più lento ma molto compatibile)."""
    cmd = ("Get-Process | Where-Object {$_.MainWindowHandle -ne 0 -and $_.MainWindowTitle} | "
           "Select-Object Id,ProcessName,MainWindowTitle,@{n='H';e={[int64]$_.MainWindowHandle}} | ConvertTo-Json -Compress")
    o = _run(["powershell", "-NoProfile", "-Command", cmd], 12)
    data = json.loads(o) if o else []
    if isinstance(data, dict):
        data = [data]
    return [{"h": int(d["H"]), "t": str(d["MainWindowTitle"])[:120], "p": d["ProcessName"], "min": False, "fg": False}
            for d in data]


def list_windows():
    """Restituisce (elenco, messaggio di errore)."""
    if os.name != "nt":
        return [], "Le finestre si leggono solo su Windows."
    with WIN_LOCK:
        now = time.monotonic()
        if now - WIN_CACHE["t"] < 3.0:
            return WIN_CACHE["v"], WIN_CACHE.get("e", "")
        err = ""
        try:
            out = _enum_windows()
        except Exception as e:
            err, out = "API Windows: %s" % e, []
        # Se EnumWindows ritorna vuoto, il fallback può recuperare le finestre
        # che alcune configurazioni di Windows non espongono correttamente.
        # Non avviamo mai PowerShell più di una volta ogni 20 secondi.
        if not out and now - WIN_CACHE["fallback_t"] > 20:
            WIN_CACHE["fallback_t"] = now
            try:
                out = _ps_windows()
                if out:
                    err = ""
            except Exception as e:
                err = (err + " | PowerShell: %s" % e).strip(" |")
        if not out and not err:
            err = "Windows non ha restituito finestre visibili (API nativa e controllo alternativo)."
        WIN_CACHE.update(t=time.monotonic(), v=out, e=err)
        return out, err


def window_action(h, act):
    h = int(h)
    if not U32.IsWindow(h):  # controllo immediato, senza rienumerare tutte le finestre
        raise ValueError("finestra non più disponibile")
    if act == "focus":
        if U32.IsIconic(h):
            U32.ShowWindow(h, 9)  # SW_RESTORE
        U32.keybd_event(0x12, 0, 0, 0)  # trucco: ALT sblocca SetForegroundWindow
        U32.SetForegroundWindow(h)
        U32.keybd_event(0x12, 0, 2, 0)
        U32.BringWindowToTop(h)
    elif act == "min":
        U32.ShowWindow(h, 6)
    elif act == "max":
        U32.ShowWindow(h, 3)
    elif act == "close":
        U32.PostMessageW(h, 0x0010, 0, 0)  # WM_CLOSE
    else:
        raise ValueError("azione finestra sconosciuta")
    with WIN_LOCK:
        # aggiorna subito la cache invece di invalidarla: la prossima lettura non aspetta una enumerazione completa
        if act == "close":
            WIN_CACHE["v"] = [w for w in WIN_CACHE["v"] if w["h"] != h]
        elif act == "min":
            for w in WIN_CACHE["v"]:
                if w["h"] == h:
                    w["min"] = True
        WIN_CACHE["t"] = time.monotonic() - 2.0  # rilettura reale entro ~1 s


# ------------------------------------------------------------------ audio e luminosità
AUDIO_LOCK = threading.Lock()


_TL = threading.local()


def _com():
    """CoInitialize una sola volta per thread (prima veniva rifatto a ogni richiesta e mai chiuso)."""
    if getattr(_TL, "com", False):
        return
    try:
        import comtypes
        comtypes.CoInitialize()
        _TL.com = True
    except Exception:
        pass


def _new_endpoint():
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    dev = AudioUtilities.GetSpeakers()
    if hasattr(dev, "EndpointVolume"):
        return dev.EndpointVolume
    itf = dev.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(itf, POINTER(IAudioEndpointVolume))


def _endpoint(fresh=False):
    """Controllo del volume in cache per thread (ricreato ogni 20 s, così segue il cambio di cuffie/casse)."""
    now = time.monotonic()
    ep = getattr(_TL, "ep", None)
    if fresh or ep is None or now - getattr(_TL, "ep_t", 0) > 20:
        ep = _TL.ep = _new_endpoint()
        _TL.ep_t = now
    return ep


def _with_ep(fn):
    """Esegue fn(endpoint); se Windows ha cambiato dispositivo audio ricrea il controllo e riprova una volta."""
    try:
        return fn(_endpoint())
    except Exception:
        return fn(_endpoint(fresh=True))


def audio_state():
    from pycaw.pycaw import AudioUtilities
    with AUDIO_LOCK:
        _com()
        out = _with_ep(lambda ep: {"v": round(ep.GetMasterVolumeLevelScalar() * 100), "m": bool(ep.GetMute()), "apps": []})
        seen = set()
        for s in AudioUtilities.GetAllSessions():
            try:
                if getattr(s, "State", 1) == 2:
                    continue
                pid = s.ProcessId
                if pid in seen:
                    continue
                seen.add(pid)
                name = s.Process.name().rsplit(".", 1)[0] if s.Process else "Suoni di sistema"
                sv = s.SimpleAudioVolume
                out["apps"].append({"pid": pid, "n": name,
                                    "v": round(sv.GetMasterVolume() * 100), "m": bool(sv.GetMute())})
            except Exception:
                continue
        return out


def vol_get():
    """Volume master e muto REALI letti da Windows (stessa scala 0-100 intera per PC e tablet)."""
    with AUDIO_LOCK:
        if VOL_CACHE["v"] is not None and time.monotonic() - VOL_CACHE["t"] < 0.25:
            return dict(VOL_CACHE["v"])  # più widget che chiedono insieme: una sola lettura
        _com()
        v = _with_ep(lambda ep: {"v": round(ep.GetMasterVolumeLevelScalar() * 100), "m": bool(ep.GetMute())})
        VOL_CACHE.update(t=time.monotonic(), v=v)
        return dict(v)


def set_master(v=None, toggle_mute=False):
    """Applica il comando e restituisce il valore effettivamente applicato (riletto da Windows)."""
    with AUDIO_LOCK:
        _com()

        def go(ep):
            if v is not None:
                ep.SetMasterVolumeLevelScalar(max(0, min(100, round(float(v)))) / 100.0, None)
            if toggle_mute:
                ep.SetMute(not ep.GetMute(), None)
            return {"v": round(ep.GetMasterVolumeLevelScalar() * 100), "m": bool(ep.GetMute())}
        res = _with_ep(go)
        VOL_CACHE.update(t=time.monotonic(), v=res)
        return dict(res)


def set_app(pid, v=None, toggle_mute=False):
    from pycaw.pycaw import AudioUtilities
    with AUDIO_LOCK:
        _com()
        for s in AudioUtilities.GetAllSessions():
            try:
                if s.ProcessId != int(pid):
                    continue
                sv = s.SimpleAudioVolume
                if v is not None:
                    sv.SetMasterVolume(max(0, min(100, float(v))) / 100.0, None)
                if toggle_mute:
                    sv.SetMute(not sv.GetMute(), None)
            except Exception:
                continue


def bright_get():
    try:
        import screen_brightness_control as sbc
        v = sbc.get_brightness()
        return v[0] if v else None
    except Exception:
        return None


def bright_set(v):
    import screen_brightness_control as sbc
    sbc.set_brightness(max(0, min(100, int(v))))


# ------------------------------------------------------------------ prestazioni
STATS = {}
TEMPS = {}
PROCS = {}


def _run(cmd, t=6):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=t, creationflags=NOWIN).stdout.strip()


_ACPI = {"t": 0.0, "v": None, "fail": 0}


def _cpu_temp_acpi():
    """Temperatura CPU da WMI. Avviare PowerShell costa parecchio: al massimo ogni 30 s, e se il PC
    non espone il dato (succede spesso) dopo 2 tentativi falliti non si riprova più."""
    if os.name != "nt" or _ACPI["fail"] >= 2 or time.time() - _ACPI["t"] < 30:
        return _ACPI["v"]
    _ACPI["t"] = time.time()
    try:
        o = _run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                  "(Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature "
                  "| Select-Object -First 1).CurrentTemperature"])
        if o:
            _ACPI["v"], _ACPI["fail"] = round(float(o.splitlines()[0]) / 10 - 273.15, 1), 0
        else:
            _ACPI["fail"] += 1
    except Exception:
        _ACPI["fail"] += 1
    return _ACPI["v"]


_GPUG = {"fail": 0}
_PS_GPU = r"""
$ErrorActionPreference='SilentlyContinue'
[Console]::OutputEncoding=[System.Text.Encoding]::UTF8
$e=@(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine | Select-Object Name,UtilizationPercentage)
$m=@(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUAdapterMemory | Select-Object Name,DedicatedUsage,SharedUsage)
ConvertTo-Json -Compress -InputObject @{e=$e;m=$m}
"""


def gpu_generic():
    """Schede video integrate (Intel, AMD…): uso % e memoria in uso dai contatori GPU di Windows, letti via WMI
    (i nomi delle classi WMI sono uguali in tutte le lingue di Windows). Se non ci sono, dopo 3 tentativi smette."""
    if os.name != "nt" or _GPUG["fail"] >= 3:
        return {}
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command",
                            _PS_GPU], capture_output=True, timeout=25, creationflags=NOWIN)
        d = json.loads(r.stdout.decode("utf-8", "replace").strip() or "{}")
        eng, mem = d.get("e") or [], d.get("m") or []
        eng = [eng] if isinstance(eng, dict) else eng
        mem = [mem] if isinstance(mem, dict) else mem
        util, used = {}, {}
        for x in eng:
            m = re.search(r"luid_(0x[0-9A-Fa-f]+_0x[0-9A-Fa-f]+).*engtype_(\w+)", str(x.get("Name", "")))
            if m:
                u = util.setdefault(m.group(1), {})
                u[m.group(2)] = u.get(m.group(2), 0.0) + float(x.get("UtilizationPercentage") or 0)
        for x in mem:
            m = re.search(r"luid_(0x[0-9A-Fa-f]+_0x[0-9A-Fa-f]+)", str(x.get("Name", "")))
            if m:
                used[m.group(1)] = (float(x.get("DedicatedUsage") or 0) + float(x.get("SharedUsage") or 0)) / 1048576.0
        ids = set(util) | set(used)
        if not ids:
            _GPUG["fail"] += 1
            return {}
        best = max(ids, key=lambda k: (max(util.get(k, {}).values() or [0]), used.get(k, 0)))
        _GPUG["fail"] = 0
        out = {"gpu": round(min(100.0, max(util.get(best, {}).values() or [0])), 1)}
        if best in used:
            out["gpuM"] = round(used[best])   # MB in uso (per le integrate il totale non è definito)
        return out
    except Exception:
        _GPUG["fail"] += 1
        return {}


def read_temps():
    t = {}
    v = _cpu_temp_acpi()
    if v is not None:
        t["cpuT"] = v
    if shutil.which("nvidia-smi"):
        try:
            o = _run(["nvidia-smi", "--query-gpu=temperature.gpu,utilization.gpu,memory.used,memory.total",
                      "--format=csv,noheader,nounits"])
            a = [x.strip() for x in o.splitlines()[0].split(",")]
            t.update(gpuT=float(a[0]), gpu=float(a[1]), gpuM=float(a[2]), gpuMT=float(a[3]))
        except Exception:
            pass
    if "gpu" not in t:
        t.update(gpu_generic())
    disks = []
    try:
        for p in psutil.disk_partitions(all=False):
            if os.name == "nt" and "fixed" not in p.opts:
                continue
            try:
                du = psutil.disk_usage(p.mountpoint)
                if not du.total:
                    continue
                disks.append({"d": p.mountpoint.rstrip("\\"), "p": du.percent,
                              "f": round(du.free / 2 ** 30, 1), "t": round(du.total / 2 ** 30)})
            except Exception:
                continue
    except Exception:
        pass
    t["disks"] = disks[:6]
    return t


def temps_loop():
    global TEMPS
    while True:
        try:
            TEMPS = read_temps()
        except Exception:
            pass
        time.sleep(30 if client_idle() else 6)


def procs_loop():
    global PROCS
    ncpu = psutil.cpu_count() or 1
    while True:
        agg = {}
        try:
            for p in psutil.process_iter(["name", "memory_info"]):
                try:
                    nm = (p.info.get("name") or "?").rsplit(".", 1)[0]
                    if nm == "System Idle Process":
                        continue
                    c = p.cpu_percent(None) / ncpu
                    mi = p.info.get("memory_info")
                    a = agg.setdefault(nm, [0.0, 0])
                    a[0] += c
                    a[1] += mi.rss if mi else 0
                except Exception:
                    continue
            tc = sorted(agg.items(), key=lambda kv: -kv[1][0])[:5]
            tm = sorted(agg.items(), key=lambda kv: -kv[1][1])[:5]
            PROCS = {"tc": [{"n": k, "v": round(v[0], 1)} for k, v in tc],
                     "tm": [{"n": k, "v": round(v[1] / 2 ** 20)} for k, v in tm]}
        except Exception:
            pass
        time.sleep(10 if client_idle() else 4)


def sampler():
    global STATS
    psutil.cpu_percent(None)
    psutil.cpu_percent(None, percpu=True)
    last, lt = psutil.net_io_counters(), time.time()
    drive = os.environ.get("SystemDrive", "C:") + "\\" if os.name == "nt" else "/"
    while True:
        time.sleep(2 if client_idle() else 1)
        now, io = time.time(), psutil.net_io_counters()
        dt = max(now - lt, 0.001)
        s = {"cpu": psutil.cpu_percent(None), "up": (io.bytes_sent - last.bytes_sent) / dt,
             "down": (io.bytes_recv - last.bytes_recv) / dt}
        last, lt = io, now
        try:
            s["cores"] = psutil.cpu_percent(None, percpu=True)
        except Exception:
            pass
        try:
            fr = psutil.cpu_freq()
            if fr:
                s["freq"] = round(fr.current)
        except Exception:
            pass
        vm = psutil.virtual_memory()
        s.update(ram=vm.percent, ramU=vm.used / 2 ** 30, ramT=vm.total / 2 ** 30)
        try:
            du = psutil.disk_usage(drive)
            s.update(disk=du.percent, diskF=du.free / 2 ** 30)
        except Exception:
            pass
        try:
            b = psutil.sensors_battery()
            if b:
                s.update(bat=b.percent, plug=bool(b.power_plugged))
                if b.secsleft and b.secsleft > 0:
                    s["batS"] = b.secsleft
        except Exception:
            pass
        s["upS"] = int(now - psutil.boot_time())
        s.update(TEMPS)
        s.update(PROCS)
        STATS = s


# ------------------------------------------------------------------ informazioni sul computer
def win_from_registry(v):
    """Edizione, versione e build di Windows da valori del registro. Windows 11 ha build >= 22000
    ma il registro continua a scrivere «Windows 10» in ProductName: lo correggiamo in base alla build."""
    try:
        build = int(str(v.get("CurrentBuild") or v.get("CurrentBuildNumber") or "0"))
    except ValueError:
        build = 0
    name = v.get("ProductName") or "Windows"
    if build >= 22000 and "Windows 10" in name:
        name = name.replace("Windows 10", "Windows 11")
    ubr = v.get("UBR")
    return {"name": name, "edition": v.get("EditionID"), "version": v.get("DisplayVersion") or v.get("ReleaseId"),
            "build": ("%d.%s" % (build, ubr)) if build and ubr is not None else (str(build) if build else None),
            "arch": platform.machine() or None}


def os_info():
    if os.name == "nt":
        try:
            import winreg
            vals = {}
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as k:
                for n in ("ProductName", "DisplayVersion", "ReleaseId", "CurrentBuild", "CurrentBuildNumber", "UBR", "EditionID"):
                    try:
                        vals[n] = winreg.QueryValueEx(k, n)[0]
                    except OSError:
                        pass
            return win_from_registry(vals)
        except Exception:
            pass
    return {"name": platform.system() + " " + platform.release(), "edition": None, "version": platform.version()[:60],
            "build": None, "arch": platform.machine() or None}


HW_PS = (
    "$o=[ordered]@{};"
    "$o.cs=@(Get-CimInstance Win32_ComputerSystem|Select Manufacturer,Model,TotalPhysicalMemory);"
    "$o.bb=@(Get-CimInstance Win32_BaseBoard|Select Manufacturer,Product);"
    "$o.bios=@(Get-CimInstance Win32_BIOS|Select Manufacturer,SMBIOSBIOSVersion);"
    "$o.cpu=@(Get-CimInstance Win32_Processor|Select Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed,L2CacheSize,L3CacheSize);"
    "$o.ram=@(Get-CimInstance Win32_PhysicalMemory|Select Manufacturer,Capacity,Speed,ConfiguredClockSpeed,SMBIOSMemoryType,PartNumber);"
    "$o.gpu=@(Get-CimInstance Win32_VideoController|Select Name,DriverVersion,CurrentHorizontalResolution,CurrentVerticalResolution,CurrentRefreshRate);"
    "$o.disk=@(Get-CimInstance Win32_DiskDrive|Select Model,Size,MediaType,InterfaceType);"
    "$o|ConvertTo-Json -Depth 4 -Compress")
MEMTYPE = {20: "DDR", 21: "DDR2", 24: "DDR3", 26: "DDR4", 34: "DDR5", 35: "LPDDR5"}


def _lst(x):
    return x if isinstance(x, list) else ([x] if isinstance(x, dict) else [])


def _gb(n, digits=0):
    try:
        return round(float(n) / 2 ** 30, digits)
    except (TypeError, ValueError):
        return None


def normalize_hw(raw):
    """Dati WMI -> sezioni per il pannello. Ogni valore non esposto dal sistema resta None («non disponibile»)."""
    cs, bb, bios = (_lst(raw.get("cs")) or [{}])[0], (_lst(raw.get("bb")) or [{}])[0], (_lst(raw.get("bios")) or [{}])[0]
    cpu = (_lst(raw.get("cpu")) or [{}])[0]
    ram = _lst(raw.get("ram"))
    mt = {MEMTYPE.get(r.get("SMBIOSMemoryType")) for r in ram} - {None}
    speeds = [r.get("ConfiguredClockSpeed") or r.get("Speed") for r in ram if (r.get("ConfiguredClockSpeed") or r.get("Speed"))]
    return {
        "system": {"maker": cs.get("Manufacturer"), "model": cs.get("Model"),
                   "bios": bios.get("SMBIOSBIOSVersion"), "bios_maker": bios.get("Manufacturer")},
        "board": {"maker": bb.get("Manufacturer"), "model": bb.get("Product")},
        "cpu": {"name": (cpu.get("Name") or "").strip() or None, "cores": cpu.get("NumberOfCores"),
                "threads": cpu.get("NumberOfLogicalProcessors"), "base_mhz": cpu.get("MaxClockSpeed"),
                "l2_kb": cpu.get("L2CacheSize"), "l3_kb": cpu.get("L3CacheSize"), "sockets": len(_lst(raw.get("cpu"))) or None},
        "ram": {"total_gb": _gb(cs.get("TotalPhysicalMemory"), 1), "modules": len(ram) or None,
                "type": "/".join(sorted(mt)) or None, "mhz": max(speeds) if speeds else None,
                "slots": [{"gb": _gb(r.get("Capacity")), "mhz": r.get("ConfiguredClockSpeed") or r.get("Speed"),
                           "maker": (r.get("Manufacturer") or "").strip() or None, "part": (r.get("PartNumber") or "").strip() or None}
                          for r in ram]},
        "gpu": [{"name": g.get("Name"), "driver": g.get("DriverVersion"),
                 "res": ("%sx%s" % (g.get("CurrentHorizontalResolution"), g.get("CurrentVerticalResolution"))
                         if g.get("CurrentHorizontalResolution") else None),
                 "hz": g.get("CurrentRefreshRate")} for g in _lst(raw.get("gpu"))],
        "disks": [{"model": (d.get("Model") or "").strip() or None, "gb": _gb(d.get("Size")),
                   "type": d.get("MediaType") or d.get("InterfaceType")} for d in _lst(raw.get("disk"))],
    }


HW = {"ready": False, "data": {}, "err": ""}


def hw_loop():
    """Legge una volta sola l'hardware (WMI via PowerShell): può richiedere qualche secondo."""
    data = {"os": os_info()}
    if os.name == "nt":
        try:
            o = _run(["powershell", "-NoProfile", "-Command", HW_PS], 60)
            data.update(normalize_hw(json.loads(o)))
        except Exception as e:
            HW["err"] = "Hardware non leggibile: %s" % e
    else:
        HW["err"] = "Le informazioni hardware si leggono solo su Windows."
    data["cpu_threads"] = psutil.cpu_count(logical=True)
    data["cpu_cores"] = psutil.cpu_count(logical=False)
    data["ram_total_gb"] = round(psutil.virtual_memory().total / 2 ** 30, 1)
    HW["data"], HW["ready"] = data, True


HW_STARTED = [False]


def ensure_hw():
    """L'hardware (WMI via PowerShell) si legge solo la prima volta che qualcuno lo chiede."""
    if not HW_STARTED[0]:
        HW_STARTED[0] = True
        threading.Thread(target=hw_loop, daemon=True).start()


def legal_text(name):
    for d in (RES, BASE, os.path.dirname(BASE)):
        try:
            with open(os.path.join(d, name), encoding="utf-8") as f:
                return f.read()
        except OSError:
            continue
    return ""


# ------------------------------------------------------------------ azioni
SYS_CMDS = {"sleep": ["rundll32.exe", "powrprof.dll,SetSuspendState 0,1,0"], "restart": ["shutdown", "/r", "/t", "15"],
            "shutdown": ["shutdown", "/s", "/t", "15"], "cancel": ["shutdown", "/a"], "logoff": ["shutdown", "/l"]}


def run_sys(v):
    if v == "monitor":
        U32.PostMessageW(0xFFFF, 0x0112, 0xF170, 2)  # spegne lo schermo
    elif v in SYS_CMDS:
        subprocess.Popen(SYS_CMDS[v], creationflags=NOWIN)
    else:
        raise ValueError("azione di sistema sconosciuta")


# ---------------------------------------------------------------------------------------------------------
# Applicazioni installate (anche Microsoft Store / UWP / MSIX) per creare scorciatoie senza cercare percorsi.
# Si avviano con «shell:AppsFolder\<AppID>», che funziona per qualunque app che compare nel menu Start.
# Tutto viene letto solo quando serve (apertura della categoria) e tenuto in cache: non pesa sul resto.
APPS = {"t": 0.0, "list": None, "loc": {}}
APP_LOCK = threading.Lock()
ICON_CACHE = {}
ICON_SEM = threading.Semaphore(2)  # al massimo 2 estrazioni di icone insieme: non pesa sul PC
_PS_APPS = r"""
$ErrorActionPreference='SilentlyContinue'
[Console]::OutputEncoding=[System.Text.Encoding]::UTF8
$pk=@{}
Get-AppxPackage | ForEach-Object { $pk[$_.PackageFamilyName]=$_.InstallLocation }
$r=@(Get-StartApps | ForEach-Object { $id=[string]$_.AppID; $loc=''; if($id -match '^([^!]+)!'){ $loc=[string]$pk[$Matches[1]] }; [pscustomobject]@{n=[string]$_.Name;id=$id;loc=$loc} })
ConvertTo-Json -InputObject $r -Compress
"""
_PS_ICON = r"""
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$i=[System.Drawing.Icon]::ExtractAssociatedIcon($env:RYGER_ICON_PATH)
$m=New-Object IO.MemoryStream
$i.ToBitmap().Save($m,[System.Drawing.Imaging.ImageFormat]::Png)
[Convert]::ToBase64String($m.ToArray())
"""
_KNOWN = {"{6D809377-6AF0-444B-8957-A3773F02200E}": ("ProgramFiles", ""),
          "{7C5A40EF-A0FB-4BFC-874A-C0F2E0B9FA8E}": ("ProgramFiles(x86)", ""),
          "{905E63B6-C1BF-494E-B29C-65B732D3D21A}": ("ProgramFiles", ""),
          "{F38BF404-1D43-42F2-9305-67DE0B28FC23}": ("SystemRoot", ""),
          "{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}": ("SystemRoot", "System32"),
          "{D65231B0-B2F1-4857-A4CE-A8E7C6EA7D27}": ("SystemRoot", "SysWOW64")}


def apps_list(force=False):
    """[(nome, id)] dei programmi del menu Start (tradizionali + Store). Restituisce (elenco, errore)."""
    if os.name != "nt":
        return [], "L'elenco delle applicazioni si legge solo su Windows."
    with APP_LOCK:
        if APPS["list"] is not None and not force and time.time() - APPS["t"] < 600:
            return APPS["list"], ""
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                                "-Command", _PS_APPS], capture_output=True, timeout=60, creationflags=NOWIN)
            txt = r.stdout.decode("utf-8", "replace").strip()
            data = json.loads(txt) if txt else []
            if isinstance(data, dict):
                data = [data]
            out, seen = [], set()
            for a in data:
                aid, name = str(a.get("id") or ""), str(a.get("n") or "").strip()
                if not aid or not name or aid in seen:
                    continue
                seen.add(aid)
                out.append({"n": name[:60], "id": aid[:300]})
                APPS["loc"][aid] = str(a.get("loc") or "")
            out.sort(key=lambda a: a["n"].lower())
            APPS["list"], APPS["t"] = out, time.time()
            return out, ""
        except Exception as e:
            return [], "Non riesco a leggere l'elenco dei programmi: %s" % e


def _png96(raw):
    from io import BytesIO
    from PIL import Image
    im = Image.open(BytesIO(raw)).convert("RGBA")
    im.thumbnail((96, 96))
    b = BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def _uwp_icon(loc):
    import glob
    import xml.etree.ElementTree as ET
    root = ET.parse(os.path.join(loc, "AppxManifest.xml")).getroot()
    logo = ""
    for el in root.iter():
        if el.tag.split("}")[-1] == "VisualElements":
            logo = el.get("Square44x44Logo") or el.get("Square150x150Logo") or el.get("SmallLogo") or ""
            break
    if not logo:
        return None
    base, ext = os.path.splitext(os.path.join(loc, logo.replace("/", os.sep)))
    cands = glob.glob(glob.escape(base) + "*.png")

    def score(f):
        n, sc = os.path.basename(f).lower(), 0
        m = re.search(r"targetsize-(\d+)", n)
        if m:
            sc += 50 - abs(int(m.group(1)) - 64) / 4.0   # meglio le versioni vicine a 64 px
        elif "scale-200" in n:
            sc += 30
        elif "scale-100" in n:
            sc += 20
        if "altform-unplated" in n and "lightunplated" not in n:
            sc += 5
        if "contrast" in n or "lightunplated" in n:
            sc -= 40
        return sc
    cands.sort(key=score, reverse=True)
    for f in cands[:3]:
        try:
            with open(f, "rb") as fh:
                return _png96(fh.read())
        except Exception:
            continue
    return None


def _classic_path(aid):
    m = re.match(r"^(\{[0-9A-Fa-f-]{36}\})[\\/](.*)$", aid)
    if m:
        k = _KNOWN.get(m.group(1).upper())
        if not k or not os.environ.get(k[0]):
            return None
        return os.path.join(os.environ[k[0]], k[1], m.group(2)) if k[1] else os.path.join(os.environ[k[0]], m.group(2))
    return aid if re.match(r"^[A-Za-z]:\\", aid) else None


def app_icon(aid):
    """Icona originale (PNG 96 px) di un programma dell'elenco, oppure None. Solo per id presenti nell'elenco."""
    if os.name != "nt":
        return None
    if APPS["list"] is None:
        apps_list()
    if aid not in APPS["loc"]:
        return None
    if aid in ICON_CACHE:
        return ICON_CACHE[aid]
    png = None
    try:
        loc = APPS["loc"][aid]
        if loc:
            png = _uwp_icon(loc)
        else:
            path = _classic_path(aid)
            if path and os.path.exists(path):
                env = dict(os.environ, RYGER_ICON_PATH=path)
                with ICON_SEM:
                    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                                        "-Command", _PS_ICON], capture_output=True, timeout=20, env=env,
                                       creationflags=NOWIN)
                import base64
                b64 = r.stdout.decode("ascii", "ignore").strip()
                if b64:
                    png = _png96(base64.b64decode(b64))
    except Exception:
        png = None
    if len(ICON_CACHE) > 400:
        ICON_CACHE.clear()
    ICON_CACHE[aid] = png
    return png


def run_button(b):
    t, v = b.get("t"), b.get("v", "")
    if t == "sys":
        run_sys(v)
    elif t == "keys":
        press(v)
    elif t == "lock":
        U32.LockWorkStation()
    elif t == "app":
        os.startfile(v)
    elif t == "url":
        webbrowser.open(v)


def do(d):
    a = d.get("a")
    if a == "vol":
        return set_master(v=d["v"])
    elif a == "mute":
        return set_master(toggle_mute=True)
    elif a == "app":
        set_app(d["pid"], v=d.get("v"), toggle_mute=bool(d.get("m")))
    elif a == "bright":
        bright_set(d["v"])
    elif a == "key":
        press(d["k"])
    elif a == "mm":
        mouse_move(d["dx"], d["dy"])
    elif a == "click":
        click(d.get("b", "l"), int(d.get("n", 1)))
    elif a == "drag":
        drag(d["s"])
    elif a == "scroll":
        scroll(d["d"])
    elif a == "lock":
        U32.LockWorkStation()
    elif a == "btn":
        run_button(CFG["bottoni"][int(d["i"])])
    elif a == "run":
        if d.get("t") not in ("keys", "app", "url", "lock", "sys"):
            raise ValueError("tipo di azione non valido")
        run_button({"t": d["t"], "v": str(d.get("v", ""))[:500]})
    elif a == "win":
        window_action(d["h"], d["w"])
    else:
        raise ValueError("azione sconosciuta")


# ------------------------------------------------------------------ rete
VIRTUAL = ("vethernet", "vmware", "virtualbox", "vbox", "hyper-v", "loopback", "bluetooth", "pseudo", "wsl", "docker")


def lan_ips():
    """Indirizzi IPv4 del PC, quelli di rete locale reale per primi. Elenco di (ip, scheda)."""
    res = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))  # nessun pacchetto inviato: serve solo la scheda di uscita
        main_ip = s.getsockname()[0]
        s.close()
    except Exception:
        main_ip = ""
    try:
        stats = psutil.net_if_stats()
        for nic, addrs in psutil.net_if_addrs().items():
            if nic in stats and not stats[nic].isup:
                continue
            for a in addrs:
                if a.family != socket.AF_INET:
                    continue
                ip = a.address
                if ip.startswith("127.") or ip.startswith("169.254."):
                    continue
                virt = any(v in nic.lower() for v in VIRTUAL)
                score = 0 if ip == main_ip else (1 if not virt else 2)
                res.append((score, ip, nic))
    except Exception:
        pass
    if main_ip and not any(r[1] == main_ip for r in res):
        res.append((0, main_ip, "rete"))
    res.sort(key=lambda r: (r[0], r[1]))
    seen, out = set(), []
    for _, ip, nic in res:
        if ip not in seen:
            seen.add(ip)
            out.append((ip, nic))
    return out


def fw_ok():
    if os.name != "nt":
        return True
    try:
        r = subprocess.run(["netsh", "advfirewall", "firewall", "show", "rule", "name=" + FW_NAME],
                           capture_output=True, text=True, timeout=8, creationflags=NOWIN)
        return r.returncode == 0 and bool(r.stdout.strip())
    except Exception:
        return False


def fw_open():
    """Crea le regole del firewall di Windows (chiede il permesso di amministratore)."""
    if os.name != "nt":
        return False
    cmd = ('/c netsh advfirewall firewall delete rule name="%s" >nul 2>&1 & '
           'netsh advfirewall firewall delete rule name="%s (ricerca)" >nul 2>&1 & '
           'netsh advfirewall firewall delete rule name="PC Screen Tasker" >nul 2>&1 & '
           'netsh advfirewall firewall delete rule name="PC Screen Tasker (ricerca)" >nul 2>&1 & '
           'netsh advfirewall firewall add rule name="%s" dir=in action=allow protocol=TCP localport=%d profile=any & '
           'netsh advfirewall firewall add rule name="%s (ricerca)" dir=in action=allow protocol=UDP localport=%d profile=any'
           % (FW_NAME, FW_NAME, FW_NAME, int(CFG["porta"]), FW_NAME, DISC_PORT))
    try:
        return ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", cmd, None, 0) > 32
    except Exception:
        return False


def autostart_get():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
            winreg.QueryValueEx(k, "RYGERNexusPanel")
            return True
    except Exception:
        return False


def autostart_set(on):
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run",
                            0, winreg.KEY_SET_VALUE) as k:
            if on:
                winreg.SetValueEx(k, "RYGERNexusPanel", 0, winreg.REG_SZ, '"%s" --min' % sys.executable)
            else:
                winreg.DeleteValue(k, "RYGERNexusPanel")
        return True
    except Exception:
        return False


def discovery_loop():
    """Risponde alla ricerca del telefono: «PCST?» → nome del PC e porta."""
    while True:
        s = None
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("", DISC_PORT))
            while True:
                data, addr = s.recvfrom(256)
                if data.strip() == b"PCST?" and CFG["rete"]:
                    msg = {"app": "PCST", "name": HOST, "port": int(CFG["porta"]), "ver": VERSION}
                    s.sendto(json.dumps(msg).encode("utf-8"), addr)
        except Exception:
            time.sleep(3)
        finally:
            try:
                if s:
                    s.close()
            except Exception:
                pass


# ------------------------------------------------------------------ server
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 60  # una connessione ferma (cavo scollegato, tablet in standby) libera il suo thread invece di accumularli
    disable_nagle_algorithm = True  # evita ritardi di ~40-200 ms per risposta (Nagle + ACK ritardato)
    wbufsize = 65536  # header e corpo partono insieme (flush automatico a fine richiesta)

    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, separators=(",", ":"))
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype if ctype.startswith("image/") else ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def authed(self):
        ok = secrets.compare_digest(norm(self.headers.get("X-Token", "")), norm(CFG["token"]))
        if ok:
            LAST_CLIENT[0] = time.time()
        return ok

    def do_GET(self):
        p = urlparse(self.path).path
        try:
            if p == "/":
                with open(PANEL, "rb") as f:
                    return self.send(200, f.read(), "text/html")
            if p in ("/license.txt", "/third-party.txt", "/notice.txt"):
                name = {"/license.txt": "LICENSE", "/third-party.txt": "THIRD_PARTY_NOTICES.md", "/notice.txt": "COPYRIGHT-NOTICE.txt"}[p]
                return self.send(200, legal_text(name) or "File non incluso in questa build.", "text/plain")
            if p in ("/logo.png", "/icon.png"):
                with open(os.path.join(RES, p[1:]), "rb") as f:
                    return self.send(200, f.read(), "image/png")
            if p == "/_show" and self.client_address[0] == "127.0.0.1":
                ACTIONS.append("show")
                return self.send(200, {"ok": True})
            if p == "/api/ping":
                return self.send(200, {"ok": True, "app": "RYGER-NEXUS", "auth": self.authed(), "name": HOST, "ver": VERSION})
            if not self.authed():
                return self.send(401, {"err": "token"})
            if p == "/api/stats":
                return self.send(200, STATS)
            if p == "/api/hw":
                ensure_hw()
                return self.send(200, {"ready": HW["ready"], "err": HW["err"], "data": HW["data"]})
            if p == "/api/info":
                o = HW["data"].get("os") or os_info()
                return self.send(200, {"name": HOST, "os": (o.get("name") or "") + (" " + o["version"] if o.get("version") else ""),
                                       "app": APP_NAME, "ver": VERSION, "build": o.get("build"), "cpu": platform.processor()[:60],
                                       "cores": psutil.cpu_count(logical=True),
                                       "ips": [i for i, _ in lan_ips()], "port": CFG["porta"]})
            if p == "/api/vol":
                return self.send(200, vol_get())
            if p == "/api/audio":
                st = audio_state()
                st["b"] = bright_get()
                return self.send(200, st)
            if p == "/api/windows":
                lst, err = list_windows()
                return self.send(200, {"list": lst, "err": err})
            if p == "/api/apps":
                lst, err = apps_list(force="refresh=1" in urlparse(self.path).query)
                return self.send(200, {"list": lst, "err": err})
            if p == "/api/appicon":
                png = app_icon((parse_qs(urlparse(self.path).query).get("id") or [""])[0])
                if png:
                    return self.send(200, png, "image/png")
                return self.send(404, {"err": "nessuna icona"})
            if p == "/api/buttons":
                return self.send(200, CFG["bottoni"])
            if p == "/api/ui":
                return self.send(200, dict(ui_get(), _revision=int(CFG.get("ui_revision", 0))))
            if p == "/api/ui/revision":
                return self.send(200, {"revision": int(CFG.get("ui_revision", 0))})
            self.send(404, {"err": "?"})
        except Exception as e:
            self.send(500, {"err": str(e)})

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            if not self.authed():
                return self.send(401, {"err": "token"})
            p = urlparse(self.path).path
            if p == "/api/do":
                res = do(data)
                return self.send(200, dict(res, ok=True) if isinstance(res, dict) else {"ok": True})
            elif p == "/api/buttons":
                CFG["bottoni"] = [{"l": str(b.get("l", ""))[:40], "e": str(b.get("e", ""))[:4],
                                   "t": b.get("t", "keys") if b.get("t") in ("keys", "app", "url", "lock", "sys") else "keys",
                                   "v": str(b.get("v", "")), "i": str(b.get("i", ""))[:300]}
                                  for b in data][:40]
                save_cfg()
            elif p == "/api/ui":
                ui_set(data)
                return self.send(200, {"ok": True, "revision": int(CFG.get("ui_revision", 0))})
            else:
                return self.send(404, {"err": "?"})
            self.send(200, {"ok": True})
        except Exception as e:
            self.send(500, {"err": str(e)})


class _Srv(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # su Windows il riuso permetterebbe due server sulla stessa porta


class Server:
    httpd = None

    def start(self):
        host = "0.0.0.0" if CFG["rete"] else "127.0.0.1"
        first, last_err = int(CFG["porta"]), None
        for port in [first] + [first + i for i in range(1, 11)]:
            try:
                self.httpd = _Srv((host, port), Handler)
            except OSError as e:
                self.httpd, last_err = None, e
                continue
            self.httpd.daemon_threads = True
            threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
            STATE["srv"] = ""
            if port != first:
                # la porta scelta era occupata da un altro programma: uso la prima libera e la ricordo
                # (telefono, ricerca automatica e firewall leggono sempre la porta attuale)
                CFG["porta"] = port
                save_cfg()
            return
        STATE["srv"] = "Impossibile avviare il server (porte occupate da altri programmi?): %s" % last_err

    def restart(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
        self.start()


SERVER = Server()


# ------------------------------------------------------------------ USB / adb
ADB_PATH = None


def find_adb():
    """adb.exe è incluso nell'exe: al primo avvio viene copiato in una cartella stabile."""
    global ADB_PATH
    if ADB_PATH and os.path.exists(ADB_PATH):
        return ADB_PATH
    names = ("adb.exe", "AdbWinApi.dll", "AdbWinUsbApi.dll")
    for src in (RES, BASE, os.path.join(BASE, "platform-tools")):
        if not os.path.exists(os.path.join(src, "adb.exe")):
            continue
        if FROZEN and src == RES:
            dst = os.path.join(os.environ.get("LOCALAPPDATA", BASE), "RYGERNexus", "adb")
            os.makedirs(dst, exist_ok=True)
            for n in names:
                a, b = os.path.join(src, n), os.path.join(dst, n)
                if os.path.exists(a) and (not os.path.exists(b) or os.path.getsize(a) != os.path.getsize(b)):
                    shutil.copy2(a, b)
            ADB_PATH = os.path.join(dst, "adb.exe")
        else:
            ADB_PATH = os.path.join(src, "adb.exe")
        return ADB_PATH
    return shutil.which("adb")


APK_NAME = "RYGER-NEXUS-MOBILE.apk"


def find_apk():
    """L'APK è incluso nell'exe (creato dalla stessa build): non si cerca altrove, così non può essere vecchio."""
    for d in (RES, BASE):
        p = os.path.join(d, APK_NAME)
        if os.path.exists(p):
            return p
    return None


def bundled_build():
    """Informazioni sulla build dell'APK incluso: {versionName, versionCode, apkSha256}."""
    for d in (RES, BASE):
        try:
            with open(os.path.join(d, "build.json"), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            continue
    return None


def _sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def apk_ready():
    """Restituisce (percorso, versionCode, errore). Controlla che l'APK sia quello descritto da build.json."""
    apk, info = find_apk(), bundled_build()
    if not apk:
        return None, 0, "APK non trovato nel programma (ricrea l'exe con GitHub)."
    if not info or "versionCode" not in info:
        return None, 0, "build.json mancante: non posso sapere quale versione dell'app sto per installare."
    if info.get("apkSha256") and _sha256(apk).lower() != str(info["apkSha256"]).lower():
        return None, 0, "L'APK incluso non corrisponde alla build (file alterato o vecchio)."
    return apk, int(info["versionCode"]), ""


def adb(*args, t=15):
    return subprocess.run([find_adb(), *args], capture_output=True, text=True, timeout=t, creationflags=NOWIN)


def devices():
    ready, other = [], []
    for line in adb("devices").stdout.splitlines()[1:]:
        p = line.split()
        if len(p) >= 2:
            (ready if p[1] == "device" else other).append(p[0])
    return ready, other


def parse_pkg(dump):
    """Da «dumpsys package» ricava (versionName, versionCode); (None, 0) se l'app non è installata."""
    name, code = None, 0
    for ln in dump.splitlines():
        ln = ln.strip()
        if ln.startswith("versionName=") and name is None:
            name = ln.split("=", 1)[1].strip()
        elif ln.startswith("versionCode=") and not code:
            try:
                code = int(ln.split("=", 1)[1].split()[0])
            except ValueError:
                pass
    return name, code


def phone_pkg(serial):
    return parse_pkg(adb("-s", serial, "shell", "dumpsys", "package", PACKAGE).stdout)


def install_on(serial, clean=False):
    """Installa/aggiorna l'APK incluso. Restituisce «ok:<versione>» oppure un messaggio d'errore chiaro."""
    apk, want, err = apk_ready()
    if err:
        return err
    have_name, have = phone_pkg(serial)
    if have >= want and not clean:
        STATE["conflict"] = None
        return "ok:%s" % (have_name or "")
    STATE["usb"] = "Installo l'app sul telefono… (se compare una richiesta, tocca Installa)"
    if clean and have_name is not None:
        adb("-s", serial, "uninstall", PACKAGE, t=60)
    r = adb("-s", serial, "install", "-r", apk, t=180)
    out = (r.stdout + r.stderr).strip()
    if "Success" not in out:
        if "INSTALL_FAILED_UPDATE_INCOMPATIBLE" in out or "signatures do not match" in out:
            STATE["conflict"] = serial
            return ("L'app sul telefono è firmata con un'altra chiave, quindi non si può aggiornare sopra. "
                    "Serve disinstallarla una volta: premi «Disinstalla e reinstalla» (si perdono solo le impostazioni dell'app sul telefono).")
        if "VERSION_DOWNGRADE" in out:
            return "Sul telefono c'è una versione più recente di quella inclusa nel programma."
        return "Installazione dell'app fallita: " + out[-160:]
    new_name, new_code = phone_pkg(serial)
    if new_code != want:
        return "Installazione non verificata: sul telefono risulta la versione %s invece della %s." % (new_code, want)
    STATE["conflict"] = None
    return "ok:%s" % (new_name or "")


def setup_phone(serial):
    port = str(CFG["porta"])
    res = install_on(serial)
    if not res.startswith("ok:"):
        return res
    adb("-s", serial, "reverse", "tcp:" + port, "tcp:" + port)
    ips = ", ".join(i for i, _ in lan_ips()) if CFG["rete"] else ""
    remote = CFG["remoto"].strip() or ips
    cmd = ["-s", serial, "shell", "am", "start", "-n", PACKAGE + "/.MainActivity",
           "--es", "token", CFG["token"], "--ei", "port", port]
    if remote:
        cmd += ["--es", "remote", remote.replace(" ", "")]
    adb("-s", serial, "shell", "input", "keyevent", "224")  # sveglia lo schermo
    out = adb(*cmd)
    if "Error" in (out.stdout + out.stderr):
        return "Telefono collegato, ma l'app non si avvia: premi «Reinstalla app sul telefono»."
    return "Telefono collegato via USB e pannello avviato."


def usb_watcher():
    known = set()
    while True:
        try:
            if not find_adb():
                STATE["usb"] = "adb.exe non trovato nel programma (ricrea l'exe con GitHub)."
                time.sleep(3)
                continue
            ready, other = devices()
            known.intersection_update(ready)
            for s in ready:
                if s not in known:
                    STATE["usb"] = setup_phone(s)
                    known.add(s)
            if not ready:
                STATE["usb"] = ("Telefono non autorizzato: sul telefono tocca «Consenti debug USB»."
                                if other else "Nessun telefono collegato con il cavo USB.")
        except Exception as e:
            STATE["usb"] = "Errore USB: %s" % e
        # adb è un processo esterno: polling troppo frequente compete con WMI
        # e con l'interfaccia Windows, soprattutto all'inizio della sessione.
        time.sleep(6)


def install_apk(clean=False):
    """Pulsante «Reinstalla app»: forza l'installazione (con disinstallazione se clean=True)."""
    try:
        ready, _ = devices()
        if not ready:
            STATE["usb"] = "Nessun telefono pronto: collega il cavo e autorizza il debug USB."
            return
        for s in ready:
            res = install_on(s, clean=clean)
            STATE["usb"] = ("App aggiornata (versione %s)." % res[3:]) if res.startswith("ok:") else res
    except Exception as e:
        STATE["usb"] = "Errore: %s" % e


# ------------------------------------------------------------------ finestra del programma
PAL = {
    "dark": {"bg": "#0a0614", "sf": "#140f2b", "sf2": "#1e1840", "ln": "#3a2f7a", "tx": "#eaf6ff", "mu": "#8d86b8",
             "ac": "#00f0ff", "ac2": "#ff2bd6", "ok": "#39ff9a", "er": "#ff3b6b", "wa": "#fcee0a",
             "btn": "#00f0ff", "btnfg": "#06121a"},
    "light": {"bg": "#f3f5ff", "sf": "#ffffff", "sf2": "#e6e9ff", "ln": "#c3c8f0", "tx": "#14112e", "mu": "#5f5a8c",
              "ac": "#0092b8", "ac2": "#e0148c", "ok": "#00a35a", "er": "#e0143c", "wa": "#b87a00",
              "btn": "#e0148c", "btnfg": "#ffffff"},
}


def gui(start_min=False):
    import tkinter as tk
    from tkinter import messagebox

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # testo nitido sugli schermi ad alta risoluzione
    except Exception:
        pass
    root = tk.Tk()
    root.title(APP_NAME + " " + VERSION)
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    ww, wh = min(680, max(520, sw - 120)), min(820, max(420, sh - 140))   # mai più grande dello schermo
    root.geometry("%dx%d+%d+%d" % (ww, wh, max(0, (sw - ww) // 2), max(0, (sh - wh) // 3)))
    root.minsize(420, 320)   # finestra ridimensionabile e ingrandibile: il contenuto scorre
    root.resizable(True, True)
    for path in (os.path.join(RES, "icon.png"), os.path.join(BASE, "icon.png")):
        if os.path.exists(path):
            try:
                root._icon = tk.PhotoImage(file=path)
                root.iconphoto(True, root._icon)
            except Exception:
                pass
            break
    for path in (os.path.join(RES, "icon.ico"), os.path.join(BASE, "icon.ico")):
        if os.path.exists(path) and os.name == "nt":
            try:
                root.iconbitmap(path)
            except Exception:
                pass
            break
    # ---- area di notifica (icona vicino all'orologio) e chiusura con conferma
    tray = {"icon": None, "told": False}

    def tray_start():
        if not pystray:
            return
        try:
            img = None
            for path in (os.path.join(RES, "icon.png"), os.path.join(BASE, "icon.png")):
                if os.path.exists(path):
                    img = Image.open(path)
                    break
            if img is None:
                return
            menu = pystray.Menu(
                pystray.MenuItem("Apri RYGER NEXUS PANEL", lambda i, it: ACTIONS.append("show"), default=True),
                pystray.MenuItem("Apri il pannello sul PC", lambda i, it: ACTIONS.append("browser")),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Esci", lambda i, it: ACTIONS.append("quit")))
            ic = pystray.Icon("RYGERNexusPanel", img, APP_NAME + " (attivo)", menu)
            ic.run_detached()
            tray["icon"] = ic
            if start_min:
                root.withdraw()
        except Exception:
            tray["icon"] = None

    def show_window():
        root.deiconify()
        try:
            root.state("normal")
        except Exception:
            pass
        root.lift()
        root.focus_force()

    def hide_to_tray():
        root.withdraw()
        ic = tray["icon"]
        if ic is not None and not tray["told"]:
            tray["told"] = True
            try:
                ic.notify("Il pannello resta attivo in background. Clic destro sull'icona per chiuderlo.", APP_NAME)
            except Exception:
                pass

    def quit_all():
        try:
            if tray["icon"] is not None:
                tray["icon"].stop()
        except Exception:
            pass
        try:
            SERVER.httpd and SERVER.httpd.shutdown()
        except Exception:
            pass
        try:
            root.destroy()
        finally:
            os._exit(0)

    def on_close():
        act = CFG.get("close_action", "ask")
        if tray["icon"] is None:
            return quit_all() if messagebox.askyesno(APP_NAME, "Chiudere RYGER NEXUS PANEL? Il telefono non potrà più collegarsi.") else None
        if act == "tray":
            return hide_to_tray()
        if act == "quit":
            return quit_all()
        P = PAL.get(CFG.get("gui_theme", "dark"), PAL["dark"])
        dlg = tk.Toplevel(root)
        dlg.title(APP_NAME)
        dlg.configure(bg=P["bg"])
        dlg.resizable(False, False)
        dlg.transient(root)
        dlg.geometry("+%d+%d" % (root.winfo_x() + 90, root.winfo_y() + 160))
        tk.Label(dlg, text="Cosa vuoi fare?", bg=P["bg"], fg=P["tx"], font=("Segoe UI", 14, "bold")).pack(padx=26, pady=(20, 4))
        tk.Label(dlg, text="Se lo tieni in background il telefono può continuare a collegarsi.", bg=P["bg"], fg=P["mu"],
                 font=("Segoe UI", 10), wraplength=360).pack(padx=26)
        remember = tk.BooleanVar(value=False)

        def choose(what):
            if remember.get() and what in ("tray", "quit"):
                CFG["close_action"] = what
                save_cfg()
            dlg.destroy()
            if what == "tray":
                hide_to_tray()
            elif what == "quit":
                quit_all()

        def mk(text, what, primary=False):
            bg, fg = (P["btn"], P["btnfg"]) if primary else (P["sf2"], P["tx"])
            tk.Button(dlg, text=text, command=lambda: choose(what), bg=bg, fg=fg, activebackground=P["ac2"], activeforeground="#ffffff",
                      relief="flat", bd=0, padx=14, pady=9, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(fill="x", padx=26, pady=(10, 0))

        mk("Tieni in background (icona vicino all'orologio)", "tray", True)
        mk("Chiudi del tutto", "quit")
        mk("Annulla", "cancel")
        tk.Checkbutton(dlg, text="Ricorda la scelta", variable=remember, bg=P["bg"], fg=P["mu"], selectcolor=P["sf2"],
                       activebackground=P["bg"], activeforeground=P["tx"], font=("Segoe UI", 10)).pack(pady=(10, 18))
        dlg.grab_set()

    # La creazione dell'icona di notifica usa API di sistema: eseguirla
    # soltanto dopo il primo disegno dell'interfaccia.
    root.after(1200, tray_start)
    root.protocol("WM_DELETE_WINDOW", on_close)
    if start_min:
        if tray["icon"] is not None:
            root.withdraw()
        else:
            root.iconify()

    # ---- contenuto scorrevole (rotellina, barra laterale e tastiera) anche con la finestra ridotta
    shell = tk.Frame(root)
    shell.pack(fill="both", expand=True)
    canvas = tk.Canvas(shell, highlightthickness=0, bd=0)
    vsb = tk.Scrollbar(shell, orient="vertical", command=canvas.yview, width=14)
    canvas.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    holder = tk.Frame(canvas)
    win_id = canvas.create_window((0, 0), window=holder, anchor="nw")

    def _on_holder(_e=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def _on_canvas(e):
        canvas.itemconfigure(win_id, width=e.width)
        _on_holder()

    holder.bind("<Configure>", _on_holder)
    canvas.bind("<Configure>", _on_canvas)

    def _wheel(e):
        w = e.widget
        try:
            if w.winfo_toplevel() is not root:
                return                      # finestre secondarie (licenza, dialoghi): scorrono da sole
            if w.winfo_class() in ("Text", "Listbox"):
                return                      # controlli con scorrimento interno
        except Exception:
            return
        if canvas.yview() == (0.0, 1.0):
            return                          # niente da scorrere
        step = -1 if (getattr(e, "delta", 0) > 0 or getattr(e, "num", 0) == 4) else 1
        canvas.yview_scroll(step * 3, "units")
        return "break"

    for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
        root.bind_all(ev, _wheel, add="+")
    root.bind_all("<Prior>", lambda e: canvas.yview_scroll(-1, "pages"), add="+")
    root.bind_all("<Next>", lambda e: canvas.yview_scroll(1, "pages"), add="+")
    V = {}
    FW = {"ok": None}

    def fw_loop():
        while True:
            FW["ok"] = fw_ok()
            time.sleep(60)

    fw_timer = threading.Timer(5, fw_loop)
    fw_timer.daemon = True
    fw_timer.start()

    def show_text(title, text):
        """Finestra con testo lungo, scorrevole (rotellina e barra)."""
        P = PAL.get(CFG.get("gui_theme", "dark"), PAL["dark"])
        d = tk.Toplevel(root)
        d.title(title)
        d.geometry("760x560")
        d.configure(bg=P["bg"])
        d.transient(root)
        fr = tk.Frame(d, bg=P["bg"])
        fr.pack(fill="both", expand=True, padx=10, pady=10)
        sb = tk.Scrollbar(fr, width=14)
        sb.pack(side="right", fill="y")
        t = tk.Text(fr, wrap="word", bg=P["sf"], fg=P["tx"], insertbackground=P["tx"], relief="flat",
                    font=("Consolas", 10), yscrollcommand=sb.set, padx=10, pady=8)
        t.pack(side="left", fill="both", expand=True)
        sb.configure(command=t.yview)
        t.insert("1.0", text or "File non incluso in questa build.")
        t.configure(state="disabled")
        tk.Button(d, text="Chiudi", command=d.destroy, bg=P["btn"], fg=P["btnfg"], relief="flat", bd=0, padx=18, pady=8,
                  font=("Segoe UI", 10, "bold")).pack(pady=(0, 10))

    def show_about():
        P = PAL.get(CFG.get("gui_theme", "dark"), PAL["dark"])
        d = tk.Toplevel(root)
        d.title("Informazioni — " + APP_NAME)
        d.configure(bg=P["bg"])
        d.resizable(False, False)
        d.transient(root)
        if getattr(root, "_icon", None):
            lg = root._icon.subsample(3, 3)
            lab = tk.Label(d, image=lg, bg=P["bg"])
            lab.image = lg
            lab.pack(pady=(16, 4))
        tk.Label(d, text=APP_NAME, bg=P["bg"], fg=P["tx"], font=("Segoe UI", 16, "bold")).pack()
        tk.Label(d, text="Versione " + VERSION, bg=P["bg"], fg=P["ac"], font=("Segoe UI", 10, "bold")).pack()
        tk.Label(d, text=TAGLINE, bg=P["bg"], fg=P["ac2"], font=("Segoe UI", 10)).pack(pady=(2, 8))
        body = (COPYRIGHT + "\nLicensed under the GNU General Public License v3.0.\n\n"
                "Software libero: puoi usarlo, studiarlo, modificarlo e ridistribuirlo secondo la GPL-3.0.\n"
                "Viene fornito SENZA ALCUNA GARANZIA, nei limiti consentiti dalla legge.\n\n"
                "Codice sorgente: " + REPO_URL)
        tk.Label(d, text=body, bg=P["bg"], fg=P["tx"], font=("Segoe UI", 10), justify="center", wraplength=420).pack(padx=24)
        row = tk.Frame(d, bg=P["bg"])
        row.pack(pady=14)

        def mk(text, cmd, prim=False):
            bg, fg = (P["btn"], P["btnfg"]) if prim else (P["sf2"], P["tx"])
            tk.Button(row, text=text, command=cmd, bg=bg, fg=fg, relief="flat", bd=0, padx=12, pady=7,
                      font=("Segoe UI", 10, "bold"), cursor="hand2").pack(side="left", padx=4)

        mk("Licenza GPL-3.0", lambda: show_text("Licenza GNU GPL v3.0", legal_text("LICENSE")), True)
        mk("Componenti di terze parti", lambda: show_text("Componenti di terze parti", legal_text("THIRD_PARTY_NOTICES.md")))
        mk("Chiudi", d.destroy)

    def do_clean():
        if messagebox.askyesno(APP_NAME, "L'app sul telefono è firmata con un'altra chiave e va disinstallata una volta.\n"
                               "Si perdono solo le impostazioni dell'app sul telefono (codice e preferenze locali): "
                               "la Home e i widget restano salvati sul PC.\n\nProcedo?"):
            threading.Thread(target=install_apk, kwargs={"clean": True}, daemon=True).start()

    def build():
        for w in holder.winfo_children():
            w.destroy()
        P = PAL.get(CFG.get("gui_theme", "dark"), PAL["dark"])
        root.configure(bg=P["bg"])
        shell.configure(bg=P["bg"])
        canvas.configure(bg=P["bg"])
        vsb.configure(bg=P["sf2"], troughcolor=P["bg"], activebackground=P["ac"], bd=0, relief="flat")
        holder.configure(bg=P["bg"])
        F = ("Segoe UI", 10)
        FB = ("Segoe UI", 10, "bold")

        def card(title):
            outer = tk.Frame(holder, bg=P["ac"], padx=0, pady=0)
            outer.pack(fill="x", padx=16, pady=(0, 10))
            inner = tk.Frame(outer, bg=P["sf"], padx=14, pady=10)
            inner.pack(fill="x", padx=(3, 0))
            tk.Label(inner, text=title.upper(), bg=P["sf"], fg=P["ac"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
            return inner

        def button(parent, text, cmd, primary=False):
            bg, fg = (P["btn"], P["btnfg"]) if primary else (P["sf2"], P["tx"])
            b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, activebackground=P["ac2"],
                          activeforeground="#ffffff", relief="flat", bd=0, padx=14, pady=7, font=FB, cursor="hand2")
            return b

        # intestazione
        head = tk.Frame(holder, bg=P["bg"])
        head.pack(fill="x", padx=16, pady=(14, 10))
        if getattr(root, "_icon", None):
            small = root._icon.subsample(4, 4)
            lab = tk.Label(head, image=small, bg=P["bg"])
            lab.image = small
            lab.pack(side="left", padx=(0, 12))
        col = tk.Frame(head, bg=P["bg"])
        col.pack(side="left")
        tk.Label(col, text="RYGER NEXUS PANEL", bg=P["bg"], fg=P["tx"], font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(col, text=TAGLINE + " · v" + VERSION, bg=P["bg"], fg=P["ac2"], font=F).pack(anchor="w")

        def toggle_theme():
            CFG["gui_theme"] = "light" if CFG.get("gui_theme", "dark") == "dark" else "dark"
            save_cfg()
            build()

        button(head, "ⓘ Informazioni", show_about).pack(side="right", padx=(0, 8))
        button(head, "☀ Tema chiaro" if CFG.get("gui_theme", "dark") == "dark" else "☾ Tema scuro", toggle_theme).pack(side="right")

        # stato
        c = card("Stato del collegamento")
        V["usb"], V["srv"] = tk.StringVar(), tk.StringVar()
        r1 = tk.Frame(c, bg=P["sf"]); r1.pack(fill="x", pady=(6, 0))
        V["dot1"] = tk.Label(r1, text="●", bg=P["sf"], fg=P["mu"], font=FB); V["dot1"].pack(side="left")
        tk.Label(r1, textvariable=V["usb"], bg=P["sf"], fg=P["tx"], font=FB, wraplength=560, justify="left").pack(side="left", padx=6)
        r2 = tk.Frame(c, bg=P["sf"]); r2.pack(fill="x", pady=(4, 0))
        V["dot2"] = tk.Label(r2, text="●", bg=P["sf"], fg=P["mu"], font=FB); V["dot2"].pack(side="left")
        tk.Label(r2, textvariable=V["srv"], bg=P["sf"], fg=P["tx"], font=F, wraplength=560, justify="left").pack(side="left", padx=6)

        # codice
        c = card("Codice di accesso")
        tk.Label(c, text="Da inserire sul tablet/telefono se non usi il cavo USB:", bg=P["sf"], fg=P["mu"], font=F).pack(anchor="w", pady=(4, 6))
        row = tk.Frame(c, bg=P["sf"]); row.pack(fill="x")
        V["code"] = tk.StringVar(value=show_code(CFG["token"]))
        e = tk.Entry(row, textvariable=V["code"], state="readonly", readonlybackground=P["sf2"], fg=P["ac"],
                     font=("Consolas", 26, "bold"), justify="center", relief="flat", width=11)
        e.pack(side="left", ipady=6)

        def copy():
            root.clipboard_clear()
            root.clipboard_append(show_code(CFG["token"]))

        def regen():
            if messagebox.askyesno("Nuovo codice", "Il telefono dovrà essere ricollegato (via USB o con il nuovo codice). Continuare?"):
                CFG["token"] = new_code()
                V["code"].set(show_code(CFG["token"]))
                save_cfg()

        button(row, "Copia", copy, True).pack(side="left", padx=(10, 4))
        button(row, "Nuovo codice", regen).pack(side="left", padx=4)

        # wifi
        c = card("Wi-Fi e rete locale")
        rete = tk.BooleanVar(value=CFG["rete"])
        remoto = tk.StringVar(value=CFG["remoto"])

        def apply(*_):
            CFG["rete"], CFG["remoto"] = rete.get(), remoto.get().strip()
            save_cfg()
            SERVER.restart()

        tk.Checkbutton(c, text="Consenti il collegamento da Wi-Fi / rete locale", variable=rete, command=apply,
                       bg=P["sf"], fg=P["tx"], selectcolor=P["sf2"], activebackground=P["sf"], activeforeground=P["tx"],
                       font=FB).pack(anchor="w", pady=(6, 2))
        V["ips"] = tk.StringVar()
        tk.Label(c, textvariable=V["ips"], bg=P["sf"], fg=P["tx"], font=("Consolas", 10), justify="left", wraplength=580).pack(anchor="w", pady=(2, 4))
        r3 = tk.Frame(c, bg=P["sf"]); r3.pack(fill="x", pady=(2, 2))
        V["fw"] = tk.StringVar()
        V["fwl"] = tk.Label(r3, textvariable=V["fw"], bg=P["sf"], fg=P["mu"], font=FB, wraplength=360, justify="left")
        V["fwl"].pack(side="left")

        def do_fw():
            if fw_open():
                V["fw"].set("Conferma la finestra di Windows (amministratore)…")
            else:
                V["fw"].set("Operazione annullata.")
            FW["ok"] = None

        button(r3, "Sblocca firewall", do_fw, True).pack(side="right")
        tk.Label(c, text="Il telefono trova il PC da solo se è sulla stessa rete Wi-Fi. Per reti diverse (5G) serve una VPN.",
                 bg=P["sf"], fg=P["mu"], font=F, wraplength=580, justify="left").pack(anchor="w", pady=(4, 6))
        tk.Label(c, text="Indirizzo personalizzato (facoltativo, es. IP della VPN):", bg=P["sf"], fg=P["mu"], font=F).pack(anchor="w")
        r4 = tk.Frame(c, bg=P["sf"]); r4.pack(fill="x", pady=(2, 2))
        tk.Entry(r4, textvariable=remoto, bg=P["sf2"], fg=P["tx"], insertbackground=P["tx"], relief="flat", font=F).pack(side="left", fill="x", expand=True, ipady=5)
        button(r4, "Salva", apply).pack(side="left", padx=(8, 0))

        # strumenti
        c = card("Strumenti")
        r5 = tk.Frame(c, bg=P["sf"]); r5.pack(fill="x", pady=(6, 4))
        button(r5, "Apri il pannello sul PC", lambda: webbrowser.open("http://127.0.0.1:%s/?t=%s" % (CFG["porta"], CFG["token"]))).pack(side="left")
        button(r5, "Reinstalla app sul telefono", lambda: threading.Thread(target=install_apk, daemon=True).start()).pack(side="left", padx=8)
        r6 = tk.Frame(c, bg=P["sf"]); r6.pack(fill="x", pady=(4, 2))
        tk.Label(r6, text="Quando chiudo la finestra:", bg=P["sf"], fg=P["tx"], font=F).pack(side="left")
        names = {"ask": "Chiedi ogni volta", "tray": "Tieni in background", "quit": "Chiudi del tutto"}
        inv = {v: k for k, v in names.items()}
        ca = tk.StringVar(value=names.get(CFG.get("close_action", "ask"), names["ask"]))

        def set_ca(*_):
            CFG["close_action"] = inv[ca.get()]
            save_cfg()

        om = tk.OptionMenu(r6, ca, *names.values(), command=set_ca)
        om.configure(bg=P["sf2"], fg=P["tx"], activebackground=P["ac2"], activeforeground="#ffffff", relief="flat", bd=0,
                     highlightthickness=0, font=F)
        om["menu"].configure(bg=P["sf2"], fg=P["tx"], font=F)
        om.pack(side="left", padx=8)
        V["clean"] = button(c, "Disinstalla e reinstalla l'app sul telefono (una volta)", do_clean)
        auto = tk.BooleanVar(value=autostart_get())

        def do_auto():
            if not autostart_set(auto.get()):
                messagebox.showwarning(APP_NAME, "Non riesco a modificare l'avvio automatico.")
                auto.set(not auto.get())

        if os.name == "nt" and FROZEN:
            tk.Checkbutton(c, text="Avvia RYGER NEXUS PANEL insieme a Windows", variable=auto, command=do_auto,
                           bg=P["sf"], fg=P["tx"], selectcolor=P["sf2"], activebackground=P["sf"], activeforeground=P["tx"],
                           font=F).pack(anchor="w", pady=(2, 0))
        tk.Label(holder, text="Con la X il programma può restare attivo vicino all'orologio (freccetta ^ della barra di Windows).",
                 bg=P["bg"], fg=P["mu"], font=F, wraplength=600).pack(pady=(2, 8))
        tick()

    ip_cache = {"at": 0.0, "items": [], "busy": False}

    def refresh_ips():
        try:
            ip_cache["items"] = lan_ips()
            ip_cache["at"] = time.monotonic()
        finally:
            ip_cache["busy"] = False

    def tick():
        try:
            P = PAL.get(CFG.get("gui_theme", "dark"), PAL["dark"])
            usb = STATE["usb"]
            V["usb"].set(usb)
            cb = V.get("clean")
            if cb is not None:
                if STATE.get("conflict") and not cb.winfo_ismapped():
                    cb.pack(anchor="w", pady=(6, 2))
                elif not STATE.get("conflict") and cb.winfo_ismapped():
                    cb.pack_forget()
            good = usb.startswith("Telefono collegato") or usb.startswith("App installata")
            V["dot1"].configure(fg=P["ok"] if good else (P["er"] if "fallit" in usb or "Errore" in usb else P["wa"]))
            if STATE["srv"]:
                V["srv"].set(STATE["srv"]); V["dot2"].configure(fg=P["er"])
            elif CFG["rete"]:
                V["srv"].set("Server attivo in rete sulla porta %s." % CFG["porta"]); V["dot2"].configure(fg=P["ok"])
            else:
                V["srv"].set("Solo cavo USB (Wi-Fi disattivato)."); V["dot2"].configure(fg=P["wa"])
            # Le interfacce di rete non cambiano ogni 700 ms: evitare scansioni
            # ripetute sul thread grafico di Tkinter.
            if time.monotonic() - ip_cache["at"] > 30 and not ip_cache["busy"]:
                ip_cache["busy"] = True
                threading.Thread(target=refresh_ips, daemon=True).start()
            ips = ip_cache["items"]
            V["ips"].set("\n".join("%s:%s   (%s)" % (i, CFG["porta"], n) for i, n in ips[:4]) or "Nessuna rete locale rilevata.")
            if FW["ok"] is None:
                pass
            elif FW["ok"]:
                V["fw"].set("Firewall: regola presente ✔"); V["fwl"].configure(fg=P["ok"])
            else:
                V["fw"].set("Firewall: Windows può bloccare il Wi-Fi.\nPremi «Sblocca firewall» (una volta sola)."); V["fwl"].configure(fg=P["er"])
        except Exception:
            pass

    def loop():
        tick()
        while ACTIONS:
            a = ACTIONS.pop(0)
            if a == "show":
                show_window()
            elif a == "browser":
                webbrowser.open("http://127.0.0.1:%s/?t=%s" % (CFG["porta"], CFG["token"]))
            elif a == "quit":
                quit_all()
        root.after(700, loop)

    build()
    loop()
    root.mainloop()


_MUTEX = None


def already_running():
    """True se un'altra copia del programma è già attiva (anche in background)."""
    global _MUTEX
    if os.name != "nt":
        return False
    try:
        _MUTEX = ctypes.windll.kernel32.CreateMutexW(None, False, "Local\\RYGERNexusPanel_single")
        return ctypes.windll.kernel32.GetLastError() == 183  # ERROR_ALREADY_EXISTS
    except Exception:
        return False


def main():
    if "--headless" not in sys.argv and already_running():
        try:
            import urllib.request
            urllib.request.urlopen("http://127.0.0.1:%s/_show" % CFG["porta"], timeout=3).read()
        except Exception:
            try:
                ctypes.windll.user32.MessageBoxW(0, "RYGER NEXUS PANEL è già in esecuzione (controlla le icone nascoste vicino all'orologio).", APP_NAME, 0x40)
            except Exception:
                pass
        return
    threading.Thread(target=sampler, daemon=True).start()
    threading.Thread(target=discovery_loop, daemon=True).start()
    SERVER.start()
    # Avvio dilazionato: evitare che adb, WMI, processi e sensori avviino
    # contemporaneamente sottoprocessi e interrogazioni costose.
    for delay, fn in ((1, usb_watcher), (3, procs_loop), (6, temps_loop)):
        timer = threading.Timer(delay, lambda task=fn: threading.Thread(target=task, daemon=True).start())
        timer.daemon = True
        timer.start()
    if "--headless" in sys.argv:
        print("%s %s in ascolto su porta %s, codice %s" % (APP_NAME, VERSION, CFG["porta"], show_code(CFG["token"])))
        while True:
            time.sleep(60)
    gui(start_min="--min" in sys.argv)


if __name__ == "__main__":
    main()
