#include "policies.h"
#include <iostream>
#include <random>
#include <string>
#include <array>
using namespace paging;
#ifdef NDEBUG
#error Use assertions
#endif

// Independent, declarative slow oracle. Recency is the epoch of the
// last access. During overflow use the first k distinct names explicitly.
struct Spec {
    int k;
    std::vector<int> resident, touched;
    std::vector<std::pair<int,u32>> priority;
    int age=0;

    Spec(int k,int u): k(k), priority(u) {}
    void pulse(u32 s) {
        for(int x:touched)priority[x]={age,mix(u32(x)^s)};
        ++age;touched.clear();
    }
    bool access(int x) {
        bool hit=std::find(resident.begin(),resident.end(),x)!=resident.end();
        if(!hit) {
            if(int(resident.size())==k) {
                if(int(touched.size())<k) {
                    auto it=std::min_element(resident.begin(),resident.end(),
                        [&](int a,int b){return priority[a]<priority[b];});
                    *it=x;
                } else {
                    int low=*std::min_element(touched.begin(),touched.begin()+k,
                        [](int a,int b){return mix(a)<mix(b);});
                    auto it=std::find_if(resident.begin(),resident.end(),[&](int a){
                        return a==low || std::find(touched.begin(),touched.begin()+k,a)==touched.begin()+k;
                    });
                    assert(it!=resident.end()); *it=x;
                }
            } else resident.push_back(x);
        }
        if(std::find(touched.begin(),touched.end(),x)==touched.end())touched.push_back(x);
        priority[x]={age,0};
        return !hit;
    }
};

struct Family {
    int u;
    std::vector<EpochClock> epoch;
    std::vector<SplitPairs> pairs;
    std::vector<Spec> spec;
    std::vector<RankClock> ranks;
    std::vector<TierClock> tiers;
    std::vector<TwoClock> two;
    std::vector<ThreeClock> three;
    Family(int m,int u,int H=5):u(u) {
        for(int i=1;i<=m;++i){
            int h=2;while(h<H)h*=2;tiers.emplace_back(i,u,h);
            two.emplace_back(i,u,h);three.emplace_back(i,u,h);
            ranks.emplace_back(i,u,H);epoch.emplace_back(i,u);pairs.emplace_back(i,u);spec.emplace_back(i,u);
        }
    }
    void pulse(u32 salt) {
        for(auto& c:epoch)c.pulse(salt);
        for(auto& c:spec)c.pulse(salt);
    }
    template<class T>
    void check_rank(std::vector<T>& family,int x,int probes,int moves) {
        bool prev=true;
        for(size_t i=0;i<family.size();++i) {
            auto& q=family[i];
            auto old=q.counts;
            bool missed=q.access(x);
            assert(!missed || prev);
            prev=missed;
            assert(q.counts.inspect-old.inspect<=unsigned(probes));
            assert(q.counts.moves-old.moves<=unsigned(moves));
            assert(q.slots[0]==x);
            if(i){
                auto& smaller=family[i-1];
                assert(smaller.hand==q.hand);
                for(int j=0;j<smaller.k;++j) {
                    assert(smaller.slots[j]==q.slots[j]);
                    if(j || q.start()<smaller.k) assert(smaller.mark[j]==q.mark[j]);
                }
            }
            for(int j=0;j<q.occupied;++j)assert(q.where[q.slots[j]]==j);
            for(int j=q.occupied;j<q.k;++j)assert(q.slots[j]==-1);
        }
    }
    void next(int x) {
        check_rank(ranks,x,2,3);
        check_rank(two,x,2,4);
        check_rank(three,x,3,5);
        check_rank(tiers,x,4,6);
        bool prevE=true,prevP=true;
        for(size_t i=0;i<epoch.size();++i) {
            auto& e=epoch[i];auto& p=pairs[i];
            bool me=e.access(x),mp=p.access(x);
            assert(me==spec[i].access(x));
            assert(!me || prevE); assert(!mp || prevP);
            prevE=me;prevP=mp;
            assert(e.contains(x)&&p.contains(x));
            for(int y:spec[i].resident)assert(e.contains(y));
            for(int j=0;j<e.k;++j) {
                int y=e.slots[j];
                if(y>=0)assert(e.where[y]==j);
            }
            if(i) {
                for(int y:epoch[i-1].slots)if(y>=0)assert(e.contains(y));
                for(int y:pairs[i-1].slots)if(y>=0)assert(p.contains(y));
            }
        }
    }
};

u64 count=0;
void exhaustive(const Family& f,int left) {
    if(!left){++count;return;}
    for(int x=0;x<f.u;++x)for(int b=0;b<=int(left!=7);++b) {
        Family a=f;
        if(b)a.pulse(100+left);
        a.next(x);
        exhaustive(a,left-1);
    }
}

void negative_controls() {
    // Repeating each request defeats any change limited to the insertion bit.
    // Try every binary choice on each of the first 11 possible admissions.
    for(int mask=0;mask<(1<<11);++mask) {
        for(int k:{3,4}) {
            Clock c(k,5);
            for(int x:{0,1,2,1,3,1,0,1,4,0,1}) {
                c.admission=(mask>>c.counts.misses)&1;
                c.access(x);
                bool repeated=c.access(x);
                assert(!repeated);
            }
            assert(c.counts.misses==unsigned(k+3));
        }
    }
    RankClock small(3,5,3),large(4,5,4);
    for(int x:{0,1,1,2,3,4,1}) {small.access(x);large.access(x);}
    assert(small.counts.misses==5 && large.counts.misses==6);
    std::cout<<"Adaptive insertion and mismatched horizons reproduced anomalies\n";
}

void flush_test() {
    for(int h:{2,4,8,16,32,64,128})for(int k=1;k<=h;++k) {
        RankClock r(k,6*h,h);
        TierClock q(k,6*h,h);
        for(int x=0;x<k;++x){
            r.access(x);r.access(x);
            q.access(x);q.access(x);
        }
        for(int x=k;x<k+2*(h-1)+1;++x){r.access(x);q.access(x);}
        for(int x=0;x<k;++x)assert(!r.contains(x)&&!q.contains(x));
    }
}

int main() {
    negative_controls();
    flush_test();
    exhaustive(Family(5,4),7);
    std::cout<<count<<" length-7 words with boundary choices passed\n";
    std::mt19937 rng(102);
    for(int trial=0;trial<30;++trial) {
        Family f(34,79,2+trial*2);
        for(int t=0;t<1200;++t){
            if(rng()% (1+3*trial)==0)f.pulse(rng());
            f.next(rng()%(trial%2?79:9));
        }
    }
    std::cout<<"36000 random requests across capacities 1..34 passed\n";
    int k=64;
    std::vector<int> clash;
    for(int x=0;clash.size()<3;++x)if(mix(x)%32==0)clash.push_back(x);
    SplitPairs p(k,1000);
    EpochClock a(k,1000);
    for(int i=0;i<300;++i){int x=clash[i%3];p.access(x);a.access(x);}
    assert(p.counts.misses==300 && a.counts.misses==3);
    std::cout<<"Conflict test: three keys, 64 slots, 300 requests, "
             <<p.counts.misses<<" pair misses, "<<a.counts.misses<<" epoch misses\n";
}
