#include <assert.h>
#include <stdio.h>
#include "../driver/k7_protocol.h"
int main(void) {
 K7State s; uint8_t out[51], ctl[]={6,0}, sel[]={2,5,0}, range[]={5,0,0,0,5,0,1,2,3,255}, multi[51]={4,1,1,3,0};
 unsigned i,j; k7_init(&s); assert(s.autonomous==1);
 assert(k7_get(&s,1,out,22)==0); assert(k7_get(&s,1,out,51)==23 && out[1]==6);
 assert(k7_set(&s,2,sel,3)==3); assert(k7_get(&s,3,out,29)==29 && out[1]==5); assert(k7_get(&s,3,out,29)==29 && out[1]==0);
 assert(k7_set(&s,5,range,10)==10 && s.sequence==0);
 assert(k7_set(&s,6,ctl,2)==2 && s.sequence==1);
 assert(k7_set(&s,5,range,10)==10 && s.sequence==1 && s.frame[0][0]==0);
 multi[19]=123; multi[22]=255;
 assert(k7_set(&s,4,multi,51)==51 && s.sequence==2);
 assert(k7_get(&s,16,out,30)==30 && out[1]==2 && out[5]==0);
 for(i=0;i<6;i++) assert(out[6+4*i]==(i==3?123:1));
 multi[1]=9; assert(k7_set(&s,4,multi,51)==0); assert(k7_set(&s,4,multi,50)==0);
 multi[1]=1; multi[3]=255; multi[4]=255; assert(k7_set(&s,4,multi,51)==51 && s.frame[3][0]==123);
 for(i=0;i<256;i++) for(j=0;j<51;j++) { uint8_t b[51]={0}; b[0]=(uint8_t)i; (void)k7_set(&s,(uint8_t)i,b,j); (void)k7_get(&s,(uint8_t)i,out,j); }
 ctl[1]=1; assert(k7_set(&s,6,ctl,2)==2 && s.autonomous==1 && s.frame[3][0]==0);
 puts("C protocol tests passed"); return 0;
}
