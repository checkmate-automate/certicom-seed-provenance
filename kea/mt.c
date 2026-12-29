// MT19937 (1998 mt19937.c: sgenrand with 69069; 2002 init_genrand with 1812433253) on the KEA words: outputs >>1 and &0x7fffffff,
// seeds every second 1990-01-01..1998-06-01 and 0..2^24; first 640 outputs; match any value's five words consecutively.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define N 624
#define M 397
static const uint32_t W[4][5]={{0x6201dd56,0x237c228a,0x3f54bc7e,0x794bdf32,0x41c67ea6},{0x62319ac4,0x7de14518,0x0abd322c,0x59e2b600,0x2781e494},{0x63decdad,0x4487eb71,0x31dff4f5,0x1cfbae39,0x446b9b3d},{0x52bfa1d7,0x2f1cf0fb,0x0ff6d5df,0x15fb7483,0x167eb0e7}};
static uint32_t mt[N]; static uint32_t CTRL[5];
static void init_old(uint32_t s){ mt[0]=s&0xffffffff; for(int i=1;i<N;i++) mt[i]=(69069*mt[i-1])&0xffffffff; }
static void init_new(uint32_t s){ mt[0]=s; for(int i=1;i<N;i++) mt[i]=1812433253u*(mt[i-1]^(mt[i-1]>>30))+i; }
static void gen(uint32_t*out){ static const uint32_t mag[2]={0,0x9908b0df}; uint32_t y;
  for(int kk=0;kk<N-M;kk++){y=(mt[kk]&0x80000000)|(mt[kk+1]&0x7fffffff);mt[kk]=mt[kk+M]^(y>>1)^mag[y&1];}
  for(int kk=N-M;kk<N-1;kk++){y=(mt[kk]&0x80000000)|(mt[kk+1]&0x7fffffff);mt[kk]=mt[kk+(M-N)]^(y>>1)^mag[y&1];}
  y=(mt[N-1]&0x80000000)|(mt[0]&0x7fffffff); mt[N-1]=mt[M-1]^(y>>1)^mag[y&1];
  for(int i=0;i<N;i++){ y=mt[i]; y^=y>>11; y^=(y<<7)&0x9d2c5680; y^=(y<<15)&0xefc60000; y^=y>>18; out[i]=y; } }
int main(int argc,char**argv){ long s0=atol(argv[1]),s1=atol(argv[2]); int control=(argc>3); uint32_t out[N],sh[N],mk[N]; long hits=0;
  if(control){ init_old((uint32_t)(s0+3)); gen(out); for(int i=0;i<5;i++)CTRL[i]=out[100+i]>>1; }
  for(long s=s0;s<s1;s++) for(int ini=0;ini<2;ini++){ if(ini)init_new((uint32_t)s); else init_old((uint32_t)s); gen(out);
    for(int i=0;i<N;i++){sh[i]=out[i]>>1; mk[i]=out[i]&0x7fffffff;}
    for(int i=0;i+5<=N;i++){ for(int v=0;v<4;v++){ if(sh[i]==W[v][0]&&!memcmp(sh+i,W[v],20)){printf("HIT >>1 value %d seed=%ld init=%d at %d\n",v,s,ini,i);hits++;} if(mk[i]==W[v][0]&&!memcmp(mk+i,W[v],20)){printf("HIT mask value %d seed=%ld init=%d at %d\n",v,s,ini,i);hits++;} }
      if(control&&sh[i]==CTRL[0]&&!memcmp(sh+i,CTRL,20))printf("CONTROL seed=%ld init=%d at %d\n",s,ini,i); } }
  printf("done %ld..%ld hits=%ld\n",s0,s1,hits); return 0; }
