// Upper-bound verifier for adjacent CLOCK. See the accompanying article for the score proof.
// Compile separately for each small capacity, e.g. -DSMALL=7. C++17.
#ifdef NDEBUG
#error "Keep assertions enabled"
#endif
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
#ifndef SMALL
#define SMALL 7
#endif
constexpr int m=SMALL, M=m+1, ANY=2;
#ifdef ONE_SPARE
constexpr bool one_spare = true;
#else
constexpr bool one_spare = false;
#endif
static_assert(m>=3 && m<=10);
using Id=uint32_t;
using Key=uint64_t;
int D,Q,limit;
#if SMALL == 10
// Number of partial matchings on j remaining large slots and i small labels.
Key countWays[M+1][m+1];
constexpr Key unit=10460353203ULL; // 3^21
void initCounts(){
    for(int i=0;i<=m;i++) countWays[0][i]=1;
    for(int j=1;j<=M;j++){
        countWays[j][0]=1;
        for(int i=1;i<=m;i++) countWays[j][i]=countWays[j-1][i]+i*countWays[j-1][i-1];
    }
    assert(countWays[M][m]<=UINT64_MAX/unit);
}
struct State {
    // Both arrays start at the hand. Small labels 1..m, large slots 0..M-1.
    // z[j]=0 denotes a distinct private page. Bit value ANY is a wildcard.
    int s[m+1],l[M],z[M];
    Key key() const {
        Key w=0,rank=0;
        unsigned mask=(1u<<m)-1;
        int n=m;
        for(int i=1;i<=m;i++) w=3*w+s[i];
        for(int j=0;j<M;j++){
            w=3*w+l[j];
            if(!z[j])continue;
            unsigned bit=1u<<(z[j]-1);
            int a=__builtin_popcount(mask&(bit-1));
            rank+=countWays[M-1-j][n]+a*countWays[M-1-j][n-1];
            mask^=bit;n--;
        }
        return rank*unit+w;
    }
    void unpack(Key k){
        Key rank=k/unit,w=k%unit;
        unsigned mask=(1u<<m)-1;
        int n=m;
        for(int j=0;j<M;j++){
            Key c=countWays[M-1-j][n];
            z[j]=0;
            if(rank<c)continue;
            rank-=c;
            Key t=countWays[M-1-j][n-1];
            int a=rank/t;
            rank%=t;
            unsigned sub=mask;
            for(int b=0;b<a;b++)sub&=sub-1;
            z[j]=__builtin_ctz(sub)+1;
            mask^=1u<<(z[j]-1);n--;
        }
        for(int j=M-1;j>=0;j--){l[j]=w%3;w/=3;}
        for(int i=m;i;i--){s[i]=w%3;w/=3;}
        assert(rank==0 && w==0);
    }
};

struct __attribute__((packed)) Entry {Key key;int value;};
#else
// With nine small frames the thirty possible slot codes fit in base 30.
constexpr Key radix=m==9 ? 30 : 32;
constexpr bool fits(){
    Key room = UINT64_MAX;
    for(int j=0;j<M;j++) room/=radix;
    for(int i=0;i<m;i++) room/=3;
    return room>=1;
}
static_assert(fits(), "State code would overflow");
static_assert(3*m+2<radix);
struct State {
    // Both arrays start at the hand. Small labels 1..m, large slots 0..M-1.
    // z[j]=0 denotes a distinct private page. Bit value ANY is a wildcard.
    int s[m+1],l[M],z[M];
    Key key() const {
        Key w=0;
        for(int i=1;i<=m;i++) w=3*w+s[i];
        for(int j=0;j<M;j++) w=radix*w+3*z[j]+l[j];
        return w;
    }
    void unpack(Key w) {
        for(int j=M-1;j>=0;j--) {
            l[j]=(w%radix)%3;
            z[j]=(w%radix)/3;
            w/=radix;
        }
        for(int i=m;i;i--) {s[i]=w%3;w/=3;}
        assert(w==0);
    }
};

