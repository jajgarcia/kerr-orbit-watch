#include "kerr.hpp"
using namespace kerr;
int main(int argc,char** argv){
    if(argc!=3){fprintf(stderr,"usage: trace cache_directory supersample\n");return 1;}
    const int factor=atoi(argv[2]), n=438*factor;
    // Without a disk, a Schwarzschild ray should escape iff impact > sqrt(27).
    Disk vacuum(0,60,0.001);
    for(double t=0;t<2*pi;t+=.122){
        for(double b:{5.1960,5.1963})
            assert(vacuum.trace(b*cos(t),b*sin(t)).order==(b<sqrt(27.)?-1:0));
    }
    assert(abs(isco(0)-6)<1e-9 && abs(isco(.998)-1.236970655175)<1e-9);
    for(int inc:{87,20,35,55,72})for(double a:{0.,.25,.5,.75,.998}){
        Disk d(a,inc);
        std::vector<Hit> grid(n*n);
        double tilt=-6*pi/180, ct=cos(tilt),st=sin(tilt),s=scale(inc);
        int hits=0,higher=0,unresolved=0,ncheck=0,agree=0;
        double error=0;
        #pragma omp parallel for schedule(dynamic,4) reduction(+:hits,higher,unresolved,ncheck,agree,error)
        for(int y=0;y<n;++y)for(int x=0;x<n;++x){
            const double dx=(x+.5)/factor-219,dy=(y+.5)/factor-218;
            if(fabs(dy)>122||dx*dx+dy*dy>217*217)continue;
            const double alpha=(ct*dx+st*dy)/s,beta=(st*dx-ct*dy)/s;
            Hit p=d.trace(alpha,beta);
            grid[y*n+x]=p;
            if(p.r){
                ++hits;higher+=(p.order>1);
                assert(std::isfinite(p.g) && p.g>0 && p.g<2 && p.r>=d.inner-1e-5 && p.r<=400.001);
            }
            unresolved+=(p.order==-2);
            if(x%13==1 && y%13==3){
                ++ncheck;
                Hit q=d.trace(alpha,beta,.0275);
                if(q.order==p.order){
                    ++agree;
                    if(p.r>0)error+=std::abs(double(q.g)-p.g);
                }
            }
        }
        printf("%s  rISCO %.7f   hits %d   higher-order %d   unresolved %d   order stable %d/%d   mean abs delta g %.4g\n",
            tag(a,inc).c_str(),d.inner,hits,higher,unresolved,agree,ncheck,error/agree);fflush(stdout);
        assert(agree>ncheck*.999 && error/agree<.0001 && unresolved==0);
        auto f=fopen((std::string(argv[1])+"/"+tag(a,inc)+".bin").c_str(),"wb");assert(f);
        if(fwrite(grid.data(),sizeof(Hit),grid.size(),f)!=grid.size())return 2;fclose(f);
    }
}
