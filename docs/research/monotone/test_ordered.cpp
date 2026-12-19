// Compare both optimized implementations with a timestamp specification,
// including exhaustive exploration of a small alphabet and all pulse choices.
#include "ordered.h"
#include "policies.h"
#include <iostream>
#include <random>
#include <memory>
#ifdef NDEBUG
#error Use assertions
#endif
using namespace paging;
using namespace std;

struct Reference {
    size_t k;
    bool relink;
    map<u32,int> age;
    int generation=1;
    Reference(int capacity,bool recency):k(capacity),relink(recency){}
    bool access(u32 x) {
        bool miss=age.find(x)==age.end();
        if(miss && age.size()==k){
            auto victim=min_element(age.begin(),age.end(),[&](auto a,auto b){
                auto rank=[&](auto e){
                    return pair<int,u32>{relink?e.second:int(e.second==generation),e.first};
                };
                return rank(a)<rank(b);
            });
            age.erase(victim);
        }
        age[x]=generation;
        return miss;
    }
};

struct Experiment {
    OrderedClock plain;
    RingTree<true> ring;
    RingTree<false> baseline;
    Clock base_ref;
    Reference a,b;
    Experiment(int k,int alphabet):plain(k),ring(k),baseline(k),base_ref(k,alphabet),a(k,false),b(k,true){}
    void request(int id,bool pulse, const Experiment* previous) {
        if(pulse){plain.pulse();ring.pulse();++a.generation;++b.generation;}
        u32 x=mix(id);
        assert(plain.access(x)==a.access(x));
        assert(ring.access(x)==b.access(x));
        assert(baseline.access(x)==base_ref.access(id));
        assert(plain.dir.size()==a.age.size() && ring.dir.size()==b.age.size());
        for(auto [v,t]:a.age)assert(plain.dir.at(v)==(t==a.generation));
        for(auto [v,t]:b.age)assert(ring.dir.at(v).mark==(t==b.generation));
        if(previous){
            for(auto& e:previous->plain.dir)assert(plain.contains(e.first));
            for(auto& e:previous->ring.dir)assert(ring.contains(e.first));
        }
    }
};
void run(const vector<int>& w,const vector<bool>& pulse,int k,int alphabet) {
    vector<unique_ptr<Experiment>> group;
    for(int i=1;i<=k;++i)group.emplace_back(new Experiment(i,alphabet));
    vector<u32> recent;
    int length=0,E=1;
    for(size_t t=0;t<w.size();++t) {
        if(pulse[t])length=0;
        E=max(E,++length);
        u32 key=mix(w[t]);
        recent.erase(remove(recent.begin(),recent.end(),key),recent.end());
        recent.insert(recent.begin(),key);
        for(int i=0;i<k;++i) {
            group[i]->request(w[t],pulse[t],i?group[i-1].get():nullptr);
            int cap=i+1;
            for(int j=0;j<int(recent.size()) && j<max(1,cap-E+1);++j)
                assert(group[i]->ring.contains(recent[j]));
            if(int(recent.size())>cap+E-1)
                for(int j=cap+E-1;j<int(recent.size());++j)assert(!group[i]->ring.contains(recent[j]));
        }
    }
    for(auto& e:group){
        auto resets=count(pulse.begin(),pulse.end(),true);
        assert(e->plain.stats.scan<=e->plain.stats.misses+w.size());
        for(auto m:{e->plain.stats,e->ring.stats}){
            assert(m.reset<=e->plain.k*resets);
            assert(m.scan<=m.misses+2*w.size());
        }
    }
}
template<class Cache>
void mismatch(){
    Cache small(2),large(3);
    int i=0;
    for(int x:{1,2,0,3,0}){
        if(i && i%2==0)small.pulse();
        if(i && i%3==0)large.pulse();
        small.access(x);large.access(x);++i;
    }
    assert(small.stats.misses==4 && large.stats.misses==5);
}
void sharp(){
    for(int k=1;k<=64;++k)for(int e=1;e<=k;++e){
        RingTree<true> a(k),b(k);
        for(int i=0;i<k+1;++i){
            if(i && i%e==0)a.pulse();
            a.access(i==e-1?0:i+1);
        }
        assert(!a.contains(0)); // recency rank k-e+2
        for(int i=0;i<k+e-1;++i){
            if(i && i%e==0)b.pulse();
            b.access(!i?1000:i);
        }
        assert(b.contains(1000)); // recency rank k+e-1
    }
}
int main(){
    mismatch<OrderedClock>();mismatch<RingTree<true>>();
    sharp();
    cout<<"Reproduced the period mismatch and both sharp LRU bounds through k=64\n";
    vector<int> w(6);
    vector<bool> pulse(6);
    for(int word=0;word<(1<<12);++word){
        for(int i=0;i<6;++i)w[i]=(word>>(2*i))&3;
        for(int mask=0;mask<32;++mask){
            for(int i=1;i<6;++i)pulse[i]=(mask>>(i-1))&1;
            run(w,pulse,5,4);
        }
    }
    cout<<"131072 ordered-directory words with boundary choices passed\n";
    mt19937 rng(393);
    for(int t=0;t<30;++t){
        vector<int> keys(1200);
        vector<bool> events(1200);
        for(int i=0;i<1200;++i){
            keys[i]=rng()%(t%2?79:9);
            events[i]=rng()%(1+5*t)==0;
        }
        run(keys,events,34,79);
    }
    cout<<"36000 random requests per ordered capacity passed\n";
}
