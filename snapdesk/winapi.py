"""The windows on a Windows desktop: list, photograph, minimise, restore (ctypes only)."""
import ctypes
from ctypes import byref, sizeof, wintypes

GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW, WS_EX_APPWINDOW, WS_EX_NOACTIVATE = 0x80, 0x40000, 0x08000000
GW_OWNER = 4
DWMWA_EXTENDED_FRAME_BOUNDS, DWMWA_CLOAKED = 9, 14
SW_SHOWMINNOACTIVE, SW_RESTORE = 7, 9
PW_RENDERFULLCONTENT = 2
SHELL_CLASSES = {'Progman', 'WorkerW', 'Shell_TrayWnd', 'Shell_SecondaryTrayWnd'}


class BitmapInfo(ctypes.Structure):
    _fields_ = [('biSize', wintypes.DWORD), ('biWidth', wintypes.LONG),
                ('biHeight', wintypes.LONG), ('biPlanes', wintypes.WORD),
                ('biBitCount', wintypes.WORD), ('biCompression', wintypes.DWORD),
                ('biSizeImage', wintypes.DWORD), ('biXPelsPerMeter', wintypes.LONG),
                ('biYPelsPerMeter', wintypes.LONG), ('biClrUsed', wintypes.DWORD),
                ('biClrImportant', wintypes.DWORD), ('colors', wintypes.DWORD * 3)]


