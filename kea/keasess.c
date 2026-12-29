// Was the KEA test-vector DSS SEED produced by the NIST-curve program? For every srand48 clock t in [t0,t1), run the prime pipeline
// (20 bytes = lrand48()>>23 each, i.e. (x>>17)>>23), take candidates k = 1..K as 20-byte SEEDs, and test q' = (SHA1(S)^SHA1(S+1))|2^159|1
// against the KEA q, the FIPS 186 App.5 q, and whether S equals the App.5 SEED. Also the halved-clock reading. Planted control: a chosen (t,k) whose q' is added as a target.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <openssl/sha.h>
static const uint64_t A=0x5DEECE66DULL,C=0xB,M=(1ULL<<48)-1;
static unsigned char TQ[4][20]; static int NQ=2; static unsigned char TS[20];
static void qprime(const unsigned char*s,unsigned char*q){unsigned char a[20],b[20],s1[20];SHA1(s,20,a);memcpy(s1,s,20);for(int i=19;i>=0;i--){if(++s1[i])break;}SHA1(s1,20,b);for(int i=0;i<20;i++)q[i]=a[i]^b[i];q[0]|=0x80;q[19]|=1;}
static void hex(const char*h,unsigned char*o){for(int i=0;i<20;i++){unsigned int b;sscanf(h+2*i,"%2x",&b);o[i]=b;}}
int main(int argc,char**argv){ long t0=atol(argv[1]),t1=atol(argv[2]); int K=atoi(argv[3]);
  hex("97ad85fd2b371ed069818ab3c6ee8773d9db029d",TQ[0]); hex("c773218c737ec8ee993b4f2ded30f48edace915f",TQ[1]); hex("d5014e4b60ef2ba8b6211b4062ba3224e0427dd3",TS);
  if(argc>4){ // control: t = t0+5, k = 3
    uint64_t x=((uint64_t)(uint32_t)(t0+5)<<16)|0x330E; unsigned char s[20]; for(int k=1;k<=3;k++) for(int i=0;i<20;i++){x=(A*x+C)&M; s[i]=(unsigned char)((x>>17)>>23);} qprime(s,TQ[2]); NQ=3; }
  long hits=0;
  for(long t=t0;t<t1;t++){ uint64_t x=((uint64_t)(uint32_t)t<<16)|0x330E; unsigned char s[20],q[20];
    for(int k=1;k<=K;k++){ for(int i=0;i<20;i++){x=(A*x+C)&M; s[i]=(unsigned char)((x>>17)>>23);}
      if(!memcmp(s,TS,20)){printf("HIT SEED(App5) t=%ld k=%d\n",t,k);hits++;}
      qprime(s,q); for(int j=0;j<NQ;j++) if(!memcmp(q,TQ[j],20)){printf("HIT q target %d t=%ld k=%d\n",j,t,k);hits++;} } }
  printf("done %ld..%ld K=%d hits=%ld\n",t0,t1,K,hits); return 0; }
