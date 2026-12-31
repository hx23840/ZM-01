// Link-local triangle BVH for capsule/surface clearance. Units: mm.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct V {
    double x,y,z;
    double operator[](int i) const { return i==0?x:i==1?y:z; }
    V operator-(V b) const{return {x-b.x,y-b.y,z-b.z};}
    V operator+(V b) const{return {x+b.x,y+b.y,z+b.z};}
    V operator*(double a) const{return {a*x,a*y,a*z};}
    double dot(V b) const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b) const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    double sq()const{return dot(*this);}
};
struct Box {
    double a[3]={1e20,1e20,1e20}, b[3]={-1e20,-1e20,-1e20};
    void add(V v){for(int i=0;i<3;i++){a[i]=min(a[i],v[i]);b[i]=max(b[i],v[i]);}}
    bool far(V p,V q,double radius)const{
        for(int i=0;i<3;i++)
            if(min(p[i],q[i])>b[i]+radius || max(p[i],q[i])<a[i]-radius)return true;
        return false;
    }
};
struct Tri {V a,b,c;int id,terminal;};
static double ptSeg(V p,V a,V b){
    V d=b-a;
    return (p-a-d*clamp((p-a).dot(d)/max(1e-20,d.sq()),0.,1.)).sq();
}
static double edge(V a,V b,V c,V d){
    V u=b-a,v=d-c,w=a-c;
    double A=u.sq(), B=u.dot(v), C=v.sq(), D=u.dot(w), E=v.dot(w), det=A*C-B*B;
    if(det>1e-14*A*C){
        double s=(B*E-C*D)/det,t=(A*E-B*D)/det;
        if(s>=0&&s<=1&&t>=0&&t<=1)return (w+u*s-v*t).sq();
    }
    return min({ptSeg(a,c,d),ptSeg(b,c,d),ptSeg(c,a,b),ptSeg(d,a,b)});
}
static double dist(V p,V q,Tri t){
    V a=t.a,b=t.b,c=t.c,n=(b-a).cross(c-a);
    double h=n.dot(p-a), k=n.dot(q-a), d=1e30;
    auto inside=[&](V v){
        return n.dot((b-a).cross(v-a))>=-1e-12&&n.dot((c-b).cross(v-b))>=-1e-12
            &&n.dot((a-c).cross(v-c))>=-1e-12;
    };
    if(n.sq()>1e-18){
        if(h*k<0 && inside(p+(q-p)*(h/(h-k))))return 0;
        if(inside(p))d=h*h/n.sq();
        if(inside(q))d=min(d,k*k/n.sq());
    }
    return min({d,edge(p,q,a,b),edge(p,q,b,c),edge(p,q,c,a)});
}
struct Node {Box box;int l,r,first,last;};
struct Tree {
    vector<Tri> t;
    vector<Node> nodes;
    int build(int i,int j){
        int idx=nodes.size(); nodes.emplace_back();
        Box b;
        for(int k=i;k<j;k++){b.add(t[k].a);b.add(t[k].b);b.add(t[k].c);}
        int l=-1,r=-1;
        if(j-i>6){
            int m=(i+j)/2,axis=0;
            for(int k=1;k<3;k++)if(b.b[k]-b.a[k]>b.b[axis]-b.a[axis])axis=k;
            nth_element(t.begin()+i,t.begin()+m,t.begin()+j,[axis](const Tri&x,const Tri&y){
                return x.a[axis]+x.b[axis]+x.c[axis]<y.a[axis]+y.b[axis]+y.c[axis];});
            l=build(i,m);r=build(m,j);
        }
        nodes[idx]={b,l,r,i,j};return idx;
    }
    void scan(int i,V p,V q,double start,double end,double& best,int& id)const{
        auto& a=nodes[i];
        if(a.box.far(p,q,best))return;
        if(a.l>=0){scan(a.l,p,q,start,end,best,id);scan(a.r,p,q,start,end,best,id);return;}
        for(int j=a.first;j<a.last;j++){
            const auto& x=t[j];
            V u=p,v=q;
            if(x.terminal && start+end>0){
                double len=sqrt((q-p).sq());
                if(len<=start+end)continue;
                u=p+(q-p)*(start/len);v=q+(p-q)*(end/len);
            }
            double d=dist(u,v,x);
            if(d<best*best){best=sqrt(d);id=x.id;}
        }
    }
};
extern "C" Tree* create(int count,const V* faces,const int* ids,const int* ends){
    Tree* tree=new Tree;
    for(int i=0;i<count;i++)tree->t.push_back({faces[3*i],faces[3*i+1],faces[3*i+2],ids[i],ends[i]});
    tree->build(0,count);return tree;
}
extern "C" void release(Tree*t){delete t;}
extern "C" void query(Tree*t,int count,const V* lines,const double* ends,double* best,int* ids){
    for(int i=0;i<count;i++)t->scan(0,lines[i*2],lines[i*2+1],ends[i*2],ends[i*2+1],best[i],ids[i]);
}
