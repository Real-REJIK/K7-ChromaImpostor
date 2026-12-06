# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only VirtualK7 feature report transport; no service or new driver."""
import ctypes as C, struct, sys
from ctypes import wintypes as W
VID,PID,PAGE,USAGE=0xffff,0x4b37,0xff31,1
class GUID(C.Structure):
    _fields_=[('a',W.DWORD),('b',W.WORD),('c',W.WORD),('d',C.c_ubyte*8)]
class Interface(C.Structure):
    _fields_=[('cbSize',W.DWORD),('guid',GUID),('flags',W.DWORD),('reserved',C.c_size_t)]
class DevInfo(C.Structure):
    _fields_=[('cbSize',W.DWORD),('guid',GUID),('devinst',W.DWORD),('reserved',C.c_size_t)]
class Attr(C.Structure):
    _fields_=[('size',W.ULONG),('vid',W.USHORT),('pid',W.USHORT),('version',W.USHORT)]
class Caps(C.Structure):
    _fields_=[('usage',W.USHORT),('page',W.USHORT),('input',W.USHORT),('output',W.USHORT),('feature',W.USHORT),('reserved',W.USHORT*17),('counts',W.USHORT*10)]

def api():
    if sys.platform!='win32': raise OSError('Live mode requires Windows; use --demo here.')
    h=C.WinDLL('hid',use_last_error=True); s=C.WinDLL('setupapi',use_last_error=True); k=C.WinDLL('kernel32',use_last_error=True); cm=C.WinDLL('cfgmgr32',use_last_error=True)
    def sig(lib,name,restype,*args):
        f=getattr(lib,name); f.restype=restype; f.argtypes=args
    ptr=C.c_void_p; d=W.DWORD; handle=W.HANDLE; boolean=C.c_ubyte
    sig(h,'HidD_GetHidGuid',None,C.POINTER(GUID)); sig(h,'HidD_GetAttributes',boolean,handle,C.POINTER(Attr))
    sig(h,'HidD_GetPreparsedData',boolean,handle,C.POINTER(ptr)); sig(h,'HidD_FreePreparsedData',boolean,ptr)
    sig(h,'HidP_GetCaps',C.c_long,ptr,C.POINTER(Caps)); sig(h,'HidD_GetFeature',boolean,handle,ptr,W.ULONG)
    sig(s,'SetupDiGetClassDevsW',handle,C.POINTER(GUID),W.LPCWSTR,W.HWND,d)
    sig(s,'SetupDiEnumDeviceInterfaces',W.BOOL,handle,ptr,C.POINTER(GUID),d,C.POINTER(Interface))
    sig(s,'SetupDiGetDeviceInterfaceDetailW',W.BOOL,handle,C.POINTER(Interface),ptr,d,C.POINTER(d),ptr)
    sig(s,'SetupDiDestroyDeviceInfoList',W.BOOL,handle)
    sig(k,'CreateFileW',handle,W.LPCWSTR,d,d,ptr,d,d,handle); sig(k,'CloseHandle',W.BOOL,handle)
    sig(cm,'CM_Get_DevNode_Registry_PropertyW',W.ULONG,d,W.ULONG,C.POINTER(W.ULONG),ptr,C.POINTER(W.ULONG),W.ULONG)
    sig(cm,'CM_Get_Parent',W.ULONG,C.POINTER(d),d,W.ULONG)
    sig(cm,'CM_Get_Device_IDW',W.ULONG,d,W.LPWSTR,W.ULONG,W.ULONG)
    return h,s,k,cm

def belongs_to_k7(cm, devinst):
    # Match the registered hardware ID, not an instance number or a path guess.
    for _ in range(32):
        buf=C.create_unicode_buffer(2048); size=W.ULONG(C.sizeof(buf)); typ=W.ULONG()
        if cm.CM_Get_DevNode_Registry_PropertyW(devinst,2,C.byref(typ),buf,C.byref(size),0)==0:
            if r'root\virtualk7' in {x.casefold() for x in buf[:].split('\0') if x}: return True
        parent=W.DWORD()
        if cm.CM_Get_Parent(C.byref(parent),devinst,0)!=0 or parent.value==devinst: return False
        devinst=parent.value
    return False

def note(message):
    pass

