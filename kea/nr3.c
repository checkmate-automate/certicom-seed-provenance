// NR ran1 / ran2 with their internal 31-bit integer outputs (iy) exposed exactly, seeded idum=-t; plus ran3's mj. Seeds: every second 1990..mid-1998, and 0..2^24.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define IA 16807
#define IM 2147483647
#define IQ 127773
#define IR 2836
#define NTAB 32
#define NDIV (1+(IM-1)/NTAB)
static long ran1i(long *idum){int j;long k;static long iy=0;static long iv[NTAB];
 if(*idum<=0||!iy){if(-(*idum)<1)*idum=1;else *idum=-(*idum);for(j=NTAB+7;j>=0;j--){k=(*idum)/IQ;*idum=IA*(*idum-k*IQ)-IR*k;if(*idum<0)*idum+=IM;if(j<NTAB)iv[j]=*idum;}iy=iv[0];}
 k=(*idum)/IQ;*idum=IA*(*idum-k*IQ)-IR*k;if(*idum<0)*idum+=IM;j=iy/NDIV;iy=iv[j];iv[j]=*idum;return iy;}
#define IM1 2147483563
#define IM2 2147483399
#define IMM1 (IM1-1)
#define IA1 40014
#define IA2 40692
#define IQ1 53668
#define IQ2 52774
#define IR1 12211
#define IR2 3791
#define NDIV2 (1+IMM1/NTAB)
static long ran2i(long *idum){int j;long k;static long idum2=123456789;static long iy=0;static long iv[NTAB];
 if(*idum<=0){if(-(*idum)<1)*idum=1;else *idum=-(*idum);idum2=(*idum);for(j=NTAB+7;j>=0;j--){k=(*idum)/IQ1;*idum=IA1*(*idum-k*IQ1)-k*IR1;if(*idum<0)*idum+=IM1;if(j<NTAB)iv[j]=*idum;}iy=iv[0];}
 k=(*idum)/IQ1;*idum=IA1*(*idum-k*IQ1)-k*IR1;if(*idum<0)*idum+=IM1;k=idum2/IQ2;idum2=IA2*(idum2-k*IQ2)-k*IR2;if(idum2<0)idum2+=IM2;j=iy/NDIV2;iy=iv[j]-idum2;iv[j]=*idum;if(iy<1)iy+=IMM1;return iy;}
#define MBIG 1000000000
#define MSEED 161803398
static long ran3i(long *idum){static int inext,inextp;static long ma[56];static int iff=0;long mj,mk;int i,ii,k;
 if(*idum<0||iff==0){iff=1;mj=labs(MSEED-labs(*idum));mj%=MBIG;ma[55]=mj;mk=1;for(i=1;i<=54;i++){ii=(21*i)%55;ma[ii]=mk;mk=mj-mk;if(mk<0)mk+=MBIG;mj=ma[ii];}
  for(k=1;k<=4;k++)for(i=1;i<=55;i++){ma[i]-=ma[1+(i+30)%55];if(ma[i]<0)ma[i]+=MBIG;}inext=0;inextp=31;*idum=1;}
 if(++inext==56)inext=1;if(++inextp==56)inextp=1;mj=ma[inext]-ma[inextp];if(mj<0)mj+=MBIG;ma[inext]=mj;return mj;}
static const uint32_t W[4][5]={{0x6201dd56,0x237c228a,0x3f54bc7e,0x794bdf32,0x41c67ea6},{0x62319ac4,0x7de14518,0x0abd322c,0x59e2b600,0x2781e494},{0x63decdad,0x4487eb71,0x31dff4f5,0x1cfbae39,0x446b9b3d},{0x52bfa1d7,0x2f1cf0fb,0x0ff6d5df,0x15fb7483,0x167eb0e7}};
static uint32_t CTRL[5]; static long hits=0;
static void chk(const uint32_t*o,int n,const char*g,long t){for(int i=0;i+5<=n;i++){for(int v=0;v<4;v++)if(o[i]==W[v][0]&&!memcmp(o+i,W[v],20)){printf("HIT %s value %d t=%ld at %d\n",g,v,t,i);hits++;} if(o[i]==CTRL[0]&&!memcmp(o+i,CTRL,20))printf("CONTROL %s t=%ld at %d\n",g,t,i);}}
int main(int argc,char**argv){long t0=atol(argv[1]),t1=atol(argv[2]);int control=(argc>3);enum{NO=200};uint32_t a[NO],b[NO],c[NO],d[NO];
 if(control){long id=-(t0+11);for(int i=0;i<NO;i++)a[i]=ran2i(&id);memcpy(CTRL,a+50,20);}
 for(long t=t0;t<t1;t++){long id;
  id=-t;for(int i=0;i<NO;i++)a[i]=ran1i(&id);chk(a,NO,"ran1 iy",t);
  id=-t;for(int i=0;i<NO;i++){long y=ran2i(&id);b[i]=y;c[i]=y-1;}chk(b,NO,"ran2 iy",t);chk(c,NO,"ran2 iy-1",t);
  id=-t;for(int i=0;i<NO;i++)d[i]=ran3i(&id);chk(d,NO,"ran3 mj",t);}
 printf("done %ld..%ld hits=%ld\n",t0,t1,hits);return 0;}
