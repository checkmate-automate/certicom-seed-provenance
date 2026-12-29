#include <openssl/ec.h>
#include <openssl/bn.h>
#include <cassert>
#include <iostream>
#include <sstream>
#include <fstream>
#include <vector>
#include <unordered_map>
#include <string>
using namespace std;
BIGNUM* bn(const string &s){BIGNUM*r=nullptr;assert(BN_hex2bn(&r,s.c_str()));return r;}
vector<string> split(string s){vector<string>v;stringstream t(s);string x;while(getline(t,x,'|'))v.push_back(x);return v;}
int main(int argc,char**argv){assert(argc==3);BN_CTX*ctx=BN_CTX_new();ifstream curves(argv[1]);string line;
while(getline(curves,line)){if(line.empty()||line[0]=='#')continue;auto d=split(line);assert(d.size()==11);auto f=bn(d[2]),a=bn(d[3]),b=bn(d[4]),n=bn(d[5]),h=bn(d[6]);EC_GROUP*g=d[1]=="prime"?EC_GROUP_new_curve_GFp(f,a,b,ctx):EC_GROUP_new_curve_GF2m(f,a,b,ctx);assert(g);auto point=[&](){return EC_POINT_new(g);};auto P=point(),Q=point(),W=point(),T=point(),J=point(),D=point();assert(EC_POINT_set_affine_coordinates(g,P,bn(d[7]),bn(d[8]),ctx));assert(EC_POINT_set_affine_coordinates(g,Q,bn(d[9]),bn(d[10]),ctx));assert(EC_POINT_is_on_curve(g,P,ctx)==1&&EC_POINT_is_on_curve(g,Q,ctx)==1);assert(EC_POINT_mul(g,W,nullptr,P,n,ctx)&&EC_POINT_is_at_infinity(g,W));assert(EC_POINT_mul(g,W,nullptr,Q,n,ctx)&&EC_POINT_is_at_infinity(g,W));assert(EC_GROUP_set_generator(g,P,n,h));assert(EC_GROUP_check(g,ctx)==1);cout<<d[0]<<" group and both points verified"<<endl;
// Verify a synthetic positive control, then test fixed candidate set on published challenge only.
auto k=BN_new();BN_set_word(k,1234567);assert(EC_POINT_mul(g,T,k,nullptr,nullptr,ctx));assert(EC_POINT_mul(g,W,k,nullptr,nullptr,ctx));assert(EC_POINT_cmp(g,T,W,ctx)==0);
ifstream vals(argv[2]);string l;size_t count=0,hits=0;while(getline(vals,l)){if(l.empty())continue;auto x=bn(l);assert(BN_nnmod(k,x,n,ctx));BN_free(x);if(BN_is_zero(k))continue;assert(EC_POINT_mul(g,W,k,nullptr,nullptr,ctx));if(EC_POINT_cmp(g,W,Q,ctx)==0){cout<<"MATCH "<<l<<endl;hits++;}assert(EC_POINT_invert(g,W,ctx));if(EC_POINT_cmp(g,W,Q,ctx)==0){cout<<"NEGATIVE MATCH "<<l<<endl;hits++;}count++;}cout<<"seed/parameter candidates "<<count<<" +/- tested; matches "<<hits<<endl;
// Bounded public challenge search: |d| < 2^32, with a planted target positive control.
const unsigned m=65536;auto key=[&](EC_POINT*p){unsigned char buf[100];auto z=EC_POINT_point2oct(g,p,POINT_CONVERSION_COMPRESSED,buf,sizeof(buf),ctx);assert(z);return string((char*)buf,z);};unordered_map<string,unsigned>tab;tab.reserve(m*2);assert(EC_POINT_set_to_infinity(g,J));for(unsigned i=0;i<m;i++){tab.emplace(key(J),i);assert(EC_POINT_add(g,J,J,P,ctx));}assert(EC_POINT_copy(D,J));assert(EC_POINT_invert(g,D,ctx));auto lookup=[&](EC_POINT*target){assert(EC_POINT_copy(J,target));for(unsigned i=0;i<m;i++){auto it=tab.find(key(J));if(it!=tab.end()){return ((unsigned long long)i*m+it->second);}assert(EC_POINT_add(g,J,J,D,ctx));}return ~0ull;};assert(lookup(T)==1234567);auto pos=lookup(Q);assert(EC_POINT_copy(T,Q)&&EC_POINT_invert(g,T,ctx));auto neg=lookup(T);cout<<"bounded positive control passed; d in [0,2^32) "<<(pos==~0ull?"none":to_string(pos))<<"; -d in [0,2^32) "<<(neg==~0ull?"none":to_string(neg))<<endl;
if(d[0]=="ECC2K-130"){auto x=BN_new(),y=BN_new();assert(EC_POINT_copy(W,P));unsigned mfield=BN_num_bits(f)-1;unsigned hits=0;for(unsigned i=0;i<mfield;i++){if(EC_POINT_cmp(g,W,Q,ctx)==0)hits++;assert(EC_POINT_invert(g,W,ctx));if(EC_POINT_cmp(g,W,Q,ctx)==0)hits++;assert(EC_POINT_invert(g,W,ctx));assert(EC_POINT_get_affine_coordinates(g,W,x,y,ctx));assert(BN_GF2m_mod_sqr(x,x,f,ctx)&&BN_GF2m_mod_sqr(y,y,f,ctx));assert(EC_POINT_set_affine_coordinates(g,W,x,y,ctx));}assert(EC_POINT_cmp(g,W,P,ctx)==0);cout<<"Frobenius orbit +/- "<<2*mfield<<" checks, hits "<<hits<<endl;}
}
}
