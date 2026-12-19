#include "ring.h"
// Exact LRU and farthest-in-future via one ordered set of positions.
pair<int,int> ordered(const vector<int>& a,int K,int n,bool minpolicy){
    set<int> rank;
    int len=a.size(),miss=0,early=0;
    vector<int> next(len),last(n,-1);
    if(minpolicy){
        for(int i=len-1;i>=0;--i){
            int x=a[i];next[i]=last[x]<0 ? len+x:last[x];last[x]=i;
        }
        fill(last.begin(),last.end(),-1);
    }
    for(int i=0;i<len;++i){
        int x=a[i];
        if(last[x]<0 || !rank.erase(last[x])){
            miss++;
            if((int)rank.size()==K) rank.erase(minpolicy?prev(rank.end()):rank.begin());
        }
        last[x]=minpolicy?next[i]:i;
        rank.insert(last[x]);
        if(i+1==len/5) early=miss;
    }
    return {miss,miss-early};
}
static void test(const string& name,vector<int> &a,int n){
    int len=a.size();
    auto prefix=[&](int pct,int K,string p){
        cout<<name<<","<<len<<","<<n<<","<<pct<<","<<K<<","<<p<<",";
    };
#ifdef CHECK_LINUX
    for(int pct:{1,2,5,10,25,50}){
        Ring q(n,max(1,n*pct/100));
        for(int x:a)q.access(x);
        q.check();
        cout<<name<<" "<<pct<<" "<<len<<" "<<q.miss<<" "<<q.ticks<<"\n";
    }
    return;
#endif
    for(int pct:{1,2,5,10,25,50}){
        int K=max(1,n*pct/100);
        for(auto p:{"FIFO","clear","marked","cap2","cap5"}){
            string policy(p);
            int b=(policy!="FIFO"&&policy!="clear"), c=policy=="FIFO"?0:policy=="cap5"?5:policy=="cap2"?2:1;
            Ring q(n,K,b,c,true);
            int early=0;
            for(int i=0;i<len;i++){
                q.access(a[i]);
                if(i+1==len/5)early=q.miss;
            }
            q.check();
            prefix(pct,K,policy);
            cout<<q.miss<<","<<q.miss-early<<","<<q.ticks<<","<<q.inc<<","<<q.quantile(99)<<","<<q.quantile(100)<<"\n";
        }
        for(bool minpolicy:{false,true}){
            auto [m,l]=ordered(a,K,n,minpolicy);
            prefix(pct,K,minpolicy?"MIN":"LRU");
            cout<<m<<","<<l<<",,,,\n";
        }
    }
    // Keep the first fifth warm across the measurement boundary above.
    for(int K:{64,128,256,512,1024,2048,4096,8192,16384,32768,65536}){
        if(K*2>n)continue;
        for(int b:{0,1})for(int j:{K,K+1,K*2}){
            Ring q(n,j,b,1);
            for(int x:a)q.access(x);
            q.check();
            cerr<<name<<","<<K<<","<<j<<","<<b<<","<<q.miss<<"\n";
        }
    }
}
int main(int argc,char**argv){
    if(argc<2)return 1;
    for(int i=1;i<argc;i++){
        string name=argv[i];
        auto v=input("decoded/"+name);
        vector<int> a;
        unordered_map<int,int> mp;
        for(auto [x,y]:v)for(;x<=y;x++)a.push_back(mp.emplace(x,mp.size()).first->second);
        test(name,a,mp.size());
    }
}
