#include "wireframe.h"
uint16_t wf_crc16(const uint8_t *data, size_t length) {
    uint16_t crc=0xffff;
    for(size_t i=0;i<length;i++){
        crc ^= (uint16_t)data[i]<<8;
        for(unsigned j=0;j<8;j++)
            crc=(uint16_t)((crc<<1)^((crc&0x8000)?0x1021:0));
    }
    return crc;
}
int wf_encode(const uint8_t *data,size_t len,uint8_t *out,size_t cap,size_t *written){
    if(!written || !out || (!data&&len) || len>WF_MAX_PAYLOAD || cap<2) return -1;
    uint16_t crc=wf_crc16(data,len);
    size_t code_at=0, pos=1; unsigned code=1;
    for(size_t i=0;i<len+2;i++){
        uint8_t byte=i<len?data[i]:(i==len?(uint8_t)(crc>>8):(uint8_t)crc);
        if(!byte){
            out[code_at]=(uint8_t)code;
            if(pos>=cap) return -1;
            code_at=pos++; code=1;
        } else {
            if(pos>=cap) return -1;
            out[pos++]=byte;
            if(++code==255){
                out[code_at]=255;
                if(pos>=cap) return -1;
                code_at=pos++; code=1;
            }
        }
    }
    out[code_at]=(uint8_t)code;
    if(pos>=cap) return -1;
    out[pos++]=0; *written=pos; return 0;
}
int wf_decode(const uint8_t *data,size_t len,uint8_t *out,size_t cap,size_t *written){
    if(!data || !written || (!out&&cap) || len<2 || len>WF_MAX_FRAME || data[len-1]!=0) return -1;
    uint8_t raw[WF_MAX_RAW];
    size_t pos=0, used=0, end=len-1;
    while(pos<end){
        unsigned code=data[pos++];
        if(!code || code-1>end-pos || code-1>sizeof raw-used) return -1;
        for(unsigned j=1;j<code;j++){
            uint8_t byte=data[pos++];
            if(!byte) return -1;
            raw[used++]=byte;
        }
        if(code!=255 && pos<end){
            if(used>=sizeof raw) return -1;
            raw[used++]=0;
        }
    }
    if(used<2 || used-2>cap) return -1;
    size_t length=used-2;
    uint16_t crc=(uint16_t)((uint16_t)raw[length]<<8)|raw[length+1];
    if(wf_crc16(raw,length)!=crc) return -1;
    for(size_t i=0;i<length;i++) out[i]=raw[i];
    *written=length;return 0;
}
