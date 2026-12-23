#include <array>
#include <cmath>
#include <cstdint>
// All possible sorted lines in 1..50. Unordered outcomes have equal mass.
// Inputs are prior row, recent-union mask and historical edge bit masks only.
extern "C" int census(const int* prev, uint64_t recent,const uint64_t* adj,
                      uint8_t* sign, uint8_t* vvd, uint8_t* digit, uint8_t* r, uint8_t* k){
 int digit0=0, i=0;
 for(int j=0;j<5;j++)digit0+=prev[j]%10;
 uint64_t bit[51]={};for(int j=1;j<=50;j++) bit[j]=1ULL<<j;
 for(int a=1;a<=46;a++)for(int b=a+1;b<=47;b++)for(int c=b+1;c<=48;c++)for(int d=c+1;d<=49;d++)for(int e=d+1;e<=50;e++){
    const int row[5]={a,b,c,d,e};
    uint64_t S=bit[a]|bit[b]|bit[c]|bit[d]|bit[e];
    int h=0,v=0,q=0,n=0;
    for(int j=0;j<5;j++){
        int delta=row[j]-prev[j];
        h=3*h+1+(delta>0)-(delta<0);
        v+=std::abs(delta);q+=row[j]%10;
        n+=!!(adj[row[j]]&S);
    }
    sign[i]=h;vvd[i]=v;digit[i]=std::abs(q-digit0);
    r[i]=__builtin_popcountll(S&recent);k[i]=n;i++;
 }
 return i;
}
// Sum the masses of 46 completions of every four-subset. A line's own
// mass appears 5 times, so subtract 4. No board identity is exported.
extern "C" void neighbourhood(const double *mass,double *sums){
 auto id=[](int a,int b,int c,int d){return ((a*51+b)*51+c)*51+d;};
 double *core=new double[51*51*51*51]();
 for(int pass=0;pass<2;pass++){
   int i=0;
   for(int a=1;a<=46;a++)for(int b=a+1;b<=47;b++)for(int c=b+1;c<=48;c++)for(int d=c+1;d<=49;d++)for(int e=d+1;e<=50;e++,i++){
    if(!pass && !mass[i])continue;
    int ids[5]={id(a,b,c,d),id(a,b,c,e),id(a,b,d,e),id(a,c,d,e),id(b,c,d,e)};
    if(!pass){for(int j:ids)core[j]+=mass[i];}
    else {double v=-4*mass[i];for(int j:ids)v+=core[j];sums[i]=v;}
   }
 }
 delete[] core;
}
