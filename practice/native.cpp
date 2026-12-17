#include "ring.h"
// ARC P traces in original block units without combining 8 sectors.
int main(int argc,char** argv){
    if (argc!=2) return 1;
    vector<int> a;
    unordered_map<int,int> mp;
    int x,n,p,q;
    while(scanf("%d%d%d%d",&x,&n,&p,&q)==4)
        for(int j=x;j<x+n;j++)a.push_back(mp.emplace(j,mp.size()).first->second);
    for(int pct:{1,2,5,10,25,50})for(int b:{0,1}){
        int k=(int)mp.size()*pct/100;
        Ring r(mp.size(),k,b,1);
        for(int i:a)r.access(i);
        r.check();
        cout<<argv[1]<<","<<a.size()<<","<<mp.size()<<","<<pct<<","<<k
            <<","<<b<<","<<r.miss<<","<<r.ticks<<"\n";
    }
}
