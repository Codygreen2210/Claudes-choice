// anisotropic Kuwahara (oil-paint) filter + line-integral brush texture. gcc -O3 -march=native -ffast-math -shared -fPIC
#include <math.h>
#include <string.h>
static inline int cl(int v,int a,int b){return v<a?a:v>b?b:v;}
// src: h*w*3 float; ten: h*w*3 (E,F,G smoothed structure tensor); rad: per-pixel radius scale; out: h*w*3
void kuwa(const float*src,const float*ten,const float*rs,float*out,int h,int w,int R,float q,int y0,int y1){
  for(int y=y0;y<y1;y++)for(int x=0;x<w;x++){
    const float*t=ten+3*(y*w+x); float E=t[0],F=t[1],G=t[2],d=sqrtf((E-G)*(E-G)+4*F*F),l1=.5f*(E+G+d),l2=.5f*(E+G-d); float A=(l1+l2)>1e-7f?(l1-l2)/(l1+l2):0; float vx=l1-E,vy=-F; float n=sqrtf(vx*vx+vy*vy); float c,s; if(n>1e-9f){c=vx/n;s=vy/n;}else{c=1;s=0;}
    float r=R*rs[y*w+x]; if(r<1.f){memcpy(out+3*(y*w+x),src+3*(y*w+x),12);continue;}
    float a=r*(1.f+A)/1.f, b=r/(1.f+A); if(a>1.8f*r)a=1.8f*r; float ia=1/(a*a),ib=1/(b*b);
    int mx=(int)ceilf(sqrtf(a*a*c*c+b*b*s*s)),my=(int)ceilf(sqrtf(a*a*s*s+b*b*c*c));
    float m[8][4]={{0}},sq[8]={0};
    int st=(r>6.5f)?2:1;
    for(int j=-my;j<=my;j+=st){int yy=cl(y+j,0,h-1);const float*row=src+3*w*yy; for(int i=-mx;i<=mx;i+=st){
      float u=i*c+j*s,v=-i*s+j*c; float e=u*u*ia+v*v*ib; if(e>1.f)continue; float u2=u/a,v2=v/b;
      int k; if(fabsf(u2)>fabsf(v2)) k=u2>0?(v2>0?0:7):(v2>0?3:4); else k=v2>0?(u2>0?1:2):(u2>0?6:5);
      const float*p=row+3*cl(x+i,0,w-1); float g=1.f-.75f*e; float L=.3f*p[0]+.5f*p[1]+.2f*p[2];
      m[k][0]+=g*p[0];m[k][1]+=g*p[1];m[k][2]+=g*p[2];m[k][3]+=g;sq[k]+=g*L*L; }}
    const float*p=src+3*(y*w+x); float o0=0,o1=0,o2=0,ow=0;
    for(int k=0;k<8;k++){ if(m[k][3]<=0)continue; float iw=1/m[k][3],a0=m[k][0]*iw,a1=m[k][1]*iw,a2=m[k][2]*iw,L=.3f*a0+.5f*a1+.2f*a2,var=fabsf(sq[k]*iw-L*L); float z=1.f/(1.f+powf(var*q,4.f)); o0+=a0*z;o1+=a1*z;o2+=a2*z;ow+=z; }
    float*o=out+3*(y*w+x); if(ow>1e-20f){o[0]=o0/ow;o[1]=o1/ow;o[2]=o2/ow;}else memcpy(o,p,12);
  }}
// smear noise along the stroke direction
void lic(const float*no,const float*ten,float*out,int h,int w,int L,int y0,int y1){
  for(int y=y0;y<y1;y++)for(int x=0;x<w;x++){ float acc=no[y*w+x],W=1; for(int sg=-1;sg<=1;sg+=2){ float fx=x,fy=y,px=0,py=0; for(int k=0;k<L;k++){ int xi=cl((int)(fx+.5f),0,w-1),yi=cl((int)(fy+.5f),0,h-1); const float*t=ten+3*(yi*w+xi); float d=sqrtf((t[0]-t[2])*(t[0]-t[2])+4*t[1]*t[1]),l1=.5f*(t[0]+t[2]+d); float vx=l1-t[0],vy=-t[1],n=sqrtf(vx*vx+vy*vy); if(n<1e-9f){vx=1;vy=0;}else{vx/=n;vy/=n;} if(k==0){vx*=sg;vy*=sg;}else if(vx*px+vy*py<0){vx=-vx;vy=-vy;} px=vx;py=vy; fx+=vx;fy+=vy; xi=cl((int)(fx+.5f),0,w-1);yi=cl((int)(fy+.5f),0,h-1); acc+=no[yi*w+xi];W+=1; }} out[y*w+x]=acc/W; }}
