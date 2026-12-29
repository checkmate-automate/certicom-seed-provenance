// random() in all BSD types (TYPE_0 LCG, TYPE_1 deg7/sep3, TYPE_2 deg15/sep1, TYPE_3 deg31/sep3, TYPE_4 deg63/sep1), glibc (16807 Schrage init) and 4.3BSD
// (1103515245 init) initialisers, 32-bit wraparound and 64-bit-long (OSF/1-style, no wrap before >>1) arithmetic. Seeds: time range and 0..2^22.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static const uint32_t W[4][5]={{0x6201dd56,0x237c228a,0x3f54bc7e,0x794bdf32,0x41c67ea6},{0x62319ac4,0x7de14518,0x0abd322c,0x59e2b600,0x2781e494},{0x63decdad,0x4487eb71,0x31dff4f5,0x1cfbae39,0x446b9b3d},{0x52bfa1d7,0x2f1cf0fb,0x0ff6d5df,0x15fb7483,0x167eb0e7}};
static const int DEG[5]={0,7,15,31,63}, SEP[5]={0,3,1,3,1};
#define NOUT 200
static uint32_t CTRL[5]; static long hits=0;
static void gen(uint32_t seed,int type,int bsd,int wide,uint32_t*out){ int64_t r[64+NOUT+700]; int deg=DEG[type],sep=SEP[type];
  if(type==0){ uint32_t s=seed; for(int i=0;i<NOUT;i++){ s=1103515245u*s+12345u; out[i]=(s>>1)&0x7fffffff; } return; }
  r[0]=seed?seed:1;
  for(int i=1;i<deg;i++){ if(bsd) r[i]=(int32_t)(1103515245u*(uint32_t)r[i-1]+12345u); else { int32_t x=(int32_t)r[i-1]; int32_t hi=x/127773, lo=x%127773; int32_t w=16807*lo-2836*hi; if(w<0)w+=2147483647; r[i]=w; } }
  int f=sep, rr=0; // fptr = &state[sep], rptr = &state[0]; discard 10*deg outputs
  int64_t st[64]; for(int i=0;i<deg;i++)st[i]=r[i];
  for(int k=0;k<10*deg+NOUT;k++){ int64_t s = wide ? (st[f]+st[rr]) : (int64_t)(int32_t)((uint32_t)st[f]+(uint32_t)st[rr]); st[f]=s; uint32_t o = wide ? (uint32_t)((s>>1)&0x7fffffff) : ((uint32_t)s>>1); if(k>=10*deg) out[k-10*deg]=o; f=(f+1)%deg; rr=(rr+1)%deg; }
}
int main(int argc,char**argv){ long s0=atol(argv[1]),s1=atol(argv[2]); int control=(argc>3); uint32_t out[NOUT];
  if(control){ gen((uint32_t)(s0+5),1,0,0,out); memcpy(CTRL,out+30,20); }
  for(long s=s0;s<s1;s++) for(int type=0;type<5;type++) for(int bsd=0;bsd<2;bsd++) for(int wide=0;wide<2;wide++){ if(type==0&&(bsd||wide))continue; gen((uint32_t)s,type,bsd,wide,out);
    for(int i=0;i+5<=NOUT;i++){ for(int v=0;v<4;v++) if(out[i]==W[v][0]&&!memcmp(out+i,W[v],20)){printf("HIT value %d seed=%ld type=%d bsd=%d wide=%d at %d\n",v,s,type,bsd,wide,i);hits++;} if(control&&out[i]==CTRL[0]&&!memcmp(out+i,CTRL,20))printf("CONTROL seed=%ld type=%d at %d\n",s,type,i);} }
  printf("done %ld..%ld hits=%ld\n",s0,s1,hits); return 0; }
