// g++ -O3 -std=c++17 shuffle.cpp -o shuffle && ./shuffle
#include <array>
#include <random>
#include <algorithm>
#include <iostream>
#include <fstream>
#include <numeric>
#include <sstream>
using namespace std;
using Row=array<int,5>;
using Counts=array<int,5>;
using Hist=array<Row,58>;
Counts scan(const Hist& h){
 Counts counts{};
 for(int t=8;t<58;t++){
   int n=t-2;
   bool lit[51]{},actual[51]{};
   for(int j:h[t-1])lit[j]=true;
   for(int j:h[t-2])lit[j]=true;
   for(int j:h[t])actual[j]=true;
   bool yes[4]{};unsigned long long coverage=0;
   auto fits=[&](int a,int b,int c,int d,int e=0){
      int miss=0,first=0; unsigned long long mark=0;
      for(int v:{a,b,c,d,e}){
        if(v==0 || lit[v])continue;
        if(!actual[v]||++miss>2||v==first)return false;
        first=v;mark|=1ULL<<v;
      }
      if(miss==2)coverage|=mark;return miss==2;
   };
   for(int r=0;r+3<n;r++){
     for(int j=0;j<5;j++){
       int a=h[r][j],d=h[r+3][j];
       if(fits(a,h[r+1][j],h[r+2][j],d)){
         yes[1]=true;
         if(a==d&&lit[a])yes[0]=true;
       }
     }
     for(int j=0;j<2;j++){
       yes[2]|=fits(h[r][j],h[r+1][j+1],h[r+2][j+2],h[r+3][j+3]);
       yes[2]|=fits(h[r][j+3],h[r+1][j+2],h[r+2][j+1],h[r+3][j]);
     }
   }
   for(int i=1;i<n-1;i++)for(int j=1;j<4;j++){
       yes[3]|=fits(h[i][j],h[i-1][j],h[i+1][j],h[i][j-1],h[i][j+1]);
       yes[3]|=fits(h[i][j],h[i-1][j-1],h[i+1][j+1],h[i+1][j-1],h[i-1][j+1]);
   }
   for(int k=0;k<4;k++)counts[k]+=yes[k];counts[4]+=(__builtin_popcountll(coverage)==5);
 }
 return counts;
}
int main(int argc, char** argv){
 bool weekly=argc==1;
 ifstream file("Main.csv");string line;
 Hist h{};getline(file,line);
 for(auto &r:h){
    getline(file,line);istringstream in(line);string s;getline(in,s,',');
    for(int &x:r){getline(in,s,',');x=stoi(s);}
 }
 mt19937 rng(weekly?20261221:20261222);
 ofstream f(weekly?"weekday.csv":"positions.csv");f<<"Frame,Vertical,Diagonal,Star,AllFive\n";
 for(int z=0;z<10000;z++){
    Hist u=h;if(z){
     if(weekly){
        for(int k=0;k<2;k++){
          array<Row,29> a;for(int i=0;i<29;i++)a[i]=h[2*i+k];
          shuffle(a.begin(),a.end(),rng);for(int i=0;i<29;i++)u[2*i+k]=a[i];
        }
     }else for(Row &r:u)shuffle(r.begin(),r.end(),rng);
   }
    auto v=scan(u);
    f<<v[0]<<","<<v[1]<<","<<v[2]<<","<<v[3]<<","<<v[4]<<"\n";
 }
}
