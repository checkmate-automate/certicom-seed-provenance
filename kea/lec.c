// L'Ecuyer 1988 combined MLCG (RANLIB ignlgi, NR ran2 core): s1 <- 40014*s1 mod 2147483563, s2 <- 40692*s2 mod 2147483399,
// z = (s1 - s2) mod 2147483562, output z (or z+1). Brute force s1 over its full range for each start word; s2 follows; verify next 4 words.
// Also ran1-style Park-Miller through a Bays-Durham shuffle can't be inverted this way; handled by seed sweep in nr.c.
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
static const uint32_t W[6][5]={{0x6201dd56,0x237c228a,0x3f54bc7e,0x794bdf32,0x41c67ea6},{0x62319ac4,0x7de14518,0x0abd322c,0x59e2b600,0x2781e494},{0x63decdad,0x4487eb71,0x31dff4f5,0x1cfbae39,0x446b9b3d},{0x52bfa1d7,0x2f1cf0fb,0x0ff6d5df,0x15fb7483,0x167eb0e7},
 {0x237c228a,0x3f54bc7e,0x794bdf32,0x41c67ea6,0x62319ac4},{0x1cfbae39,0x446b9b3d,0x52bfa1d7,0x2f1cf0fb,0x0ff6d5df}}; // last two: across ra->xa and xb->rb
int main(int argc,char**argv){ const uint64_t m1=2147483563ULL,m2=2147483399ULL,a1=40014,a2=40692; int control=(argc>1);
  uint32_t WC[5]; if(control){ uint64_t s1=12345,s2=67890; for(int i=0;i<5;i++){s1=a1*s1%m1;s2=a2*s2%m2;WC[i]=(uint32_t)((s1+m1-1-s2)%(m1-1))+1;} }
  int NV=control?7:6;
  for(int v=0;v<NV;v++){ const uint32_t*w=(v<6)?W[v]:WC;
    for(int off=0;off<2;off++){ // output = z or z+1
      uint64_t z0=w[0]-off;
      for(uint64_t s1=1;s1<m1;s1++){ uint64_t s2=(s1+m1-1-z0)%(m1-1); if(s2==0||s2>=m2)continue; uint64_t t1=s1,t2=s2; int ok=1;
        for(int i=1;i<5;i++){ t1=a1*t1%m1; t2=a2*t2%m2; uint64_t z=(t1+m1-1-t2)%(m1-1); if(z!=w[i]-off){ok=0;break;} }
        if(ok) printf("%s value %d off=%d s1=%llu s2=%llu\n",v==6?"CONTROL":"HIT",v,off,(unsigned long long)s1,(unsigned long long)s2); } } }
  printf("lecuyer done\n"); return 0; }
