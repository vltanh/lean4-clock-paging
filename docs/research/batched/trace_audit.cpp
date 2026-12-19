// Paired, untimed checks for the paper. Rank 0 denotes a first occurrence.
#include "../monotone/maintenance/cache.h"
#include "../monotone/policies.h"
#include "../practice/ring.h"
#include <array>
#include <cstdio>
#ifdef NDEBUG
#error Enable assertions
#endif
using namespace maintenance;
struct Sum {
    vector<int> a;
    explicit Sum(int n): a(n+1) {}
    void add(int i,int x){for(;i<int(a.size());i+=i&-i)a[i]+=x;}
    int before(int i)const{int t=0;for(--i;i>0;i-=i&-i)t+=a[i];return t;}
};
struct Counts{
    U misses=0,extra=0,saved=0,possible=0;
    void check(int k,int r,int a,int b,bool miss){
        assert(r || miss);
        if(r && r<=k-a)assert(!miss);
        if(r>k+b)assert(miss);
        bool lru=!r || r>k;
        misses+=miss;
        saved+=lru&&!miss;
        extra+=!lru&&miss;
        possible+=r>k-a && r<=k+b;
    }
};
template<Rule R>
void experiment(const string& name,const vector<Key>& x,const vector<int>& rank,int e){
    constexpr bool first=R==Rule::Lazy;
    const int a=first?max(0,e-2):e-1,b=first?(e-1)/2:e-1;
    vector<bool> prev(x.size(),true);
    for(int k:{4096,4097,16384}){
        Cache<R> c(k);
        Counts total;
        for(size_t i=0;i<x.size();++i){
            if(i && i%e==0)c.pulse();
            bool miss=c.access(x[i]);
            assert(!miss || prev[i]);
            prev[i]=miss;
            total.check(k,rank[i],a,b,miss);
        }
        cout<<name<<','<<k<<','<<e<<','<<(first?"first":"packed")<<','<<x.size()<<','
            <<total.misses<<','<<total.extra<<','<<total.saved<<','<<total.possible<<'\n';
    }
}
int main(int argc,char**argv){
    if(argc!=2)return 1;
    cout<<"trace,k,E,policy,n,misses,extra,saved,band\n";
    for(string name:{"OLTP","P2","P3","P6","P7","P9","P12"}){
        vector<Key> keys;
        for(auto r:input(string(argv[1])+"/"+name))
            for(unsigned x=r.a;x<=r.z;++x)keys.push_back(paging::mix(x));
        vector<int> rank(keys.size());
        Sum s(int(keys.size()));
        unordered_map<Key,int> last;
        for(int t=1;t<=int(keys.size());++t){
            int& prev=last[keys[t-1]];
            if(prev){
                rank[t-1]=int(last.size())-s.before(prev);
                s.add(prev,-1);
            }
            prev=t;s.add(t,1);
        }
        for(int e:{256,4096}){
            experiment<Rule::Packed>(name,keys,rank,e);
            experiment<Rule::Lazy>(name,keys,rank,e);
        }
        cout<<flush;
    }
}
