"""Windows-only integration; every call fails safely."""
import ctypes, logging, sys

def blur(hwnd, on, tint, frost, w, h, radius):
    if sys.platform != "win32":
        return
    try:
        class Accent(ctypes.Structure):
            _fields_ = [("state", ctypes.c_int), ("flags", ctypes.c_int),
                        ("color", ctypes.c_uint), ("anim", ctypes.c_int)]
        class Data(ctypes.Structure):
            _fields_ = [("attr", ctypes.c_int), ("data", ctypes.c_void_p), ("size", ctypes.c_size_t)]
        r, g, b = tint
        a = Accent(4 if on else 0, 0, (int(frost * 2.0) << 24) | (b << 16) | (g << 8) | r, 0)
        d = Data(19, ctypes.cast(ctypes.byref(a), ctypes.c_void_p), ctypes.sizeof(a))
        u, gdi = ctypes.windll.user32, ctypes.windll.gdi32
        hwnd = ctypes.c_void_p(hwnd)
        u.SetWindowCompositionAttribute(hwnd, ctypes.byref(d))
        # clip the blur to the rounded shape
        rgn = gdi.CreateRoundRectRgn(0, 0, w + 1, h + 1, radius * 2, radius * 2) if on else None
        u.SetWindowRgn(hwnd, ctypes.c_void_p(rgn) if rgn else None, True)
    except Exception:
        logging.exception("Blur unavailable")

def hide_from_capture(hwnd, on):
    """Lets us grab the screen behind the clock. False if unsupported."""
    if sys.platform != "win32":
        return False
    try:
        return bool(ctypes.windll.user32.SetWindowDisplayAffinity(ctypes.c_void_p(hwnd), 0x11 if on else 0))
    except Exception:
        logging.exception("Refraction unavailable")
        return False

def autostart(on):
    if sys.platform != "win32":
        return
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE) as k:
            if on:
                cmd = f'"{sys.executable}"'
                if not getattr(sys, "frozen", False):
                    cmd += f' "{sys.argv[0]}"'
                winreg.SetValueEx(k, "AquaClock", 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(k, "AquaClock")
                except FileNotFoundError:
                    pass
    except OSError:
        logging.exception("Autostart failed")
