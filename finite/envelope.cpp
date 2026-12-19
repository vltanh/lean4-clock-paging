#define ENVELOPE
#include "ratio.cpp"
void run(int steps,int maxperiod){
 U n=states.n;
 // The zero-small-cost subgraph is acyclic after removing idle hits.
 vector<U> ord;vector<char> seen(n);
 vector<U> cut{0};
 for(U i=0;i<edges.n;i++)if(edges[i]>>31)seen[edges[i]&MASK]=1;
 for(U u=1;u<n;u++)if(seen[u])cut.push_back(u);
 cout<<"cut "<<cut.size()<<endl;
 fill(seen.begin(),seen.end(),0);
 auto visit=[&](auto &&self,U u)->void{
   if(seen[u]==2)return;
   assert(!seen[u]);seen[u]=1;
   for(U j=start[u];j<start[u+1];j++)if(!(edges[j]>>31))self(self,edges[j]&MASK);
   seen[u]=2;ord.push_back(u);
 };
 for(U u=n;u-->0;)visit(visit,u);
 vector<int> v(n),z(n);
 vector<vector<int>> hist(maxperiod,vector<int>(cut.size()));
 cout<<"budgets ";
 for(int k=0;k<=steps;++k){
    for(U u:ord){
        int best=0;
        for(U j=start[u];j<start[u+1];j++){
            U e=edges[j],w=e&MASK;
            if(e>>31 && k==0)continue;
            int a=(e>>31?v[w]:z[w])+int(e>>30&1);
            if(a>best)best=a;
        }
        z[u]=best;
    }
    cout<<z[0]-k<<" "<<flush;
    // Require equality up to translation on every post-miss state.
    for(int p=1;p<=min(maxperiod,k);p++){
        auto& a=hist[(k-p)%maxperiod];int g=z[0]-a[0];bool good=true;
        for(U i=0;i<cut.size();i++)if(z[cut[i]]!=a[i]+g){good=false;break;}
        if(good){cout<<"\nrec "<<m<<" "<<M<<" threshold "<<k-p<<" period "<<p<<" increment "<<g<<"\n";return;}
    }
    for(U i=0;i<cut.size();i++)hist[k%maxperiod][i]=z[cut[i]];
    v.swap(z);
 }
 cout<<"\n";
}
int main(int argc,char**argv){
 parameters(argc,argv);
 int steps=argc>3?stoi(argv[3]):100;
 int window=argc>4?stoi(argv[4]):16;
 if(steps<0 || steps>1000000 || window<=0 || window>steps+16)
    throw invalid_argument("Bad step count or period window");
 build();run(steps,window);
}
