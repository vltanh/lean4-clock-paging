// C++17 marked insertion CLOCK. State position zero is the hand in each ring.
// Reachable states use one name per small slot and unnamed distinct private slots.
// The solver uses exact integer potentials and emits a lower witness.
#include <algorithm>
#ifdef NDEBUG
#error "Compile with assertions enabled."
#endif
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>
#include <stdexcept>
#include <string>
#include <memory>
#include <fstream>
using namespace std;
using U=uint32_t;
using W=uint64_t;
using I=int64_t;
using D=__int128_t;
static constexpr U END=~0u, MASK=(1u<<30)-1;
static constexpr unsigned BLOCK=20;
template<class T> struct Blocks {
    vector<unique_ptr<T[]>> a;
    U n=0;
    T& operator[](U i)const{return a[i>>BLOCK][i&((1u<<BLOCK)-1)];}
    void push(T z){
        if(n==END)throw runtime_error("too many entries for 32-bit indexing");
        if(!(n&((1u<<BLOCK)-1))) a.emplace_back(new T[1u<<BLOCK]);
        (*this)[n++]=z;
    }
};
Blocks<W> states;
Blocks<U> start, edges;
vector<U> ht;
static inline W mix(W x){
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
U slot(W k) {
    U j=mix(k)&(ht.size()-1);
    while(ht[j]!=END && states[ht[j]]!=k) j=(j+1)&(ht.size()-1);
    return j;
}
U add(W k){
    if(4ULL*states.n>=3ULL*ht.size()){
        ht.assign(max<size_t>(1024,ht.size()*2),END);
        for(U i=0;i<states.n;i++)ht[slot(states[i])]=i;
    }
    U &v=ht[slot(k)];
    if(v==END){
        if(states.n>=MASK)throw runtime_error("state index overflow");
        v=states.n;states.push(k);
    }
    return v;
}
int m,M,w;
struct State{
    // a is the small bit mask. z[j]=2*(i+1)+bit for a large page
    // from small slot i, bit alone for private, 2*(m+1) for empty.
    U a;int z[32];
    W key()const{
        W q=0;
        for(int j=M-1;j>=0;--j)q=q*w+z[j];
        return (q<<m)|a;
    }
    void unpack(W q){
        a=q&((1u<<m)-1);q>>=m;
        for(int j=0;j<M;j++){z[j]=q%w;q/=w;}
    }
    template<typename T> void each(T send)const{
        U present=0;
        // requests for common pages
        for(int j=0;j<M;j++)if(z[j]>=2&&z[j]<w-1){
            int i=z[j]/2-1;present|=1u<<i;
            if((a>>i&1)&&(z[j]&1))continue;
            State b=*this;b.a|=1u<<i;b.z[j]|=1;
            send(b,0u,i);
        }
        int h=0;
        // requests for small-only pages
        if(present!=(1u<<m)-1){
            State b=*this;
            while(b.z[h]&1){b.z[h]^=1;if(++h==M)h=0;}
            rotate(b.z,b.z+h+1,b.z+M);
            for(int i=0;i<m;i++)if(!(present>>i&1)){
                b.a=a|(1u<<i);b.z[M-1]=2*i+3;
                send(b,1u,i);
            }
        }
        State c=*this;
        int k=__builtin_ctz(~a);
        if(k==m){k=0;c.a=0;}else c.a=a>>(k+1);
        c.a|=1u<<(m-1);
        for(int j=0;j<M;j++)if(z[j]>=2&&z[j]<w-1){
            int u=z[j]/2;
            int v=u-k-1;
            if(v<0)v+=m;
            c.z[j]=2*v+(z[j]&1);
        }
        // large-only pages
        for(int j=0;j<M;j++)if(z[j]<2){
            auto old=c.z[j];c.z[j]=2*m+1;
            send(c,2u,m+j);c.z[j]=old;
        }
        // a page in neither cache
        h=0;
        while(c.z[h]&1){c.z[h]^=1;if(++h==M)h=0;}
        rotate(c.z,c.z+h+1,c.z+M);c.z[M-1]=2*m+1;
        send(c,3u,m+M);
    }
};
void build(){
    State s{}; s.a=(1u<<m)-1;
    for(int j=0;j<M;j++)s.z[j]=j<M-m?w-1:2*(j-(M-m)+1)+1;
    add(s.key());
    for(U i=0;i<states.n;++i){
        start.push(edges.n);s.unpack(states[i]);assert(s.key()==states[i]);
        s.each([&](const State& t,U type,int){edges.push(add(t.key())|(type<<30));});
        if((i+1)%5000000==0) cerr<<"expanded "<<i+1<<" reached "<<states.n<<" edges "<<edges.n<<"\n";
    }
    start.push(edges.n);
    vector<U>().swap(ht);
    cout<<"m "<<m<<" M "<<M<<" states "<<states.n<<" edges "<<edges.n<<endl;
}
int code(U u,U e){
    State s{}; s.a=(1u<<m)-1;s.unpack(states[u]);int res=-1;U j=start[u];
    s.each([&](const State &t,U type,int x){
        if(j==e){assert(type==edges[j]>>30 && t.key()==states[edges[j]&MASK]); res=x;}++j;
    });
    assert(res>=0);return res;
}
void witness(const vector<U>& next,U src,bool cycle){
    U i=src;vector<U> p;
    while(i){
        U lo=0,hi=i;
        // Reachable states are assigned consecutive indices in BFS expansion order.
        // Reverse scans below only inspect disjoint ranges of edge indices.
        U j=start[hi];
        do{--j;}while((edges[j]&MASK)!=i);
        while(lo+1<hi){U a=(lo+hi)/2;if(start[a]<=j)lo=a;else hi=a;}
        p.push_back(code(lo,j));i=lo;
    }
    cout<<"path";for(auto it=p.rbegin();it!=p.rend();it++)cout<<" "<<*it;cout<<"\n";
    cout<<(cycle?"cycle":"tail");
    const U first=src;
    do{
        U e=next[src];if(e==END)break;
        cout<<" "<<code(src,e);
        src=edges[e]&MASK;
    }while(src!=first);
    cout<<endl;
    if(cycle)assert(src==first);
}
void solve(I p,I q,bool show){
    U n=states.n;
    // If a selected cycle exists it is strictly improving. Check after
    // every third pass. A completed pass with no selected cycle bounds
    // all values by n*q, so even three more passes fit into int64_t
    // for q<=2^30+31 and n<=2^30-1.
    vector<I> v(n);vector<U> next(n),seen(n);
    for(;;){
        fill(v.begin(),v.end(),0);fill(next.begin(),next.end(),END);
        I score[4]={0,q,-p,q-p};
        for(uint64_t step=1;;step++){
            bool changed=false;
            for(U u=0;u<n;u++){
                I val=v[u];U eBest=END,hi=start[u+1];
                for(U j=start[u];j<hi;j++){
                    U e=edges[j];I vv=score[e>>30]+v[e&MASK];
                    if(vv>val){val=vv;eBest=j;}
                }
                if(eBest!=END){v[u]=val;next[u]=eBest;changed=true;}
            }
            if(!changed){
                for(U u=0;u<n;u++){
                    assert(v[u]>=0);
                    for(U j=start[u];j<start[u+1];j++){
                        U e=edges[j];assert(v[u]>=score[e>>30]+v[e&MASK]);
                    }
                }
                if(v[0]+m*(q-p)>0){
                    I a=m,b=m;
                    for(U u=0;next[u]!=END;){
                        U e=edges[next[u]];a+=e>>31;b+=e>>30&1;u=e&MASK;
                    }
                    assert(b*q>p*a);
                    I g=gcd(a,b);p=b/g;q=a/g;
                    cout<<"finite "<<p<<"/"<<q<<endl;
                    if(show)witness(next,0,false);
                    break;
                }
                cout<<"upper "<<p<<"/"<<q<<" passes "<<step<<" root slack "<<m*(p-q)-v[0]<<endl;
                return;
            }
            if(step%3)continue;
            fill(seen.begin(),seen.end(),0);
            I P=0,Q=1;U src=END;
            for(U x=0;x<n;++x)if(!seen[x]){
                U u=x;
                while(!seen[u]&&next[u]!=END){seen[u]=x+1;u=edges[next[u]]&MASK;}
                if(seen[u]!=x+1)continue;
                I a=0,b=0;U z=u;
                do{U e=edges[next[u]];a+=e>>31;b+=e>>30&1;u=e&MASK;}while(u!=z);
                if(D(b)*Q>D(P)*a){P=b;Q=a;src=z;}
            }
            if(src!=END){
                assert(Q>0 && D(P)*q>D(Q)*p);
                I g=gcd(P,Q);p=P/g;q=Q/g;
                cout<<"lower "<<p<<"/"<<q<<" passes "<<step<<endl;
                if(show)witness(next,src,true);
                break;
            }
        }
    }
}
void parameters(int argc,char**argv){
    if(argc<3)throw invalid_argument("Pass two capacities m M");
    m=stoi(argv[1]);M=stoi(argv[2]);
    if(m<1||M<=m||M>31)throw invalid_argument("Require 1 <= m < M <= 31");
    w=2*m+3;
    W v=1ULL<<m;
    for(int i=0;i<M;i++){
        if(UINT64_MAX/v<W(w))throw runtime_error("key overflow");
        v*=w;
    }
}

#ifndef ENVELOPE
int main(int argc,char**argv){
    parameters(argc,argv);
    // Optional starting lower bound. Supply its own witness separately.
    if(argc!=3&&argc!=5)throw invalid_argument("Pass m M [p q]");
    I p=argc==5?stoll(argv[3]):1,q=argc==5?stoll(argv[4]):1;
    if(q<1 || p<q || p>MASK)throw invalid_argument("Require 1 <= q <= p <= 2^30-1");
    build();solve(p,q,true);
}
#endif
