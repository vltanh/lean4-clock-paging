// Unit keys are nonnegative 32-bit ints. Fields used for workload measurements
// (counts) and the ordinary key -> frame directory are not policy state.
#pragma once
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace paging {
using u32 = std::uint32_t;
using u64 = std::uint64_t;
inline u32 mix(u32 x) { // bijection on 32-bit words
    x ^= x >> 16; x *= 0x7feb352du;
    x ^= x >> 15; x *= 0x846ca68bu;
    return x ^ (x >> 16);
}
struct Counts {
    u64 misses=0, inspect=0, changes=0, moves=0, rebuild=0, spill=0;
};

// All fully associative policies share this simulation harness.
// The array stores identifiers or movable handles, never page contents.
struct Ring {
    int k;
    std::vector<int> slots, where;
    std::vector<bool> mark;
    int hand=0;
    Counts counts;
    Ring(int capacity,int universe): k(capacity), slots(k,-1), where(universe,-1),mark(k) {
        if(k<1) throw std::invalid_argument("capacity");
    }
    void set(int i,bool b) {
        if(mark[i]!=b) {mark[i]=b; ++counts.changes;}
    }
    void insert(int i,int x,bool b) {
        if(slots[i]!=-1)where[slots[i]]=-1;
        slots[i]=x; where[x]=i; set(i,b); ++counts.misses;
    }
    bool contains(int x) const {return where[x]>=0;}
};

struct Clock : Ring {
    bool admission;
    Clock(int k,int n,bool b=false): Ring(k,n),admission(b) {}
    bool access(int x) { // returns true on a miss
        if(contains(x)){set(where[x],true);return false;}
        while(mark[hand]) {
            ++counts.inspect;set(hand,false);if(++hand==k)hand=0;
        }
        ++counts.inspect;
        insert(hand,x,admission);
        if(++hand==k)hand=0;
        return true;
    }
};

// Rank zero is the most recent request. Use the SAME horizon for every
// compared cache. The hand visits virtual ranks 1..horizon-1. One fixed
// lookahead gives a passed resident a second chance without a long hit path.
struct RankClock : Ring {
    const int horizon;
    RankClock(int capacity,int universe,int H): Ring(capacity,universe),horizon(H) {
        if(H<2)throw std::invalid_argument("horizon");
        hand=1;
    }
    int start() const {return hand;}
    bool access(int x) {
        const int found=where[x];
        if(found==0){set(0,true);return false;}
        // Empty ranks form a suffix. The first vacancy is an endpoint.
        // Occupancy is the ordinary count of resident directory entries.
        int end=found<0?occupied:found;
        const int start=hand;
        int v=0;
        for(int i=start;i<end && i-start<2;++i) {
            ++counts.inspect;
            if(!mark[i]){v=i;break;}
            set(i,false);
        }
        bool credit=mark[0];
        int displaced=slots[v];
        if(found<0){
            ++counts.misses;
            if(end==k) {
                where[displaced]=-1;
                if(v==0)++counts.spill;
            }else ++occupied;
        }
        if(end<k && end>0) {
            put(end,displaced);
            set(end,v==0 && end>=start && credit);
        }
        if(v) {put(v,slots[0]);set(v,credit);}
        put(0,x);
        if(++hand==horizon)hand=1;
        set(0,found>=0 && found<=hand);
        return found<0;
    }
    int occupied=0;
private:
    void put(int i,int x) {
        slots[i]=x;where[x]=i;++counts.moves;
    }
};

// Two to four CLOCK probes at nested scales. H is a common power of two.
// Derived ranks coincide during part of a sweep. Skip duplicate probes.
template<int First,int... Rest>
struct MultiClock : Ring {
    static constexpr bool valid() {
        int prev=First;
        for(int shift:{Rest...}){
            if(shift<0 || shift>=prev)return false;
            prev=shift;
        }
        return prev==0 && First<31;
    }
    static_assert(valid(),"shifts must strictly decrease to zero");
    const int horizon;
    int occupied=0;
    MultiClock(int capacity,int universe,int H): Ring(capacity,universe),horizon(H) {
        if(H<2 || (H&(H-1)))throw std::invalid_argument("power-of-two horizon");
        hand=1;
    }
    int start() const {return probe(First);}
    int probe(int shift) const {
        return 1+((hand-1)&((horizon-1)>>shift));
    }
    bool access(int x) {
        const int found=where[x];
        if(found==0){set(0,true);return false;}
        const int end=found<0?occupied:found;
        int incoming=slots[0];
        bool credit=mark[0];
        int last=0;
        for(int shift:{First,Rest...}) {
            int i=probe(shift);
            if(i==last)continue;
            if(i>=end)break;
            last=i;
            ++counts.inspect;
            if(mark[i]){set(i,false);continue;}
            int old=slots[i];put(i,incoming);incoming=old;
            set(i,credit);credit=false;
        }
        if(found<0) {
            ++counts.misses;
            if(end==k) {
                if(incoming==slots[0])++counts.spill;
                where[incoming]=-1;
            }else ++occupied;
        }
        if(end<k && end>0) {
            put(end,incoming);set(end,credit && end>=probe(First));
        }
        put(0,x);
        if(++hand==horizon)hand=1;
        set(0,found>=0 && found<=probe(First));
        return found<0;
    }
private:
    void put(int i,int x) {slots[i]=x;where[x]=i;++counts.moves;}
};

using TwoClock=MultiClock<4,0>;
using ThreeClock=MultiClock<6,3,0>;
using TierClock=MultiClock<6,4,2,0>;

struct EpochClock : Ring {
    using Ring::Ring;
    // The caller supplies a common pulse between requests. hand==k means
    // that the last slot is the only remaining admission slot this epoch.
    bool access(int x) {
        if(contains(x)){set(where[x],true);return false;}
        if(hand!=k) {
            while(hand<k && mark[hand]) {++counts.inspect;++hand;}
            if(hand==k) {
                int victim=0;
                for(int i=1;i<k;++i) {
                    ++counts.inspect;
                    if(mix(slots[i])<mix(slots[victim]))victim=i;
                }
                exchange(victim,k-1);
            }
        }
        ++counts.inspect;
        if(hand==k) {++counts.spill; insert(k-1,x,true);}
        else insert(hand,x,true); // leave hand on the newly marked slot
        return true;
    }
    void pulse(u32 salt) {
        // Vacancies must lead the list. Before full occupancy the only
        // vacancies form a contiguous run, possibly after fresh insertions.
        int end=0;
        for(int i=0;i<k;++i) {
            ++counts.rebuild;
            if(slots[i]<0)exchange(i,end++);
        }
        // Swapping a vacancy over a prefix of new (marked) insertions never
        // changes relative order among unmarked occupied slots.
        for(int i=end;i<k;++i) {
            ++counts.rebuild;
            if(!mark[i])exchange(i,end++);
        }
        order(end,k,31,salt);
        for(int i=end;i<k;++i){++counts.rebuild;set(i,false);}
        hand=0;
    }
private:
    void exchange(int i,int j) {
        if(i==j)return;
        std::swap(slots[i],slots[j]);
        if(slots[i]>=0)where[slots[i]]=i;
        if(slots[j]>=0)where[slots[j]]=j;
        bool b=mark[i];set(i,mark[j]);set(j,b);counts.moves+=2;
    }
    // In-place binary radix exchange of the marked suffix, at most 32 levels.
    void order(int first,int stop,int bit,u32 salt) {
        if(stop-first<2 || bit<0)return;
        int l=first,r=stop;
        while(l<r) {
            ++counts.rebuild;
            if((mix(u32(slots[l])^salt)>>bit)&1u)exchange(l,--r);
            else ++l;
        }
        order(first,l,bit-1,salt);
        order(l,stop,bit-1,salt);
    }
};

// Linear hashing. Pairs use their own one-bit hand. At most one parent
// has a third slot (at k-1), with room for two residents of either child.
struct SplitPairs {
    int k,n,base,split;
    std::vector<int> slots;
    std::vector<bool> hand;
    Counts counts;
    SplitPairs(int capacity,int /*universe*/): k(capacity),n(k/2),base(1),
        split(0),slots(k,-1),hand(n) {
        if(k<1)throw std::invalid_argument("capacity");
        while(base<=n/2)base*=2;
        split=n-base;
    }
    int index(u32 h) const {
        int i=h&(base-1);
        return i<split ? int(h&(2u*base-1)):i;
    }
    void choose(int i,bool b) {
        if(hand[i]!=b){hand[i]=b;++counts.changes;}
    }
    bool access(int x) {
        if(k==1) {
            ++counts.inspect;
            if(slots[0]==x)return false;
            slots[0]=x;++counts.misses;return true;
        }
        u32 h=mix(x);
        int i=index(h),a=2*i,b=a+1,c=k-1;
        bool bridge=(k%2 && i==split);
        // a,b carry a pair from one child when both are occupied.
        // c carries the other child's singleton, if present.
        ++counts.inspect;
        if(slots[a]==x){choose(i,true);return false;}
        ++counts.inspect;
        if(slots[b]==x){choose(i,false);return false;}
        if(bridge) {
            ++counts.inspect;
            if(slots[c]==x)return false;
        }
        ++counts.misses;
        if(slots[a]<0){slots[a]=x;choose(i,true);return true;}
        if(!bridge || !((mix(slots[a])^h)&base)) {
            // Vacant second position first, then replace the older way.
            int j=(slots[b]<0 || hand[i])? b:a;
            slots[j]=x;choose(i,j==a);return true;
        }
        if(slots[c]<0){slots[c]=x;return true;}
        // Grow the singleton's child into the pair. The old pair leaves
        // its newer member as singleton, dropping the older if full.
        int keep=slots[(slots[b]<0 || hand[i])?a:b];
        slots[a]=slots[c];slots[b]=x;slots[c]=keep;
        counts.moves+=2;
        choose(i,false);return true;
    }
    bool contains(int x) const {
        if(k==1)return slots[0]==x;
        int i=index(mix(x));
        return slots[2*i]==x || slots[2*i+1]==x ||
               (k%2 && i==split && slots[k-1]==x);
    }
};
} // namespace paging
