#include "wireframe.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
int main(void) {
    uint8_t in[WF_MAX_PAYLOAD], frame[WF_MAX_FRAME], out[WF_MAX_PAYLOAD];
    size_t n, m;
    assert(wf_crc16((const uint8_t*)"123456789",9)==0x29b1);
    assert(wf_encode(NULL,0,frame,sizeof frame,&n)==0);
    assert(n==4 && memcmp(frame,"\x03\xff\xff\0",4)==0);
    for(size_t i=0;i<sizeof in;i++) in[i]=(uint8_t)i;
    for(size_t len=0;len<=sizeof in;len++) {
        assert(wf_encode(in,len,frame,sizeof frame,&n)==0);
        assert(wf_decode(frame,n,out,sizeof out,&m)==0);
        assert(m==len && memcmp(in,out,len)==0);
    }
    memset(in,0xff,sizeof in);
    assert(wf_encode(in,sizeof in,frame,sizeof frame,&n)==0);
    assert(wf_decode(frame,n,out,sizeof out,&m)==0);
    assert(m==sizeof in && memcmp(in,out,m)==0);
    frame[2]^=1;
    assert(wf_decode(frame,n,out,sizeof out,&m)==-1);
    assert(wf_encode(in,2,frame,1,&n)==-1);
    assert(wf_encode(in,2,frame,sizeof frame,&n)==0);
    assert(wf_decode(frame,n,out,1,&m)==-1);
    assert(wf_decode(frame,n-1,out,sizeof out,&m)==-1);
    puts("C fixed vectors, all payload lengths, limits and CRC passed");
}
