// Are the four 160-bit KEA test-vector values (ra, xa, xb, rb) five consecutive 31-bit outputs of random()/rand()?
// Generators: glibc random() TYPE_3 (16807 Schrage init, 310 discards, (r[i-3]+r[i-31])>>1) and 4.3BSD random() (1103515245x+12345 init).
// Seeds: every second 1990-01-01..1998-06-01 and 0..2^24. Match: any 5 consecutive outputs equal to a value's five big-endian words.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static const uint32_t W[4][5]={{0x6201dd56,0x237c228a,0x3f54bc7e,0x794bdf32,0x41c67ea6},{0x62319ac4,0x7de14518,0x0abd322c,0x59e2b600,0x2781e494},
 {0x63decdad,0x4487eb71,0x31dff4f5,0x1cfbae39,0x446b9b3d},{0x52bfa1d7,0x2f1cf0fb,0x0ff6d5df,0x15fb7483,0x167eb0e7}};
static uint32_t CTRL[5];
#define NOUT 256
static void gen(uint32_t seed,int bsd,uint32_t*out){ int32_t r[34+NOUT+400]; int n=0;
  r[0]=seed? seed:1;
  for(int i=1;i<31;i++){ if(bsd){ r[i]=1103515245*r[i-1]+12345; } else { int32_t hi=r[i-1]/127773, lo=r[i-1]%127773; int32_t w=16807*lo-2836*hi; if(w<0)w+=2147483647; r[i]=w; } }
  for(int i=31;i<34;i++) r[i]=r[i-31];
  // generate 310 discards + NOUT outputs
  for(int i=34;i<34+310+NOUT;i++){ r[i]=(int32_t)((uint32_t)r[i-31]+(uint32_t)r[i-3]); }
  for(int i=0;i<NOUT;i++) out[i]=((uint32_t)r[34+310+i])>>1; }
int main(int argc,char**argv){ long s0=atol(argv[1]),s1=atol(argv[2]); int control=(argc>3); uint32_t out[NOUT]; long hits=0;
  if(control){ gen((uint32_t)(s0+7),0,out); memcpy(CTRL,out+40,20); }
  for(long s=s0;s<s1;s++) for(int bsd=0;bsd<2;bsd++){ gen((uint32_t)s,bsd,out);
    for(int i=0;i+5<=NOUT;i++){ uint32_t o=out[i];
      for(int v=0;v<4;v++) if(o==W[v][0] && !memcmp(out+i,W[v],20)){printf("HIT value %d seed=%ld bsd=%d at output %d\n",v,s,bsd,i);hits++;}
      if(control && o==CTRL[0] && !memcmp(out+i,CTRL,20)) printf("CONTROL seed=%ld at output %d\n",s,i); } }
  printf("done %ld..%ld hits=%ld\n",s0,s1,hits); return 0; }
