// Prefix only. Label bits 0..49. For pairs the endpoints of all completed
// edges determine the exact completed edge set by induced subgraph.
#include <array>
#include <cmath>
#include <cstdint>
#include <unordered_map>
using namespace std;
using Mask=uint64_t;
using Byte=uint8_t;
constexpr int N=2118760;
using Vec=array<double,50>;
using Factors=array<array<double,2>,5>;
struct Group {
    unordered_map<Mask,int> ids;
    int *index;
    Mask *keys;
    Byte *sizes;
    void include(int i,Mask s,int k){
        auto a=ids.emplace(s,ids.size());
        auto j=a.first->second;
        index[i]=j;
        if(a.second){keys[j]=s;sizes[j]=k;}
    }
};

extern "C" int partition_sets(const int *prev, Mask recent,Mask flags,const Mask *adj,
    const Vec *wt,const double *coef,const Byte *block,const Factors *factor,
    double *mass,Byte *trans,int *indices,Mask *keys,Byte *sizes,int *lengths){
    Group A{{},indices,keys,sizes},B{{},indices+N,keys+N,sizes+N};
    int d0=0;
    for(int j=0;j<5;j++)d0+=prev[j]%10;
    int r=0;
    for(int a=0;a<46;a++)for(int b=a+1;b<47;b++)for(int c=b+1;c<48;c++)
    for(int d=c+1;d<49;d++)for(int e=d+1;e<50;e++,r++){
        const int x[]={a,b,c,d,e};
        Mask w=(Mask(1)<<a)|(Mask(1)<<b)|(Mask(1)<<c)|(Mask(1)<<d)|(Mask(1)<<e);
        int h=0,v=0,l=0,k=0;
        Mask ends=0;
        double pos=1,neg=1;
        for(int j=0;j<5;j++){
            int n=x[j],diff=n+1-prev[j];
            h=3*h+1+(diff>0)-(diff<0);
            v+=abs(diff);l+=(n+1)%10;
            Mask links=adj[n]&w;
            if(links){ends|=Mask(1)<<n;k+=__builtin_popcountll(links);}
            int p=0;
            for(int i=0;i<j;i++)p+=(block[x[i]]==block[n]);
            pos*=factor[n][p][0];neg*=factor[n][p][1];
        }
        trans[r]=h;trans[N+r]=v;trans[2*N+r]=abs(l-d0);
        trans[3*N+r]=__builtin_popcountll(w&recent);
        for(int i=0;i<4;i++){
            const auto &u=wt[i];
            mass[i*N+r]=u[a]*u[b]*u[c]*u[d]*u[e]*coef[i];
        }
        mass[4*N+r]=pos;mass[5*N+r]=neg;
        A.include(r,w&flags,__builtin_popcountll(w&flags));
        B.include(r,ends,k/2);
    }
    lengths[0]=A.ids.size();lengths[1]=B.ids.size();
    return r;
}
