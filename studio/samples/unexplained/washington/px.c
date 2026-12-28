// 4K drawing core: z-buffer triangles, deferred light with shadow maps, the chalk pass, a radar scope. float, -O3 -ffast-math
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
typedef unsigned char u8;
// S: nv x 4 (sx, sy, 1/z, cam z). T: nt x 3. iz (W*H) cleared by caller to 0, id to -1
void raster(int W,int H,const float*S,const int*T,int nt,int t0,float near,float*iz,int*id){
  for(int t=0;t<nt;t++){ const float*a=S+4*T[3*t],*b=S+4*T[3*t+1],*c=S+4*T[3*t+2]; if(a[3]<near||b[3]<near||c[3]<near) continue;
    float A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(A)<1e-7f) continue; float ia=1/A;
    float mx=fminf(a[0],fminf(b[0],c[0])),Mx=fmaxf(a[0],fmaxf(b[0],c[0])),my=fminf(a[1],fminf(b[1],c[1])),My=fmaxf(a[1],fmaxf(b[1],c[1]));
    int x0=(int)ceilf(fmaxf(mx,0)),x1=(int)floorf(fminf(Mx,W-1)),y0=(int)ceilf(fmaxf(my,0)),y1=(int)floorf(fminf(My,H-1)); if(x1<x0||y1<y0) continue;
    float dw1x=-(c[1]-a[1])*ia*-1,dw2x; // w1 = weight of b, w2 = weight of c
    dw1x=(c[1]-a[1])*ia; dw2x=-(b[1]-a[1])*ia;
    for(int y=y0;y<=y1;y++){ float px=x0-a[0],py=y-a[1]; float w1=(px*(c[1]-a[1])-py*(c[0]-a[0]))*ia,w2=(py*(b[0]-a[0])-px*(b[1]-a[1]))*ia; float*z=iz+(size_t)y*W+x0; int*q=id+(size_t)y*W+x0;
      for(int x=x0;x<=x1;x++,z++,q++,w1+=dw1x,w2+=dw2x){ if(w1<-1e-5f||w2<-1e-5f||w1+w2>1.00001f) continue; float v=a[2]+w1*(b[2]-a[2])+w2*(c[2]-a[2]); if(v>*z){*z=v;*q=t0+t;} } } } }
