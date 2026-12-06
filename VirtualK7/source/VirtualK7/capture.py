"""Read our virtual device only, via Windows system DLLs. No third-party packages."""
import argparse, ctypes as C, json, struct, sys, time
from ctypes import wintypes as W
VID,PID,PAGE,USAGE=0xffff,0x4b37,0xff31,1
PALETTE={'green':(0,255,0),'cyan':(0,255,255),'blue':(0,0,255),'red':(255,0,0),'yellow':(255,255,0),'white':(255,255,255),'magenta':(255,0,255)}

def convert(rgb, levels=7):
    candidates=[('off',0,(0,0,0))]+[(name,l,tuple(round(x*l/levels) for x in c)) for name,c in PALETTE.items() for l in range(1,levels+1)]
    name,l,_=min(candidates,key=lambda v:sum((a-b)**2 for a,b in zip(rgb,v[2])))
    return {'color':name,'level':l}

def decode(raw):
    if len(raw)<30 or raw[0]!=16 or raw[5]>1: raise ValueError('Invalid snapshot')
    seq,auto=struct.unpack_from('<IB',raw,1)
    rgba=[tuple(raw[6+4*i:10+4*i]) for i in range(6)]
    rgb=[tuple(round(v*a/255) for v in (r,g,b)) for r,g,b,a in rgba]
    return {'sequence':seq,'autonomous':bool(auto),'rgba':rgba,'rgb':rgb,'k7':[convert(c) for c in rgb]}

def demo():
    for i in range(8):
        data=bytes([16])+struct.pack('<IB',i,0)+bytes(x for j in range(6) for x in (*list(PALETTE.values())[(i+j)%7],255))
        print(json.dumps(decode(data)),flush=True); time.sleep(.15)

class GUID(C.Structure):
    _fields_=[('a',W.DWORD),('b',W.WORD),('c',W.WORD),('d',C.c_ubyte*8)]
class Interface(C.Structure):
    _fields_=[('cbSize',W.DWORD),('guid',GUID),('flags',W.DWORD),('reserved',C.c_size_t)]
class Attr(C.Structure):
    _fields_=[('size',W.ULONG),('vid',W.USHORT),('pid',W.USHORT),('version',W.USHORT)]
class Caps(C.Structure):
    _fields_=[('usage',W.USHORT),('page',W.USHORT),('input',W.USHORT),('output',W.USHORT),('feature',W.USHORT),('reserved',W.USHORT*17),('counts',W.USHORT*10)]

def api():
    if sys.platform!='win32': raise OSError('Live mode requires Windows; use --demo here.')
    h=C.WinDLL('hid',use_last_error=True); s=C.WinDLL('setupapi',use_last_error=True); k=C.WinDLL('kernel32',use_last_error=True)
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
    return h,s,k

def find(h,s,k):
    invalid=C.c_void_p(-1).value; g=GUID(); h.HidD_GetHidGuid(C.byref(g))
    info=s.SetupDiGetClassDevsW(C.byref(g),None,None,0x12)
    if info==invalid: raise C.WinError(C.get_last_error())
    matches=[]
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
            if not s.SetupDiGetDeviceInterfaceDetailW(info,C.byref(item),buf,need.value,None,None): continue
            path=C.wstring_at(C.addressof(buf)+4)
            # Never open arbitrary real HID devices (including keyboards).
            if 'vid_ffff&pid_4b37' not in path.lower(): continue
            fd=k.CreateFileW(path,0x80000000,3,None,3,0,None)
            if fd==invalid: continue
            keep=False
            try:
                attr=Attr(); attr.size=C.sizeof(attr)
                if not h.HidD_GetAttributes(fd,C.byref(attr)) or (attr.vid,attr.pid)!=(VID,PID): continue
                pp=C.c_void_p()
                if not h.HidD_GetPreparsedData(fd,C.byref(pp)): continue
                try:
                    caps=Caps(); rc=h.HidP_GetCaps(pp,C.byref(caps))
                    if rc!=0x00110000 or (caps.page,caps.usage)!=(PAGE,USAGE) or caps.feature!=30: continue
                finally: h.HidD_FreePreparsedData(pp)
                matches.append(fd); keep=True
            finally:
                if not keep: k.CloseHandle(fd)
        if len(matches)!=1: raise OSError(f'Expected exactly one VirtualK7 capture collection; found {len(matches)}.')
        return matches.pop()
    finally:
        for fd in matches: k.CloseHandle(fd)
        s.SetupDiDestroyDeviceInfoList(info)

def live(hz):
    h,s,k=api(); fd=find(h,s,k); last=None
    try:
        while True:
            buf=(C.c_ubyte*30)(); buf[0]=16
            if not h.HidD_GetFeature(fd,buf,len(buf)): raise C.WinError(C.get_last_error())
            frame=decode(bytes(buf))
            if frame['sequence']!=last:
                print(json.dumps(frame),flush=True); last=frame['sequence']
            time.sleep(1/hz)
    finally: k.CloseHandle(fd)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--demo',action='store_true'); p.add_argument('--hz',type=int,default=60); a=p.parse_args()
    if not 1<=a.hz<=240: p.error('hz must be 1..240')
    try: demo() if a.demo else live(a.hz)
    except KeyboardInterrupt: pass
    except (OSError,ValueError) as e: p.exit(1,f'{e}\n')
