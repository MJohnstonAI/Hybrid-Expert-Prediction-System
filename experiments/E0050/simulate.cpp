// g++ -O3 -std=c++17 -fopenmp simulate.cpp -o simulate
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
constexpr int M=52,K=3,D=M*K;
constexpr double strength[]={.02,.10,.25};
using Row=array<int,5>;
using Rows=array<Row,59>;
using RNG=mt19937_64;
struct Op {int m,a,b,c,d;};
vector<Op> table[3][3][512];
void init(){
    ifstream f("offsets.txt");int m,a,b,c,d,num=0;
    while(f>>m>>a>>b>>c>>d){
        ++num;
        for(int r=max({a,b,c,d})/3;r<3;++r)
        for(int j=max({a%3,b%3,c%3,d%3});j<3;++j)
        for(int mask=0;mask<512;mask++){
            if(((mask>>a)&1)&&((mask>>b)&1)&&!((mask>>c)&1)&&!((mask>>d)&1))
                table[r][j][mask].push_back({m,a,b,c,d});
        }
    }
    assert(num==348);
}
Rows data58(){
    Rows H{};ifstream file("history.csv");string line;getline(file,line);
    for(int i=0;i<58;i++){
        getline(file,line);replace(line.begin(),line.end(),',',' ');istringstream s(line);
        string date;s>>date;
        for(int &v:H[i]){s>>v;assert(1<=v&&v<=50);--v;}
    }
    H[58]={8,16,20,29,47};return H;
}
using Edges=array<vector<int>,M>;
struct Grid{
    Edges E;
    int seen[M][2500]={};
    int stamp=0, n=0;
    uint64_t lit=0;
    void build(const Rows& H,int t){
        ++stamp;lit=0;
        for(int i=t-2;i<t;i++)for(int x:H[i])lit|=1ULL<<x;
        n=50-__builtin_popcountll(lit);
        for(auto& e:E)e.clear();
        int mark[60]={};
        for(int i=0;i<t-2;i++)for(int j=0;j<5;j++)mark[i]|=((lit>>H[i][j])&1)<<j;
        for(int i=0;i<t-2;i++)for(int j=0;j<5;j++){
            int mask=((mark[i]>>j)&7)|(((mark[i+1]>>j)&7)<<3)|(((mark[i+2]>>j)&7)<<6);
            if(__builtin_popcount(mask)<2)continue;
            auto& ops=table[min(2,t-3-i)][min(2,4-j)][mask];
            auto value=[&](int p){return H[i+p/3][j+p%3];};
            for(auto op:ops){
                if(value(op.a)==value(op.b))continue;
                int a=value(op.c),b=value(op.d);
                if(a==b)continue;
                if(a>b)swap(a,b);
                int id=50*a+b;
                if(seen[op.m][id]!=stamp){seen[op.m][id]=stamp;E[op.m].push_back(id);}
            }
        }
    }
};
int index_of(RNG& rng,int n){return int(uniform_int_distribution<int>(0,n-1)(rng));}
Row uniform_set(RNG& rng){
    Row a;uint64_t used=0;
    for(auto& v:a){do{v=index_of(rng,50);}while(used>>v&1);used|=1ULL<<v;}
    sort(a.begin(),a.end());return a;
}
Row draw(RNG& rng,const Grid& g,int m,double w){
    Row r=uniform_set(rng);
    if(m<0||g.E[m].empty()||generate_canonical<double,53>(rng)>=w)return r;
    Row f;int a=0;uint64_t used=g.lit;
    for(int v:r)if(used>>v&1)f[a++]=v;
    if(a>3)return r;
    int e=g.E[m][index_of(rng,int(g.E[m].size()))];
    f[a++]=e/50;f[a++]=e%50;used|=(1ULL<<(e/50))|(1ULL<<(e%50));
    while(a<5){int v=index_of(rng,50);if(!(used>>v&1)){f[a++]=v;used|=1ULL<<v;}}
    sort(f.begin(),f.end());return f;
}
struct Record{double pair=0,endpoint=0,reset=0,oracle=0,best=0,first=0,first_delta=0;int top=0,recovered=0,active=0;};
Record trial(int mode,int id,const Rows& original){
    RNG rng(20261223ULL+uint64_t(mode)*1000000+id);
    Rows H=original;int truth=-1,level=mode-2;
    bool simulate=mode==0||mode>=2;
    if(mode==1)shuffle(H.begin(),H.begin()+58,rng);
    if(mode>=2)truth=index_of(rng,M);
    if(simulate)for(int i=0;i<8;i++)H[i]=uniform_set(rng);
    Record z;array<double,D> q;q.fill(1./D);
    Grid g;
    for(int t=8;t<58;t++){
        g.build(H,t);
        if(simulate)H[t]=draw(rng,g,truth,truth<0?0:strength[level]);
        uint64_t hits=0;for(int v:H[t])hits|=1ULL<<v;
        int k=5-__builtin_popcountll(hits&g.lit),n=g.n;
        double mix=0,control=0,reset=0;
        for(int m=0;m<M;m++){
            const auto &e=g.E[m];double a=0,b=0;
            if(k>=2&&!e.empty()){
                int h=0,d=0;
                for(int p:e){int u=(hits>>(p/50))&1,v=(hits>>(p%50))&1;h+=u*v;d+=u+v;}
                a=double(h)*n*(n-1)/(e.size()*k*(k-1))-1;
                b=double(n-1)/(n-2)*(double(n)*d/(k*e.size())-2);
                z.active+=(m==truth);
            }
            for(int j=0;j<K;j++){
                int l=m*K+j;double ratio=1+strength[j]*a;
                control+=q[l]*(1+strength[j]*b);
                reset+=ratio/D;q[l]*=ratio;mix+=q[l];
                if(m==truth&&j==level)z.oracle+=log(ratio);
            }
        }
        for(double& x:q)x/=mix;
        z.pair+=log(mix);z.endpoint+=log(control);z.reset+=log(reset);
        if(t==32){z.first=z.pair;z.first_delta=z.pair-z.endpoint;}
    }
    z.best=z.pair+log(D*(*max_element(q.begin(),q.end())));
    double mx=0;
    for(int m=0;m<M;m++){
        double v=q[3*m]+q[3*m+1]+q[3*m+2];
        if(v>mx){mx=v;z.top=m;}
    }
    z.recovered=truth==z.top;return z;
}
int main(int argc,char** argv){
    init();Rows hist=data58();
    int mode=argc>1?stoi(argv[1]):5;
    if(mode==5){
        auto v=trial(-1,0,hist);
        cout<<setprecision(16)<<v.pair<<" "<<v.endpoint<<" "<<v.reset<<" "<<v.best<<" "<<v.top+1<<endl;return 0;
    }
    assert(0<=mode&&mode<=4);
    int N=argc>2?stoi(argv[2]):mode<2?4999:1500;
    vector<Record> rec(N);
    #pragma omp parallel for schedule(static)
    for(int i=0;i<N;i++)rec[i]=trial(mode,i,hist);
    ofstream out("runs"+to_string(mode)+".csv");
    out<<"pair,endpoint,reset,oracle,best,first,first_delta,top,recovered,active\n"<<setprecision(15);
    for(auto v:rec)out<<v.pair<<","<<v.endpoint<<","<<v.reset<<","<<v.oracle<<","<<v.best<<","<<v.first<<","<<v.first_delta<<","<<v.top+1<<","<<v.recovered<<","<<v.active<<"\n";
    return 0;
}
