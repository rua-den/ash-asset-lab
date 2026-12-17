/* Repaint original 2K UV islands from registered owner reference, never from an AI face. */
#include <stdint.h>
#include <math.h>
#include <string.h>
static int clamp(int a,int l,int h){return a<l?l:(a>h?h:a);}
void raster(int N,int W,int H,const float *uv,const float*pos,const float *fw,const float*sw,const int *idx,uint8_t*dst,uint8_t *mask,const uint8_t*ref1,const uint8_t*ref2,int rw,int rh,float strength){
 for(int t=0;t<N;t++){int A=idx[3*t],B=idx[3*t+1],C=idx[3*t+2];float ax=uv[A*2]*W-.5f,ay=uv[A*2+1]*H-.5f,bx=uv[B*2]*W-.5f,by=uv[B*2+1]*H-.5f,cx=uv[C*2]*W-.5f,cy=uv[C*2+1]*H-.5f;
 float dx1=bx-ax,dy1=by-ay,dx2=cx-ax,dy2=cy-ay,den=dx1*dy2-dx2*dy1;if(fabsf(den)<1e-6)continue;
 int l=clamp(floorf(fminf(ax,fminf(bx,cx))),0,W-1),r=clamp(ceilf(fmaxf(ax,fmaxf(bx,cx))),0,W-1),u=clamp(floorf(fminf(ay,fminf(by,cy))),0,H-1),b=clamp(ceilf(fmaxf(ay,fmaxf(by,cy))),0,H-1);
 for(int y=u;y<=b;y++)for(int x=l;x<=r;x++){float dx=x-ax,dy=y-ay;float b1=(dx*dy2-dy*dx2)/den,b2=(dx1*dy-dy1*dx)/den,b0=1-b1-b2;if(b0<-.0001||b1<-.0001||b2<-.0001)continue;
 int k=y*W+x;if(mask[k])continue;float p[3];for(int j=0;j<3;j++)p[j]=b0*pos[3*A+j]+b1*pos[3*B+j]+b2*pos[3*C+j];
 float wf=strength*(b0*fw[A]+b1*fw[B]+b2*fw[C]),ws=strength*(b0*sw[A]+b1*sw[B]+b2*sw[C]);if(wf+ws<.001f)continue;mask[k]=1;
 float fxx=(.5f+(p[0]-.001f)/.322f)*rw-.5f,fyy=(.5f-(p[2]-1.6984f)/.322f)*rh-.5f,sxx=(.5f+(p[1]+.015f)/.322f)*rw-.5f,syy=(.5f-(p[2]-1.690f)/.322f)*rh-.5f;
 int fx=clamp(fxx,0,rw-2),fy=clamp(fyy,0,rh-2),sx=clamp(sxx,0,rw-2),sy=clamp(syy,0,rh-2);float dxp=fminf(1.f,fmaxf(0.f,fxx-fx)),dyp=fminf(1.f,fmaxf(0.f,fyy-fy)),dqx=fminf(1.f,fmaxf(0.f,sxx-sx)),dqy=fminf(1.f,fmaxf(0.f,syy-sy));
 for(int j=0;j<3;j++){float f=(1-dyp)*((1-dxp)*ref1[(fy*rw+fx)*3+j]+dxp*ref1[(fy*rw+fx+1)*3+j])+dyp*((1-dxp)*ref1[((fy+1)*rw+fx)*3+j]+dxp*ref1[((fy+1)*rw+fx+1)*3+j]);float s=(1-dqy)*((1-dqx)*ref2[(sy*rw+sx)*3+j]+dqx*ref2[(sy*rw+sx+1)*3+j])+dqy*((1-dqx)*ref2[((sy+1)*rw+sx)*3+j]+dqx*ref2[((sy+1)*rw+sx+1)*3+j]);dst[3*k+j]=clamp(lroundf((1-ws)*((1-wf)*dst[3*k+j]+wf*f)+ws*s),0,255);}
 }}
}
