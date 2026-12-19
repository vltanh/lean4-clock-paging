#include "cache.h"
#include "../ordered.h"
#include <array>
#include <iostream>
#include <random>
#include <set>
#include <utility>
#ifdef NDEBUG
#error Use assertions
#endif
using namespace maintenance;
using namespace std;

// First occurrence in the latest batch, including nonresident references.
struct Oracle {
    map<Key,pair<int,int>> history;
    set<Key> resident;
    int tick=0,batch=0,k;
    Oracle(int n):k(n){}
    bool access(Key x) {
        bool miss=!resident.count(x);
        if(miss && int(resident.size())==k){
            auto older=[&](Key i,Key j){return history.at(i)<history.at(j);};
            auto old=min_element(resident.begin(),resident.end(),older);
            if(history.at(*old).first==batch)old=max_element(resident.begin(),resident.end(),older);
            resident.erase(old);
        }
        resident.insert(x);
        if(!history.count(x)||history.at(x).first!=batch)history[x]={batch,tick};
        ++tick;return miss;
    }
};

template<Rule R>
vector<Key> order(const Cache<R>& c){
    vector<Key> r;
    int h=c.head;
    if(h<0)return r;
    int i=h;
    do {
        r.push_back(c.f[i].key);
        int j=c.f[i].next;
        assert(c.f[j].prev==i && c.dir.at(c.f[i].key)==i);
        i=j;
        assert(r.size()<=c.dir.size());
    }while(i!=h);
    assert(r.size()==c.dir.size());
    return r;
}
struct Trial{
    Cache<Rule::First> first;
    Cache<Rule::Lazy> lazy;
    Cache<Rule::Packed> packed;
    Cache<Rule::Scan> scan;
    paging::RingTree<true> ref;
    Oracle spec;
    explicit Trial(int k):first(k),lazy(k),packed(k),scan(k),ref(k),spec(k){}
    void pulse(){
        ++spec.batch;
        first.pulse();lazy.pulse();scan.pulse();packed.pulse();ref.pulse();
        assert(order(scan)==order(packed));
        for(auto& p:packed.dir)assert(!packed.b.get(p.second));
    }
    void next(Key x,bool deep=true){
        bool a=first.access(x),b=packed.access(x);
        assert(a==lazy.access(x) && a==spec.access(x));
        assert(b==ref.access(x) && b==scan.access(x));
        if(deep){
            assert(order(first)==order(lazy));
            assert(order(packed)==order(scan));
            for(Key p:spec.resident){
                assert(first.contains(p) && lazy.contains(p));
                bool marked=spec.history.at(p).first==spec.batch;
                assert(first.b.get(first.dir.at(p))==marked && lazy.b.get(lazy.dir.at(p))==marked);
            }
            for(auto& p:ref.dir){
                assert(packed.contains(p.first) && scan.contains(p.first));
                assert(packed.b.get(packed.dir.at(p.first))==p.second.mark);
            }
        }
    }
};
void words() {
    for(int word=0;word<4096;++word)for(int mask=0;mask<32;++mask){
        for(int k=1;k<=5;++k){
            Trial c(k);
            for(int i=0;i<6;++i){
                if(i && (mask>>(i-1)&1))c.pulse();
                c.next(word>>(2*i)&3);
            }
            c.pulse();
        }
    }
}
void bits_test(){
    mt19937 rng(244);
    for(int k:{1,63,64,65,128,193,1300,4096,5003,16384,65537}){
        LazyBits l(k);Bits b(k);
        for(int t=0;t<100000;++t){
            int i=int(rng()%k);
            if(rng()%1139==0){l.clear();b.clear();}
            if(t%2==0){b.set(i);l.set(i);}
            assert(l.get(i)==b.get(i));
            if(t%241==0)for(unsigned j=0;j<b.a.size();++j)assert(l.word(j)==b.a[j]);
        }
    }
}
void stress(){
    mt19937 rng(34565);
    for(int k:{1,2,3,15,63,64,65,130,257,518,1025,4096}){
        Trial t(k);
        for(int j=0;j<5000;++j){
            if(j%490==0 || j%490==183 || j%490==188)t.pulse();
            Key x=Key(rng()%(2*k+1))*0x9e3779b9u;
            t.next(x,j%127==0);
        }
        t.pulse();
        if(k>=1025)assert(t.packed.stats.rounds>0);
    }
}
void inclusive(){
    mt19937 rng(105);
    vector<Cache<Rule::Lazy>> c;
    vector<Key> last;
    for(int e:{1,2,3,5,12,27,100,2048}){
        c.clear();for(int k=1;k<=40;++k)c.emplace_back(k);
        last.clear();
        for(int i=0;i<2000;++i){
            Key x=rng()%59;
            last.erase(remove(last.begin(),last.end(),x),last.end());
            last.insert(last.begin(),x);
            for(auto& z:c){
                if(i%e==0)z.pulse();
                z.access(x);
                if(z.k>1)for(auto p:c[z.k-2].dir)assert(z.contains(p.first));
                if(z.k>=e)for(int j=0;j<int(last.size());++j){
                    if(j<z.k-max(0,e-2))assert(z.contains(last[j]));
                    if(j>=z.k+(e-1)/2)assert(!z.contains(last[j]));
                }
            }
        }
    }
}
void sharp(){
    for(int k=1;k<=80;++k)for(int e=1;e<=k;++e){
        Cache<Rule::Lazy> a(k),b(k);
        int lo=max(0,e-2),hi=(e-1)/2;
        // 0 appears first and last with lo distinct names between.
        a.access(0);
        for(int i=1;i<=lo;++i)a.access(i);
        if(e>1)a.access(0);
        for(int j=0;j<k-lo;++j){
            if(j%e==0)a.pulse();
            a.access(1+lo+j);
        }
        assert(!a.contains(0));
        // hi names have a request both before and after 0.
        for(int i=1;i<=hi;++i)b.access(i);
        b.access(0);
        if(e%2==0)b.access(0);
        for(int i=1;i<=hi;++i)b.access(i);
        for(int j=0;j<k-1;++j){
            if(j%e==0)b.pulse();
            b.access(1+hi+j);
        }
        assert(b.contains(0));
    }
}
// Check that the two completions in the probe lower bound really differ.
// This checks the specification, not the universal quantifier over programs.
void witness(){
    for(int k=3;k<=34;++k)for(int e:{2,3,7,32}){
        for(int x=0;x<k-2;++x){
            Cache<Rule::Packed> a(k),b(k);
            for(int i=0;i<k;++i){
                if(i && i%e==0){a.pulse();b.pulse();}
                a.access(i);b.access(i);
            }
            for(int i=k;i%e;++i){a.access(0);b.access(0);}
            a.pulse();b.pulse();
            for(int i=0;i<e;++i){a.access(i? k-1:x);b.access(k-1);}
            a.pulse();b.pulse();
            for(int i=0;i<e;++i){a.access(k-2);b.access(i? k-2:x);}
            for(int j=0;j<k-2;++j){
                if(j%e==0){a.pulse();b.pulse();}
                a.access(k+j);b.access(k+j);
            }
            assert(!a.contains(x) && b.contains(x));
        }
    }
}
int main(){
    sharp();witness();cout<<"Sharp first-touch examples and probe witnesses passed"<<endl;
    bits_test();cout<<"1,100,000 lazy bitmap operations passed"<<endl;
    stress();cout<<"60,000 partial, full, sparse and dense operations passed"<<endl;
    words();cout<<"131,072 words with boundary choices over capacities 1..5 passed"<<endl;
    inclusive();cout<<"16,000 requests at each size 1..40 passed inclusion and LRU bounds"<<endl;
}
