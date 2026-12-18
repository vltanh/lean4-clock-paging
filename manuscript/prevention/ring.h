#pragma once
#include <bits/stdc++.h>
using namespace std;
using Count=long long;
struct Range{unsigned a,z;};
[[maybe_unused]] static vector<Range> input(const string &path){
    static_assert(sizeof(Range)==8);
    ifstream in(path,ios::binary|ios::ate);
    auto n=in.tellg();
    if(n<=0 || n%8!=0) throw runtime_error("invalid input file");
    vector<Range> v(n/8); in.seekg(0);
    in.read((char*)v.data(),n);
    for (auto r:v) if(r.a>r.z||r.z>=1u<<28) throw runtime_error("invalid range");
    return v;
}
// Unit-size ring. One decrement or one replacement is one inspection.
// Empty-slot fill is free of inspections. The charge identity is checked.
#ifdef CHECK_LINUX
extern "C" void shim_start(int,int);
extern "C" int shim_step(int,int);
extern "C" long long shim_work(void);
#endif
struct Ring{
    int k,b,c,size=0,h=0;
    vector<int> slot,loc;
    vector<unsigned char> credit;
    vector<int> hist;
    Count miss=0,inc=0,ticks=0;
    Ring(int n,int K,int B=0,int C=1,bool histogram=false):k(K),b(B),c(C),slot(k,-1),loc(n,-1),credit(k,0),hist(histogram?K*C+2:0){
#ifdef CHECK_LINUX
        if(!b && c==1)shim_start(n,K);
#endif
    }
    bool has(int x)const{return loc[x]>=0;}
    // Return displaced id, -1 on empty fill, -2 on hit.
    int access(int x,bool touch=true){
#ifdef CHECK_LINUX
        int result=step(x,touch);
        if(b==0 && c==1){
            assert(shim_step(x,touch)==result);
            assert(shim_work()==ticks);
        }
        return result;
    }
    int step(int x,bool touch){
#endif
        int i=loc[x];
        if(i>=0){
            if(touch && credit[i]<c){credit[i]++; inc++;}
            return -2;
        }
        miss++;
        int old=-1;
        if(size==k){
            int work=1;
            while(credit[h]){
                --credit[h];work++;
                if(++h==k) h=0;
            }
            ticks+=work;
            if(!hist.empty())hist[work]++;
            old=slot[h];loc[old]=-1;
        }else size++;
        loc[x]=h;slot[h]=x;credit[h]=b;
        if(++h==k)h=0;
        return old;
    }
    int quantile(int p)const{
        Count target=((miss-size)*p+99)/100;
        for(int i=0;i<(int)hist.size();i++)if((target-=hist[i])<=0)return i;
        return -1;
    }
    void check() const{
        assert(ticks==miss-size+b*miss+inc-accumulate(credit.begin(),credit.end(),0LL));
    }
};
