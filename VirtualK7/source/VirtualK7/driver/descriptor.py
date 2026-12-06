"""Generate a HID report descriptor from HID Lighting and Illumination usages."""
def descriptor():
    d=bytearray([0x05,0x59,0x09,1,0xA1,1])
    def start(r,u): d.extend([0x85,r,0x09,u,0xA1,2])
    def end(): d.append(0xC0)
    def field(usages,bits,count,maximum,constant=False):
        for u in usages: d.extend([0x09,u])
        d.extend([0x15,0])
        if maximum<=127: d.extend([0x25,maximum])
        elif maximum<=32767: d.extend([0x26,*maximum.to_bytes(2,'little')])
        else: d.extend([0x27,*maximum.to_bytes(4,'little')])
        d.extend([0x75,bits,0x95,count,0xB1,3 if constant else 2])
    start(1,2); field([3],16,1,65535,True); field([4,5,6,7,8],32,5,0x7fffffff,True); end()
    start(2,0x20); field([0x21],16,1,65535); end()
    start(3,0x22); field([0x21],16,1,65535); field([0x23,0x24,0x25,0x27,0x26],32,5,0x7fffffff); field(list(range(0x28,0x2e)),8,6,255); end()
    start(4,0x50); field([3],8,1,8); field([0x55],8,1,1); field([0x21],16,8,65535); field([0x51,0x52,0x53,0x54]*8,8,32,255); end()
    start(5,0x60); field([0x55],8,1,1); field([0x61,0x62],16,2,65535); field([0x51,0x52,0x53,0x54],8,4,255); end()
    start(6,0x70); field([0x71],8,1,1); end(); end()
    # Separate vendor-specific collection, only a read-only snapshot implemented.
    d.extend([0x06,0x31,0xFF,0x09,1,0xA1,1,0x85,16]); field([2],8,29,255); end()
    return bytes(d)
