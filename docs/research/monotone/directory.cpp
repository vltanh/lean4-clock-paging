#include "ordered.h"
#include "policies.h"
#include "../practice/ring.h"
#include <chrono>
using Timer=chrono::steady_clock;

template<class T>
void run(const string& name,const vector<unsigned>& w,int k,const string& policy,unsigned period) {
    T c(k);
    size_t t=0;
    auto start=Timer::now();
    for(unsigned x:w){
        if constexpr (!is_same_v<T,paging::RingTree<false>>) {
            if(t && t%period==0)c.pulse();
        }
        c.access(x);
        ++t;
    }
    auto ns=chrono::duration_cast<chrono::nanoseconds>(Timer::now()-start).count();
    auto s=c.stats;
    cout<<name<<','<<t<<','<<k<<','<<policy<<','<<period<<','<<s.misses<<','
        <<s.scan<<','<<s.reset<<','<<s.overflow<<','<<ns<<'\n';
}

int main(int argc,char**argv){
    if(argc!=2){cerr<<"Supply the path to practice/decoded\n";return 2;}
    cout<<"trace,requests,k,policy,period,misses,scan,reset,overflow,ns\n";
    for(string name:{"OLTP","P2","P3","P6","P7","P9","P12"}){
        vector<unsigned> keys;
        for(auto r:input(string(argv[1])+"/"+name))
            for(unsigned x=r.a;x<=r.z;++x)keys.push_back(paging::mix(x));
        for(int k:{1024,2048,4096,4097,8192,16384}){
            run<paging::RingTree<false>>(name,keys,k,"clock0",0);
            for(unsigned period:{4096u,16384u}){
                run<paging::OrderedClock>(name,keys,k,"ordered",period);
                run<paging::RingTree<true>>(name,keys,k,"relink",period);
            }
            cout<<flush;
        }
    }
}