def find(h,s,k,cm):
    invalid=C.c_void_p(-1).value; g=GUID(); h.HidD_GetHidGuid(C.byref(g))
    info=s.SetupDiGetClassDevsW(C.byref(g),None,None,0x12)
    if info==invalid: raise C.WinError(C.get_last_error())
    matches=[]; seen=0
    try:
        i=0
        while True:
            item=Interface(); item.cbSize=C.sizeof(item)
            if not s.SetupDiEnumDeviceInterfaces(info,None,C.byref(g),i,C.byref(item)):
                if C.get_last_error()==259: break
                raise C.WinError(C.get_last_error())
            i+=1; need=W.DWORD()
            s.SetupDiGetDeviceInterfaceDetailW(info,C.byref(item),None,0,C.byref(need),None)
            if not 6<=need.value<=65536: continue
            buf=C.create_string_buffer(need.value); C.cast(buf,C.POINTER(W.DWORD))[0]=8 if C.sizeof(C.c_void_p)==8 else 6
            dev=DevInfo(); dev.cbSize=C.sizeof(dev)
            if not s.SetupDiGetDeviceInterfaceDetailW(info,C.byref(item),buf,need.value,None,C.byref(dev)): continue
            path=C.wstring_at(C.addressof(buf)+4)
            if not belongs_to_k7(cm,dev.devinst): continue
            seen+=1; note('Candidate: '+path)
            # Metadata access does not request read/write access to the collection.
            fd=k.CreateFileW(path,0,3,None,3,0,None)
            if fd==invalid:
                note(f'  metadata open failed: WinError {C.get_last_error()}'); continue
            try:
                attr=Attr(); attr.size=C.sizeof(attr)
                if not h.HidD_GetAttributes(fd,C.byref(attr)):
                    note(f'  attributes failed: WinError {C.get_last_error()}'); continue
                pp=C.c_void_p()
                if not h.HidD_GetPreparsedData(fd,C.byref(pp)):
                    note(f'  preparsed data failed: WinError {C.get_last_error()}'); continue
                try:
                    caps=Caps(); rc=h.HidP_GetCaps(pp,C.byref(caps))
                    if rc!=0x00110000:
                        note(f'  HidP_GetCaps failed: 0x{rc&0xffffffff:08x}'); continue
                    note(f'  VID={attr.vid:04X} PID={attr.pid:04X} PAGE={caps.page:04X} USAGE={caps.usage:04X} FEATURE={caps.feature}')
                    if (attr.vid,attr.pid)!=(VID,PID) or (caps.page,caps.usage)!=(PAGE,USAGE): continue
                    if not 30<=caps.feature<=4096:
                        note('  Unexpected feature report length'); continue
                    length=caps.feature
                finally: h.HidD_FreePreparsedData(pp)
            finally: k.CloseHandle(fd)
            # Open only the identified VirtualK7 vendor collection. No writes.
            # Some HID interfaces permit feature requests on a zero-access handle.
            for access in (0x80000000,0):
                fd=k.CreateFileW(path,access,3,None,3,0,None)
                if fd==invalid:
                    note(f'  capture open ({access:#x}) failed: WinError {C.get_last_error()}'); continue
                try:
                    frame=read_frame(h,fd,length)
                except (OSError,ValueError) as e:
                    note(f'  report 16 ({access:#x}) failed: {e}'); k.CloseHandle(fd); continue
                except BaseException:
                    k.CloseHandle(fd); raise
                matches.append((fd,length,frame)); break
        note(f'VirtualK7 candidates: {seen}; readable capture collections: {len(matches)}')
        if len(matches)!=1: raise OSError(f'Expected exactly one readable VirtualK7 capture collection; found {len(matches)}.')
        return matches.pop()
    finally:
        for fd,_,_ in matches: k.CloseHandle(fd)
        s.SetupDiDestroyDeviceInfoList(info)

def read_frame(h,fd,length,buffer=None):
    buf=buffer if buffer is not None else (C.c_ubyte*length)()
    buf[0]=16
    if not h.HidD_GetFeature(fd,buf,len(buf)): raise C.WinError(C.get_last_error())
    if len(buf)<30 or buf[0]!=16 or buf[5]>1: raise ValueError('Invalid VirtualK7 snapshot')
    seq,auto=struct.unpack_from('<IB',buf,1)
    return seq,bool(auto),bytes(buf[6:30])

class StudioReader:
    def __init__(self):
        self.h=self.k=self.fd=self.buffer=None
        self.length=0; self.last=None; self.cells=None; self.error=''; self.retry=0
    def close(self):
        if self.fd is not None: self.k.CloseHandle(self.fd)
        self.fd=self.buffer=self.last=self.cells=None; self.retry=0
    def read(self,now):
        if now<self.retry: return False,None,self.error
        try:
            if self.fd is None:
                self.h,s,self.k,cm=api()
                self.fd,self.length,frame=find(self.h,s,self.k,cm)
                self.buffer=(C.c_ubyte*self.length)()
            else: frame=read_frame(self.h,self.fd,self.length,self.buffer)
            if self.last is None or frame[2]!=self.last[2]:
                raw=frame[2]
                self.cells=[tuple(round(v*raw[i+3]/255) for v in raw[i:i+3]) for i in range(0,24,4)]
            self.last=frame
            self.error=''
            return not frame[1],self.cells,''
        except (OSError,ValueError) as e:
            self.close(); self.error=str(e); self.retry=now+2
            return False,None,self.error
