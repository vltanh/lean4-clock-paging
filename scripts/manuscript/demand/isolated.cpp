// Serial differential test for the extracted list routines.
#include "ring.h"
#ifndef CHECK_LINUX
#error "Build with the Linux test shim"
#endif
int main() {
    ios::sync_with_stdio(false);
    cout<<"m,prefix_length,block_length,copies,k,prefix_misses,block_misses,prefix_ticks,block_ticks,total_misses,total_ticks\n";
    int m,n,b,reps,pre[2],blk[2],cases=0;
    while (cin>>m>>n>>b>>reps>>pre[0]>>pre[1]>>blk[0]>>blk[1]) {
        vector<int> word(n+b*reps);
        for(int& v: word) { cin>>v; assert(cin && v>=0 && v<m+2); }
        for(int j=0;j<2;++j) {
            Ring ring(m+2,m+j);
            for(int u=0;u<n;++u)ring.access(word[u]);
            assert(pre[j]==ring.miss);
            auto ini=ring.ticks;
            Count dt=0;
            for(int r=0;r<reps;++r) {
                auto t=ring.ticks;
                for(int u=0;u<b;++u)ring.access(word[n+r*b+u]);
                if(!r)dt=ring.ticks-t;
                assert(dt==ring.ticks-t && ring.miss==pre[j]+(r+1)*blk[j]);
            }
            ring.check();
            cout<<m<<","<<n<<","<<b<<","<<reps<<","<<m+j<<","<<pre[j]<<","<<blk[j]
                <<","<<ini<<","<<dt<<","<<ring.miss<<","<<ring.ticks<<endl;
        }
        ++cases;
    }
    assert(cases==3);
}
