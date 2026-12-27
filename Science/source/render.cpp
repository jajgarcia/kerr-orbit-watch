// Convert traced intersections to a false-color, contrast-compressed dial illustration.
// Not an image-plane integration of the RELXILL spectrum.
#include "kerr.hpp"
#include <png.h>
#include <array>
#include <cstdint>
using namespace kerr;
using namespace std;
double ramp(double x){x=clamp(x,0.,1.); return x*x*(3-2*x);}
double mix(double x,double y,double f){return x+(y-x)*f;}
double lattice(int i,int j){
    uint32_t n=uint32_t(i)*0x9e3779b1u+uint32_t(j)*0x85ebca6bu;
    n^=n>>15;n*=0x2c1b3c6du;n^=n>>12;n*=0x297a2d39u;n^=n>>15;
    return double(n)/2147483648.-1.;
}
double noise(double logRadius,double phi,double scale,int cycles){
    double x=logRadius*scale,y=phi*cycles/(2*pi);
    int i=floor(x),j=floor(y);
    double u=ramp(x-i),v=ramp(y-j);
    j=(j%cycles+cycles)%cycles;
    int k=(j+1)%cycles;
    return mix(mix(lattice(i,j),lattice(i+1,j),u),mix(lattice(i,k),lattice(i+1,k),u),v);
}
double illuminate(const Hit &h){
    if(h.r==0)return 0;
    const double r=h.r,g=h.g,x=log(r),theta=h.phi+9*x;
    const double warp=x+.034*noise(x,theta,5,5)+.007*noise(x,theta,20,16)+.002*noise(x,theta,40,40);
    const double lanes=1.2*noise(warp,theta,14,8)+1.4*noise(warp,theta,45,15)
                      +1.04*noise(warp,theta,125,29)+.66*noise(warp,theta,292,45)
                      +.49*noise(warp,theta,650,107)+.84*noise(x,theta,7,19)+.85*noise(x,theta,20,55)+.80*noise(x,theta,70,133);
    // r^-3 rest-frame emissivity, g^4 bolometric transport, same mapping for both spins.
    return pow(6.0/r,3)*sq(g*g)*exp(lanes-.38);
}
using RGB=array<double,3>;
RGB tint(double f){
    const double t=pow(max(f,0.),.59);
    return {1-exp(-1.59*t),1-exp(-.65*pow(t,1.18)),1-exp(-.27*pow(t,1.04))};
}
void save(const string& p,const vector<unsigned char>& img,int n){
    png_image s{};s.version=PNG_IMAGE_VERSION;s.width=n;s.height=n;s.format=PNG_FORMAT_RGB;
    if(!png_image_write_to_file(&s,p.c_str(),0,img.data(),0,nullptr)){fprintf(stderr,"%s\n",s.message);exit(2);}
}
vector<double> blur(const vector<double>&pix,int n,double sigma){
    vector<double> a=pix,b(n*n);
    int radius=int(3*sigma+1);
    vector<double>w(radius*2+1);double total=0;
    for(int i=-radius;i<=radius;++i){total+=w[i+radius]=exp(-.5*sq(i/sigma));}
    for(auto &v:w)v/=total;
    for(int i=0;i<2;++i){
      #pragma omp parallel for
      for(int y=0;y<n;y++)for(int x=0;x<n;x++){
        double f=0;for(int k=max(-x,-radius);k<=min(n-1-x,radius);k++)f+=a[y*n+x+k]*w[radius+k];
        b[x*n+y]=f;
      }
      a.swap(b);
    }
    return a;
}
int main(int argc,char**argv){
    if(argc<4){fprintf(stderr,"usage: render cache_directory supersample output_dir [display_scale]\n");return 1;}
    const int factor=atoi(argv[2]),N=438*factor,scale=argc>4?atoi(argv[4]):1,n=438*scale,k=factor/scale;assert(factor%scale==0);
    for(int inc:{87,20,35,55,72})for(double a:{0.,.25,.5,.75,.998}){
        auto name=tag(a,inc);
        FILE*f=fopen((string(argv[1])+"/"+name+".bin").c_str(),"rb");assert(f);
        vector<Hit> grid(N*N);
        auto count=fread(grid.data(),sizeof(Hit),grid.size(),f);assert(count==grid.size());fclose(f);
        vector<RGB> colors(n*n);vector<double>energy(n*n);
        #pragma omp parallel for schedule(dynamic,4)
        for(int y=0;y<n;y++)for(int x=0;x<n;x++){
            int idx=y*n+x;
            for(int j=0;j<k;j++)for(int i=0;i<k;i++){
                auto h=grid[(y*k+j)*N+x*k+i];
                if(!h.r)continue;
                double l=illuminate(h)*1.7;
                RGB c=tint(l);
                for(int ch=0;ch<3;ch++)colors[idx][ch]+=c[ch]/(k*k);
                energy[idx]+=l/(l+1.4)/(k*k);
            }
        }
        vector<double> sm=blur(energy,n,1.7*scale),md=blur(energy,n,6.2*scale),lg=blur(energy,n,15.*scale);
        vector<unsigned char> result(n*n*3);
        for(int y=0;y<n;y++)for(int x=0;x<n;x++){
            double dx=(x+.5)/scale-219,dy=(y+.5)/scale-218;
            double vign=ramp((114-fabs(dy))/25)*ramp((1-hypot(dx/210.0,dy/120.0))/.39);
            int ind=y*n+x;
            double glare=sm[ind]*.38+md[ind]*.20+lg[ind]*.16;
            for(int ch=0;ch<3;ch++){
                double c=colors[ind][ch]+glare*RGB{1,.64,.33}[ch]*(1-.8*colors[ind][ch]);
                result[ind*3+ch]=lround(255*vign*clamp(c,0.,1.));
            }
        }
        save(string(argv[3])+"/disk_"+name+".png",result,n);
    }
    return 0;
}
