#include "cache.h"
#include "../policies.h"
#include "../../practice/ring.h"

using namespace maintenance;
using Timer=chrono::steady_clock;
U elapsed(Timer::time_point a,Timer::time_point b){
    return chrono::duration_cast<chrono::nanoseconds>(b-a).count();
}
template<Rule R>
void run(const string& trace,const vector<unsigned>& keys,int k,const string& name,int e){
    Cache<R> c(k);
    vector<U> times;
    times.reserve(e?keys.size()/e:0);
    auto start=Timer::now();
    for(size_t i=0;i<keys.size();++i){
        if constexpr(Cache<R>::periodic){
            if(i && i%e==0){
                auto t=Timer::now();
                c.pulse();
                times.push_back(elapsed(t,Timer::now()));
            }
        }
        c.access(keys[i]);
    }
    U dt=elapsed(start,Timer::now());
    sort(times.begin(),times.end());
    Work s=c.stats;
    cout<<trace<<','<<keys.size()<<','<<k<<','<<name<<','<<e<<','<<s.faults
        <<','<<s.probes<<','<<s.overflow<<','<<s.moves<<','<<s.marks<<','<<s.words
        <<','<<s.entries<<','<<s.rounds<<','<<s.dense<<','<<times.size()
        <<','<<accumulate(times.begin(),times.end(),U(0))<<','
        <<(times.empty()?0:times[(99*times.size()-1)/100])<<','<<dt<<'\n';
}
int main(int argc,char**argv){
    if(argc!=3)return 2;
    int rep=atoi(argv[2]);
    cout<<"trace,n,k,policy,E,misses,probes,overflow,moves,marked,words,entries,radix,dense,pulses,sweep_ns,p99_ns,total_ns\n";
    for(string name:{"OLTP","P2","P3","P6","P7","P9","P12"}){
        vector<unsigned> w;
        for(auto r:input(string(argv[1])+"/"+name))
            for(unsigned x=r.a;x<=r.z;++x)w.push_back(paging::mix(x));
        for(int k:{4096,4097,16384}){
            // Rotate the order of runs. All use the identical map and ring.
            for(int a=0;a<10;++a){
                int j=(a+3*rep)%10;
                int e=j<6?256:4096;
                if(!j)run<Rule::Clock>(name,w,k,"clock0",0);
                else if(j==1)run<Rule::LRU>(name,w,k,"lru",0);
                else switch((j-2)%4){
                case 0:run<Rule::Scan>(name,w,k,"scan",e);break;
                case 1:run<Rule::Packed>(name,w,k,"packed",e);break;
                case 2:run<Rule::First>(name,w,k,"first",e);break;
                case 3:run<Rule::Lazy>(name,w,k,"lazy",e);break;
                }
            }
            cout<<flush;
        }
    }
}
