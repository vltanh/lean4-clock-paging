#include "policies.h"
#include "../practice/ring.h"
#include <chrono>
using paging::u32;
using paging::Counts;
using Timer=chrono::steady_clock;
struct Word {vector<int> a; int universe=0;};
Word decode(const string& fn) {
    Word w;
    unordered_map<unsigned,int> id;
    for(auto r:input(fn))for(unsigned x=r.a;x<=r.z;++x)
        w.a.push_back(id.emplace(x,int(id.size())).first->second);
    w.universe=int(id.size());
    return w;
}
template<class T>
void run(const string& name,const Word& w,int k,const string& policy,T cache,int span) {
    size_t t=0;
    auto start=Timer::now();
    for(int x:w.a) {
        if constexpr (is_same_v<T,paging::EpochClock>) {
            if(t && t%span==0)cache.pulse(u32(t/span));
        }
        cache.access(x);
        ++t;
    }
    auto nanos=chrono::duration_cast<chrono::nanoseconds>(Timer::now()-start).count();
    Counts c=cache.counts;
    cout<<name<<","<<t<<","<<k<<","<<policy<<","<<span<<","<<c.misses<<","
        <<c.inspect<<","<<c.changes<<","<<c.moves<<","<<c.rebuild<<","<<c.spill
        <<","<<nanos<<"\n";
}
int main(int argc,char**argv) {
    if(argc!=2){cerr<<"Supply the path to practice/decoded\n";return 2;}
    cout<<"trace,requests,k,policy,parameter,misses,inspect,flips,moves,maintenance,overflow,ns\n";
    for(string name:{"OLTP","P2","P3","P6","P7","P9","P12"}) {
        Word w=decode(string(argv[1])+"/"+name);
        int u=w.universe;
        for(int k:{1024,2048,4096,4097,8192,16384}) {
            run(name,w,k,"two",paging::TwoClock(k,u,16384),16384);
            run(name,w,k,"three",paging::ThreeClock(k,u,16384),16384);
            run(name,w,k,"tier",paging::TierClock(k,u,16384),16384);
            run(name,w,k,"rank",paging::RankClock(k,u,16384),16384);
            run(name,w,k,"clock0",paging::Clock(k,u),0);
            run(name,w,k,"clock1",paging::Clock(k,u,true),0);
            run(name,w,k,"pairs",paging::SplitPairs(k,u),0);
            for(int span:{1024,16384})
                run(name,w,k,"epoch",paging::EpochClock(k,u),span);
        }
        cout<<flush;
    }
}
