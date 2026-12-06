"""Copy and patch a local Microsoft sample. No download/install/network access."""
import argparse, codecs, re, shutil
from pathlib import Path
from driver.descriptor import descriptor
ROOT=Path(__file__).resolve().parent

def read_inx(path):
    """Decode an INX template and retain its original BOM/encoding."""
    raw = path.read_bytes()
    if raw.startswith(codecs.BOM_UTF16_LE):
        encoding, bom = 'utf-16-le', codecs.BOM_UTF16_LE
    elif raw.startswith(codecs.BOM_UTF16_BE):
        encoding, bom = 'utf-16-be', codecs.BOM_UTF16_BE
    elif raw.startswith(codecs.BOM_UTF8):
        encoding, bom = 'utf-8', codecs.BOM_UTF8
    else:
        encoding, bom = 'utf-8', b''
    return raw[len(bom):].decode(encoding), encoding, bom

def once(s, old, new):
    if s.count(old)!=1: raise ValueError(f'Expected exactly one occurrence: {old[:90]}')
    return s.replace(old,new,1)

def body(s,name,replacement):
    m=re.search(r'^'+name+r'\([^\n]*\n',s,re.M)
    if not m: raise ValueError(f'Function missing: {name}')
    a=re.search(r'^\{\s*$',s[m.end():],re.M)
    if not a: raise ValueError(name)
    start=m.end()+a.start()
    end=re.search(r'^\}',s[start+1:],re.M)
    if not end: raise ValueError(name)
    return s[:start]+replacement+s[start+1+end.start()+1:]

def patch_source(s):
    s=once(s,'#include "vhidmini.h"','#include "vhidmini.h"\n#ifdef _KERNEL_MODE\n#error VirtualK7 must be compiled as UMDF only\n#endif')
    data=descriptor(); arr=',\n    '.join(', '.join(f'0x{x:02X}' for x in data[i:i+12]) for i in range(0,len(data),12))
    pattern=r'(HID_REPORT_DESCRIPTOR\s+G_DefaultReportDescriptor\[\]\s*=\s*)\{.*?^\};'
    s,n=re.subn(pattern,lambda m:m[1]+'{\n    '+arr+'\n};',s,flags=re.S|re.M)
    if n!=1: raise ValueError('Unexpected descriptor declaration')
    s=once(s,'hidAttributes->VendorID     = HIDMINI_VID;','hidAttributes->VendorID     = K7_VID;')
    s=once(s,'hidAttributes->ProductID    = HIDMINI_PID;','hidAttributes->ProductID    = K7_PID;')
    s=once(s,'deviceContext->DeviceData   = 0;','deviceContext->DeviceData   = 0;\n    k7_init(&deviceContext->K7);')
    s=once(s,'WdfIoQueueDispatchParallel);','WdfIoQueueDispatchSequential);')
    # No registry descriptor override, no timer/input queue for our feature-only device.
    a=s.index('    status = ManualQueueCreate(device,'); b=s.index('\n    return status;\n}',a)
    s=s[:a]+'''    deviceContext->HidDescriptor = G_DefaultHidDescriptor;
    deviceContext->ReportDescriptor = G_DefaultReportDescriptor;
    status = STATUS_SUCCESS;
'''+s[b:]
    for call in ['ReadReport(queueContext, Request, &completeRequest)','WriteReport(queueContext, Request)','GetInputReport(queueContext, Request)','SetOutputReport(queueContext, Request)']:
        if call not in s: raise ValueError(call)
        s=s.replace('status = '+call+';', 'status = STATUS_NOT_SUPPORTED;')
    for fn,operation in [('GetFeature','get'),('SetFeature','set')]:
        direction='ToReadFromDevice' if operation=='get' else 'ToWriteToDevice'
        s=body(s,fn,'''{
    HID_XFER_PACKET packet;
    size_t size;
    NTSTATUS status = RequestGetHidXferPacket_'''+direction+'''(Request, &packet);
    if (!NT_SUCCESS(status)) return status;
    size = k7_'''+operation+'''(&QueueContext->DeviceContext->K7, packet.reportId,
                  packet.reportBuffer, packet.reportBufferLen);
    if (!size) return STATUS_INVALID_PARAMETER;
    WdfRequestSetInformation(Request, size);
    return STATUS_SUCCESS;
}''')
    return s

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('sample',type=Path,help='local vhidmini2 directory'); ap.add_argument('--out',type=Path,default=ROOT/'build-src'); a=ap.parse_args()
    src=a.sample.resolve(); dst=a.out.resolve()
    if not (src/'driver/umdf2/VhidminiUm.inx').is_file(): ap.error('Expected vhidmini2 sample directory')
    if dst.exists() or src==dst or src in dst.parents: ap.error('Output must be a new directory outside the source')
    c=patch_source((src/'driver/vhidmini.c').read_text(encoding='utf-8-sig'))
    h=(src/'driver/vhidmini.h').read_text(encoding='utf-8-sig')
    h=once(h,'#include "common.h"','#include "common.h"\n#include "k7_protocol.h"')
    h=once(h,'    BYTE                    DeviceData;','    BYTE                    DeviceData;\n    K7State                 K7;')
    inf, inf_encoding, inf_bom = read_inx(src/'driver/umdf2/VhidminiUm.inx')
    inf=inf.replace('root\\VhidminiUm','root\\VirtualK7').replace('TODO-Set-Provider','VirtualK7 Local').replace('TODO-Set-Manufacturer','VirtualK7 Local').replace('HID minidriver (UMDF v2) Device','Virtual K7+ RGB Strip')
    common=(src/'inc/common.h').read_text(encoding='utf-8-sig')
    common=common.replace('UMDF Virtual hidmini device Manufacturer string','VirtualK7 Local').replace('UMDF Virtual hidmini device Product string','Virtual K7+ RGB Strip').replace('UMDF Virtual hidmini device Serial Number string','VirtualK7-Prototype-01').replace('UMDF Virtual hidmini device','Virtual K7+ RGB Strip')
    shutil.copytree(src,dst)
    for file,content in [('driver/vhidmini.c',c),('driver/vhidmini.h',h),('inc/common.h',common)]: (dst/file).write_text(content,encoding='utf-8')
    (dst/'driver/umdf2/VhidminiUm.inx').write_bytes(inf_bom + inf.encode(inf_encoding))
    shutil.copy2(ROOT/'driver/k7_protocol.h',dst/'driver/k7_protocol.h')
    print('Prepared:',dst,'\nOpen the UMDF project in Visual Studio + WDK. No files installed.')
if __name__=='__main__': main()
