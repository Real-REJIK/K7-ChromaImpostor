"""Register one ROOT\\VirtualK7 device, using Windows SetupAPI only.
Run in an elevated Windows terminal. Does not alter signing policy.
"""
import ctypes as C
from ctypes import wintypes as W
import sys
import os
import uuid
import re
from pathlib import Path

HARDWARE_ID = r"ROOT\VirtualK7"


def main():
    if sys.platform != 'win32':
        raise SystemExit('Windows only.')
    if not C.windll.shell32.IsUserAnAdmin():
        raise SystemExit('Run PowerShell as Administrator.')
    if len(sys.argv) != 2 or not re.fullmatch(r'oem[0-9]+\.inf', sys.argv[1], re.I):
        raise SystemExit('Pass the published VirtualK7 INF name (oemNN.inf).')
    staged = Path(os.environ['SystemRoot']) / 'INF' / sys.argv[1]
    data = staged.read_bytes() if staged.is_file() else b''
    if not any(HARDWARE_ID.lower().encode(enc) in data.lower() for enc in ('utf-8', 'utf-16-le')):
        raise SystemExit('Expected VirtualK7 driver package not found.')
    api = C.WinDLL('setupapi', use_last_error=True)
    class GUID(C.Structure):
        _fields_ = [('Data1', W.DWORD), ('Data2', W.WORD), ('Data3', W.WORD), ('Data4', C.c_ubyte * 8)]
    class INFO(C.Structure):
        _fields_ = [('cbSize', W.DWORD), ('ClassGuid', GUID), ('DevInst', W.DWORD), ('Reserved', C.c_size_t)]
    P = C.POINTER
    H = W.HANDLE
    D = W.DWORD
    B = W.BOOL
    def fn(name, ret, *args):
        f = getattr(api, name)
        f.restype, f.argtypes = ret, args
        return f
    getset = fn('SetupDiGetClassDevsW', H, P(GUID), W.LPCWSTR, H, D)
    enum = fn('SetupDiEnumDeviceInfo', B, H, D, P(INFO))
    getprop = fn('SetupDiGetDeviceRegistryPropertyW', B, H, P(INFO), D, P(D), C.c_void_p, D, P(D))
    create_set = fn('SetupDiCreateDeviceInfoList', H, P(GUID), H)
    create = fn('SetupDiCreateDeviceInfoW', B, H, W.LPCWSTR, P(GUID), W.LPCWSTR, H, D, P(INFO))
    setprop = fn('SetupDiSetDeviceRegistryPropertyW', B, H, P(INFO), D, C.c_void_p, D)
    call = fn('SetupDiCallClassInstaller', B, D, H, P(INFO))
    instance = fn('SetupDiGetDeviceInstanceIdW', B, H, P(INFO), W.LPWSTR, D, P(D))
    destroy = fn('SetupDiDestroyDeviceInfoList', B, H)
    invalid = C.c_void_p(-1).value
    def check(ok):
        if not ok:
            raise C.WinError(C.get_last_error())
    def info():
        item = INFO()
        item.cbSize = C.sizeof(INFO)
        return item
    def getid(h, item):
        buf = C.create_unicode_buffer(512)
        check(instance(h, C.byref(item), buf, len(buf), None))
        return buf.value
    # Include non-present ROOT devices too, so reruns do not make duplicates.
    h = getset(None, 'ROOT', None, 4)  # DIGCF_ALLCLASSES
    if h == invalid:
        raise C.WinError(C.get_last_error())
    try:
        i = 0
        while True:
            item = info()
            if not enum(h, i, C.byref(item)):
                err = C.get_last_error()
                if err == 259:  # ERROR_NO_MORE_ITEMS
                    break
                raise C.WinError(err)
            i += 1
            buf = C.create_unicode_buffer(8192)
            typ, needed = D(), D()
            if not getprop(h, C.byref(item), 1, C.byref(typ), buf, C.sizeof(buf), C.byref(needed)):
                err = C.get_last_error()
                if err == 13:  # ERROR_INVALID_DATA: property absent
                    continue
                if err == 122 and needed.value > C.sizeof(buf):
                    buf = C.create_unicode_buffer((needed.value + 1) // 2)
                    check(getprop(h, C.byref(item), 1, C.byref(typ), buf, C.sizeof(buf), C.byref(needed)))
                else:
                    raise C.WinError(err)
            if HARDWARE_ID.casefold() in [x.casefold() for x in buf[:].split('\0') if x]:
                print('Already registered:', getid(h, item))
                return
    finally:
        destroy(h)
    guid = GUID.from_buffer_copy(uuid.UUID('745a17a0-74d3-11d0-b6fe-00a0c90f57da').bytes_le)
    h = create_set(C.byref(guid), None)
    if h == invalid:
        raise C.WinError(C.get_last_error())
    try:
        item = info()
        check(create(h, 'HIDClass', C.byref(guid), 'Virtual K7+ RGB Strip', None, 1, C.byref(item)))
        raw = (HARDWARE_ID + '\0\0').encode('utf-16-le')
        check(setprop(h, C.byref(item), 1, C.create_string_buffer(raw), len(raw)))
        check(call(0x19, h, C.byref(item)))  # DIF_REGISTERDEVICE
        print('Registered:', getid(h, item))
    finally:
        destroy(h)


if __name__ == '__main__':
    try:
        main()
    except OSError as e:
        raise SystemExit(f'SetupAPI failed: {e}')
