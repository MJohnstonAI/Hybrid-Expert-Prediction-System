// Post-score descriptive correction for the 14 supplementary contrasts.
// Same full random histories as simulate.cpp. Never selects a new rule.
#define main unused_primary_main
#include "simulate.cpp"
#undef main
using Scores=array<double,14>;
double choose_[51][6];
vector<array<int,4>> forms[5];
void setup(){
    for(int x=0;x<=50;x++){
        choose_[x][0]=1;
        if(x>0)for(int j=1;j<=5;j++)choose_[x][j]=choose_[x-1][j]+choose_[x-1][j-1];
    }
    for(int i=0;i<56;i++)for(int j=0;j<5;j++){
        int p=i*5+j;
        for(int v:{-1,1})for(int h:{-1,1}){
            auto add=[&](int kind,int height,int width,initializer_list<int> offsets){
                if(i+v*height<0||i+v*height>=56||j+h*width<0||j+h*width>=5)return;
                array<int,4> a{-1,-1,-1,-1};int k=0;
                for(int d:offsets)a[k++]=p+d;
                forms[kind].push_back(a);
            };
            add(0,1,1,{0,5*v,h});
            add(1,2,1,{0,5*v,10*v,h});
            add(1,1,2,{0,h,2*h,5*v});
            add(2,1,2,{0,h,2*h,h+5*v});
            add(2,2,1,{0,5*v,10*v,5*v+h});
            if(v==1){
                add(3,2,2,{0,5+h,10+2*h});
                add(4,3,3,{0,5+h,10+2*h,15+3*h});
            }
        }
    }
    for(auto& vec:forms){
        for(auto& f:vec)sort(f.begin(),f.end());
        sort(vec.begin(),vec.end(),[](auto a,auto b){return a[3]<b[3];});
    }
}
Scores extra(const Rows& orig,int mode,int id){
    RNG rng(20261223ULL+uint64_t(mode)*1000000+id);
    Rows H=orig;
    if(mode==0)for(int t=0;t<58;t++)H[t]=uniform_set(rng);
    if(mode==1)shuffle(H.begin(),H.begin()+58,rng);
    Scores out={};int seen[2500]={};int cnt[50]={},recent[50]={};
    for(int t=0;t<58;t++){
        if(t){for(int x:H[t-1]){cnt[x]++;recent[x]++;}}
        if(t>=6)for(int x:H[t-6])recent[x]--;
        if(t<8)continue;
        uint64_t lit=0,Y=0;
        for(int j=t-2;j<t;j++)for(int v:H[j])lit|=1ULL<<v;
        for(int v:H[t])Y|=1ULL<<v;
        int n=50-__builtin_popcountll(lit),k=__builtin_popcountll(Y&~lit);
        auto bit=[&](int p){return 1ULL<<H[p/5][p%5];};
        for(int i=0;i<5;i++){
            int stamp=t*5+i,edges=0,hits=0;
            uint64_t one=0;
            for(auto f:forms[i]){
                if(f[3]>=(t-2)*5)break;
                uint64_t all=bit(f[1])|bit(f[2])|bit(f[3]);
                if(f[0]>=0)all|=bit(f[0]);
                if(__builtin_popcountll(all)!=(f[0]>=0?4:3))continue;
                uint64_t missing=all&~lit;
                int size=__builtin_popcountll(missing);
                if(size==1)one|=missing;
                if(size==2){
                    int code=__builtin_ctzll(missing)*50+63-__builtin_clzll(missing);
                    if(seen[code]!=stamp){
                        seen[code]=stamp;edges++;hits+=(Y&missing)==missing;
                    }
                }
            }
            if(one&&k)out[2*i]+=log(.9+.1*n*__builtin_popcountll(one&Y)/(k*__builtin_popcountll(one)));
            if(edges&&k>=2)out[2*i+1]+=log(.9+.1*n*(n-1)*hits/(edges*k*(k-1)));
        }
        int sizes[360]={},won[360]={},group[50];
        for(int v=0;v<50;v++){
            group[v]=6*cnt[v]+recent[v];sizes[group[v]]++;won[group[v]]+=int((Y>>v)&1);
        }
        for(int wide=0;wide<2;wide++){
            uint64_t C[5]={};uint64_t F=0;
            for(int i=wide?0:t-3;i<=t-3;i++)for(int j=0;j<5;j++)for(int b=0;b<5;b++){
                int a=H[i][j],d=H[i+1][b];
                if(a==d||j==b)continue;
                if(H[t-1][b]==a&&j<=d&&d<=45+j)C[j]|=1ULL<<d;
                if(H[t-1][j]==d&&b<=a&&a<=45+b)C[b]|=1ULL<<a;
            }
            bool hit=false;
            for(int j=0;j<5;j++){F|=C[j];if((C[j]>>H[t][j])&1)hit=true;}
            if(!F)continue;
            double dp[6]={1};
            int m[360]={};
            for(int x=0;x<50;x++){
                for(int j=4;j>=0;j--)if(!((C[j]>>x)&1))dp[j+1]+=dp[j];
                if((F>>x)&1)m[group[x]]++;
            }
            out[10+2*wide]+=log((1.+hit)/(2.-dp[5]/choose_[50][5]));
            double gain=log(2.)*__builtin_popcountll(Y&F);
            for(int v:H[t]){
                int b=group[v],s=sizes[b],a=m[b],w=won[b];if(!a)continue;
                m[b]=0;double z=0;
                for(int r=0;r<=w;r++)z+=choose_[a][r]*choose_[s-a][w-r]*(1<<r);
                gain-=log(z/choose_[s][w]);
            }
            out[11+2*wide]+=gain;
        }
    }
    return out;
}
int main(){
    setup();Rows hist=data58();
    Scores obs=extra(hist,2,0);
    ofstream f("supplement_calibration.csv");f<<setprecision(16);
    f<<"scenario,contrast,observed,ge,tail,max_ge,max_tail\n";
    string names[]={"L3_1","L3_2","L4_1","L4_2","T4_1","T4_2","D3_1","D3_2","D4_1","D4_2","tight_slot","tight_number","historical_slot","historical_number"};
    for(int mode=0;mode<2;mode++){
        vector<Scores> res(4999);
        #pragma omp parallel for schedule(static)
        for(int i=0;i<4999;i++)res[i]=extra(hist,mode,i);
        for(int j=0;j<14;j++){
            int p=0,q=0;
            for(auto &r:res){p+=r[j]+1e-10>=obs[j];q+=*max_element(r.begin(),r.end())+1e-10>=obs[j];}
            f<<(mode?"order":"IID")<<","<<names[j]<<","<<obs[j]<<","<<p<<","<<(1.+p)/5000<<","<<q<<","<<(1.+q)/5000<<"\n";
        }
    }
}
