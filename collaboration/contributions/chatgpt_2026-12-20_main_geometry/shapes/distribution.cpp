#include <iostream>
#include <fstream>
#include <array>
using namespace std;
int main(){
 ifstream in("edges.txt");
 ofstream f("distribution.csv");
 f<<"date,c0,c1,c2,c3,c4,c5\n";
 for(int t=0;t<50;t++){
  int m;string stamp;in>>stamp>>m;long long n[6]={};unsigned long long nbr[51]={},bit[51]={};
  for(int u=1;u<=50;u++)bit[u]=1ULL<<u;
  for(int u=0;u<m;u++){int x,y;in>>x>>y;nbr[x]|=bit[y];nbr[y]|=bit[x];}
  for(int a=1;a<=46;a++)for(int b=a+1;b<=47;b++)for(int c=b+1;c<=48;c++)for(int d=c+1;d<=49;d++){
    auto S=bit[a]|bit[b]|bit[c]|bit[d];
    for(int e=d+1;e<=50;e++){
      auto z=S|bit[e];n[!!(nbr[a]&z)+!!(nbr[b]&z)+!!(nbr[c]&z)+!!(nbr[d]&z)+!!(nbr[e]&z)]++;
    }
  }
  f<<stamp;for(auto v:n)f<<","<<v;f<<"\n";
 }
}
