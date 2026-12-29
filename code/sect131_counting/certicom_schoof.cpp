#include <bits/stdc++.h>
#include <wmmintrin.h>
using namespace std; using U=uint64_t;
struct F{U a=0,b=0,c=0; F(){} F(U v):a(v){} F(U a,U b,U c):a(a),b(b),c(c){} explicit operator bool()const{return a||b||c;} bool operator==(const F&o)const{return a==o.a&&b==o.b&&c==o.c;} F& operator^=(const F&o){a^=o.a;b^=o.b;c^=o.c;return *this;}};
inline F red(U*w){U h0=(w[2]>>3)|(w[3]<<61),h1=(w[3]>>3)|(w[4]<<61),h2=(w[4]>>3)|(w[5]<<61);U r0=w[0]^h0^(h0<<2)^(h0<<3)^(h0<<8);U r1=w[1]^h1^(h1<<2)^(h1<<3)^(h1<<8)^(h0>>62)^(h0>>61)^(h0>>56);U r2=(w[2]&7)^h2^(h2<<2)^(h2<<3)^(h2<<8)^(h1>>62)^(h1>>61)^(h1>>56);U hi=r2>>3;r0^=hi^(hi<<2)^(hi<<3)^(hi<<8);return F(r0,r1,r2&7);}
inline void cl(U a,U b,U &l,U &h){__m128i v=_mm_clmulepi64_si128(_mm_set_epi64x(0,a),_mm_set_epi64x(0,b),0);l^=(U)_mm_cvtsi128_si64(v);h^=(U)_mm_cvtsi128_si64(_mm_srli_si128(v,8));}
inline F mul(F x,F y){if(!x||!y)return F();if(x==F(1))return y;if(y==F(1))return x;U w[6]={};cl(x.a,y.a,w[0],w[1]);cl(x.a,y.b,w[1],w[2]);cl(x.b,y.a,w[1],w[2]);cl(x.b,y.b,w[2],w[3]);cl(x.a,y.c,w[2],w[3]);cl(x.c,y.a,w[2],w[3]);cl(x.b,y.c,w[3],w[4]);cl(x.c,y.b,w[3],w[4]);cl(x.c,y.c,w[4],w[5]);return red(w);}
inline F sq(F x){U w[6]={};cl(x.a,x.a,w[0],w[1]);cl(x.b,x.b,w[2],w[3]);cl(x.c,x.c,w[4],w[5]);return red(w);}
F inv(F x){if(!x)throw runtime_error("inverse zero");if(x==F(1))return x;F r=x;int k=1;for(int i=6;i>=0;--i){F t=r;for(int j=0;j<k;j++)t=sq(t);r=mul(r,t);k*=2;if((130>>i)&1){r=mul(sq(r),x);k++;}}assert(k==130);return sq(r);}
F parse(string s){if(s.substr(0,2)=="0x")s=s.substr(2);F r;for(char c:s){int n=c<='9'?c-'0':tolower(c)-'a'+10;r=F((r.a<<4)|n,(r.b<<4)|(r.a>>60),(r.c<<4)|(r.b>>60));}return r;}
using P=vector<F>; const P X={F(),F(1)}, ONE={F(1)};
void trim(P& a){while(!a.empty()&&!a.back())a.pop_back();} P add(P a,const P&b){a.resize(max(a.size(),b.size()));for(size_t i=0;i<b.size();i++)a[i]^=b[i];trim(a);return a;}
P scale(P a,F b){for(auto &x:a)x=mul(x,b);trim(a);return a;}
P prod(const P&a,const P&b){if(a.empty()||b.empty())return {};P r(a.size()+b.size()-1);for(size_t i=0;i<a.size();i++)if(a[i])for(size_t j=0;j<b.size();j++)if(b[j])r[i+j]^=mul(a[i],b[j]);trim(r);return r;}
P square(const P&a){if(a.empty())return {};P r(2*a.size()-1);for(size_t i=0;i<a.size();i++)r[2*i]=sq(a[i]);return r;}
pair<P,P> divrem(P a,const P&b){if(b.empty())throw runtime_error("poly div zero");P q(a.size()>=b.size()?a.size()-b.size()+1:0);F invb=inv(b.back());while(a.size()>=b.size()){size_t k=a.size()-b.size();F v=mul(a.back(),invb);q[k]=v;for(size_t j=0;j+1<b.size();j++)if(b[j])a[k+j]^=mul(v,b[j]);a.pop_back();trim(a);}trim(q);return {q,a};}
P gcd(P a,P b){while(!b.empty()){P r=divrem(a,b).second;a=move(b);b=move(r);}return a.empty()?a:scale(a,inv(a.back()));}
F B; P modp; P rem(P a){while(a.size()>=modp.size()){size_t k=a.size()-modp.size();F v=a.back();for(size_t j=0;j+1<modp.size();j++)if(modp[j])a[k+j]^=mul(v,modp[j]);a.pop_back();trim(a);}return a;}
P rmul(const P&a,const P&b){return rem(prod(a,b));} P rsq(const P&a){return rem(square(a));}
P rinv(P a){P r=modp,s=a,u={},v=ONE;while(!s.empty()){auto [q,t]=divrem(r,s);P w=add(u,prod(q,v));r=move(s);s=move(t);u=move(v);v=move(w);}if(r.size()!=1)throw runtime_error("nonunit");return rem(scale(u,inv(r[0])));}
map<int,P> psis; P psi(int n){if(psis.count(n))return psis[n];P r;int k=n/2;if(n%2){P s=psi(k),t=psi(k+1);r=add(prod(psi(k+2),prod(square(s),s)),prod(psi(k-1),prod(square(t),t)));}else{r=prod(psi(k),add(prod(psi(k+2),square(psi(k-1))),prod(psi(k-2),square(psi(k+1)))));assert(!r.empty()&&!r[0]);r.erase(r.begin());}return psis[n]=r;}
void init(F b){B=b;psis.clear();psis[0]={};psis[1]=ONE;psis[2]=X;psis[3]={b,F(),F(),F(1),F(1)};psis[4]={F(),F(),b,F(),F(),F(),F(1)};}
bool torsion(int l){modp=psi(l);assert(modp.size()==(l*l+1)/2&&modp.back()==F(1));P z=X;for(int i=0;i<131;i++)z=rsq(z);P g=gcd(modp,add(z,X));if(g.size()<=1)return false;modp=g;F sb=B;for(int i=0;i<130;i++)sb=sq(sb);P h=add(add(X,ONE),scale(rinv(X),sb)),s=h;for(int i=1;i<131;i++){h=rsq(h);s=add(s,h);}return gcd(g,s).size()>1;}
P H;
struct Z{P u,v;}; Z za(Z a,const Z&b){return {add(a.u,b.u),add(a.v,b.v)};} Z zp(P p){return {{},p};} Z zs(Z a){P u=rsq(a.u);return {u,add(rsq(a.v),rmul(u,H))};} Z zm(const Z&a,const P&b){return {rmul(a.u,b),rmul(a.v,b)};} bool ze(const Z&a,const Z&b){return a.u==b.u&&a.v==b.v;}
struct Pt{P x;Z y;}; Pt dbl(const Pt&p){P ix=rinv(p.x);Z s=za(zp(p.x),zm(p.y,ix));Z t=za(za(zs(s),s),zp(ONE));assert(t.u.empty());P xx=t.v;Z yy=za(zp(rsq(p.x)),zm(za(s,zp(ONE)),xx));return {xx,yy};}
Pt ptplus(const Pt&p,const Pt&q){if(p.x==q.x){if(ze(p.y,q.y))return dbl(p);throw runtime_error("opposite points");}P di=rinv(add(p.x,q.x));Z s=zm(za(p.y,q.y),di);Z t=za(za(zs(s),s),zp(add(add(p.x,q.x),ONE)));assert(t.u.empty());P xx=t.v;Z yy=za(za(zm(s,add(p.x,xx)),zp(xx)),p.y);return {xx,yy};}
Pt neg(Pt p){p.y=za(p.y,zp(p.x));return p;}
int powmod(int a,int e,int l){int r=1;while(e){if(e&1)r=r*a%l;a=a*a%l;e>>=1;}return r;}
int trace(int l){modp=psi(l);assert(modp.back()==F(1));P xinv=rinv(X);H=add(add(X,ONE),scale(rsq(xinv),B));
 P xq=X,hpow=H,s={};for(int i=0;i<131;i++){xq=rsq(xq);s=add(s,hpow);hpow=rsq(hpow);}P s1=s,xqq=xq;for(int i=0;i<131;i++){xqq=rsq(xqq);s=add(s,hpow);hpow=rsq(hpow);}
 Pt A={xqq,{xqq,rmul(xqq,s)}};
 int q=powmod(2,131,l);Pt P0={X,{X,{}}};vector<Pt> pm={Pt{},P0};int k=min(q,l-q);for(int j=2;j<=k;j++)pm.push_back(j==2?dbl(P0):ptplus(pm.back(),P0));Pt C= q<=l/2?pm[k]:neg(pm[k]);
 if(A.x==C.x&&ze(A.y,neg(C).y))return 0;
 Pt Q={xq,{xq,rmul(xq,s1)}};
 P D=add(A.x,C.x);Z N=za(A.y,C.y);P D2=rsq(D);Z N2=zs(N);Z ND=zm(N,D);Z rhs=za(N2,ND);
 Pt sum;if(D.empty()){if(!ze(A.y,C.y))throw runtime_error("same x mixed signs");sum=dbl(A);}Pt T=Q;int found=-1;
 for(int j=1;j<=l/2;j++){
  bool xok=D.empty()?T.x==sum.x:ze(zp(rmul(add(add(add(T.x,A.x),C.x),ONE),D2)),rhs);
  if(xok){for(int sign:{1,-1}){Pt V=sign==1?T:neg(T);bool yok=D.empty()?ze(V.y,sum.y):ze(zm(za(za(V.y,zp(V.x)),A.y),D),zm(N,add(A.x,V.x)));if(yok){if(found!=-1)throw runtime_error("ambiguous t");found=(j*sign+l)%l;}}}
  if(j<l/2)T=j==1?dbl(Q):ptplus(T,Q);
 }
 if(found<0)throw runtime_error("no trace");return found;
}
int main(int argc,char**argv){if(argc<3)return 1;F b=parse(argv[1]);init(b);for(int i=2;i<argc;i++){int l=stoi(argv[i]);auto t=chrono::steady_clock::now();try{int v=trace(l);cout<<l<<" "<<v<<" "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;}catch(exception&e){cerr<<l<<" ERROR "<<e.what()<<endl;}}}