class System:
    def __init__(self):
        self.user = ctypes.WinDLL('user32', use_last_error=True)
        self.gdi = ctypes.WinDLL('gdi32')
        self.dwm = ctypes.WinDLL('dwmapi')
        # handles are pointer sized: without these, ctypes would cut them to 32 bits
        H, P, I, U = wintypes.HANDLE, ctypes.c_void_p, ctypes.c_int, wintypes.UINT
        self.enum_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, H, wintypes.LPARAM)
        for library, name, result, args in (
                (self.user, 'EnumWindows', wintypes.BOOL, [self.enum_proc, wintypes.LPARAM]),
                (self.user, 'IsWindow', wintypes.BOOL, [H]),
                (self.user, 'IsWindowVisible', wintypes.BOOL, [H]),
                (self.user, 'IsIconic', wintypes.BOOL, [H]),
                (self.user, 'GetWindow', H, [H, U]),
                (self.user, 'GetWindowLongW', wintypes.LONG, [H, I]),
                (self.user, 'SetWindowLongW', wintypes.LONG, [H, I, wintypes.LONG]),
                (self.user, 'GetClassNameW', I, [H, wintypes.LPWSTR, I]),
                (self.user, 'GetWindowRect', wintypes.BOOL, [H, P]),
                (self.user, 'ShowWindow', wintypes.BOOL, [H, I]),
                (self.user, 'GetWindowDC', H, [H]),
                (self.user, 'ReleaseDC', I, [H, H]),
                (self.user, 'PrintWindow', wintypes.BOOL, [H, H, U]),
                (self.gdi, 'CreateCompatibleDC', H, [H]),
                (self.gdi, 'CreateCompatibleBitmap', H, [H, I, I]),
                (self.gdi, 'SelectObject', H, [H, H]),
                (self.gdi, 'GetDIBits', I, [H, H, U, U, P, P, U]),
                (self.gdi, 'DeleteObject', wintypes.BOOL, [H]),
                (self.gdi, 'DeleteDC', wintypes.BOOL, [H]),
                (self.dwm, 'DwmGetWindowAttribute', ctypes.c_long,
                 [H, wintypes.DWORD, P, wintypes.DWORD])):
            function = getattr(library, name)
            function.restype, function.argtypes = result, args

    def make_dpi_aware(self):
        """Real pixels on scaled screens (per monitor, version 2)."""
        try:
            call = self.user.SetProcessDpiAwarenessContext
            call.argtypes = [ctypes.c_void_p]
            call(ctypes.c_void_p(-4))
        except AttributeError:
            self.user.SetProcessDPIAware()

    def _is_app_window(self, hwnd):
        if not self.user.IsWindowVisible(hwnd) or self.user.IsIconic(hwnd):
            return False
        style = self.user.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if not style & WS_EX_APPWINDOW:
            if style & (WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE):
                return False
        name = ctypes.create_unicode_buffer(64)
        self.user.GetClassNameW(hwnd, name, 64)
        if name.value in SHELL_CLASSES:
            return False
        cloaked = wintypes.DWORD()      # other virtual desktop, suspended store app
        self.dwm.DwmGetWindowAttribute(hwnd, DWMWA_CLOAKED, byref(cloaked), sizeof(cloaked))
        if cloaked.value:
            return False
        left, top, right, bottom = self.frame(hwnd)
        return right - left > 1 and bottom - top > 1

    def windows(self):
        """Handles of the windows on screen, top one first."""
        found = []

        def visit(hwnd, _):
            if self._is_app_window(hwnd):
                found.append(hwnd)
            return True

        self.user.EnumWindows(self.enum_proc(visit), 0)
        return found

    def frame(self, hwnd):
        """The visible rectangle, without the invisible resize border."""
        rect = wintypes.RECT()
        if self.dwm.DwmGetWindowAttribute(
                hwnd, DWMWA_EXTENDED_FRAME_BOUNDS, byref(rect), sizeof(rect)):
            self.user.GetWindowRect(hwnd, byref(rect))
        return rect.left, rect.top, rect.right, rect.bottom

    def capture(self, hwnd):
        """(x, y, width, height, BGRA bytes) of a window, even a covered one, or None."""
        outer = wintypes.RECT()
        if not self.user.GetWindowRect(hwnd, byref(outer)):
            return None
        full_w, full_h = outer.right - outer.left, outer.bottom - outer.top
        left, top, right, bottom = self.frame(hwnd)
        x0, y0 = max(left - outer.left, 0), max(top - outer.top, 0)
        width, height = min(right - left, full_w - x0), min(bottom - top, full_h - y0)
        if width < 1 or height < 1:
            return None

        screen = self.user.GetWindowDC(None)
        dc = self.gdi.CreateCompatibleDC(screen)
        bitmap = self.gdi.CreateCompatibleBitmap(screen, full_w, full_h)
        old = self.gdi.SelectObject(dc, bitmap)
        try:
            if not self.user.PrintWindow(hwnd, dc, PW_RENDERFULLCONTENT):
                return None
            self.gdi.SelectObject(dc, old)
            # negative height: rows from the top down
            info = BitmapInfo(sizeof(BitmapInfo) - 12, full_w, -full_h, 1, 32, 0)
            pixels = ctypes.create_string_buffer(full_w * full_h * 4)
            if not self.gdi.GetDIBits(dc, bitmap, 0, full_h, pixels, byref(info), 0):
                return None
        finally:
            self.gdi.DeleteObject(bitmap)
            self.gdi.DeleteDC(dc)
            self.user.ReleaseDC(None, screen)

        view = memoryview(pixels).cast('B')
        rows = bytearray().join(
            view[((y0 + row) * full_w + x0) * 4:((y0 + row) * full_w + x0 + width) * 4]
            for row in range(height))
        return left, top, width, height, bytes(rows)

    def alive(self, hwnd):
        return bool(self.user.IsWindow(hwnd))

    def minimised(self, hwnd):
        return bool(self.user.IsIconic(hwnd))

    def minimise(self, hwnd):
        self.user.ShowWindow(hwnd, SW_SHOWMINNOACTIVE)
        return self.minimised(hwnd)     # False for windows running as administrator

    def restore(self, hwnd):
        if self.minimised(hwnd):
            self.user.ShowWindow(hwnd, SW_RESTORE)

    def hide_from_taskbar(self, hwnd):
        style = self.user.GetWindowLongW(hwnd, GWL_EXSTYLE)
        self.user.SetWindowLongW(hwnd, GWL_EXSTYLE,
                                 style | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)
