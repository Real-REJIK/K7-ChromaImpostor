import struct, unittest
from capture import decode, convert
from driver.descriptor import descriptor
from prepare_driver import body
class Tests(unittest.TestCase):
 def test_frame(self):
  f=decode(b'\x10'+struct.pack('<IB',33,0)+bytes([255,0,0,128])*6)
  self.assertEqual(f['sequence'],33); self.assertEqual(f['rgb'][0],(128,0,0)); self.assertEqual(f['k7'][0],{'color':'red','level':4})
 def test_invalid(self):
  with self.assertRaises(ValueError): decode(b'\x10')
 def test_palette(self):
  self.assertEqual(convert((0,0,0)),{'color':'off','level':0})
  self.assertEqual(convert((255,0,255)),{'color':'magenta','level':7})
 def test_descriptor_sizes(self):
  d=descriptor(); pos=0; report=bits=count=depth=0; sizes={}
  while pos<len(d):
   tag=d[pos]; pos+=1; n=(0,1,2,4)[tag&3]; v=int.from_bytes(d[pos:pos+n],'little'); pos+=n
   base=tag&252
   if base==0x84: report=v
   elif base==0x74: bits=v
   elif base==0x94: count=v
   elif base==0xb0: sizes[report]=sizes.get(report,0)+bits*count
   elif base==0xa0: depth+=1
   elif base==0xc0: depth-=1; self.assertGreaterEqual(depth,0)
  self.assertEqual(depth,0); self.assertEqual({k:v//8+1 for k,v in sizes.items()},{1:23,2:3,3:29,4:51,5:10,6:2,16:30})
 def test_patcher(self):
  src='NTSTATUS\nGetFeature(\n  int x\n)\n/* comment */\n{\n if(x) { x++; }\n}\nnext'
  self.assertEqual(body(src,'GetFeature','{return 0;}'),'NTSTATUS\nGetFeature(\n  int x\n)\n/* comment */\n{return 0;}\nnext')
if __name__=='__main__': unittest.main()
