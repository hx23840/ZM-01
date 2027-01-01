// W12 segment-triangle BVH plus signed separation of oriented box envelopes.
#include "../../experiments/W12/distance.cpp"
struct Cuboid {V p,axis[3],h;};
static double gap(const Cuboid &a,const Cuboid &b){
 double g=-1e99;
 auto check=[&](V n){
  double q=n.sq();if(q<1e-20)return;
  double s=fabs((a.p-b.p).dot(n));
  for(int k=0;k<3;k++)s-=a.h[k]*fabs(a.axis[k].dot(n))+b.h[k]*fabs(b.axis[k].dot(n));
  g=max(g,s/sqrt(q));
 };
 for(auto u:a.axis)check(u);
 for(auto u:b.axis)check(u);
 for(auto u:a.axis)for(auto v:b.axis)check(u.cross(v));
 return g;
}
extern "C" void clearance(int n,int m,int k,const Cuboid* scene,const int *pairs,double *out){
 for(int i=0;i<n;i++)for(int j=0;j<k;j++)out[i*k+j]=gap(scene[m*i+pairs[2*j]],scene[m*i+pairs[2*j+1]]);
}