struct __attribute__((packed)) Entry {Key key;int value;};
#endif
Key mix(Key x) {
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
vector<Entry> table;
vector<Id> slots,work;
bool checking=false;
int best=0;
uint64_t tests=0;

Id locate(Key w) {
    Id k=mix(w)&(slots.size()-1);
    while(slots[k] && table[slots[k]].key!=w) k=(k+1)&(slots.size()-1);
    return k;
}

void offer(const State& a,int val) {
    if(val<=0) return;
    Key key=a.key();
    Id k=locate(key);
    if(checking) {
        ++tests;
        assert(slots[k] && table[slots[k]].value>=val);
        return;
    }
    if(val>=limit) throw runtime_error("Startup margin exhausted. No upper certificate.");
    Id id=slots[k];
    if(id) {
        if(table[id].value>=val) return;
        table[id].value=val;
    } else {
        if(table.size()>=(m==10 ? 100000000u : 1u<<30)) throw runtime_error("State limit reached.");
        id=slots[k]=table.size();
        table.push_back({key,val});
        if(4*table.size()>3*slots.size()) {
            slots.assign(2*slots.size(),0);
            for(Id i=1;i<table.size();i++) slots[locate(table[i].key)]=i;
        }
    }
    work.push_back(id);
    best=max(best,val);
}

// Projection on the other bit after passing a shared page.
// A forced zero needs a common hit. A possible one can pass without a hit.
int partner(int scanned,int other) {
    return (scanned==0 || other==1) ? 1 : ANY;
}

void expand(State a,int val,int depth=0);
void large_scan(State a,int pending,int frozen,int val,int depth=0) {
    int n=0;
    for(int j=0;j<M;j++) n+=!a.z[j];
    assert(n>=2);
    for(int j=0;j<=M;j++) {
        val-=(n-2)*Q;
        if(val<=0) return;
        int r=j%M, x=a.z[r], bit=a.l[r];
        if(bit!=1) { // replace here
            State b=a;
            for(int k=0;k<M-1;k++) {
                b.z[k]=a.z[(r+1+k)%M];
                b.l[k]=a.l[(r+1+k)%M];
            }
            b.z[M-1]=pending;
            b.l[M-1]=0;
            if(m==10 && depth && val<=2*Q) {
                assert(depth<=2*M);
                expand(b,val,depth);
            } else offer(b,val);
        }
        if(j==M) return; // second inspection of the cleared head
        if(!x || ((frozen>>j)&1)) {
            if(!bit) return;
        } else {
            a.s[x]=partner(bit,a.s[x]);
        }
        a.l[j]=0;
        if(x) {val-=2*Q;if(val<=0) return;}
    }
}

void expand(State a,int val,int depth) {
    int where[m+1];
    fill(where,where+m+1,-1);
    for(int j=0;j<M;j++) where[a.z[j]]=j;
    bool outside=!one_spare || count(a.z,a.z+M,0)==1;
    // Any small-only page may be requested, with no small miss.
    for(int i=1;i<=m;i++) if(where[i]<0) {
        State b=a;
        b.s[i]=1;
        large_scan(b,i,0,val,depth+1);
    }
    // All common hits can be delayed to the first relevant inspection.
    int frozen=0;
    for(int h=0;h<=m;h++) {
        int p=h%m+1, j=where[p], bit=a.s[p];
        if(bit!=1) {
            int age=j<0 ? 2*m : M-1-j;
            if(val+D>age*Q) {
                State c=a;
                for(int i=1;i<m;i++) c.s[i]=a.s[(p+i-1)%m+1];
                c.s[m]=0;
                for(int k=0;k<M;k++)
                    if(a.z[k]) c.z[k]=(a.z[k]+m-p)%m;
                for(int mark=0;mark<=(j>=0);mark++) {
                    if(j>=0 && a.l[j]!=ANY && a.l[j]!=mark) continue;
                    int cost=age+(j>=0 && !mark ? m-1 : 0);
                    int credit=val+D-Q*cost;
                    if(credit<=0) continue;
                    if(j>=0) c.l[j]=mark;
                    // A page in neither ring, or one of the old private pages.
                    if(outside) large_scan(c,m,frozen,credit);
                    for(int k=0;k<M;k++) if(!a.z[k]) {
                        int price=k+1+(m-1)*(a.l[k]==1);
                        if(credit>price*Q) {
                            State b=c;
                            b.z[k]=m;
                            b.l[k]=1;
                            offer(b,credit-price*Q);
                        }
                    }
                }
            }
        }
        if(h==m) return;
        if(j<0) {if(!bit) return;}
        else {
            a.l[j]=partner(bit,a.l[j]);
            frozen|=1<<j;
        }
        a.s[p]=0;
    }
}

// Cover all partial matchings after the first small miss of a positive run.
// Victim at b is marked and now private. A loss hits r. A joint has r=-1.
void arrange(State& a,int k,int b,int r,Id used,int n,int credit) {
    if(one_spare && n>2) return;
    if(r<0 && (n-2)*Q>=credit) return;
    if(k==M) {
        if(r<0) {
            if(n>=2) large_scan(a,m,(1<<M)-1,credit);
        } else offer(a,credit);
        return;
    }
    if(k==b || k==r) {
        arrange(a,k+1,b,r,used,n,credit);
        return;
    }
    a.l[k]=ANY;
    a.z[k]=0;
    arrange(a,k+1,b,r,used,n+1,credit);
    for(int i=1;i<m;i++) if(!(used>>i&1)) {
        a.z[k]=i;
        arrange(a,k+1,b,r,used|(1<<i),n,credit);
    }
}

void seeds() {
    State a{};
    for(int i=1;i<m;i++) a.s[i]=ANY;
    a.s[m]=0;
    for(int age=0;age*Q<D;age++) {
        int b=M-1-age;
        a.z[b]=0;
        a.l[b]=1;
        arrange(a,0,b,-1,0,1,D-age*Q);
        // The head mark blocks all positive extensions. See the subsection on the largest capacity check.
        if(m==10 && D<=2*Q) continue;
        for(int r=0;r<M && D>(age+r+1)*Q;r++) if(r!=b) {
            a.z[r]=m;
            a.l[r]=1;
            arrange(a,0,b,r,0,1,D-(age+r+1)*Q);
        }
    }
}

#ifndef TEST_TRANSITIONS
int main(int argc,char** argv) {
    if(argc!=3) throw invalid_argument("Pass D Q for ratio m - D/(2Q).");
    D=stoi(argv[1]); Q=stoi(argv[2]);
    assert(Q>0 && Q<=100000 && D>0 && D<=Q*(m-1));
    limit=(2*(m-1)*Q-D)*m;
#if SMALL == 10
    initCounts();
    slots.resize(1u<<27);
    table.reserve(100000000);
#else
    if(m==9){
        slots.resize(1u<<27);
        table.reserve(175000000);
    } else slots.resize(4096);
#endif
    table.push_back({});
    seeds();
    int rounds=0;
    while(!work.empty()) {
        vector<Id> now;
        now.swap(work);
        ++rounds;
        if(m>=9 && rounds%8==1) cerr<<"Round "<<rounds<<", "<<table.size()-1<<", best "<<best<<" records\n";
        for(Id i:now) {
            State s{};
            s.unpack(table[i].key);
            expand(s,table[i].value);
        }
    }
    // Regenerate all inequalities with a read-only table.
    if(m>=9) cerr<<"Checking closure of "<<table.size()-1<<", best "<<best<<" records\n";
    checking=true;
    seeds();
    for(Id i=1;i<table.size();i++) {
        State s{};
        s.unpack(table[i].key);
        assert(s.key()==table[i].key && table[i].value>0 && table[i].value<limit);
        expand(s,table[i].value);
    }
    if(one_spare) cout<<"fixed ";
    cout<<"m "<<m<<" M "<<M<<" D "<<D<<" Q "<<Q<<" states "<<table.size()-1
        <<" rounds "<<rounds<<" checks "<<tests<<" max "<<best<<" margin "<<limit<<"\n";
}
#endif
