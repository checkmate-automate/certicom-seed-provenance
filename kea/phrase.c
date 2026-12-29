// Phrase-with-counter model for the unknown DSS SEED behind the KEA test-vector q (and other targets).
// SEED candidates: H(phrase ‖ ctr) with H in {SHA-1, SHA-0, MD5 (zero-padded to 160)}, ctr formats: none, " %d", "%d", " %d." , "\n%d", 32-bit BE, 32-bit LE, 16-bit BE;
// ctr 0..CMAX. For each SEED: q' = (SHA1(SEED) ^ SHA1(SEED+1)) | 2^159 | 1. Compare q' and the SEED itself against all targets (18-byte prefix).
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#include <openssl/sha.h>
#include <openssl/md5.h>
#include "sha0.h"
static unsigned char TG[64][20]; static char TN[64][40]; static int NT;
static void check(const unsigned char*v,const char*what,const char*ph,int fmt,long c,int h){ for(int i=0;i<NT;i++) if(!memcmp(v,TG[i],18)) printf("HIT %s matches %s  phrase=\"%s\" fmt=%d ctr=%ld hash=%d\n",what,TN[i],ph,fmt,c,h); }
int main(int argc,char**argv){ long CMAX=atol(argv[1]);
  FILE*f=fopen("targets.txt","r"); char n[40],hx[64]; while(fscanf(f,"%39s %63s",n,hx)==2){ for(int i=0;i<20;i++){unsigned int b;sscanf(hx+2*i,"%2x",&b);TG[NT][i]=b;} strcpy(TN[NT],n); NT++; } fclose(f);
  // control: phrase "control" fmt 1 ctr 42 sha1 -> plant its q' as a target
  { unsigned char s[20],a[20],b[20]; const char*cp="control 42"; SHA1((unsigned char*)cp,strlen(cp),s); SHA1(s,20,a); unsigned char s1[20]; memcpy(s1,s,20); for(int i=19;i>=0;i--){ if(++s1[i]) break; } SHA1(s1,20,b); for(int i=0;i<20;i++)TG[NT][i]=a[i]^b[i]; TG[NT][0]|=0x80; TG[NT][19]|=1; strcpy(TN[NT],"CONTROL_q"); NT++; }
  FILE*pf=fopen(argc>2?argv[2]:"phrases.txt","r"); char ph[256]; long n_=0;
  while(fgets(ph,256,pf)){ ph[strcspn(ph,"\n")]=0; if(!*ph)continue;
    for(long c=0;c<=CMAX;c++) for(int fmt=0;fmt<8;fmt++){ unsigned char m[300]; int L=strlen(ph); memcpy(m,ph,L);
      if(fmt==0){ if(c) continue; }
      else if(fmt==1) L+=sprintf((char*)m+L," %ld",c); else if(fmt==2) L+=sprintf((char*)m+L,"%ld",c); else if(fmt==3) L+=sprintf((char*)m+L," %ld.",c);
      else if(fmt==4) L+=sprintf((char*)m+L,"\n%ld",c); else if(fmt==5){m[L++]=c>>24;m[L++]=c>>16;m[L++]=c>>8;m[L++]=c;} else if(fmt==6){m[L++]=c;m[L++]=c>>8;m[L++]=c>>16;m[L++]=c>>24;} else {m[L++]=c>>8;m[L++]=c;}
      for(int h=0;h<3;h++){ unsigned char s[20]={0};
        if(h==0) SHA1(m,L,s); else if(h==1) sha0(m,L,s); else MD5(m,L,s);
        n_++;
        check(s,"SEED",ph,fmt,c,h);
        unsigned char a[20],b[20],s1[20],q[20]; SHA1(s,20,a); memcpy(s1,s,20); for(int i=19;i>=0;i--){ if(++s1[i]) break; } SHA1(s1,20,b); for(int i=0;i<20;i++)q[i]=a[i]^b[i]; q[0]|=0x80; q[19]|=1;
        check(q,"q'",ph,fmt,c,h); } } }
  printf("done: %ld seed candidates, %d targets\n",n_,NT); return 0; }
