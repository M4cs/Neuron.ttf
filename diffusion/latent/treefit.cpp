// Offline estimator for the discrete spatial decoder. All examples are
// training patches. The output contains class counts and structure only.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <memory>
#include <queue>
#include <vector>

#ifndef ALPHABET
#define ALPHABET 2048
#endif
constexpr int V=16, F=12, K=ALPHABET, P=16;
using byte=std::uint8_t;
struct Datum { std::uint16_t code; byte feature[F]; byte target[P]; };
static_assert(sizeof(Datum)==30);
struct Hist {
    int n=0;
    int y[P][V]{};
    void add(const Datum& d) {
        ++n;
        for(int i=0;i<P;i++) ++y[i][d.target[i]];
    }
};
int fcount=12, maxdepth=8, minCount=36;
struct Node {
    Datum *a=nullptr,*b=nullptr;
    Hist count;
    int depth, id=-1;
    int best=-1;
    double gain=0;
    void train(){
        // Codes outside the support of a fitted sampler keep the base projection.
        if(a==b) return;
        auto votes=std::make_unique<Hist[]>(F*V);
        bool done=(b-a<2*minCount||depth>=maxdepth);
        for(Datum *p=a;p<b;++p){
            count.add(*p);
            if(done) continue;
            for(int j=0;j<fcount;j++){
                const int v=p->feature[j];
                if(v<V) votes[j*V+v].add(*p);
            }
        }
        assert(count.n>0);
        if(done) return;
        // Total reduction in summed Brier loss over the 16 target cells.
        // A small mode-gain term prioritizes useful discrete decisions.
        for(int j=0;j<fcount*V;++j){
            Hist& h=votes[j];
            if(h.n<minCount||count.n-h.n<minCount) continue;
            double g=0;
            const double rho=double(h.n)/count.n;
            const double correction=double(count.n)/(double(h.n)*(count.n-h.n));
            int delta=0;
            for(int p=0;p<P;p++){
                int m=0,u=0,v=0;
                for(int c=0;c<V;c++){
                    int t=count.y[p][c],s=h.y[p][c];
                    double diff=s-rho*t;
                    g+=diff*diff;
                    m=std::max(m,t); u=std::max(u,s); v=std::max(v,t-s);
                }
                delta+=u+v-m;
            }
            g=g*correction+0.5*delta;
            if(g>gain+1e-7){ best=j;gain=g; }
        }
    }
    void write(std::ostream& out)const{
        for(int p=0;p<P;p++)for(int c=0;c<V;c++)
            if(count.y[p][c]>0) out<<' '<<p*V+c<<' '<<count.y[p][c];
        out<<'\n';
    }
};
struct ByGain {
    bool operator()(const Node *x, const Node *y) const{
        if(x->gain!=y->gain) return x->gain<y->gain;
        return x->id>y->id;
    }
};
int main(int argc,char** argv){
    if(argc!=7){std::cerr<<"treefit training.bin tree.txt leaves depth min_support features\n";return 1;}
    const int leaves=std::stoi(argv[3]); maxdepth=std::stoi(argv[4]);
    minCount=std::stoi(argv[5]); fcount=std::stoi(argv[6]);
    assert(fcount>=1&&fcount<=F&&maxdepth>=1&&minCount>=1&&leaves>K&&leaves<64000);
    std::ifstream file(argv[1],std::ios::binary|std::ios::ate);
    assert(file.good());
    std::size_t size=file.tellg();
    assert(size%sizeof(Datum)==0);
    std::vector<Datum> examples(size/sizeof(Datum));
    file.seekg(0);file.read(reinterpret_cast<char*>(examples.data()),size);
    assert(file.good());
    std::vector<Datum> ordered(examples.size());
    std::vector<int> cursor(K+1,0);
    for(auto& p: examples){assert(p.code<K);++cursor[p.code+1];}
    for(int i=0;i<K;i++)cursor[i+1]+=cursor[i];
    auto write=cursor;
    for(auto& p: examples) ordered[write[p.code]++]=p;
    examples.clear(); examples.shrink_to_fit();
    std::vector<Node> pool(2*leaves);
    std::priority_queue<Node*,std::vector<Node*>,ByGain> queue;
    std::ofstream out(argv[2]);
    assert(out.good());
    for(int k=0;k<K;++k){
        Node& n=pool[k];
        n.a=ordered.data()+cursor[k];n.b=ordered.data()+cursor[k+1];n.depth=0;n.id=k;n.train();
        if(n.best!=-1)queue.push(&n);
        out<<k; n.write(out);
    }
    int index=K, sizeNow=K;
    while(sizeNow<leaves&&!queue.empty()){
        auto& n=*queue.top();queue.pop();
        if(n.gain<1) break;
        int attr=n.best/V,color=n.best%V;
        Datum* mid=std::partition(n.a,n.b,[=](const Datum& p){return p.feature[attr]!=color;});
        Node& a=pool[index++];Node& b=pool[index++];
        a.a=n.a;a.b=mid;a.id=n.id;a.depth=n.depth+1;
        b.a=mid;b.b=n.b;b.id=sizeNow++;b.depth=n.depth+1;
        a.train();b.train();
        if(a.best!=-1)queue.push(&a);
        if(b.best!=-1)queue.push(&b);
        out<<n.depth<<' '<<n.id<<' '<<b.id<<' '<<attr<<' '<<color<<' '<<n.gain<<'\n';
        a.write(out);b.write(out);
        if(sizeNow%2000==0) std::cout<<sizeNow<<" leaves, marginal gain "<<n.gain<<std::endl;
    }
    std::cout<<"Nodes "<<index<<", terminal leaves "<<sizeNow<<std::endl;
}
