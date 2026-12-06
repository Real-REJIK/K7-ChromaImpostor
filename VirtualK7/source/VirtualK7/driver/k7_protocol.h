/* VirtualK7 prototype: independent, fixed-size LampArray protocol engine. */
#ifndef K7_PROTOCOL_H
#define K7_PROTOCOL_H
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#define K7_LAMPS 6
#define K7_CAPTURE_ID 16
#define K7_CAPTURE_SIZE 30
/* Diagnostic VID/PID for local prototype only; not a USB allocation. */
#define K7_VID 0xFFFF
#define K7_PID 0x4B37
#define K7_USAGE_PAGE 0xFF31
#define K7_USAGE 0x01

typedef struct {
    uint8_t pending[K7_LAMPS][4], frame[K7_LAMPS][4];
    uint32_t sequence;
    uint16_t selected;
    uint8_t autonomous;
} K7State;
static void k7_init(K7State *s) { memset(s, 0, sizeof(*s)); s->autonomous = 1; }
static uint16_t k7_u16(const uint8_t *p) { return (uint16_t)(p[0] | ((uint16_t)p[1] << 8)); }
static void k7_w16(uint8_t *p, uint16_t v) { p[0]=(uint8_t)v; p[1]=(uint8_t)(v>>8); }
static void k7_w32(uint8_t *p, uint32_t v) { unsigned i; for(i=0;i<4;i++) p[i]=(uint8_t)(v>>(i*8)); }
static void k7_publish(K7State *s) { memcpy(s->frame,s->pending,sizeof(s->frame)); s->sequence++; }
/* Returns actual report size, zero on unsupported/malformed request. */
static size_t k7_get(K7State *s, uint8_t id, uint8_t *p, size_t n) {
    size_t size;
    switch(id) { case 1: size=23; break; case 3: size=29; break; case K7_CAPTURE_ID: size=K7_CAPTURE_SIZE; break; default: return 0; }
    if(n<size) return 0;
    memset(p,0,size); p[0]=id;
    if(id==1) {
        k7_w16(p+1,K7_LAMPS); k7_w32(p+3,60000); k7_w32(p+7,10000);
        k7_w32(p+11,1000); k7_w32(p+15,4); k7_w32(p+19,16667);
    } else if(id==3) {
        k7_w16(p+1,s->selected); k7_w32(p+3,5000+10000*s->selected);
        k7_w32(p+7,5000); k7_w32(p+11,500); k7_w32(p+15,0); k7_w32(p+19,2);
        p[23]=p[24]=p[25]=p[26]=255; p[27]=1; p[28]=0;
        s->selected=(uint16_t)((s->selected+1)%K7_LAMPS);
    } else {
        k7_w32(p+1,s->sequence); p[5]=s->autonomous;
        memcpy(p+6,s->frame,sizeof(s->frame));
    }
    return size;
}
static size_t k7_set(K7State *s, uint8_t id, const uint8_t *p, size_t n) {
    unsigned i, a, b, count; uint8_t flags; size_t size;
    switch(id) { case 2: size=3; break; case 4: size=51; break; case 5: size=10; break; case 6: size=2; break; default: return 0; }
    if(n<size || p[0]!=id) return 0;
    if(id==2) { a=k7_u16(p+1); s->selected=(uint16_t)(a<K7_LAMPS?a:0); return size; }
    if(id==6) {
        if(p[1]>1) return 0;
        if(s->autonomous!=p[1]) { s->autonomous=p[1]; memset(s->pending,0,sizeof(s->pending)); k7_publish(s); }
        return size;
    }
    if(id==4) {
        count=p[1]; flags=p[2];
        if(count>8 || flags>1) return 0;
        if(s->autonomous) return size;
        for(i=0;i<count;i++) { a=k7_u16(p+3+2*i); if(a<K7_LAMPS) memcpy(s->pending[a],p+19+4*i,4); }
    } else {
        flags=p[1]; a=k7_u16(p+2); b=k7_u16(p+4);
        if(flags>1 || a>b) return 0;
        if(s->autonomous) return size;
        for(i=a;i<=b && i<K7_LAMPS;i++) memcpy(s->pending[i],p+6,4);
    }
    if(flags&1) k7_publish(s);
    return size;
}
#endif
