// Exact support, lexicographically ordered five-subsets. No realized outcome input.
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
using number = uint8_t;
using Line = array<number,5>;
using Two = array<double,2>;
constexpr int N=2118760, M=6*11*11;
using Marg = array<double,50>;
using Cells = array<double,M>;
using ByOccurrence = array<Two,5>;

extern "C" int enumerate_lines(Line *lines){
    int n=0;
    for(int a=0;a<46;++a)for(int b=a+1;b<47;++b)for(int c=b+1;c<48;++c)
    for(int d=c+1;d<49;++d)for(int e=d+1;e<50;++e)
        lines[n++]={number(a),number(b),number(c),number(d),number(e)};
    return n;
}

// r[l][j] is the pair of signed, successive normalizer factors when label
// l is the (j+1)-st label in its exchangeability block within a possible line.
inline Two block_ratio(const Line &l, const number *id, const ByOccurrence *r){
    Two ans={1,1};
    for(int j=0;j<5;++j){
        int m=0;
        for(int i=0;i<j;++i)m+=id[l[i]]==id[l[j]];
        const Two &v=r[l[j]][m];
        ans[0]*=v[0];ans[1]*=v[1];
    }
    return ans;
}

extern "C" void generate(const Line *lines, int ncomp, const Marg *wt, const double *coef,
                         const number *idP,const ByOccurrence *rP,const double *priorP,
                         const number *idA,const ByOccurrence *rA,
                         const number *out,const number *hist,const number *geo,
                         double *base, double *p,double *aP,double *aM,
                         uint16_t *cell, number *intersection, number *flaghits,const number *flag){
    for(int t=0;t<N;++t){
        auto &l=lines[t];
        double sum=0;
        for(int j=0;j<ncomp;++j){
            const Marg &w=wt[j];
            sum+=coef[j]*w[l[0]]*w[l[1]]*w[l[2]]*w[l[3]]*w[l[4]];
        }
        base[t]=sum;
        auto lr=block_ratio(l,idP,rP);
        p[t]=sum*(priorP[0]*lr[0]+priorP[1]*lr[1]);
        auto ar=block_ratio(l,idA,rA);
        aP[t]=p[t]*ar[0];aM[t]=p[t]*ar[1];
        int k=0,h=0,g=0,z=0,u=0;
        for(int j=0;j<5;++j){
            k+=out[l[j]];u+=flag[l[j]];
            for(int i=0;i<j;++i){
                int q=l[i]*50+l[j];
                h+=hist[q];g+=geo[q];z+=hist[q]*geo[q];
            }
        }
        cell[t]=121*k+11*h+g;
        intersection[t]=z;flaghits[t]=u;
    }
}

// Iteratively match all label marginals while renormalizing each (k,h,g)
// cell exactly at every iteration. Use multiplicative updates in the dual.
extern "C" int balance(const Line *lines, const uint16_t *cell, const number *inter,
                        const double *control, double factor, double *answer,double *res){
    Cells mass{},den{},sc{};
    Marg target{},f{},m{};
    f.fill(1.);
    double z[11];
    for(int i=0;i<=10;++i)z[i]=pow(factor,i);
    for(int t=0;t<N;++t){
        mass[cell[t]]+=control[t];
        for(int v:lines[t])target[v]+=control[t];
    }
    for(int it=1;it<=250;++it){
        den.fill(0.);m.fill(0.);
        for(int t=0;t<N;++t){
            auto &l=lines[t];
            double x=control[t]*z[inter[t]]*f[l[0]]*f[l[1]]*f[l[2]]*f[l[3]]*f[l[4]];
            den[cell[t]]+=x;
            answer[t]=x;
        }
        for(int i=0;i<M;++i)sc[i]=mass[i]>0 ? mass[i]/den[i]:0;
        for(int t=0;t<N;++t){
            answer[t]*=sc[cell[t]];
            for(int v:lines[t])m[v]+=answer[t];
        }
        double err=0;
        for(int v=0;v<50;++v)err=max(err,abs(target[v]-m[v]));
        if(err<2e-10){
            res[0]=err;
            for(int i=0;i<50;++i)res[i+1]=log(f[i]);
            return it;
        }
        for(int v=0;v<50;++v)f[v]*=target[v]/m[v];
    }
    return -1;
}

extern "C" void margins(const Line *lines,const double *p,double *ans){
    fill(ans,ans+50,0.);
    for(int t=0;t<N;++t)for(int v:lines[t])ans[v]+=p[t];
}