// deferred shading. X world pos (nv*3) N normals (nv*3) M per tri material; mats: nm x 8 (albedo rgb, emis rgb, spec, rim). lights nl x 16: pos3, rgb3, rad, dir3, cosin, cosout, smidx, wrap, 0,0. SM shadow maps sn*n*n with matrices 4x4 (world->sx,sy,1/z)
void shade(int W,int H,const float*S,const float*X,const float*N,const int*T,const int*M,const float*mats,const float*iz,const int*id,const float*eye,const float*lights,int nl,const float*SM,const float*SMm,int sn,const float*amb,float*out,u8*nrm){
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t p=(size_t)y*W+x; int t=id[p]; float*o=out+3*p; if(t<0){ nrm[3*p]=nrm[3*p+1]=nrm[3*p+2]=128; continue; }
    int i0=T[3*t],i1=T[3*t+1],i2=T[3*t+2]; const float*a=S+4*i0,*b=S+4*i1,*c=S+4*i2; float ia=1/((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])),px=x-a[0],py=y-a[1],w1=(px*(c[1]-a[1])-py*(c[0]-a[0]))*ia,w2=(py*(b[0]-a[0])-px*(b[1]-a[1]))*ia,w0=1-w1-w2;
    float z=1/iz[p]; w0*=a[2]*z; w1*=b[2]*z; w2*=c[2]*z; float P[3],n[3]; for(int k=0;k<3;k++){ P[k]=w0*X[3*i0+k]+w1*X[3*i1+k]+w2*X[3*i2+k]; n[k]=w0*N[3*i0+k]+w1*N[3*i1+k]+w2*N[3*i2+k]; }
    float l=1/sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]+1e-12f); n[0]*=l;n[1]*=l;n[2]*=l; float v[3]={eye[0]-P[0],eye[1]-P[1],eye[2]-P[2]}; l=1/sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]+1e-12f); v[0]*=l;v[1]*=l;v[2]*=l; float nv=n[0]*v[0]+n[1]*v[1]+n[2]*v[2]; if(nv<0){n[0]=-n[0];n[1]=-n[1];n[2]=-n[2];nv=-nv;}
    const float*m=mats+8*M[t]; float hemi=.6f+.4f*n[2],r=m[3]+m[0]*amb[0]*hemi,g=m[4]+m[1]*amb[1]*hemi,bl=m[5]+m[2]*amb[2]*hemi;
    for(int j=0;j<nl;j++){ const float*L=lights+16*j; float d[3]={L[0]-P[0],L[1]-P[1],L[2]-P[2]},d2=d[0]*d[0]+d[1]*d[1]+d[2]*d[2],q=1/sqrtf(d2+1e-9f); d[0]*=q;d[1]*=q;d[2]*=q; float wr=L[13],nl_=(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]+wr)/(1+wr); if(nl_<=0) continue; float at=1/(d2+L[6]*L[6]);
      if(L[10]>-1){ float cs=-(d[0]*L[7]+d[1]*L[8]+d[2]*L[9]); at*=CL((cs-L[11])/(L[10]-L[11]+1e-6f),0,1); if(at<=0) continue; }
      float est=nl_*at*fmaxf(L[3],fmaxf(L[4],L[5]))*(fmaxf(m[0],fmaxf(m[1],m[2]))+m[6]*.2f); if(est<.0012f) continue; int s=(int)L[12]; if(s>=0){ const float*Q=SMm+16*s; float X4[4]={P[0]+n[0]*.012f,P[1]+n[1]*.012f,P[2]+n[2]*.012f,1},h[4]; for(int k=0;k<4;k++) h[k]=Q[4*k]*X4[0]+Q[4*k+1]*X4[1]+Q[4*k+2]*X4[2]+Q[4*k+3]; if(h[3]>.02f){ float sx=h[0]/h[3],sy=h[1]/h[3],si=1/h[3]; float lit=0; int c0=0; static const float J5[5][2]={{0,0},{-1.3f,-.5f},{.5f,-1.3f},{1.3f,.5f},{-.5f,1.3f}}; for(int q5=0;q5<5;q5++){ int ux=(int)(sx+J5[q5][0]+.5f),uy=(int)(sy+J5[q5][1]+.5f); c0++; if(ux<0||uy<0||ux>=sn||uy>=sn){lit+=1;continue;} lit+= si>=SM[(size_t)s*sn*sn+(size_t)uy*sn+ux]*.994f-1e-4f; } at*=lit/c0; } }
      float sp=0; if(m[6]>0){ float hx=d[0]+v[0],hy=d[1]+v[1],hz=d[2]+v[2],hl=1/sqrtf(hx*hx+hy*hy+hz*hz+1e-9f),nh=(n[0]*hx+n[1]*hy+n[2]*hz)*hl; nh=nh<0?0:nh; nh*=nh;nh*=nh;nh*=nh;nh*=nh;nh*=nh; sp=m[6]*nh; }
      r+=(m[0]*nl_+sp)*L[3]*at; g+=(m[1]*nl_+sp)*L[4]*at; bl+=(m[2]*nl_+sp)*L[5]*at; }
    if(m[7]>0){ float f=1-nv; f=f*f*f*m[7]; r+=f*amb[0]*6; g+=f*amb[1]*6; bl+=f*amb[2]*6; }
    o[0]=r;o[1]=g;o[2]=bl; nrm[3*p]=(u8)(n[0]*127+128); nrm[3*p+1]=(u8)(n[1]*127+128); nrm[3*p+2]=(u8)(n[2]*127+128); } }
// pencil lines where depth, surface direction or object changes
void edges(int W,int H,const float*iz,const int*id,const int*OB,const u8*nrm,int r,float kd,float kn,u8*E){
  memset(E,0,(size_t)W*H);
  for(int y=r;y<H-r;y++) for(int x=r;x<W-r;x++){ size_t p=(size_t)y*W+x; float c=iz[p],l=iz[p-r],R=iz[p+r],u=iz[p-r*W],d=iz[p+r*W],m=fmaxf(c,fmaxf(fmaxf(l,R),fmaxf(u,d))); if(m<=0) continue; float e=(fabsf(l+R-2*c)+fabsf(u+d-2*c))/m; e=CL((e-kd)*6,0,1); int o=id[p]<0?-1:OB[id[p]],o1=id[p+r]<0?-1:OB[id[p+r]],o2=id[p+r*W]<0?-1:OB[id[p+r*W]]; if(o!=o1||o!=o2) e=fmaxf(e,.8f);
    const u8*a=nrm+3*(p-r),*b=nrm+3*(p+r),*g=nrm+3*(p-(size_t)r*W),*h=nrm+3*(p+(size_t)r*W); float q=0; for(int k=0;k<3;k++){ float s=a[k]-(float)b[k],t=g[k]-(float)h[k]; q+=s*s+t*t; } q=sqrtf(q)/127; q=CL((q-kn)*.9f,0,.85f); E[p]=(u8)(255*fmaxf(e,q)); } }
