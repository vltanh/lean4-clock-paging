// Page directory with a stable common ordering. No policy timestamps.
// Counters are for experiments only. Keys are already in directory order.
#pragma once
#include <cassert>
#include <cstdint>
#include <map>
#include <stdexcept>

namespace paging {
struct Metrics {
    std::uint64_t misses=0, scan=0, reset=0, overflow=0;
};

// Policy state is the reference bit in each map node and one iterator.
// The caller signals a shared epoch boundary BEFORE the next request.
struct OrderedClock {
    using Key=std::uint32_t;
    const std::size_t k;
    std::map<Key,bool> dir;
    decltype(dir)::iterator cursor=dir.end();
    Metrics stats;
    explicit OrderedClock(int capacity): k(capacity) {
        if(capacity<1)throw std::invalid_argument("capacity");
    }
    OrderedClock(const OrderedClock&)=delete;
    void pulse() {
        for(auto& page:dir){page.second=false; ++stats.reset;}
        cursor=dir.begin();
    }
    bool contains(Key x) const {return dir.count(x);}
    bool access(Key x) {
        auto hit=dir.find(x);
        if(hit!=dir.end()){hit->second=true;return false;}
        ++stats.misses;
        if(dir.size()<k) {
            dir.emplace(x,true);
            // No scan yet. Rewind on filling the last free frame.
            if(dir.size()==k)cursor=dir.begin();
            return true;
        }
        while(cursor!=dir.end() && cursor->second){++stats.scan; ++cursor;}
        ++stats.scan;
        if(cursor==dir.end()) {
            ++stats.overflow;
            dir.erase(dir.begin());
        } else {
            cursor=dir.erase(cursor);
        }
        dir.emplace(x,true);
        return true;
    }
};

// Same ordered lookup, using the links of an existing CLOCK ring.
// Batched=false is ordinary clear-insertion CLOCK. Batched=true keeps
// earlier untouched residents in order and appends the newly marked ones.
template<bool Batched>
struct RingTree {
    using Key=std::uint32_t;
    struct Entry;
    using Map=std::map<Key,Entry>;
    using Pos=typename Map::iterator;
    struct Entry { Pos prev,next; bool mark; };
    const std::size_t k;
    Map dir;
    Pos hand=dir.end();
    Metrics stats;
    explicit RingTree(int capacity): k(capacity) {
        if(capacity<1)throw std::invalid_argument("capacity");
    }
    RingTree(const RingTree&)=delete;
    bool contains(Key x) const {return dir.count(x);}
    void append(Pos p) {
        auto& node=p->second;
        if(hand==dir.end()){hand=node.next=node.prev=p;return;}
        node.next=hand; node.prev=hand->second.prev;
        node.prev->second.next=p; hand->second.prev=p;
    }
    void cut(Pos p) {
        auto& node=p->second;
        if(p==hand)hand=p==node.next?dir.end():node.next;
        node.prev->second.next=node.next;
        node.next->second.prev=node.prev;
    }
    void pulse() {
        static_assert(Batched);
        // End with nonempty directory means all residents are marked.
        if(hand==dir.end())hand=dir.begin();
        for(auto p=dir.begin();p!=dir.end();++p) {
            ++stats.reset;
            if(p->second.mark){cut(p);append(p);p->second.mark=false;}
        }
    }
    bool access(Key x) {
        auto hit=dir.find(x);
        if(hit!=dir.end()){hit->second.mark=true;return false;}
        ++stats.misses;
        bool all=false;
        if(dir.size()==k) {
            if constexpr(Batched) {
                if(hand!=dir.end()) {
                    auto start=hand;
                    while(hand->second.mark){
                        ++stats.scan;hand=hand->second.next;
                        if(hand==start){hand=dir.end();break;}
                    }
                }
                if(hand==dir.end()){all=true;hand=dir.begin();++stats.overflow;}
            } else {
                while(hand->second.mark){++stats.scan;hand->second.mark=false;hand=hand->second.next;}
            }
            ++stats.scan;
            auto old=hand;
            cut(old);
            dir.erase(old);
        }
        auto it=dir.emplace(x,Entry{dir.end(),dir.end(),Batched}).first;
        append(it);
        if(all)hand=dir.end();
        return true;
    }
};
} // namespace paging
