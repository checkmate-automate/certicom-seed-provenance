// SHA-0 (FIPS 180, 1993): SHA-1 without the one-bit rotate in the message schedule.
#include <stdint.h>
#include <string.h>
static inline uint32_t rol(uint32_t x,int n){return (x<<n)|(x>>(32-n));}
static void sha0(const unsigned char*msg,size_t len,unsigned char out[20]){
 uint32_t h0=0x67452301,h1=0xEFCDAB89,h2=0x98BADCFE,h3=0x10325476,h4=0xC3D2E1F0;
 size_t tot=((len+8)/64+1)*64; unsigned char*buf=alloca(tot); memset(buf,0,tot); memcpy(buf,msg,len); buf[len]=0x80;
 uint64_t bl=(uint64_t)len*8; for(int i=0;i<8;i++)buf[tot-1-i]=bl>>(8*i);
 for(size_t off=0;off<tot;off+=64){ uint32_t w[80];
  for(int i=0;i<16;i++)w[i]=(buf[off+4*i]<<24)|(buf[off+4*i+1]<<16)|(buf[off+4*i+2]<<8)|buf[off+4*i+3];
  for(int i=16;i<80;i++)w[i]=w[i-3]^w[i-8]^w[i-14]^w[i-16];   // no rotate: SHA-0
  uint32_t a=h0,b=h1,c=h2,d=h3,e=h4;
  for(int i=0;i<80;i++){uint32_t f,k; if(i<20){f=(b&c)|(~b&d);k=0x5A827999;}else if(i<40){f=b^c^d;k=0x6ED9EBA1;}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8F1BBCDC;}else{f=b^c^d;k=0xCA62C1D6;}
   uint32_t t=rol(a,5)+f+e+k+w[i]; e=d;d=c;c=rol(b,30);b=a;a=t;}
  h0+=a;h1+=b;h2+=c;h3+=d;h4+=e; }
 uint32_t H[5]={h0,h1,h2,h3,h4}; for(int i=0;i<5;i++){out[4*i]=H[i]>>24;out[4*i+1]=H[i]>>16;out[4*i+2]=H[i]>>8;out[4*i+3]=H[i];} }
