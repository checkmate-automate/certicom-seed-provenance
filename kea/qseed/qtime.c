// KEA q: is the DSS SEED five consecutive rand() outputs after srand(t), t = Unix time 1993-01-01..1998-06-01?
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <openssl/sha.h>
static const uint8_t Q[20]={0x97,0xad,0x85,0xfd,0x2b,0x37,0x1e,0xd0,0x69,0x81,0x8a,0xb3,0xc6,0xee,0x87,0x73,0xd9,0xdb,0x02,0x9d};
static int check(uint8_t *s){uint8_t s1[20],h1[20],h2[20];memcpy(s1,s,20);for(int i=19;i>=0;i--){if(++s1[i])break;}
 SHA1(s,20,h1);SHA1(s1,20,h2);h1[0]|=0x80;h1[19]|=1;for(int i=1;i<19;i++)h1[i]^=h2[i];h1[0]^=h2[0]&0x7f;h1[19]^=h2[19]&0xfe;
 return memcmp(h1,Q,20)==0;}
int main(int argc,char**argv){uint32_t t0=725846400,t1=896659200; if(argc>1){t0=1;t1=1<<20;} // control: small seeds
 int skip=argc>2?atoi(argv[2]):0; long n=0;
 for(uint32_t t=t0;t<t1;t++){uint32_t x=t&0x7fffffff,w[5];for(int i=0;i<skip;i++)x=(1103515245u*x+12345u)&0x7fffffff;
  for(int i=0;i<5;i++){x=(1103515245u*x+12345u)&0x7fffffff;w[i]=x;}
  uint8_t s[20];for(int i=0;i<5;i++){s[4*i]=w[i]>>24;s[4*i+1]=w[i]>>16;s[4*i+2]=w[i]>>8;s[4*i+3]=w[i];}
  if(check(s)){printf("HIT MSfirst t=%u\n",t);} 
  for(int i=0;i<5;i++){s[4*i]=w[4-i]>>24;s[4*i+1]=w[4-i]>>16;s[4*i+2]=w[4-i]>>8;s[4*i+3]=w[4-i];}
  if(check(s)){printf("HIT LSfirst t=%u\n",t);} n++;}
 printf("done %ld seeds skip=%d\n",n,skip);}
