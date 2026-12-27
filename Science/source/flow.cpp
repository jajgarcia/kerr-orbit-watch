// Off-watch synthesis. Build with g++ -std=c++17 -O3 -fopenmp flow.cpp -lpng -o flow
#define main old_render_entry
#include "render.cpp"
#undef main
constexpr int U=1024,V=1536,W=438,H=209,F=18;
float atlas[V+1][U+1];
float sample(float row,float x){
  int y=int(row),i=int(floorf(x));float a=row-y,b=x-i; i&=(U-1);
  return (atlas[y][i]*(1-b)+atlas[y][i+1]*b)*(1-a)+(atlas[y+1][i]*(1-b)+atlas[y+1][i+1]*b)*a;
}
struct Ray{float u,v,speed,L;};
int main(int argc,char**argv){
 if(argc!=3)return 1;
 #pragma omp parallel for
 for(int j=0;j<=V;j++)for(int i=0;i<=U;i++){
   double x=log(1.20)+j*log(35./1.20)/V,t=2*pi*(i%U)/U+9*x;
   double w=x+.034*noise(x,t,5,5)+.007*noise(x,t,20,16)+.002*noise(x,t,40,40);
   double q=1.2*noise(w,t,14,8)+1.4*noise(w,t,45,15)+1.04*noise(w,t,125,29)+.66*noise(w,t,292,45)
           +.49*noise(w,t,650,107)+.84*noise(x,t,7,19)+.85*noise(x,t,20,55)+.8*noise(x,t,70,133);
   // Broad orbiting knots survive filtering on a small watch display.
   double az=2*pi*(i%U)/U;
   double coarse=1.1*noise(x,az+2.4*x,12,14)+.82*noise(x,az+4.1*x,19,25);
   atlas[j][i]=exp(q*.92+coarse-.52);
 }
 RGB lut[8192];for(int i=0;i<8192;i++)lut[i]=tint(i/512.);
 for(int inc:{87,20,35,55,72})for(double a:{.998,0.,.25,.5,.75}){
   auto key=tag(a,inc);
   FILE* f=fopen((string(argv[1])+"/"+key+".bin").c_str(),"rb");assert(f);
   vector<Hit> grid(W*W*16);assert(fread(grid.data(),sizeof(Hit),grid.size(),f)==grid.size());fclose(f);
   vector<Ray> rays(W*H*16);vector<double> base(W*W),vig(W*H);
   #pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){
     int z=y*W+x;double dx=x+.5-219,dy=y+110.5-218;
     vig[z]=ramp((114-fabs(dy))/25)*ramp((1-hypot(dx/210.,dy/120.))/.39)*clamp((208.5-y)/14.,0.,1.);
     if(vig[z]==0)continue;
     for(int j=0;j<16;j++){
       Hit h=grid[((y+110)*4+j/4)*W*4+x*4+j%4];
       if(!h.r||h.r>35)continue;
       double r=h.r,g=h.g;
       Ray &p=rays[z*16+j];
       p={float(h.phi*U/(2*pi)),float(clamp(log(r/1.20)*V/log(35./1.20),0.,V-.001)),float(U*8.0/(2*pi*(r*sqrt(r)+a))),float(1.7*pow(6./r,3)*sq(g*g))};
       double lum=p.L*sample(p.v,p.u);
       base[z]+=lum/(lum+1.4)/16.;
     }
   }
   auto sm=blur(base,W,1.7),md=blur(base,W,6.2),lg=blur(base,W,15);
   vector<unsigned char> rgb(W*H*3*F);
   #pragma omp parallel for schedule(dynamic)
   for(int frame=0;frame<F;frame++){
     float time=1.5f*frame/F;
     // Blend the adjacent periodic copies with complementary raised-cosine windows.
     float weight=.5-.5*cos(pi*time/1.5);
     for(int z=0;z<W*H;z++){
       if(vig[z]==0)continue;
       RGB col{};
       for(int j=0;j<16;j++){
         auto p=rays[z*16+j];if(p.L==0)continue;
         float u=p.u-p.speed*time;
         float v1=sample(p.v,u), v2=sample(p.v,u+1.5*p.speed);
         float a1=sqrtf(v1),a2=sqrtf(v2);
         float lum=p.L*sq((1-weight)*a1+weight*a2);
         auto c=lut[min(8191,int(lum*512+.5))];
         for(int k=0;k<3;k++)col[k]+=c[k]/16;
       }
       double glow=sm[z]*.38+md[z]*.2+lg[z]*.16;
       for(int k=0;k<3;k++){
         double c=col[k]+glow*RGB{1,.64,.33}[k]*(1-.8*col[k]);
         rgb[(frame*W*H+z)*3+k]=round(255*vig[z]*clamp(c,0.,1.));
       }
     }
   }
   string path=string(argv[2])+"/"+key+".rgb";
   f=fopen(path.c_str(),"wb");assert(f);assert(fwrite(rgb.data(),1,rgb.size(),f)==rgb.size());fclose(f);
   puts(key.c_str());fflush(stdout);
 }
}
