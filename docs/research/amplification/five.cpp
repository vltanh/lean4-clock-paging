// Exhaustive upper bound and shortest preparation for m=5,M=6. C++17.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
constexpr int m=5,M=6;
struct State {
    // Absolute names are immaterial. Slots start at the hand.
    // a and b use -1 for empty, 0 for clear, 1 for marked.
    // pos[j] points from a large slot to its small slot or -1.
    array<int,m> a;
    array<int,M> b,pos;
    unsigned key() const {
        unsigned k=0;
        for(int u:a) k=k*3+(u+1);
        for(int j=0;j<M;++j) k=k*13+(b[j]<0 ? 0 : 1+2*(pos[j]+1)+b[j]);
        return k;  // 3^5 * 13^6 < 2^32.
    }
    template<class T> static int advance(T &ring){
        int k=0;
        while(ring[k]==1) {ring[k]=0;k=(k+1)%ring.size();}
        rotate(ring.begin(),ring.begin()+k+1,ring.end());
        ring.back()=0;
        return k;
    }
    int step(int i,int j){
        if(i<0){
            int k=advance(a);
            for(int &t:pos)if(t>=0) t=(t==k ? -1 : (t+m-k-1)%m);
        }else a[i]=1;
        if(j<0){
            int k=advance(b);
            rotate(pos.begin(),pos.begin()+k+1,pos.end());j=M-1;
        }else b[j]=1;
        pos[j]=i<0 ? m-1 : i;
        return j;
    }
};
struct Edge{int to,weight;};
struct Node{unsigned key;int begin,parent,request;};
int main(){
    State root{};root.a.fill(-1);root.b.fill(-1);root.pos.fill(-1);
    State goal{{1,1,1,1,1},{0,0,0,0,1,1},{-1,2,3,4,0,1}};
    vector<Node> ns;vector<Edge> es;unordered_map<unsigned,int> ids;
    auto save=[&](const State& r,int parent,int request){
        auto [it,created]=ids.emplace(r.key(),int(ns.size()));
        if(created) ns.push_back({it->first,0,parent,request});
        return it->second;
    };
    save(root,-1,-1);
    for(int u=0;u<int(ns.size());++u){
        ns[u].begin=int(es.size());
        unsigned k=ns[u].key;
        State s{};
        for(int j=M-1;j>=0;--j){
            int v=int(k%13)-1;k/=13;
            s.b[j]=v<0?-1:v%2;s.pos[j]=v<0?-1:v/2-1;
        }
        for(int i=m-1;i>=0;--i){s.a[i]=int(k%3)-1;k/=3;}
        assert(s.key()==ns[u].key);
        auto access=[&](int i,int j){
            State z=s;z.step(i,j);
            int v=save(z,u,i>=0?i:j>=0?m+j:m+M);
            es.push_back({v,2*(j<0)-9*(i<0)});
        };
        for(int i=0;i<m;++i)if(s.a[i]>=0){
            auto p=find(s.pos.begin(),s.pos.end(),i);
            access(i,p==s.pos.end()?-1:int(p-s.pos.begin()));
        }
        for(int j=0;j<M;++j)if(s.b[j]>=0 && s.pos[j]<0) access(-1,j);
        access(-1,-1);
    }
    int n=int(ns.size());ns.push_back({0,int(es.size()),-1,-1});
    vector<int> h(n,-100000000);h[0]=0;
    for(int pass=0;;++pass){
        assert(pass<100);
        bool changed=false;
        for(int u=0;u<n;++u)for(int e=ns[u].begin;e<ns[u+1].begin;++e){
            auto [v,w]=es[e];
            if(h[v]<h[u]+w){h[v]=h[u]+w;changed=true;}
        }
        if(!changed)break;
    }
    // Only these inequalities and h(root)=0 are needed for the proof.
    assert(h[0]==0);
    for(int u=0;u<n;++u){
        assert(h[u]<=0 && h[u]>-100000000);
        for(int e=ns[u].begin;e<ns[u+1].begin;++e){
            auto [v,w]=es[e];assert(h[v]>=h[u]+w);
        }
    }
    cout<<n<<" states, "<<es.size()<<" transitions. Upper bound verified.\n";
    vector<int> path;
    for(int u=ids.at(goal.key());u;u=ns[u].parent)path.push_back(ns[u].request);
    reverse(path.begin(),path.end());
    cout<<"Preparation in canonical request codes:";
    for(int x:path)cout<<" "<<x;
    cout<<"\n";
}
