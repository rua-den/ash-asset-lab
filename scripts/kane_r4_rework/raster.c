/* Triangle-labelled co-registered orthographic render. Depth is actual Blender camera-space z. */
#include <stdint.h>
#include <math.h>
void mask(int w, int h, int n, const float *p, const int32_t *t, const int32_t *labels, float*d, unsigned char*rgb,int shell){
 for(int k=0;k<n;k++){int m=labels[k];if(m<=0)continue;
  const float *a=p+t[3*k]*3,*b=p+t[3*k+1]*3,*c=p+t[3*k+2]*3;
  float mnx=fminf(a[0],fminf(b[0],c[0])), mny=fminf(a[1],fminf(b[1],c[1]));
  float mxx=fmaxf(a[0],fmaxf(b[0],c[0])), mxy=fmaxf(a[1],fmaxf(b[1],c[1]));
  int i0=fmaxf(0,floorf(mnx)),j0=fmaxf(0,floorf(mny)),i1=fminf(w-1,ceilf(mxx)),j1=fminf(h-1,ceilf(mxy));
  float bx=b[0]-a[0],by=b[1]-a[1],cx=c[0]-a[0],cy=c[1]-a[1],det=bx*cy-by*cx;if(fabsf(det)<1e-9f)continue;
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){
    float x=i+.5f-a[0],y=j+.5f-a[1],u=(x*cy-y*cx)/det,v=(bx*y-by*x)/det;
    if(u<0||v<0||u+v>1)continue;
    float z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);int ix=j*w+i;
    if(z<d[ix]){d[ix]=z;rgb[ix]=(unsigned char)m;}
  }
 }
}
