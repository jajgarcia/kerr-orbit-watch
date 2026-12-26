// Observer at infinity. G=M=c=1. Geodesic potentials as in Gralla & Lupsasca (2020).
// Integrate backwards in Mino time in u=1/r and an auxiliary Cartesian unit vector.
// The vector follows polar motion plus the -lambda/sin^2(theta) part of dphi/dtau.
// Splitting off frame dragging avoids coordinate singularities on the spin axis.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cassert>
#include <vector>
#include <string>
#include <cstdlib>
namespace kerr {
constexpr double pi=3.141592653589793;
double sq(double x){return x*x;}
double isco(double a){
    double z=1+std::cbrt(1-a*a)*(std::cbrt(1+a)+std::cbrt(1-a));
    double z2=std::sqrt(3*a*a+z*z);
    return 3+z2-std::sqrt((3-z)*(3+z+2*z2));
}
struct Hit{float r,phi,g,order;};
struct State{
    double u,x,y,z,du,dx,dy,dz,drag;
    State add(double h,const State& k)const{
        return {u+h*k.u,x+h*k.x,y+h*k.y,z+h*k.z,du+h*k.du,dx+h*k.dx,dy+h*k.dy,dz+h*k.dz,drag+h*k.drag};
    }
};
struct Disk{
    const double a,si,ci,inner,outer,uh;
    Disk(double spin,double deg,double rmax=400):a(spin),si(sin(deg*pi/180)),ci(cos(deg*pi/180)),inner(isco(a)),outer(rmax),uh(1/(1+sqrt(1-a*a))){}
    Hit trace(double alpha,double beta,double resolution=0.055)const{
        const double a2=a*a,L=-alpha*si, Q=beta*beta+(alpha*alpha-a2)*ci*ci;
        const double K=L*L+Q,B=Q+sq(L-a);
        const double h=resolution/sqrt(12+alpha*alpha+beta*beta);
        const auto deriv=[&](const State& t){
            const double u=t.u, p=-K-2*a2*t.z*t.z;
            return State{t.du,t.dx,t.dy,t.dz,
                u*(a2-K+u*(3*B-2*a2*Q*u)), p*t.x,p*t.y,(p+a2)*t.z,
                -a*u*(2-a*L*u)/std::max(1e-10,1-u*(2-a2*u))};
        };
        State v{0,si,0,ci,1,-beta*ci,alpha,beta*si,0};
        int plane=0;
        for(int j=0;j<int(90/resolution);++j){
            const State p=v;
            auto k1=deriv(p),k2=deriv(p.add(h/2,k1)),k3=deriv(p.add(h/2,k2)),k4=deriv(p.add(h,k3));
            v=p.add(h/6,k1).add(h/3,k2).add(h/3,k3).add(h/6,k4);
            if((p.z>0)!=(v.z>0)){
                ++plane;
                // Locate the equatorial event by cubic Hermite interpolation of z and u.
                double f=p.z/(p.z-v.z);
                auto interp=[&](double s,double e,double ds,double de){
                   return s+(e-s)*f*f*(3-2*f)+h*f*(1-f)*((1-f)*ds-f*de);
                };
                for(int m=0;m<2;m++)f-=interp(p.z,v.z,p.dz,v.dz)/(v.z-p.z);
                const double u=interp(p.u,v.u,p.du,v.du);
                if(u>=1/outer && u<=1/inner){
                    const double r=1/u, sr=sqrt(r);
                    const double g=sqrt(1-3*u+2*a*u/sr)/(1+(a-L)*u/sr);
                    const double phi=atan2(interp(p.y,v.y,p.dy,v.dy),interp(p.x,v.x,p.dx,v.dx))
                                  +interp(p.drag,v.drag,k1.drag,k4.drag);
                    return {float(r),float(phi),float(g),float(plane)};
                }
            }
            if(v.u>=uh)return {0,0,0,-1}; // capture
            if(v.u<=0)return {0,0,0,0};   // returned to infinity
        }
        return {0,0,0,-2};
    }
};
std::string tag(double a,int inc){ return std::string("a")+std::to_string(lround(1000*a))+"_i"+std::to_string(inc); }
double scale(int inc){return 10.4;}
}
