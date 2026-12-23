// Independent implementation for unconditional pair-count diagnostics.
// All possible connected four-cell choices in each 3 x 3 window.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Row=array<int,5>;
using Grid=array<Row,59>;
using Mask=uint64_t;
using Graph=array<Mask,51>;
using Window=array<int,9>;
struct Ends {int i,j;};
struct Form {int a,b,x,y;};
constexpr int STATES=1<<18;
vector<Ends> lookup[STATES];
bool seen[STATES]{};
vector<Form> forms;
Mask bit(int x){return Mask(1)<<x;}
bool near(int x,int y){return max(abs(x/3-y/3),abs(x%3-y%3))<=1;}
void designs(){
    for(int a=0;a<9;++a)for(int b=a+1;b<9;++b)
    for(int x=0;x<9;++x)for(int y=x+1;y<9;++y){
        if(x==a||x==b||y==a||y==b||x/3==y/3)continue;
        int v[]={a,b,x,y};
        bool ok[]={true,false,false,false};
        for(int r=0;r<3;++r)for(int i=0;i<4;++i)for(int j=0;j<4;++j)
            if(ok[i]&&near(v[i],v[j]))ok[j]=true;
        if(ok[1]&&ok[2]&&ok[3])forms.push_back({a,b,x,y});
    }
}
const vector<Ends>& templates(int code){
    if(!seen[code]){
        seen[code]=true;
        int u[9];for(int j=0;j<9;++j)u[j]=(code>>(2*j))&3;
        Mask done[9]{};
        for(auto f:forms){
            if(u[f.x]||u[f.y]||(done[f.x]&bit(f.y)))continue;
            if((u[f.a]==1&&u[f.b]==2)||(u[f.b]==1&&u[f.a]==2)){
                lookup[code].push_back({f.x,f.y});done[f.x]|=bit(f.y);
            }
        }
    }
    return lookup[code];
}
struct Totals { int n=0,hits=0,n15=0,hits15=0; };
Totals evaluate(const Grid &rows,ostream *audit=nullptr){
    Totals totals;
    Graph H{};
    for(int t=3;t<59;++t){
        const Row &last=rows[t-3];
        for(int x:last)for(int y:last)if(y>x)H[x]|=bit(y);
        if(t<8)continue;
        array<int,51> role{};
        for(int x:rows[t-2])role[x]|=1;
        for(int x:rows[t-1])role[x]|=2;
        Graph found{};
        // All shapes fit some complete window, including those at an edge.
        for(int r=0;r+2<t-2;r++)for(int s=0;s<=2;s++){
            int code=0;
            Window grid;
            for(int j=0;j<9;++j){
                grid[j]=rows[r+j/3][s+j%3];
                code|=role[grid[j]]<<(2*j);
            }
            for(const auto &f:templates(code)){
                int a=grid[f.i],b=grid[f.j];
                if(a>b)swap(a,b);
                if(H[a]&bit(b))found[a]|=bit(b);
            }
        }
        int n=0,h=0;
        for(int i=1;i<=50;i++){
            n+=__builtin_popcountll(found[i]);
            if(audit)for(int j=i+1;j<=50;j++)if(found[i]&bit(j))*audit<<t+1<<","<<i<<","<<j<<"\n";
        }
        for(int i:rows[t])for(int j:rows[t])h+=int(bool(found[i]&bit(j)));
        totals.n+=n;totals.hits+=h;
        if(t>=44){totals.n15+=n;totals.hits15+=h;}
    }
    return totals;
}
int main(){
    ifstream src("main.csv");
    string str;getline(src,str);
    Grid original{};
    for(auto &row:original){
        getline(src,str,',');
        for(int i=0;i<5;i++){getline(src,str,i==4?'\n':',');row[i]=stoi(str);}
    }
    designs();
    ofstream verification("verify_edges.csv");
    verification<<"row,x,y\n";
    const auto obs=evaluate(original,&verification);
    cout<<"Observed "<<obs.n<<" "<<obs.hits<<" "<<obs.n15<<" "<<obs.hits15<<"\n";
    ofstream f("reference_runs.csv");
    f<<"law,run,n,hits,n15,hits15\n";
    for(int mode=0;mode<2;++mode){
        seed_seq seed{20261223,mode,52};mt19937_64 rng(seed);
        uniform_int_distribution<int> dist(1,50);
        for(int trial=1;trial<=9999;trial++){
            Grid h;
            if(mode==1){
                h=original;
                shuffle(h.begin(),h.end(),rng);
            }else{
                for(Row &v:h){
                    Mask used=0;
                    for(int &x:v){
                        do{x=dist(rng);}while(used&bit(x));
                        used|=bit(x);
                    }
                    sort(v.begin(),v.end());
                }
            }
            auto z=evaluate(h);
            f<<(mode?"permuted":"IID")<<","<<trial<<","<<z.n<<","<<z.hits<<","<<z.n15<<","<<z.hits15<<"\n";
        }
    }
}
