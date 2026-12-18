// Fully associative, serial, unit frames. IDs are already in the common key order.
// Both implementations use the same intrusive ring and frame index.
#pragma once
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <stdexcept>
#include <vector>

namespace maintenance {
using Key=std::uint32_t;
using U=std::uint64_t;
struct Work {
    U faults=0, probes=0, overflow=0, moves=0, marks=0, words=0, entries=0, rounds=0, dense=0;
};
struct Bits {
    std::vector<U> a;
    explicit Bits(int n):a((std::size_t(n)+63)/64){}
    bool get(int i) const {return (a[i>>6]>>(i&63))&1;}
    void set(int i) {a[i>>6]|=U(1)<<(i&63);}
    void drop(int i){a[i>>6]&=~(U(1)<<(i&63));}
    void clear(){std::fill(a.begin(),a.end(),0);}
};

// Insert-only use of Hagerup's barrier representation, arXiv:1711.00808,
// sections 3.1--3.3. Zero-based links, with the first 'wall' words on the left.
// Only the nonzero transition is needed. Eviction never unmarks a frame.
struct LazyBits {
    using I=std::uint32_t;
    std::vector<U> a;
    I wall;
    explicit LazyBits(int n):a((std::size_t(n)+63)/64),wall(I(a.size())){}
    void clear() {wall=I(a.size());}
    I upper(I i) const {return I(a[i]>>32);}
    I mate(I i) const {
        I j=upper(i);
        if(j<a.size() && (j<wall)!=(i<wall) && upper(j)==i)return j;
        return i;
    }
    U word(I i) const {
        I j=mate(i);
        if(j<wall)return 0;
        return i<wall ? U(I(a[i])) | (U(I(a[j]))<<32) : a[i];
    }
    void store(I i,U v) {
        if(i<wall){
            I j=mate(i);
            assert(j>=wall);
            a[i]=(U(j)<<32)|I(v);
            a[j]=(U(i)<<32)|(v>>32);
        }else{
            a[i]=v;
            I j=mate(i);
            if(j!=i)a[j]=(U(j)<<32)|I(a[j]);
        }
    }
    bool get(int slot) const {return (word(I(slot)>>6)>>(slot&63))&1;}
    void set(int slot) {
        I i=I(slot)>>6;
        U old=word(i);
        if(!old){
            assert(wall);
            I j=mate(i),end=wall-1,right=mate(end);
            U saved=word(end);
            wall=end;
            store(end,saved);
            if(i!=right){
                a[j]=(U(right)<<32)|I(a[j]);
                a[right]=(U(j)<<32)|I(a[i]);
            }
        }
        store(i,old|(U(1)<<(slot&63)));
    }
};

enum class Rule { Clock, LRU, Scan, Packed, First, Lazy };
struct Frame {Key key;int prev,next;};
template<Rule R>
struct Cache {
    static constexpr bool first=R==Rule::First || R==Rule::Lazy;
    static constexpr bool batch=R==Rule::Packed || R==Rule::Scan;
    static constexpr bool periodic=first || batch;
    const int k;
    std::map<Key,int> dir;
    std::vector<Frame> f;
    std::conditional_t<R==Rule::Lazy,LazyBits,Bits> b;
    int head=-1;
    Work stats;
    explicit Cache(int cap):k(cap),f(cap),b(R==Rule::LRU?0:cap){
        if(k<=0)throw std::invalid_argument("capacity");
    }
    void detach(int i){
        int x=f[i].prev,y=f[i].next;
        if(i==head)head=(i==y?-1:y);
        f[x].next=y;f[y].prev=x;
    }
    void append(int i){
        if(head<0){head=f[i].prev=f[i].next=i;return;}
        int tail=f[head].prev;
        f[i].prev=tail;f[i].next=head;
        f[head].prev=f[tail].next=i;
    }
    void last(int i){
        if(i==f[head].prev)return;
        ++stats.moves;
        detach(i);append(i);
    }
    bool contains(Key key) const {return dir.count(key);}
    bool access(Key key) {
        auto it=dir.find(key);
        if(it!=dir.end()){
            int i=it->second;
            if constexpr(R==Rule::LRU)last(i);
            else if constexpr(first) {
                if(!b.get(i)){last(i);b.set(i);}
            } else b.set(i);
            return false;
        }
        ++stats.faults;
        int slot=int(dir.size());
        bool saturated=false;
        if(slot==k){
            if constexpr(batch){
                if(head>=0){
                    int start=head;
                    while(b.get(head)){
                        ++stats.probes;
                        head=f[head].next;
                        if(head==start){head=-1;break;}
                    }
                }
                if(head<0){
                    ++stats.overflow;
                    saturated=true;
                    head=dir.begin()->second;
                }
                slot=head;
            } else if constexpr(first){
                // Untouched prefix first. Once saturated, keep the earliest
                // k-1 distinct requests, rotating only the tail.
                slot=head;
                if(b.get(head)){slot=f[head].prev;++stats.overflow;}
            } else if constexpr(R==Rule::Clock) {
                while(b.get(head)){
                    b.drop(head);head=f[head].next;++stats.probes;
                }
                slot=head;
            }else slot=head;
            ++stats.probes;
            dir.erase(f[slot].key);
            detach(slot);
        }
        dir.emplace(key,slot);
        f[slot].key=key;
        append(slot);
        if(saturated)head=-1;
        if constexpr(periodic)b.set(slot);
        return true;
    }
    void scan() {
        for(auto const& x:dir){
            ++stats.entries;
            if(b.get(x.second)){last(x.second);++stats.marks;}
        }
        b.clear();
    }
    // Four stable byte passes. The first removes marked nodes, using their
    // next links for scratch. The final list is restored in increasing key order.
    void radix() {
        int begin[256],end[256];
        int list=-1;
        for(int shift=0;shift<32;shift+=8) {
            std::fill_n(begin,256,-1);
            auto place=[&](int i) {
                int d=(f[i].key>>shift)&255;
                if(begin[d]<0)begin[d]=i;
                else f[end[d]].next=i;
                end[d]=i;
            };
            if(!shift){
                for(std::size_t w=0;w<b.a.size();++w){
                    U bits=b.a[w];b.a[w]=0;
                    while(bits){
                        int i=int(w*64+__builtin_ctzll(bits));
                        detach(i);place(i);
                        bits&=bits-1;
                    }
                }
            } else {
                for(int i=list;i>=0;){
                    int next=f[i].next;place(i);i=next;
                }
            }
            list=-1;
            for(int d=255;d>=0;--d)if(begin[d]>=0){
                f[end[d]].next=list;list=begin[d];
            }
        }
        while(list>=0){int next=f[list].next;append(list);list=next;}
    }
    void pulse() {
        if constexpr(first){
            if constexpr(R==Rule::First)stats.words+=b.a.size();
            else ++stats.words;
            b.clear();
        }else if constexpr(batch){
            if(dir.empty())return;
            if(head<0)head=dir.begin()->second;
            if constexpr(R==Rule::Scan){scan();return;}
            std::size_t d=0;
            for(U w:b.a)d+=__builtin_popcountll(w);
            stats.words+=b.a.size();
            if(!d)return;
            // Dense branch remains O(d). For tiny sets avoid radix setup
            // by using fixed-size local storage, independent of k.
            if(4*d>=dir.size()){
                ++stats.dense;
                scan();
            } else if(d<=128){
                int ids[128];int n=0;
                for(std::size_t w=0;w<b.a.size();++w){
                    U v=b.a[w];b.a[w]=0;
                    while(v){ids[n++]=int(w*64+__builtin_ctzll(v));v&=v-1;}
                }
                assert(std::size_t(n)==d);
                std::sort(ids,ids+n,[&](int i,int j){return f[i].key<f[j].key;});
                for(int i=0;i<n;++i)last(ids[i]);
                stats.marks+=d;stats.words+=b.a.size();
            }else{
                radix();
                stats.marks+=d;stats.moves+=d;stats.words+=b.a.size();
                stats.rounds+=4*d;
            }
        }
    }
};
} // namespace maintenance
