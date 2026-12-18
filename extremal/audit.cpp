// Cross-check the abstract expansion against ordinary queues and the score definition.
#define TEST_TRANSITIONS
#include "prove.cpp"
#include <deque>
#include <random>
#include <utility>
using Queue=deque<pair<int,int>>;
struct Pair {
    Queue small,large;
    int potential() const {
        int r=0,p=0;
        for(auto [x,mark]:large){
            ++r;
            bool found=false;
            for(auto [y,b]:small) found|=x==y;
            if(!found) p+=r+(m-1)*mark;
        }
        return p;
    }
    void hit(int mask){
        for(auto q:{&small,&large}) for(auto& [x,b]:*q)
            if(mask & (1<<x)) b=1;
    }
    static int request(Queue& q,int x,int& inspected){
        for(auto& [y,b]:q) if(y==x){b=1;return 0;}
        while(true){
            auto [y,b]=q.front();
            q.pop_front();
            inspected|=1<<y;
            if(!b) break;
            q.emplace_back(y,0);
        }
        q.emplace_back(x,0);
        return 1;
    }
    int step(int x,int& inspected){
        int old=potential();
        int a=request(small,x,inspected);
        int b=request(large,x,inspected);
        return 2*Q*b-(2*m*Q-D)*a+Q*(potential()-old);
    }
    State encode() const {
        State s{};
        for(int i=1;i<=m;i++) s.s[i]=small[i-1].second;
        for(int j=0;j<M;j++){
            s.l[j]=large[j].second;
            for(int i=1;i<=m;i++)
                if(large[j].first==small[i-1].first) s.z[j]=i;
        }
        return s;
    }
};

uint64_t trials=0;
mt19937 rng(87101);
bool covers(State a,State b){
    for(int i=1;i<=m;i++) if(a.s[i]!=ANY && a.s[i]!=b.s[i]) return false;
    for(int j=0;j<M;j++) if(a.z[j]!=b.z[j] || (a.l[j]!=ANY && a.l[j]!=b.l[j])) return false;
    return true;
}
void compare(State a,bool exhaustive){
    Pair p;
    int common=0,n=0;
    vector<int> choices;
    for(int i=1;i<=m;i++) p.small.emplace_back(i,a.s[i]);
    for(int j=0;j<M;j++){
        int x=a.z[j];
        if(x) common|=1<<x;
        else {++n; x=m+1+j; choices.push_back(x);}
        p.large.emplace_back(x,a.l[j]);
    }
    if(one_spare && n>2) return;
    if(!one_spare || n==1) choices.push_back(m+M+1);
    for(int i=1;i<=m;i++) if(!(common&(1<<i))) choices.push_back(i);
    if(!exhaustive){
        for(int i=1;i<=m;i++) if(rng()%5==0) a.s[i]=ANY;
        for(int j=0;j<M;j++) if(rng()%5==0) a.l[j]=ANY;
    }
    State decoded{};
    decoded.unpack(a.key());
    assert(equal(a.l,a.l+M,decoded.l) && equal(a.z,a.z+M,decoded.z)
           && equal(a.s+1,a.s+m+1,decoded.s+1));
    constexpr int high=1000;
    table.resize(1);
    work.clear();
    fill(slots.begin(),slots.end(),0);
    expand(a,high);
    for(int x:choices){
        int mask=exhaustive?common:int(rng())&common;
        while(true){
            Pair all=p;
            all.hit(mask);
            int inspected=0;
            int v=high+all.step(x,inspected);
            Pair now=p;
            now.hit(mask&inspected);
            int seen=0;
            assert(high+now.step(x,seen)==v && seen==inspected);
            now.hit(mask&~inspected);
            assert(now.encode().key()==all.encode().key());
            Pair immediate=p;
            immediate.hit(mask&inspected);
            immediate.step(x,seen);
            State target=immediate.encode();
            bool found=false;
            for(size_t k=1;k<table.size();k++){
                State r{};
                r.unpack(table[k].key);
                if(table[k].value>=v && covers(r,target)){found=true;break;}
            }
            assert(found);
            ++trials;
            if(!exhaustive || mask==0) break;
            mask=(mask-1)&common;
        }
    }
}
void enumerate(State a,int j,int used){
    if(j==M){
        for(int mask=0;mask<(1<<(M+m));mask++){
            for(int i=1;i<=m;i++) a.s[i]=mask>>(i-1)&1;
            for(int i=0;i<M;i++) a.l[i]=mask>>(i+m)&1;
            compare(a,true);
        }
        return;
    }
    for(int i=0;i<=m;i++) if(!i || !(used>>i&1)){
        a.z[j]=i;
        enumerate(a,j+1,used|(1<<i));
    }
}
int main(){
    D=3; Q=2; limit=2000;
    slots.resize(256);
#if SMALL == 10
    initCounts();
#endif
    // In particular, the all-wildcard seed must survive packing.
    State wild{},unpacked{};
    for(int i=1;i<=m;i++) wild.s[i]=ANY;
    for(int j=0;j<M;j++) {wild.z[j]=m-j; wild.l[j]=ANY;}
    unpacked.unpack(wild.key());
    assert(equal(wild.l,wild.l+M,unpacked.l) && equal(wild.z,wild.z+M,unpacked.z)
           && equal(wild.s+1,wild.s+m+1,unpacked.s+1));
    if(m==3) enumerate({},0,0);
    else for(int r=0;r<10000;r++){
        State a{};
        for(int i=1;i<=m;i++) a.s[i]=rng()%2;
        int n=one_spare ? 1+rng()%2 : 1+rng()%M;
        for(int j=0;j<M;j++){
            a.z[j]=(j<n ? 0 : j-n+1);
            a.l[j]=rng()%2;
        }
        shuffle(a.z,a.z+M,rng);
        compare(a,false);
    }
    cout<<"m "<<m<<" restricted "<<one_spare<<" transitions checked "<<trials<<"\n";
}