static inline float rnd(float x){return x;}
// the chalk pass. L: H x W x 3 linear light, E lines 0..255, th: tn x tn rank texture 0..255, pap: tn x tn paper tone 0..255 (128=1), wob: gh x gw x 2 pixel offsets on a 16 px grid, bm: border mask u8
void chalk(int W,int H,const float*L,const u8*E,const u8*th,const u8*pap,int tn,const float*wob,int gw,const u8*bm,float expo,float sat,float grit,u8*out){
  static float lut[4096]; static float le=-1; if(le!=expo){ for(int i=0;i<4096;i++){ float m=i/4095.f*2; lut[i]=powf(1-expf(-m*expo),.62f); } le=expo; }
  for(int y=0;y<H;y++){ int gy=y>>4; float fy=(y&15)/16.f; const float*w0=wob+(size_t)gy*gw*2,*w1=w0+gw*2; const u8*T=th+(size_t)(y%tn)*tn,*Q=pap+(size_t)(y%tn)*tn; u8*o=out+(size_t)y*W*3; const u8*B=bm+(size_t)y*W;
    for(int x=0;x<W;x++,o+=3){ int gx=x>>4; float fx=(x&15)/16.f; const float*a=w0+2*gx,*b=w1+2*gx; float dx=(a[0]*(1-fx)+a[2]*fx)*(1-fy)+(b[0]*(1-fx)+b[2]*fx)*fy,dy=(a[1]*(1-fx)+a[3]*fx)*(1-fy)+(b[1]*(1-fx)+b[3]*fx)*fy;
      float sx=CL(x+dx,0,W-1.001f),sy=CL(y+dy,0,H-1.001f); int ix=(int)sx,iy=(int)sy; float ax=sx-ix,ay=sy-iy; size_t p=(size_t)iy*W+ix; int nx=ix<W-1,ny=iy<H-1; const float*l0=L+3*p,*l1=l0+3*nx,*l2=l0+(size_t)3*W*ny,*l3=l2+3*nx; if(l0[0]+l0[1]+l0[2]+l1[0]+l1[1]+l1[2]+l2[0]+l2[1]+l2[2]+l3[0]+l3[1]+l3[2]<=1e-5f&&!(E[p]|E[p+nx]|E[p+(size_t)W*ny]|E[p+(size_t)W*ny+nx])){ float g=(Q[x%tn]-128)/128.f*.30f+1; o[0]=(u8)(31*g); o[1]=(u8)(25*g); o[2]=(u8)(23*g); continue; } float c[3]; for(int k=0;k<3;k++) c[k]=(l0[k]*(1-ax)+l1[k]*ax)*(1-ay)+(l2[k]*(1-ax)+l3[k]*ax)*ay;
      float e=((E[p]*(1-ax)+E[p+nx]*ax)*(1-ay)+(E[p+(size_t)W*ny]*(1-ax)+E[p+(size_t)W*ny+nx]*ax)*ay)/255;
      float m=fmaxf(c[0],fmaxf(c[1],c[2])),v=lut[(int)(CL(m*.5f,0,1)*4095)]; float t=T[x%tn]/255.f,g=(Q[x%tn]-128)/128.f; float pb=31*(1+g*.30f),pg=25*(1+g*.30f),pr=23*(1+g*.30f);
      float s=CL((v*1.32f-t*grit-.03f)*2.6f,0,1)*(.34f+.62f*v); float hi=CL((v-.62f)*2.4f-t*.3f,0,1); s=CL(s+hi*.4f,0,1); float im=1/fmaxf(m,1e-4f); float k=.72f+.28f*CL(v,0,1);
      float cb=(CL(c[2]*im*sat+1-sat,0,1))*246*k,cg=(CL(c[1]*im*sat+1-sat,0,1))*242*k,cr=(CL(c[0]*im*sat+1-sat,0,1))*238*k;
      float B0=pb+(cb-pb)*s,G0=pg+(cg-pg)*s,R0=pr+(cr-pr)*s; float ln=CL((e*1.5f-t*.55f)*1.7f,0,1),la=ln*CL(1-v*1.35f,0,1)*.62f,ld=ln*CL(v*1.8f-.55f,0,1)*.85f;
      B0+=(196-B0)*la;G0+=(184-G0)*la;R0+=(172-R0)*la; B0+=(24-B0)*ld;G0+=(20-G0)*ld;R0+=(20-R0)*ld; float bb=B[x]/255.f;
      o[0]=(u8)CL(pb+(B0-pb)*bb,0,255); o[1]=(u8)CL(pg+(G0-pg)*bb,0,255); o[2]=(u8)CL(pr+(R0-pr)*bb,0,255); } } }
