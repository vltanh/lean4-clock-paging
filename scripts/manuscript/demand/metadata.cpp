#include "ring.h"
// Serial model of metadata reuse. No data is read or verified. A verified
// flag just controls subsequent lookups, and vanishes on each eviction.
struct Trace {
    string name;
    vector<Range> v;
    int blocks,levels=0,limit=1; // hash device block zero is reserved
    int base[5]={};
    Trace(string name_,vector<Range> v_,int blocks_)
      :name(name_),v(move(v_)),blocks(blocks_){
        vector<int> lengths;
        int n=blocks;
        while(n>1){ n=(n+127)/128;lengths.push_back(n); }
        levels=lengths.size();
        assert(levels>=2&&levels<=4);
        for(int l=levels-1;l>=0;l--){base[l]=limit;limit+=lengths[l];}
    }
    int id(unsigned x,int level)const{return base[level]+(x>>(7*(level+1)));}
};
struct Trial {
    const Trace &t;
    Ring r;
    vector<unsigned char> verified,unused;
    int cluster;
    bool gate,mark_pref,late;
    // mode 0 = aligned cluster, 1 = contiguous forward, 2 = budgeted forward
    int mode,credit=0;
    bool contiguous=false;
    Count earned=0,extra=0;
    Count checks=0,skipped=0,pre=0,dem=0,pre_load=0,dem_load=0,pre_used=0;
    Count walks=0,cold_leaf=0,leaf_count=0,total_unverified=0;
    Trial(const Trace &t_,int k,int b,int width,bool gate_,bool promote,bool late_,int choice=0)
      : t(t_),r(t.limit,k,b,1),verified(t.limit),unused(t.limit),cluster(width),
        gate(gate_),mark_pref(promote),late(late_),mode(choice){}
    void touch(int x,bool speculative){
        if(speculative) pre++;else dem++;
        int victim=r.access(x,!speculative||mark_pref);
        if(victim!=-2){
            verified[x]=false;unused[x]=speculative;
            if(speculative)pre_load++;else dem_load++;
        }else if(!speculative && unused[x]){pre_used++;unused[x]=false;}
    }
    bool cached(Range io){
        for(int l=0;l<t.levels-1;l++){
            bool ok=true;
            for(int x=t.id(io.a,l);x<=t.id(io.z,l);x++){
                checks++;
                if(!r.has(x))return false;
                r.access(x);
                if(!verified[x])ok=false;
            }
            if(!l&&ok)return true;
        }
        return true;
    }
    void ahead(Range io){
        for(int l=t.levels-2;l>=0;--l){
            int a=t.id(io.a,l),z=t.id(io.z,l);
            if(l==0 && mode){
                if(contiguous){
                    int n=min(t.limit-z-1,mode==1?cluster-1:credit);
                    if(mode==2)credit-=n;
                    z+=n;extra+=n;
                }
            }else if(l==0){a&=~(cluster-1);z=min(t.limit-1,z|(cluster-1));}
            for(int x=a;x<=z;x++)touch(x,true);
        }
    }
    void demand(unsigned block){
        int leaf=t.id(block,0);
        touch(leaf,false);
        if(verified[leaf])return;
        walks++;
        for(int l=t.levels-1;l>=0;l--){
            int x=t.id(block,l);
            touch(x,false);
            if(!verified[x]){
                total_unverified++;
                if(!l){earned++; if(mode==2)credit=min(cluster-1,credit+1);}
            }
            verified[x]=true;
        }
    }
    void run(){
        long previous=-2;
        for(auto io:t.v){
            contiguous=previous+1==io.a;
            previous=io.z;
            assert(io.z<(unsigned)t.blocks);
            // Diagnostic before any gate or prefetch, without marking.
            for(int x=t.id(io.a,0);x<=t.id(io.z,0);x++){
                leaf_count++;
                if(!r.has(x))cold_leaf++;
            }
            bool issue=cluster>0;
            if(issue&&gate&&cached(io)){issue=false;skipped++;}
            if(issue&&!late)ahead(io);
            for(unsigned x=io.a;x<=io.z;x++)demand(x);
            if(issue&&late)ahead(io);
            if(mode==2)assert(extra+credit<=earned && credit>=0);
        }
        r.check();
        assert(r.miss==dem_load+pre_load && pre_used<=pre_load);
        cout<<t.name<<","<<t.v.size()<<","<<t.blocks<<","<<r.k<<","<<cluster
            <<","<<gate<<","<<r.b<<","<<mark_pref<<","<<late<<","<<checks<<","<<skipped
            <<","<<pre<<","<<dem<<","<<pre_load<<","<<dem_load<<","<<r.miss<<","<<pre_used
            <<","<<r.ticks<<","<<leaf_count<<","<<cold_leaf<<","<<walks<<","<<total_unverified<<","<<mode<<","<<earned<<","<<extra<<"\n";
    }
};
void batch(const Trace &t){
    for(int k:{128,512,2048,8192})for(bool late:{false,true}){
        for(int width:{1,4,16,64})for(bool gate:{false,true}){
            Trial(t,k,0,width,gate,true,late).run();
            if(width==64){
                Trial(t,k,1,width,gate,true,late).run();
                Trial(t,k,0,width,gate,false,late).run();
            }
        }
        for(int mode:{1,2})Trial(t,k,0,64,true,true,late,mode).run();
        if(!late)Trial(t,k,0,0,false,true,false).run();
    }
}
int main(int argc,char **argv){
    for(int i=1;i<argc;i++){
        string name=argv[i];
        if(name=="sequential"||name=="random"){
            vector<Range> v;
            mt19937 rng(42);
            for(unsigned j=0;j<131072;j++){
                unsigned a=name=="sequential"?j:rng()%(1u<<21);
                v.push_back({a,a});
            }
            batch(Trace(name,move(v),1<<21));
        }else batch(Trace(name,input("decoded/"+name),name=="Cloud"?1<<23:1<<21));
    }
}
