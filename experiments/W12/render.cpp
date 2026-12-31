// Orthographic, flat-shaded rasterizer for STEP-derived triangles in measured link poses.
#include <cmath>
#include <algorithm>
using namespace std;
struct Point {double x,y,z;};
extern "C" void paint(int width,int height,unsigned char* rgb,float* depth,int n,const float* faces,
                      const int* body,const unsigned char* color,const double* M) {
    for(int i=0;i<n;i++){
        auto m=M+body[i]*12;
        auto vertex=[&](int j){
            auto p=faces+9*i+j*3;
            auto axis=[&](int k){return m[k]*p[0]+m[k+1]*p[1]+m[k+2]*p[2]+m[k+3];};
            return Point{axis(0),axis(4),axis(8)};
        };
        auto a=vertex(0),b=vertex(1),c=vertex(2);
        int l=max(0,int(ceil(min({a.x,b.x,c.x})))),r=min(width-1,int(floor(max({a.x,b.x,c.x}))));
        int t=max(0,int(ceil(min({a.y,b.y,c.y})))),d=min(height-1,int(floor(max({a.y,b.y,c.y}))));
        if(l>r||t>d)continue;
        double X=b.x-a.x,Y=b.y-a.y,Z=b.z-a.z,U=c.x-a.x,V=c.y-a.y,W=c.z-a.z;
        double nx=Y*W-Z*V,ny=Z*U-X*W,nz=X*V-Y*U;
        if(abs(nz)<1e-8)continue;
        double lamp=(-.42*nx-.69*ny+.59*nz)*copysign(1.,nz)/sqrt(nx*nx+ny*ny+nz*nz);
        double brightness=.55+.52*max(0.,lamp)+.09*abs(nz)/sqrt(nx*nx+ny*ny+nz*nz);
        for(int y=t;y<=d;y++)for(int x=l;x<=r;x++){
            double v=((x-a.x)*V-(y-a.y)*U)/nz,w=((y-a.y)*X-(x-a.x)*Y)/nz;
            if(v<0||w<0||v+w>1)continue;
            int k=y*width+x;
            double z=a.z+v*Z+w*W;
            if(z<=depth[k])continue;
            depth[k]=z;
            for(int j=0;j<3;j++)rgb[3*k+j]=min(255.,color[3*i+j]*brightness);
        }
    }
}