// add coloured glows (chalky): n x 8: x,y,r,b,g,rr,v,core
void glows(int W,int H,u8*o,const u8*th,int tn,const float*G,int n){
  for(int j=0;j<n;j++){ const float*g=G+8*j; float R=g[2]*4.2f; int x0=CL((int)(g[0]-R),0,W),x1=CL((int)(g[0]+R),0,W),y0=CL((int)(g[1]-R),0,H),y1=CL((int)(g[1]+R),0,H); float ir=1/(g[2]*g[2]);
    for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++){ float dx=x-g[0],dy=y-g[1],d=(dx*dx+dy*dy)*ir; if(d>17) continue; float t=th[(size_t)(y%tn)*tn+x%tn]/255.f; float a=g[6]*(expf(-d*.42f)*.55f+expf(-d*3.2f)*.6f); float tx=CL(.45f+a*1.5f-t*.55f,.10f,1.15f); a=CL(a*tx,0,.97f); float c=CL((g[7]-sqrtf(d))*5,0,1)*CL(g[6]*1.4f,0,1); u8*p=o+3*((size_t)y*W+x); for(int k=0;k<3;k++){ float q=p[k]; q+=(255-q)*a*g[3+k]; q+=((200+55*g[3+k])-q)*c*(.75f+.25f*(1-t)); p[k]=(u8)CL(q,0,255); } } } }
// radar scope. pol: H*W*2 (radius 0..1.x, angle 0..1) as float; blips n x 6: r, ang, size_r, size_a, strength, 0 ; clutter: cn x cn polar map u8
void scope(int W,int H,const float*pol,float sweep,const float*bl,int n,const u8*clu,int cn,const u8*th,int tn,float tau,float gain,float*out){
  static float dl[1024]; for(int i=0;i<1024;i++) dl[i]=expf(-i/1024.f/tau);
  for(size_t p=0;p<(size_t)W*H;p++){ float r=pol[2*p],a=pol[2*p+1]; float*o=out+3*p; if(r>1.0f){ o[0]=o[1]=o[2]=0; continue; } float ag=sweep-a; ag-=floorf(ag); float g=dl[(int)(ag*1023)]; float c=clu[(size_t)((int)(CL(r,0,.9999f)*cn))*cn+(int)(a*(cn-1))]/255.f; float s=c*g; float q=0; for(int j=0;j<n;j++){ const float*b=bl+6*j; float da=a-b[1]; da-=roundf(da); float u=(r-b[0])/b[2],w=da*r/b[3],e=u*u+w*w; if(e<9) q+=b[4]*expf(-e*1.2f)*g; }
    float fr=g*g; fr*=fr; float line=ag<.0016f?.55f*(1-r*.3f):0; float base=.020f+.016f*g; float v=(s*.55f+q)*gain; // fresh paint is violet white, the afterglow goes yellow green
    float R=.62f,G=.95f,B=.42f; R+=(.80f-R)*fr; G+=(.84f-G)*fr; B+=(1.05f-B)*fr; o[0]=(v+line+base)*R; o[1]=(v+line+base)*G; o[2]=(v+line+base)*B; } }

// where does each marked pixel look on the flat glass: radius and angle (others get 9). ey: eye, R: 3x3 camera rows
void disc(int W,int H,const int*id,const int*mt,int want,const float*ey,const float*R,float f,float h,float r,float*pol){
  for(int y=0;y<H;y++) for(int x=0;x<W;x++){ size_t p=(size_t)y*W+x; if(id[p]<0||mt[id[p]]!=want){ pol[2*p]=9; pol[2*p+1]=0; continue; } float dx=(x-W*.5f)/f,dy=(H*.5f-y)/f,D[3]; for(int i=0;i<3;i++) D[i]=R[i]*dx+R[3+i]*dy+R[6+i]; float k=(h-ey[2])/D[2],X=(ey[0]+k*D[0])/r,Y=(ey[1]+k*D[1])/r,a=atan2f(X,Y)/6.2831853f; pol[2*p]=sqrtf(X*X+Y*Y); pol[2*p+1]=a-floorf(a); } }
