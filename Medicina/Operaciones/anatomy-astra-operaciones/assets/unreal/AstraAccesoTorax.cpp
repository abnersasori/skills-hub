#include "AstraAccesoTorax.h"
#include "AstraParedVascular.h"
#include "AstraInstantePiel.h"
#include "AstraVolumen.h"
#include "Serialization/MemoryReader.h"
#include "Misc/FileHelper.h"
#include "AstraDibujo.h"
#if __has_include("AstraInjerto.h")
#include "AstraInjerto.h"
#endif

namespace AstraAccesoTorax
{
namespace Pared
{
using V=FVector;
using M=FAstraPiel;
constexpr double Tau=6.2831853071795864769;
constexpr uint32 Menta=0x8FE5D7, Ocre=0xFFD18E, Marfil=0xF3DEC0, Acero=0xBCDCEC;
static double S(double a,double b,double t) { return FMath::SmoothStep(a,b,t); }
static double L(double a,double b,double t) { return a+(b-a)*t; }
static double Cuad(double x) { return x*x; }
static double Bulto(double x) { return 1./Cuad(1.+x*x); }
static double Sat(double x) { return FMath::Clamp(x,0.,1.); }
static double Curva(double p,double a,double b,double q,double t)
{
    // Cúbica monótona por intervalos. Evita dientes en la escotadura esternal.
    const double d=b-a;
    const double m=(a-p)*d<=0.?0.:2.*d*(a-p)/(b-p);
    const double n=(q-b)*d<=0.?0.:2.*d*(q-b)/(q-a);
    return a+t*(m+t*(3.*d-2.*m-n+t*(m+n-2.*d)));
}
template<typename T>
static double Dato(double i,int n,const T& f)
{
    const double x=FMath::Clamp(i,0.,double(n-1));
    const int k=FMath::Min(int(x),n-2);
    return Curva(f(FMath::Max(0,k-1)),f(k),f(k+1),f(FMath::Min(n-1,k+2)),x-k);
}

// Secciones en cm de Fuente_antes_sangre. El atlas completo no se carga de nuevo.
// Piel 2247, Y anterior a Z 27..61 para |X| = 0,1,2,3,4,6,8,10,12,14,16,18.
// 481/506/617, X lateral y caras medial posterior/anterior a Z 38.5..54, paso .5.
// 893, centros XY por sección de Z 57.2 a 39.2, paso -.5. Comprobación en verificar.py.
static constexpr double PielAtlas[35][12] = {
    {11.49,11.52,11.61,11.66,11.54,11,10.02,8.69,6.5,3.88,-6,-0.99},
    {11.55,11.62,11.75,11.83,11.75,11.25,10.31,9.09,7.08,4.43,-6,-1},
    {11.58,11.67,11.85,11.92,11.88,11.49,10.58,9.38,7.66,4.92,-6,-0.92},
    {11.61,11.71,11.87,11.96,11.97,11.68,10.85,9.72,8.11,5.35,-6,-0.71},
    {11.6,11.7,11.83,11.93,11.97,11.79,11.1,10.07,8.55,5.75,-3.71,-0.45},
    {11.6,11.67,11.78,11.89,11.93,11.86,11.29,10.39,8.94,6.08,-3.07,-0.15},
    {11.6,11.7,11.82,11.91,11.99,11.93,11.42,10.59,9.14,6.25,-2.57,0.13},
    {11.67,11.78,11.91,12.01,12.08,11.99,11.51,10.69,9.28,6.29,-2.02,0.38},
    {11.72,11.83,11.99,12.1,12.11,11.97,11.54,10.73,9.32,6.29,-1.53,0.61},
    {11.64,11.74,11.92,12.06,12.09,11.9,11.54,10.73,9.22,6.23,-1.13,0.82},
    {11.43,11.53,11.7,11.89,11.96,11.82,11.44,10.71,9.09,6.17,0.16,1.03},
    {11.22,11.3,11.47,11.67,11.82,11.77,11.42,10.72,9.15,6.13,0.85,1.15},
    {11.21,11.3,11.54,11.79,11.99,12.04,11.79,11.22,9.72,6.43,1.46,1.26},
    {11.21,11.47,11.88,12.17,12.33,12.37,12.22,11.75,10.38,7.14,1.87,1.36},
    {11.22,11.55,12.06,12.36,12.51,12.51,12.31,11.81,10.7,7.96,2.26,1.47},
    {11.25,11.56,12.01,12.33,12.45,12.45,12.14,11.79,10.68,8.41,2.79,1.57},
    {11.2,11.51,11.94,12.22,12.35,12.28,11.89,11.37,10.36,8.37,3.49,1.76},
    {11.01,11.36,11.76,12.04,12.17,12.01,11.58,10.95,9.96,8.03,3.94,2.05},
    {10.71,11.11,11.53,11.77,11.86,11.71,11.27,10.58,9.51,7.67,4.37,2.4},
    {10.25,10.63,11.11,11.33,11.43,11.32,10.93,10.19,9.04,7.31,4.69,2.72},
    {9.71,10.08,10.57,10.85,10.95,10.92,10.55,9.76,8.56,6.95,4.85,2.99},
    {9.22,9.64,10.11,10.39,10.47,10.49,10.13,9.29,8.07,6.52,4.73,3.17},
    {8.99,9.34,9.72,9.91,9.97,9.96,9.62,8.71,7.57,5.97,4.38,3.25},
    {8.67,8.93,9.2,9.38,9.43,9.37,8.94,8.09,6.97,5.43,4.06,3.11},
    {8.07,8.29,8.57,8.73,8.78,8.67,8.19,7.4,6.29,4.94,3.76,2.9},
    {7.37,7.58,7.84,8,8.04,7.92,7.41,6.6,5.51,4.5,3.51,2.7},
    {6.59,6.8,7.07,7.24,7.3,7.09,6.5,5.69,4.74,3.89,3.22,2.43},
    {5.7,5.93,6.26,6.49,6.49,6.19,5.53,4.71,3.93,3.18,2.68,1.97},
    {4.69,4.94,5.33,5.59,5.58,5.26,4.47,3.53,2.73,1.97,1.85,1.29},
    {3.79,4.01,4.37,4.63,4.65,3.97,2.83,1.85,0.85,0.53,0.5,-0.29},
    {3.15,3.28,3.55,3.81,3.79,2.92,1.47,0.37,-0.56,-1.13,-1.62,-6},
    {2.84,2.87,3.05,3.16,2.94,1.89,0.41,-0.76,-1.89,-3.94,-6,-6},
    {2.73,2.73,2.73,2.67,2.28,1.06,-0.52,-1.83,-3.74,-6,-6,-6},
    {2.76,2.73,2.58,2.29,1.82,0.4,-1.48,-3.37,-6,-6,-6,-6},
    {2.9,2.85,2.57,2.11,1.5,-0.28,-2.85,-6,-6,-6,-6,-6},
};
static constexpr double EsternonAtlas[32][3] = {
    {0.409,10.428,10.749},
    {0.66,10.226,10.906},
    {0.9,10.092,10.937},
    {1.004,9.966,11.1},
    {1.647,9.705,11.278},
    {1.903,9.621,11.292},
    {2.118,9.468,11.196},
    {2.195,9.355,10.978},
    {2.248,9.236,10.87},
    {2.296,9.044,10.727},
    {2.28,8.855,10.535},
    {2.17,8.665,10.273},
    {2.133,8.466,10.06},
    {2.108,8.248,9.971},
    {2.044,8.096,9.869},
    {1.944,7.944,9.723},
    {1.963,7.789,9.525},
    {1.967,7.608,9.322},
    {1.889,7.424,9.252},
    {1.804,7.257,9.154},
    {1.653,7.098,8.733},
    {1.692,6.939,8.417},
    {1.765,6.756,8.19},
    {1.584,6.587,8.105},
    {1.331,6.933,8.028},
    {2.127,5.443,7.852},
    {2.62,4.309,7.375},
    {2.719,3.701,6.979},
    {2.543,3.388,6.538},
    {2.483,3.376,6.186},
    {2.306,3.45,5.793},
    {1.699,3.652,4.648},
};
static constexpr double ArteriaAtlas[37][2] = {
    {4.016,0.212},
    {3.864,0.377},
    {3.665,0.621},
    {3.47,0.932},
    {3.281,1.267},
    {3.112,1.602},
    {2.959,1.941},
    {2.818,2.3},
    {2.68,2.679},
    {2.539,3.086},
    {2.39,3.558},
    {2.233,4.069},
    {2.077,4.616},
    {1.931,5.163},
    {1.806,5.68},
    {1.722,6.135},
    {1.663,6.523},
    {1.646,6.834},
    {1.653,7.09},
    {1.667,7.298},
    {1.686,7.481},
    {1.7,7.652},
    {1.705,7.809},
    {1.703,7.965},
    {1.699,8.121},
    {1.694,8.277},
    {1.689,8.433},
    {1.685,8.602},
    {1.681,8.777},
    {1.676,8.954},
    {1.665,9.13},
    {1.642,9.303},
    {1.595,9.46},
    {1.537,9.607},
    {1.476,9.735},
    {1.413,9.85},
    {1.375,9.931},
};


struct FBorde
{
    double Ancho, Fondo, Frente;
};
static FBorde Esternon(double z)
{
    auto v=[&](int c){return Dato((z-38.5)*2.,32,[&](int k){return EsternonAtlas[k][c];});};
    const double punta=S(38.37,38.57,z)*(1.-S(54.02,54.22,z));
    const double posterior=v(1),anterior=v(2),y=.5*(posterior+anterior);
    return {v(0)*FMath::Sqrt(punta),L(y,posterior,punta),L(y,anterior,punta)};
}
static double Cutis(double x,double z)
{
    x=FMath::Abs(x);
    const double k=x<4.?x:4.+(x-4.)*.5;
    const double y=Dato(z-27.,35,[&](int j){
        return Dato(k,12,[&](int i){return PielAtlas[j][i];});
    });
    // Las reconstrucciones de superficie y hueso tienen distinta resolución.
    // Reservar el plano superficial en el punto de máxima prominencia del esternón.
    if(x>=3.5||z<38.37||z>54.22)return y;
    const double capa=Esternon(z).Frente+.37;
    return y+FMath::Max(0.,capa-y)*(1.-S(1.0,3.5,x))*S(38.37,39.1,z)*(1.-S(53.8,54.22,z));
}
static V Mamaria(double z)
{
    auto v=[&](int c){return Dato((57.2-z)*2.,37,[&](int i){return ArteriaAtlas[i][c];});};
    return V(v(0),v(1),z);
}

// Colores lineales para los dos caminos de FAstraDibujo, con alfa 255 (tejido neutro).
static FColor C(uint32 rgb) { return AstraColor(rgb).ToFColor(false); }
static uint8 Byte(double i) { return uint8(FMath::Clamp(i+.5,0.,255.)); }
static FColor Luz(FColor c,double f) { return FColor(Byte(c.R*f),Byte(c.G*f),Byte(c.B*f),255); }
static FColor Mez(FColor a,FColor b,double t)
{
    t=Sat(t);
    return FColor(Byte(L(a.R,b.R,t)),Byte(L(a.G,b.G,t)),Byte(L(a.B,b.B,t)),255);
}
struct FPunto
{
    V P;
    FColor T;
};

// Todos los paños derivan sus normales de la geometría ya deformada. La trama se
// evalúa en las coordenadas de reposo para que no se deslice en la inspiración.
template<typename T>
static void Pano(M& g,int nx,int ny,int signo,const T& f,bool anillo=false)
{
    const int base=g.V.Num(),paso=nx+(anillo?0:1);
    const int n=paso*(ny+1);
    g.V.AddUninitialized(n);g.N.AddUninitialized(n);g.C.AddUninitialized(n);
    for(int j=0;j<=ny;j++)for(int i=0;i<paso;i++){
        const int a=base+j*paso+i;
        const FPunto p=f(double(i)/nx,double(j)/ny);
        g.V[a]=p.P;g.C[a]=p.T;
    }
    for(int j=0;j<=ny;j++)for(int i=0;i<paso;i++){
        const int a=base+j*paso+i;
        const int b=i+1<paso?a+1:anillo?a+1-paso:a;
        const int prev=i?a-1:anillo?a+paso-1:a;
        const V u=g.V[b]-g.V[prev],v=g.V[j<ny?a+paso:a]-g.V[j>0?a-paso:a];
        V normal=(u^v)*double(signo);
        if(!normal.Normalize())normal=V(0.,1.,0.);
        g.N[a]=normal;
        if(i==nx||j==ny)continue;
        if(signo>0){g.Cara(a,b,b+paso);g.Cara(a,b+paso,a+paso);}
        else{g.Cara(a,b+paso,b);g.Cara(a,a+paso,b+paso);}
    }
}

static double Redondear(double a,double q)
{
    return FMath::Sign(a)*FMath::Pow(FMath::Abs(a),q);
}
// Perfil ovalado o rectangular redondeado de sección variable. El marco viaja por
// transporte paralelo, incluso en tramos verticales del vaso o del separador.
struct FTramo
{
    V P;
    double Ancho,Espesor;
    FColor Color;
};
template<typename T>
static void Perfil(M& g,int np,int na,const V& ancho,double potencia,bool metal,const T& f)
{
    V ejeX=ancho,ejeY=V::ZeroVector;
    FTramo tramo{};
    double anterior=-1.;
    const int base=g.V.Num();
    Pano(g,na,np,1,[&](double a,double t)->FPunto{
        if(t!=anterior){
            anterior=t;
            tramo=f(t);
            const V dir=(f(FMath::Min(1.,t+.5/np)).P-f(FMath::Max(0.,t-.5/np)).P).GetSafeNormal();
            ejeX-=dir*(dir|ejeX);
            if(!ejeX.Normalize())dir.FindBestAxisVectors(ejeX,ejeY);
            ejeY=dir^ejeX;
        }
        const double co=FMath::Cos(Tau*a),si=FMath::Sin(Tau*a);
        const double x=potencia==1.?co:Redondear(co,potencia),y=potencia==1.?si:Redondear(si,potencia);
        double reflejo=1.;
        if(metal)reflejo=.60+.43*FMath::Abs(si)+.47*Bulto((a-.21)*21.)+.30*Bulto((a-.78)*29.);
        return {tramo.P+ejeX*(x*tramo.Ancho)+ejeY*(y*tramo.Espesor),Luz(tramo.Color,reflejo)};
    },true);
    // Tapas con normales propias, sin promediar el borde con el frente.
    for(int k=0;k<2;k++){
        const int a=base+np*na*k,b=g.V.Num();
        const V n=(g.V[a]-g.V[a+(k?-na:na)]).GetSafeNormal();
        for(int i=0;i<na;i++){
            const V p=g.V[a+i];const FColor c=g.C[a+i];
            g.Vertice(p,n,c);
        }
        for(int i=1;i+1<na;i++){
            if(k)g.Cara(b,b+i,b+i+1);
            else g.Cara(b,b+i+1,b+i);
        }
    }
}
static void Barra(M& g,V a,V b,V eje,double ancho,double esp,uint32 color)
{
    const FColor c=C(color);
    Perfil(g,5,20,eje,.31,true,[&](double t){return FTramo{a+(b-a)*t,ancho,esp,c};});
}

struct FEstado
{
    double U,T,Partes,Brecha,Aire,Cicatriz,Marca,Campo;
    int Fase;
    FEstado(int fase,double u,double segundos)
    {
        Fase=fase;U=u;T=segundos;
        Partes=fase==1?AstraInstantePiel::Separar(u):(fase==2||fase==6||fase==7)?1.:fase==4?1.-S(.66,.95,u):0.;
        Brecha=fase==2?S(.07,.88,u):fase==7?1.:fase==4?1.-S(.273,.491,u):0.;
        Marca=fase==1?S(.131,.166,u)*(1.-S(.307,.339,u)):0.;
        Campo=fase==1?S(.00,.18,u):(fase==2||fase==6||fase==7)?1.:fase==4?1.-S(.86,1.,u):0.;
        Cicatriz=fase==4?S(.95,.98,u):fase==5?1.:0.;
        Aire=fase==3?0.:(.5-.5*FMath::Cos(Tau*segundos/4.8))*(1.-Brecha)*.107;
    }
    bool Transparente()const {return Fase==6&&U>=.58&&U<.90;}
    double Barrido()const {return Fase==1?AstraInstantePiel::Fraccion(U):S(.321,.569,U);}
    double Division()const {return Fase==6?S(.318,.36,U):Fase==2?1.-S(.0,.06,Brecha):0.;}
    double SacoAbierto()const {return Fase==7?S(.164,.408,U):Fase==4?1.:0.;}
    double MuestraSierra()const {return S(.04,.18,U)*(1.-S(.70,.86,U));}
    double Movimiento(double z)const {return Aire*S(28.,39.,z)*(1.-S(47.,57.,z));}
    double Hueco(int lado,double z)const
    {
        const double extremo=.51+.49*S(38.3,42.2,z)*(1.-S(49.,54.3,z));
        return Brecha*(lado>0?6.50:4.10)*extremo*S(36.2,38.48,z)*(1.-S(54.05,55.40,z));
    }
    double Suelo(double z)const {return S(36.2,40.8,z)*(1.-S(50.9,55.4,z));}
    double Borde(int lado,double z)const
    {
        const double local=Fase==1?AstraInstantePiel::Avance(U,z)*(.054+.009*FMath::Cos(z*9.+lado))*(1.-Partes):0.;
        return local+Hueco(lado,z)+Partes*(2.75+.35*Brecha)*Suelo(z);
    }
    double Ypiel(double x,double z)const
    {
        return Cutis(x,z)+Movimiento(z)+Partes*Suelo(z)*(.57+.35*Brecha)*Bulto(x*.37);
    }
    double X(int lado,double x,double z)const
    {
        return lado*(x+Hueco(lado,z)*(1.-S(2.8,15.7,x)));
    }
    V Hueso(int lado,double x,double y,double z)const
    {
        return V(X(lado,x,z),y+Movimiento(z),z);
    }
};


// Acabado de las superficies externas del campo. Una etiqueta de material
// afecta sólo a su propia pieza 3D. Las otras lecciones conservan el mismo atlas.
static FColor AcabadoQ(FColor c,uint8 clase,const FEstado& s){
    if(s.Fase==2||s.Fase==6)c.A=clase;
    return c;
}
static void HerramientaQ(M& g,int inicio,const FEstado& s){
    if(s.Fase!=2&&s.Fase!=6)return;
    for(int i=inicio;i<g.C.Num();i++)g.C[i].A=193;
}
// Textura de la piel en coordenadas anatómicas y sombra de contacto bajo el campo.
// El paño estéril tiene un dobladillo y una trama propios, no es un rectángulo 2D.
static double AnchoPiel(double z)
{
    return 15.1+1.65*S(30.,43.,z)+1.22*S(45.,52.,z)-10.9*S(54.8,60.8,z);
}
static double Ventana(const FEstado& s,int lado,double z)
{
    const double centro=S(34.7,38.2,z)*(1.-S(54.,57.65,z));
    return centro*(6.72+s.Hueco(lado,z)*.91)+(1.-s.Campo)*19.;
}
static V PielLocal(const FEstado& s,int lado,double x,double z)
{
    const double borde=s.Borde(lado,z);
    return V(lado*(borde+x*(1.-borde/AnchoPiel(z))),s.Ypiel(x,z),z);
}
static void Superficie(M& g,const FEstado& s,int lado)
{
    const FColor piel=C(0xD29C7D),leve=C(0xC38972),campo=C(0x28676B);
    const FColor tejido=C(0xB77562),grasa=C(0xD9AD68),fascia=C(0xCBA08A);
    // Una superficie en reposo por columna. El segundo lado tiene su propio
    // grano y su propio campo de desplazamiento al abrir la pared.
    Pano(g,s.Fase==1?108:87,s.Fase==1?234:182,-lado,[&](double u,double v)->FPunto{
        const double z=26.+38.*v,x=AnchoPiel(z)*u;
        const V p=PielLocal(s,lado,x,z);
        const double a=FMath::Abs(p.X),i=Ventana(s,lado,z)-a;
        const double sombra=.31*Bulto(i*3.6)*s.Campo;
        const double grano=.024*FMath::Sin(22.*x+14.2*z+lado)+.017*FMath::Cos(x*13.9-17.*z);
        const double tono=.34+.13*FMath::Sin(z*1.57+lado*x*.93)+.15*FMath::Cos(x*4.61-z*1.98);
        const double borde=.17*s.Partes*s.Suelo(z)*Bulto(x*1.6);
        const double oclusion=.105*Bulto(x*1.7)*S(38.,41.,z)*(1.-S(51.,55.,z));
        const double canal=.15*Bulto((z-53.95+Cuad(x*.13))/.52)*(1.-S(3.,10.,x));
        const double herida=s.Fase==1?AstraInstantePiel::Avance(s.U,z)*Bulto(x*8.1):0.;
        const double filo=s.Fase==1?AstraInstantePiel::Sombra(s.U)*
            Bulto((z-AstraInstantePiel::Altura(s.U)+p.X*.365-.105)/(.22+.052*a))*Bulto((p.X+1.44)/2.7):0.;
        const double l=1.+grano-sombra-borde-oclusion-canal-.23*S(12.,17.,x)-.37*filo;
        return {p,AcabadoQ(Luz(Mez(Mez(piel,leve,tono),C(0x9A443B),.54*herida),l),194,s)};
    });
    if(s.Partes>.0001){
        // Borde redondeado con transición de piel, tejido subcutáneo y fascia.
        Pano(g,19,147,lado,[&](double u,double v)->FPunto{
            const double z=36.25+19.1*v,m=s.Suelo(z),h=s.Partes*m;
            const double lobulo=FMath::Cos(z*9.21+u*6.13+lado)*FMath::Sin(10.*u-3.72*z);
            const double pliegue=FMath::Sin(11.4*z+.7*lado+4.9*u)*.026-.092*lobulo*Bulto((u-.42)*3.2);
            const double x=s.Borde(lado,z)+h*(.036*u-.36*u*u+.075*FMath::Sin(4.8*u)+pliegue*u);
            // El fondo continúa detrás de la fascia aun cuando está empezando
            // a separarse la piel. El relieve de la grasa se fija al tejido.
            const double y=s.Ypiel(0.,z)-S(0.,.14,h)*(.10+2.31*u-.11*FMath::Cos(Tau*u))+.012;
            const FColor fibra=Mez(grasa,fascia,S(.48,.74,u));
            const FColor col=Mez(Mez(piel,fibra,S(.09,.23,u)),tejido,S(.78,1.,u));
            return {V(lado*x,y,z),AcabadoQ(Luz(col,1.-.43*u+.22*lobulo-.12*Bulto((u-.13)*23.)),195,s)};
        });
        // Plano profundo común detrás de los cartílagos. Termina justo en el
        // borde óseo, de modo que nunca cubre la ventana central de la escena.
        Pano(g,32,121,-lado,[&](double u,double v)->FPunto{
            const double z=36.2+19.2*v;
            const FBorde b=Esternon(z);
            const double x=L(s.Transparente()?b.Ancho*.98:0.,4.8,u);
            const double veteado=FMath::Cos(7.29*x-7.23*z)+.77*FMath::Sin(13.42*z+5.1*x);
            const double seno=Bulto((x-b.Ancho-.07)*2.69);
            const double plano=S(b.Ancho-.28,b.Ancho+.67,x);
            const double y=FMath::Min(Cutis(0.,z)-.62,b.Frente-.44+.30*plano)
                           +.033*veteado-.096*seno-.14*u;
            const double i=.90+.059*veteado-.28*seno-.18*S(2.3,3.06,x);
            const double penumbra=.51*s.Partes*Bulto((x-2.645)*1.47)*s.Suelo(z);
            return {s.Hueso(lado,x,y,z),AcabadoQ(Luz(Mez(fascia,tejido,.18+.60*plano),i*(1.-penumbra)),196,s)};
        });
    }
    if(s.Campo>.001){
        Pano(g,51,129,-lado,[&](double u,double v)->FPunto{
            const double z=26.+38.*v, x0=Ventana(s,lado,z),d=u*20.,x=x0+d;
            const double b=s.Borde(lado,z),ancho=AnchoPiel(z);
            const double local=FMath::Clamp((x-b)/(1.-b/ancho),0.,ancho);
            const double base=s.Ypiel(local,z);
            const double costura=Bulto((d-.42)*3.3);
            const double ondula=.14*FMath::Sin(d*2.1+.6*z+lado)*FMath::Cos(.24*z+.88*d)
                                +.12*FMath::Sin(3.43*d-.71*z)*S(1.,3.,d);
            const double y=base+.37+costura*.16+ondula-.30*FMath::Max(0.,x-ancho)
                           +.29*S(ancho-2.4,ancho,x);
            const double hilo=1.+.038*FMath::Sin(41.*z+11.7*d)+.053*FMath::Cos(28.*d);
            return {V(x*lado,y,z),AcabadoQ(Luz(campo,hilo+costura*.23-.22*S(6.,13.,d)),199,s)};
        });
    }
}

// Relieve de la cicatriz tras el cierre, independiente del acceso.
static void LineaMedia(M& g,const FEstado& s)
{
    const bool cicatriz=s.Fase>=4;
    const double intensidad=cicatriz?s.Cicatriz:.0;
    if(intensidad<=.0001)return;
    const double maduro=s.Fase==5?S(.02,.94,s.U):0.;
    const FColor base=C(0xD19B79),marca=cicatriz?Mez(C(0xAB544B),C(0xE8B599),maduro):C(0x9F574D);
    const double ancho=cicatriz?L(.134,.065,maduro):.106;
    const double alto=cicatriz?L(.078,.015,maduro):-.018;
    Pano(g,12,154,-1,[&](double u,double v)->FPunto{
        const double z=38.25+16.17*v,a=2.*u-1.,r=1.-a*a;
        const double fin=S(0.,.06,v)*(1.-S(.94,1.,v));
        const double x=(.022*FMath::Sin(1.71*z)+.017*FMath::Cos(4.26*z)+a*ancho*fin*(1.+.13*FMath::Sin(9.31*z)));
        const double y=s.Ypiel(x,z)+.040+r*alto*fin;
        const double m=S(.0,.83,r)*intensidad*(cicatriz?1.:S(-.03,.02,s.Barrido()-(1.-v)));
        return {V(x,y,z),Luz(Mez(base,marca,m),.96+.02*FMath::Cos(13.82*z))};
    });
}
static void ReferenciaMedia(FAstraDibujo& e,const FEstado& s)
{
    const double nivel=s.Fase==0?S(.08,.47,s.U):s.Fase==1?1.-S(.296,.335,s.U):.0;
    if(nivel<.02)return;
    for(int i=0;i<19;i++){
        const double z=38.86+i*.80;
        const V a(0.,s.Ypiel(0.,z)+.045,z),b(0.,s.Ypiel(0.,z+.36)+.045,z+.36);
        const double trazo=s.Fase==1?1.-S(-.15,.25,z-AstraInstantePiel::Altura(s.U)):1.;
        if(trazo>.025)e.Tubo({a,b},.043*nivel*trazo,0xF8DFAC,7);
    }
}

static void MedioEsternon(M& g,const FEstado& s,int lado)
{
    const FColor cortical=C(0xE5CBA2),articular=C(0xBCB8A6),interior=C(0xD2AA7F);
    // Perfil independiente de la cara de sección. El contorno lateral y las
    // uniones manubrio/cuerpo y cuerpo/xifoides permanecen reconocibles.
    Pano(g,30,130,lado,[&](double u,double v)->FPunto{
        const double z=L(38.385,54.214,v),t=(u-.5)*Tau*.50;
        const FBorde b=Esternon(z);
        const double x=b.Ancho*Redondear(FMath::Max(0.,FMath::Cos(t)),.68);
        const double y=L(b.Fondo,b.Frente,.5+.5*Redondear(FMath::Sin(t),.74));
        const double junta=Bulto((z-50.58-.039*x*x)*12.)+.89*Bulto((z-40.30+.075*x*x)*14.);
        const double d=.99+.04*FMath::Sin(x*8.+z*1.7)+.018*FMath::Cos(18.2*z+4.2*x)-.17*junta-.19*S(.7,1.,x/b.Ancho);
        const double barra=.625+s.Hueco(lado,46.2)-s.Hueco(lado,z);
        const double cubre=S(39.07,39.32,z)*(1.-S(50.14,50.65,z));
        const double sombra=s.Fase==2?.44*cubre*Bulto((x-barra-.14)*1.98):.0;
        FColor color=Luz(Mez(cortical,articular,.7*junta),d*(1.-sombra));
        if(s.Fase==2||s.Fase==6||s.Fase==3)color.A=198;
        return {s.Hueso(lado,x,y-.12*junta*FMath::Sin(t),z),color};
    });
    if(s.Brecha<.00001)return;
    Pano(g,14,130,-lado,[&](double u,double v)->FPunto{
        const double z=L(38.385,54.214,v);
        const FBorde b=Esternon(z);
        const double junta=Bulto((z-50.58)*12.)+.89*Bulto((z-40.30)*14.);
        const double y=L(b.Fondo+.12*junta,b.Frente-.12*junta,u);
        const double capa=S(.05,.17,u)*(1.-S(.83,.95,u));
        const double grano=.16*FMath::Sin(14.21*z+38.6*u)*FMath::Cos(63.8*u-7.44*z);
        // Importante mantener el número de vértices. La lupa de hueso reutiliza la cara.
        const double mancha=.49+.22*FMath::Sin(17.16*z+u*12.7)+.22*FMath::Cos(21.41*z-34.2*u)+.33*grano;
        auto color=Luz(Mez(cortical,Mez(interior,C(0x782325),.35+.54*mancha),capa),.99+grano-.21*junta);
        color.A=capa>.32?231:234;
        return {s.Hueso(lado,.0,y,z),color};
    });
}

// Arcos 1 a 7. La sección cartilaginosa se distingue de la porción ósea.
// Controles de la mitad anterior de 566/569/572/575/578/581/582 y 556..562.
// La imagen contralateral es el reflejo didáctico de los mismos arcos.
static const V Costales[7][7]={
    {{2.08,4.54,52.24},{2.93,4.19,52.49},{3.71,3.60,52.83},{4.94,3.07,53.17},{5.61,2.51,53.57},{6.24,1.48,54.13},{6.73,.18,54.92}},
    {{1.39,7.26,49.94},{2.25,7.20,49.81},{3.14,6.91,49.79},{4.37,6.30,50.03},{5.25,5.70,50.27},{6.49,4.32,50.79},{7.92,1.30,52.21}},
    {{1.42,8.43,47.29},{2.52,8.44,47.08},{3.68,8.16,47.12},{4.87,7.61,47.20},{6.42,6.64,47.55},{8.03,4.80,48.30},{9.67,1.48,50.00}},
    {{1.59,9.40,44.81},{2.51,9.43,44.52},{3.91,9.39,44.12},{5.56,8.93,43.85},{7.46,7.70,44.28},{9.19,5.56,45.13},{10.72,2.42,46.40}},
    {{1.85,9.93,42.83},{3.51,10.30,41.54},{5.66,10.29,40.39},{7.71,9.33,40.09},{9.12,8.01,40.51},{10.68,5.59,41.39},{11.97,2.64,42.69}},
    {{1.54,10.57,40.99},{3.52,10.74,39.09},{5.54,10.68,37.35},{8.76,8.97,36.87},{9.76,8.02,37.09},{11.35,5.63,37.82},{12.54,2.48,38.95}},
    {{.84,10.84,39.72},{3.01,10.79,36.76},{5.57,10.51,34.06},{9.91,7.88,33.48},{10.90,7.03,33.88},{12.15,5.01,34.85},{13.08,2.43,35.70}}
};
static V CurvaV(const V* p,int n,double t)
{
    auto x=[&](int k){return Dato(t*(n-1),n,[&](int j){return p[j][k];});};
    return V(x(0),x(1),x(2));
}
static void Costillas(M& g,const FEstado& s,int lado)
{
    const bool dentro=s.Fase==3;
    const FColor hueso=C(0xD9BF99),cartilago=C(0xBBBCAB),musculo=C(0x9E5748);
    const int n=dentro?41:25;
    for(int j=0;j<7;j++){
        Perfil(g,n,dentro?20:14,V(0.,0.,1.),.76,false,[&](double t)->FTramo{
            const double f=dentro?t:.42*t;
            V p=CurvaV(Costales[j],7,f);
            const double u=S(.478,.529,f);
            const double sombra=1.-.15*Bulto((f-.5)*65.)-.18*(1.-S(0.,.13,f));
            const FColor color=Luz(Mez(cartilago,hueso,u),sombra*(.96+.041*FMath::Cos(40.*f)));
            double radio=1.;
            if(!dentro){
                // El cartílago entra en su escotadura y continúa bajo la
                // fascia lateral. Las terminaciones del perfil quedan ocultas.
                const double apoyo=1.-S(.0,.15,t);
                const double distal=S(.65,1.,t);
                const FBorde b=Esternon(p.Z);
                p.X=L(p.X,FMath::Min(p.X-.17,b.Ancho*.78),apoyo);
                p.Y=L(p.Y,L(b.Fondo,b.Frente,.49),apoyo)-.39*distal;
                // El séptimo arco sigue por debajo de la fascia lateral. Cuando
                // la pared se abre, conservar la inserción y la continuidad del arco.
                if(j==6)p.Y-=.26*S(.12,.25,t)*(1.-S(.35,.57,t))*S(.25,.63,s.Brecha);
                radio=.13+.87*FMath::Sqrt(FMath::Max(0.,1.-Cuad(apoyo+distal)));
            }
            return {s.Hueso(lado,p.X,p.Y,p.Z),(.68+.036*j)*(.77+.23*S(.0,.12,f))*radio,
                    ((j==0?.67:.452)+.067*u)*radio,color};
        });
        if(!dentro||j==6)continue;
        // Fibras intercostales en los intervalos, por delante de la mamaria.
        Pano(g,48,19,-lado,[&](double u,double v)->FPunto{
            const V alto=CurvaV(Costales[j],7,u),bajo=CurvaV(Costales[j+1],7,u);
            const V q=alto+(bajo-alto)*v;
            const double fibra=FMath::Cos(171.*u-15.*v+1.1*j);
            const double relieve=S(.03,.33,v)*(1.-S(.69,.97,v));
            const double dia=.75+.26*relieve+.092*fibra;
            return {s.Hueso(lado,q.X,q.Y-.19*relieve-.035*fibra,q.Z),Luz(musculo,dia)};
        });
    }
}

static const V Subclavia[]={
    {2.204,-.823,53.20},{2.176,-.724,54.7},{2.351,-.57,55.83},
    {2.900,-.242,56.731},{3.500,-.071,57.092},{4.100,.021,57.239},
    {4.700,.106,57.206},{5.300,.180,57.065},{5.900,.168,56.734},
    {6.500,.148,56.391},{7.100,.137,56.069},{7.700,.113,55.815},{8.300,.107,55.582}
};
static void Vasos(M& g,const FEstado& s)
{
    const FColor madre=C(0xBE564C),vaso=C(0xE96347);
    const bool lateral=s.Fase==3,injerto=s.Fase==4;
    Perfil(g,54,20,V(0.,1.,0.),1.,false,[&](double t)->FTramo{
        const V p=CurvaV(Subclavia,UE_ARRAY_COUNT(Subclavia),t);
        const double r=.388-.052*S(.69,1.,t);
        return {p,r,r,madre};
    });
    // La raíz de la 893 queda fija en los tres planos. En el cierre el injerto
    // de AstraInjerto empieza exactamente en la sección conservada de Z=54.2.
    Perfil(g,injerto?20:100,18,V(1.,0.,0.),1.,false,[&](double t)->FTramo{
        const double z=L(57.2,injerto?54.2:39.2,t);
        V p=Mamaria(z);
        if(!lateral&&!injerto){
            const double m=1.-S(50.2,54.2,z);
            p.X+=m*s.Hueco(1,z);
            p.Y+=m*s.Movimiento(z);
        }
        const double r=.147*(1.+.017*FMath::Cos(Tau*(s.T/.8-.31*t))*S(.03,.15,t)*(1.-S(.82,.98,t)));
        return {p,r,r,Luz(vaso,.975+.034*FMath::Sin(26.*t))};
    });
    if(!lateral)return;
    // Sombra de contacto y tejido de sostén discretos, detrás del vaso visto
    // desde la cavidad. No se atribuyen ramas individuales al GLB del atlas.
    const FColor lecho=C(0x925B48);
    Pano(g,12,98,-1,[&](double u,double t)->FPunto{
        const double z=L(54.13,39.2,t),w=2.*u-1.;
        const V p=Mamaria(z);
        const double ancho=.28+.055*FMath::Sin(4.8*z)+.03*FMath::Cos(9.7*z);
        return {p+V(w*ancho,.146+.35*Cuad(w),0.),Luz(lecho,.78+.29*Cuad(w))};
    });
}

// Superficie torácica del diafragma, pieza 431 del mismo atlas. Z máxima en
// X=-6..7 e Y=0..10, paso de un cm. Los cuatro huecos paracavos de las filas
// 1 y 2 y las tres muestras costales terminales sin malla son interpolados.
// El tendón central se continúa con la base del pericardio fibroso. La grasa y
// la textura son ilustradas. https://www.ncbi.nlm.nih.gov/books/NBK519558/
// https://teachmeanatomy.info/thorax/organs/heart/pericardium/
static constexpr double Cupulas[11][14]={
    {41.12,41.02,40.85,40.56,40.24,39.87,39.50,39.29,39.29,39.27,39.15,39.03,38.92,38.65},
    {41.24,41.18,40.99,40.71,40.48,40.24,40.01,39.82,39.68,39.51,39.32,39.22,39.09,38.81},
    {41.25,41.23,41.07,40.76,40.56,40.36,40.17,39.99,39.77,39.56,39.38,39.27,39.16,38.91},
    {41.20,41.19,41.05,40.77,40.54,40.38,40.22,40.03,39.83,39.61,39.42,39.30,39.22,39.01},
    {41.13,41.14,41.02,40.78,40.58,40.42,40.23,40.03,39.86,39.68,39.50,39.38,39.27,39.05},
    {41.04,41.05,40.98,40.77,40.59,40.39,40.19,40.01,39.86,39.72,39.54,39.42,39.26,38.96},
    {40.84,40.88,40.83,40.68,40.49,40.27,40.07,39.93,39.86,39.73,39.56,39.41,39.16,38.76},
    {40.50,40.56,40.56,40.47,40.32,40.11,39.93,39.82,39.77,39.67,39.51,39.27,38.88,38.34},
    {39.93,40.07,40.12,40.13,40.06,39.97,39.82,39.68,39.59,39.46,39.25,38.84,38.25,37.52},
    {38.12,38.84,39.27,39.53,39.64,39.69,39.60,39.38,39.24,39.01,38.56,37.92,37.01,34.86},
    {34.76,34.76,36.30,38.07,38.71,39.04,39.03,38.72,38.39,37.83,36.96,35.56,35.56,35.56},
};
static double Cupula(double x,double y)
{
    return Dato(y,11,[&](int j){return Dato(x+6.,14,[&](int i){return Cupulas[j][i];});});
}
static void Diafragma(M& g,const FEstado& s)
{
    const FColor musculo=C(0xA0544A),tendon=C(0xCCAAA0),grasa=C(0xBA8660);
    Pano(g,92,77,1,[&](double u,double v)->FPunto{
        const double x=L(-8.4,9.3,u);
        const double y=L(-4.8,11.10,v)-.19*Cuad(x*.16)*S(.74,1.,v);
        const double distancia=Cuad((x-.69)/6.2)+Cuad((y-3.47)/4.57);
        const double central=1.-S(.72,1.42,distancia);
        const double angulo=FMath::Atan2(x-.61,FMath::Max(.71,y-3.17));
        const double fibra=FMath::Sin(52.*angulo+.39*y)+.47*FMath::Cos(71.*angulo-.6*y);
        const double lobulos=.50+.23*FMath::Sin(5.76*x-2.18*y)+.25*FMath::Cos(4.3*x+5.39*y);
        const double insercion=Bulto((y-6.24+.065*Cuad(x-1.65)+.25*lobulos)*1.37);
        const double caida=Cuad(FMath::Max(0.,y-10.))*3.99+.09*Cuad(FMath::Min(0.,y));
        // La cava inferior atraviesa el tendón. La interpolación de la malla
        // sobre su hiato no debe invadir el extremo inferior de la aurícula.
        const double cava=.58*Bulto((x+2.50)*.58)*Bulto((y-1.46)*.54);
        const double z=Cupula(x,y)-caida+.026*fibra*(1.-central)-cava-.09*central
                      +insercion*(.12+.22*lobulos)-.48*s.Aire;
        const double pared=S(8.6,11.10,y);
        const double luz=.87-.32*pared-.27*(1.-S(3.4,6.87,y))-.23*insercion
                        +.062*fibra*(1.-central)+.095*lobulos;
        return {V(x,y,z),Luz(Mez(Mez(musculo,tendon,central),grasa,insercion*.82),luz)};
    });
}

// La profundidad de la pared posterior excede el cono de visión de las dos
// cámaras. Los recesos laterales enlazan con la cara profunda de la pared.
static void Mediastino(M& g,const FEstado& s)
{
    const FColor fondo=C(0x562E35),borde=C(0x9B7063),areolar=C(0xC49673);
    Pano(g,54,57,-1,[&](double u,double v)->FPunto{
        const double x=L(-16.,17.,u),z=L(23.,66.,v);
        const double ondula=.09*FMath::Sin(x*4.7-z*.44)+.08*FMath::Cos(7.1*z-x*2.51);
        const double lateral=S(1.,10.5,FMath::Abs(x));
        const double y=-4.82+2.8*lateral+ondula+.27*FMath::Cos(1.93*x+.52*z);
        return {V(x,y,z),Mez(fondo,borde,.19+.28*lateral+ondula*.58)};
    });
    Diafragma(g,s);
    if(s.Transparente())return;
    for(int lado:{-1,1}){
        Pano(g,26,94,lado,[&](double u,double v)->FPunto{
            const double z=L(35.2,56.,v);
            const double lobulo=.5+.28*FMath::Cos(5.3*z+11.6*u)+.21*FMath::Sin(2.18*z-18.21*u);
            const double pliegue=Bulto(10.7*(u-.17-.031*FMath::Cos(2.96*z)));
            const double w=.235+.63*(1.-S(.0,.16,u))+.80*S(.38,.96,u)
                          -.12*pliegue-.17*lobulo+.07*FMath::Sin(1.81*z+6.2*u);
            const double x=s.Hueco(lado,z)+w;
            const double profundo=FMath::Min(Esternon(z).Fondo+.26,Cutis(.0,z)-.73);
            const double y=L(profundo+s.Movimiento(z),-4.94,u);
            const double m=.75-.33*u+.16*lobulo-.23*Bulto((u-.062)*19.)+.083*pliegue;
            return {V(lado*x,y,z),Luz(Mez(borde,areolar,.21+.41*pliegue+.25*lobulo),m)};
        });
    }
}

// El inventario omite el pericardio. Su cara anterior se aproxima con la
// envolvente de los dos extremos del latido de ACORON03. Cada corte conserva
// X mínimo, X máximo e Y anterior de X=-4..8. Z=38,5..51,5 con paso de 0,5.
// El margen visual, la textura fibrosa, la flexión y la abertura son ilustrados.
static constexpr double SacoAtlas[27][15]={
    {-1.45,6.168,-0.703,0.22,0.644,1.646,2.806,3.534,3.988,4.403,4.581,4.555,4.325,4.14,3.354},
    {-2.142,6.827,0.307,1.229,1.647,2.778,3.843,4.508,4.886,5.201,5.368,5.309,5.115,4.928,4.194},
    {-2.83,7.316,1.006,1.928,2.488,3.734,4.675,5.256,5.592,5.818,5.964,5.886,5.717,5.586,4.856},
    {-3.246,7.692,1.46,2.377,3.457,4.544,5.381,5.82,6.117,6.272,6.385,6.345,6.194,6.058,5.335},
    {-3.433,8,1.776,3.156,4.257,5.185,5.919,6.363,6.584,6.618,6.722,6.67,6.513,6.345,5.71},
    {-3.536,8,2.698,3.84,4.868,5.696,6.366,6.767,6.961,7.01,6.973,6.926,6.768,6.621,5.911},
    {-3.624,8,3.389,4.392,5.359,6.078,6.744,7.103,7.266,7.305,7.188,7.025,6.907,6.739,6.083},
    {-3.762,8,3.886,4.728,5.688,6.404,7.022,7.354,7.527,7.52,7.31,7.111,6.956,6.858,6.147},
    {-3.909,8,4.192,5.07,5.92,6.598,7.224,7.482,7.648,7.619,7.471,7.174,6.952,6.912,6.166},
    {-4,8,4.364,5.457,6.071,6.794,7.216,7.583,7.764,7.731,7.559,7.247,6.91,6.775,6.071},
    {-4,8,4.534,5.629,6.157,6.739,7.273,7.635,7.816,7.804,7.614,7.211,6.855,6.649,5.944},
    {-4,8,4.529,5.715,6.238,6.723,7.292,7.673,7.83,7.842,7.629,7.168,6.74,6.453,5.718},
    {-4,8,4.409,5.624,6.214,6.717,7.264,7.648,7.814,7.821,7.592,7.105,6.482,6.173,5.443},
    {-4,8,4.308,5.417,6.212,6.625,7.197,7.628,7.795,7.797,7.527,7.019,6.327,5.824,5.046},
    {-4,7.805,4.161,5.163,6.062,6.472,7.064,7.563,7.659,7.664,7.425,6.889,6.108,5.373,4.554},
    {-4,7.484,4.02,4.96,5.797,6.416,6.964,7.298,7.512,7.512,7.293,6.726,5.817,4.861,3.936},
    {-4,7.103,3.841,4.786,5.577,6.279,6.67,7.075,7.3,7.326,7.106,6.595,5.51,4.272,3.274},
    {-3.998,6.816,3.614,4.54,5.225,6.044,6.29,6.778,7.061,7.121,6.923,6.341,5.296,3.885,2.629},
    {-3.887,6.577,3.251,4.232,4.903,5.785,6.16,6.47,6.868,6.876,6.609,5.94,4.807,3.354,2.112},
    {-3.775,6.292,2.839,3.87,4.547,5.527,6.001,6.155,6.557,6.625,6.322,5.572,4.349,2.833,1.465},
    {-3.668,6.034,2.471,3.513,4.125,5.215,5.809,5.737,6.174,6.303,6.009,5.237,3.963,2.518,0.768},
    {-3.565,5.595,2.193,3.198,3.745,4.901,5.541,5.434,5.767,5.862,5.55,4.72,3.433,2.015,0.265},
    {-3.553,5.145,1.866,2.761,3.328,4.402,5.041,4.946,5.417,5.574,5.26,4.393,2.844,1.492,-0.491},
    {-3.425,4.777,1.668,2.572,2.949,3.614,4.261,4.458,5.036,5.168,4.857,3.99,2.532,0.722,-1.284},
    {-3.155,4.725,1.353,2.274,2.668,3.321,3.62,3.9,4.478,4.653,4.415,3.602,2.042,-0.136,-2.348},
    {-2.614,4.514,0.799,1.729,2.138,2.949,3.23,3.417,3.75,4.142,3.893,3.05,1.564,-0.603,-3.471},
    {-1.783,4.174,-0.034,0.903,1.327,2.267,2.531,2.718,3.29,3.52,3.282,2.384,0.837,-1.297,-4.204},
};

static double LatidoSaco(const FEstado& s)
{
    const double t=.8*FMath::Frac(s.T/.8);
    return t>.19&&t<.48?Cuad(FMath::Sin(.5*Tau*(t-.19)/.29)):0.;
}

struct FSeccionSaco
{
    double Z,Altura,Lateral,Medio,Apertura,Latido;
    int Lado;
    FSeccionSaco(const FEstado& s,int lado,double z)
        : Z(z),Altura((z-38.5)*2.),Latido(LatidoSaco(s)),Lado(lado)
    {
        const double limite=Dato(Altura,27,[&](int k){return SacoAtlas[k][lado>0?1:0];});
        Lateral=L(limite,lado>0?6.1:-4.47,S(50.93,52.67,z));
        Medio=.50+.098*FMath::Cos(z*.92);
        // Arcos elípticos tangentes al segmento recto. El fin de la abertura
        // ya no produce un pico de tejido aislado por encima del corazón.
        const double t=Sat((z-39.13)/2.60)*Sat((50.56-z)/2.72);
        const double extremos=FMath::Sqrt(t*(2.-t));
        const double ancho=FMath::Min(FMath::Abs(Lateral-Medio)-.13,lado>0?5.52:3.82);
        Apertura=extremos*ancho*s.SacoAbierto();
    }
    V Sitio(double u)const
    {
        const double x=L(Medio+Lado*Apertura,Lateral,u);
        double frente=Dato(Altura,27,[&](int k){
            return Dato(4.+x,13,[&](int j){return SacoAtlas[k][j+2];});
        });
        // La reflexión del saco continúa en el tejido conjuntivo alrededor
        // de las raíces vasculares. El plano se retira hacia el mediastino,
        // siempre por detrás de la mamaria movilizada en la fase de cierre.
        const double alto=FMath::Max(0.,Z-51.50);
        const double fasciculo=.14*FMath::Sin(3.16*x+.8*Z)+.097*FMath::Cos(4.1*x-3.36*Z);
        const double posterior=.911+.31*Bulto((x-1.14)*.83)+fasciculo;
        frente=L(frente-1.23*alto,posterior,S(.0,1.73,alto));
        const double aparta=S(0.,2.61,Apertura);
        const double rodete=Bulto(u*11.4);
        const double pliegue=aparta*(.39*rodete+.127*Bulto((u-.26)*10.)*(.69+.31*FMath::Cos(6.*Z+u)));
        const double ondula=.022*FMath::Sin(4.8*Z+.81*x)*FMath::Cos(2.1*x-.84*Z)
                           +.019*FMath::Cos(7.13*x-2.89*Z)*FMath::Sin(5.12*Z+1.35*x);
        const double pulso=.087*Latido*Bulto(.26*(Z-44.31))*Bulto(.20*(x-2.37));
        return V(x,frente+ondula+pliegue-pulso,Z);
    }
};

static double AlturaSaco(double v)
{
    // Coinciden las filas del saco y de su labio de retorno, con resolución
    // adicional junto a los dos extremos redondeados.
    const double j=144.*v;
    if(j<6.)return L(38.5,39.13,j/6.);
    if(j>106.)return L(50.56,56.2,(j-106.)/38.);
    return L(39.13,50.56,.5-.5*FMath::Cos(.5*Tau*((j-6.)/100.)));
}

static void Saco(FAstraDibujo& e,const FEstado& s)
{
    M& g=e.Piel[0];
    const FColor fibra=C(0xDABDAE),sombra=C(0x9F7775),borde=C(0xF2D5BC);
    const FColor tenue=C(0xCC9083),nacar=C(0xEFDED0);
    const FColor adiposo=C(0xC99469),conectivo=C(0x996052);
    for(int lado:{-1,1}){
        FSeccionSaco corte(s,lado,38.5);
        Pano(g,61,144,-lado,[&](double u,double v)->FPunto{
            const double z=AlturaSaco(v);
            if(corte.Z!=z)corte=FSeccionSaco(s,lado,z);
            const V p=corte.Sitio(u);
            const double x=p.X,a=S(0.,2.61,corte.Apertura);
            const double trama=.036*FMath::Cos(17.1*z+11.8*x+.73*FMath::Sin(2.6*x))
                               +.028*FMath::Cos(12.1*x-13.2*z+.58*FMath::Sin(3.8*z));
            const double bruma=.5+.26*FMath::Cos(1.53*x+.64*z)+.17*FMath::Sin(3.31*z-.72*x);
            const double reflejoSuperior=S(50.32,52.31,z+.24*FMath::Cos(1.84*x)-.16*FMath::Sin(3.72*x));
            const double lobulos=.51+.22*FMath::Cos(4.16*x+.89*z)+.25*FMath::Cos(5.37*x-4.23*z);
            const double sombraBorde=.30*S(.55,1.,u)+.188*reflejoSuperior+.28*(1.-S(38.5,40.98,z));
            const double reflejo=.17*Bulto((x+.18*z-9.36)*.79)+.07*Bulto((x-.22*z+5.8)*.94);
            const FColor base=Mez(Mez(fibra,tenue,.64*bruma),nacar,reflejo+.042);
            const double arruga=a*Bulto(u*16.);
            const double h=FMath::Max(.0,s.Hueco(lado,z)-FMath::Abs(x));
            const double contacto=s.Brecha*.17*Bulto(h*1.12)+.16*a*Bulto((u-.13)*15.);
            const FColor estroma=Mez(conectivo,adiposo,.17+.69*lobulos);
            const FColor color=Mez(Mez(Mez(base,sombra,S(.74,1.,u)),borde,arruga),estroma,reflejoSuperior);
            const double luz=.96+trama-sombraBorde+reflejo-contacto+.21*reflejoSuperior*(lobulos-.5);
            const double bordeSombra=s.Brecha*(1.-S(.0,2.18,h));
            const double sombraQ=(s.Fase==2?.47:.0)*bordeSombra;
            return {p,AcabadoQ(Luz(color,FMath::Max(.12,luz*(1.-sombraQ))),197,s)};
        });
        // El pliegue presenta un borde redondeado con retorno hacia la cara
        // interna. El epicardio sigue adherido al corazón bajo esta ventana.
        if(s.SacoAbierto()>.005){
            Pano(g,11,100,lado,[&](double u,double v)->FPunto{
                const double z=AlturaSaco((6.+100.*v)/144.);
                if(corte.Z!=z)corte=FSeccionSaco(s,lado,z);
                const V p=corte.Sitio(0.);
                const double curva=.5*Tau*u,f=S(.0,.61,corte.Apertura);
                const V q=p+V(-lado*.096*FMath::Sin(curva),-.102*(1.-FMath::Cos(curva)),0.)*f;
                return {q,Mez(borde,sombra,S(.29,.93,u))};
            });
        }
        // Límite curvo de la cara lateral del saco detrás de la pared.
        Pano(g,8,144,-lado,[&](double u,double v)->FPunto{
            const double z=AlturaSaco(v);
            if(corte.Z!=z)corte=FSeccionSaco(s,lado,z);
            const V q=corte.Sitio(1.);
            return {q+V(lado*.27*FMath::Sin(.46*Tau*u),-4.1*u,0.),Luz(sombra,.60-.31*u)};
        });
    }
}

// Referencia breve de topografía, sin atribuir una segmentación al atlas.
// El frénico derecho desciende en el plano pleuropericárdico externo, del
// lado de la aurícula derecha. https://www.ncbi.nlm.nih.gov/books/NBK513325/
static V ReferenciaFrenico(const FEstado& s,double z)
{
    const FSeccionSaco corte(s,-1,z);
    const double separacion=corte.Medio-corte.Apertura-corte.Lateral;
    const double t=1.-(.092+.035*FMath::Sin(2.16*z))/separacion;
    return corte.Sitio(Sat(t))+V(-.026,.047,0.);
}
static void GuiaFrenico(FAstraDibujo& e,const FEstado& s)
{
    if(s.Fase!=7||e.Frase!=3)return;
    const FColor guia=C(0xF8C978),fasciculo=C(0xD1985C);
    const double intensidad=.7+.30*S(.0,.12,e.Fase)*(1.-S(.88,1.,e.Fase));
    Perfil(e.Piel[0],38,10,V(1.,0.,0.),1.,false,[&](double u)->FTramo{
        const double z=L(42.90,46.75,u);
        const double peso=.03+.97*S(0.,.12,u)*(1.-S(.88,1.,u));
        const double r=.062*peso*intensidad;
        return {ReferenciaFrenico(s,z),r,.78*r,Mez(fasciculo,guia,peso)};
    });
}

// Señal simultánea sobre toda la línea media de las dos mitades todavía
// contiguas. No describe un sentido de avance ni una trayectoria instrumental.
static V CentroDivision(const FEstado& s,double z)
{
    const double junta=Bulto((z-50.58)*12.)+.89*Bulto((z-40.30)*14.);
    return V(0.,Esternon(z).Frente-.12*junta+s.Movimiento(z)+.028,z);
}
static void Division(M& g,const FEstado& s)
{
    const double nivel=s.Division();
    if(nivel<.006)return;
    const FColor corte=C(0x77564C),hueso=C(0xE5CBA2);
    Pano(g,8,146,-1,[&](double u,double v)->FPunto{
        const double z=L(38.42,54.19,v),q=2.*u-1.;
        const V p=CentroDivision(s,z)+V(.094*q,0.,0.);
        const double local=s.Fase==6?S(-.018,.014,s.Barrido()-(1.-v)):1.;
        return {p,Mez(hueso,corte,nivel*local*(1.-S(.33,1.,FMath::Abs(q))))};
    });
}

#include "AstraManoPiel.inl"
namespace Tejido {
#include "AstraPuntoPiel.inl"
}

// Pieza de referencia a un lado del campo. El cuerpo, la camisa metálica,
// la hoja y el protector se presentan de perfil, sin contacto con la pared.
static V EjeSierra(const FEstado& s,double t)
{
    const double margen=15.5*(1.-s.MuestraSierra());
    return V(-7.66+1.84*t-margen,16.39-4.44*t,40.23+11.32*t);
}
static V AnchoSierra(){return V(.987,0.,-.16).GetSafeNormal();}
static V Guarda(const FEstado& s,double t)
{
    const double curva=S(.84,1.,t);
    return EjeSierra(s,.695+.27*t)+AnchoSierra()*(-.63+.99*curva)+V(0.,.035,.25*FMath::Sin(.5*Tau*curva));
}
static void Sierra(FAstraDibujo& e,M& g,const FEstado& s)
{
    if(s.MuestraSierra()<.001)return;
    const V eje=AnchoSierra();
    const FColor mango=C(0x304B5C),cuerpo=C(0x527382),acero=C(0xB9CFD5);
    Perfil(g,65,30,eje,.79,false,[&](double t)->FTramo{
        const double a=.82+.36*S(.0,.13,t)-.19*S(.19,.51,t)+.19*S(.66,.81,t)-.27*S(.86,1.,t);
        const double costilla=FMath::Cos(91.*t)*S(.12,.24,t)*(1.-S(.61,.72,t));
        const double w=a+.03*costilla;
        return {EjeSierra(s,t*.53),w,.92*w,Luz(Mez(mango,cuerpo,S(.60,.65,t)),.95+.104*costilla)};
    });
    // Anillos de unión, casquillo y mando exterior del mango.
    for(double t:{.04,.064,.39,.466}){
        const double w=t<.1?1.20:1.19;
        Perfil(g,5,24,eje,1.,true,[&](double u)->FTramo{
            return {EjeSierra(s,t+.014*u),w,w*.91,t<.1?cuerpo:acero};
        });
    }
    Barra(g,EjeSierra(s,.21)+eje*.989,EjeSierra(s,.45)+eje*1.193,eje,.145,.25,0x92AFBA);
    e.Bola(EjeSierra(s,.343)+V(.24,.93,.32),V(.31,.12,.47),0x5DBCB6,FRotator(0.,0.,18.),18);
    Perfil(g,32,28,eje,1.,true,[&](double t)->FTramo{
        const double w=.83-.33*S(.08,.49,t)+.14*S(.76,.80,t)-.22*S(.9,1.,t);
        return {EjeSierra(s,.51+.213*t),w,.93*w,acero};
    });
    Barra(g,EjeSierra(s,.714),EjeSierra(s,.95),eje,.185,.071,0xC5D4D9);
    for(int j=0;j<9;++j){
        const V p=EjeSierra(s,.738+.022*j);
        const V q=EjeSierra(s,.748+.022*j);
        Barra(g,p+eje*.134,q+eje*.235,eje,.055,.07,0xE2E9E6);
    }
    Perfil(g,49,18,eje,.48,true,[&](double t)->FTramo{
        const double ancho=.118+.035*S(.73,.88,t);
        return {Guarda(s,t),ancho,.118,acero};
    });
    e.Bola(Guarda(s,1.),V(.178,.133,.163),0xDFE7E2,FRotator::ZeroRotator,14);
}

// Indicador didáctico. La referencia permanece separada y la marca recorre
// la superficie real del plano seleccionado. No reproduce la pose quirúrgica.
static void IndicadorPlano(FAstraDibujo& e,const FEstado& s)
{
    const double nivel=S(.241,.302,s.U)*(1.-S(.548,.579,s.U));
    if(nivel<.012)return;
    const double z=L(53.97,38.60,s.Barrido());
    const V punto=CentroDivision(s,z)+V(.0,.105,.0);
    const V origen=EjeSierra(s,.846)+V(.35,.185,.0);
    const double conexion=S(.238,.296,s.U)*(1.-S(.339,.382,s.U));
    const auto guia=[&](double t){return origen+(punto-origen)*t+V(.0,5.7*t*(1.-t),.0);};
    for(int j=0;j<11&&conexion>.01;j++){
        const double u=(.11+j*.073),seccion=conexion;
        if(u>seccion)break;
        e.Tubo({guia(u),guia(u+.038)},.047,0x73EADD,8);
    }
    if(conexion>.018)e.Bola(origen,V(.074,.043,.074)*conexion,0x9FFFF0,FRotator::ZeroRotator,10);
    const double libertad=S(.276,.310,s.U);
    if(libertad<.03)return;
    const double escala=nivel*libertad;
    e.Bola(punto,V(.147,.113,.147)*escala,0xFFF3BE,FRotator::ZeroRotator,16);
    TArray<V> halo;
    const double radio=(.368+.022*FMath::Cos(Tau*s.T*.672))*escala;
    for(int j=0;j<=36;j++){
        const double a=(Tau*j)/36.;
        halo.Add(punto+V(radio*FMath::Cos(a),.117,radio*FMath::Sin(a)));
    }
    e.Tubo(halo,.057*escala,0x63F9E0,8);
}
static V Brazo(const FEstado& s,int lado,double z)
{
    // Cara externa del soporte. Sigue la curvatura de la pared.
    const double x=lado*(.665+s.Hueco(lado,46.2));
    return V(x,14.66-.323*(z-39.27),z);
}
static void Separador(FAstraDibujo& e,M& g,const FEstado& s)
{
    const FColor metal=C(0xABC3CB),pala=C(0x849BA4);
    const double izq=Brazo(s,-1,39.27).X,der=Brazo(s,1,39.27).X;
    // Estructura identificable sin controles interactivos ni secuencia de maniobras.
    Barra(g,V(-8.07,14.59,39.27),V(8.75,14.59,39.27),V(0.,0.,1.),.275,.23,0x9FB7C2);
    for(int i=0;i<54;i++){
        const double x=-7.88+i*.304;
        if(FMath::Abs(x-izq)<.55||FMath::Abs(x-der)<.55)continue;
        Barra(g,V(x-.062,14.59,38.91),V(x+.072,14.59,38.91),V(0.,1.,0.),.196,.092,0x879FA9);
    }
    for(int lado:{-1,1}){
        const double x=lado<0?izq:der;
        Perfil(g,22,20,V(1.,0.,0.),.26,true,[&](double t)->FTramo{
            return {Brazo(s,lado,L(39.24,50.36,t)),.287*(1.-.19*S(.74,1.,t)),.229,metal};
        });
        Barra(g,V(x-.55,14.66,39.27),V(x+.55,14.66,39.27),V(0.,0.,1.),.47,.35,0x8EA9B5);
        for(double z:{42.67,46.07,48.74}){
            const V p=Brazo(s,lado,z),tapa=p+V(0.,.24,0.);
            const double h=s.Hueco(lado,z);
            const double xx=lado*(.135+h),pie=Esternon(z).Fondo+.26;
            // El ala acanalada protege visualmente el canto de cada mitad.
            Perfil(g,15,18,V(0.,0.,1.),.29,true,[&](double t)->FTramo{
                const double a=S(.0,.35,t);
                const double borde=L(p.X,xx,a)+lado*.135*S(.89,1.,t);
                return {V(borde,L(p.Y,pie,t),z),.64+.067*FMath::Sin(t*3.03),.125,pala};
            });
            e.Bola(tapa,V(.173,.056,.17),0xD0E2E4,FRotator::ZeroRotator,12);
            e.Tubo({tapa+V(-.09,.052,-.04),tapa+V(.09,.052,.04)},.020,0x4F626A,6);
        }
        e.Bola(V(x,15.03,39.27),V(.294,.156,.294),0xC8D9D9,FRotator::ZeroRotator,18);
        e.Bola(V(x,15.162,39.27),V(.12,.036,.12),0x577781,FRotator::ZeroRotator,10);
    }
    Barra(g,V(der+.14,15.05,39.25),V(der+1.33,15.07,38.49),V(.53,0.,.84),.134,.094,0xB7CFD1);
    e.Bola(V(der+1.33,15.09,38.49),V(.214,.38,.21),0x758F99,FRotator::ZeroRotator,16);
}

static V Alambre(const FEstado& s,double z,double a)
{
    const FBorde b=Esternon(z);
    const double x=(b.Ancho+.044)*Redondear(FMath::Cos(a),.68);
    const double y=.5*(b.Fondo+b.Frente)+(.5*(b.Frente-b.Fondo)+.056)*Redondear(FMath::Sin(a),.74);
    return V(x,y+s.Movimiento(z),z);
}
// Vista docente de un drenaje en el mediastino anterior. El resto de la
// conducción y el reservorio se leen en el esquema de la misma escena.
// El tono cálido representa líquido en el conducto, sin escala de velocidad.
static void DrenajeVisible(FAstraDibujo& e,const FEstado& s)
{
    if(s.U<.098||s.U>.211)return;
    const double frente=S(.098,.115,s.U)*(1.-S(.190,.211,s.U));
    if(frente<.01)return;
    M& g=e.Piel[0];
    const V apoyo[]={
        {-.89,6.12,48.94},{-1.16,6.96,47.24},{-1.38,7.52,45.61},
        {-1.31,7.67,43.46},{-1.21,8.06,42.15},{-.97,9.44,40.86},
        {-.89,10.79,39.43},{-1.02,11.045,37.69},{-1.19,11.20,36.54},
        {-1.30,11.34,36.17},{-1.65,12.34,35.71},{-2.67,12.56,34.52},
        {-3.78,12.45,32.37},{-5.45,12.44,28.97}
    };
    auto curva=[&](double u){
        return CurvaV(apoyo,UE_ARRAY_COUNT(apoyo),u);
    };
    // Las fenestraciones siguen la cara anterior de la curva en el campo.
    auto punto=[&](double u,double lado,double radio){
        const V t=(curva(FMath::Min(1.,u+.002))-curva(FMath::Max(0.,u-.002))).GetSafeNormal();
        const V a=(V(1.,0.,0.)^t).GetSafeNormal();
        const V d=t^a;
        return curva(u)+(a*FMath::Cos(lado)+d*FMath::Sin(lado))*radio;
    };
    const double inicio=1.-frente;
    Pano(g,40,212,1,[&](double a,double t)->FPunto{
        const double u=L(inicio,1.,t);
        const double ang=Tau*a;
        const double orilla=S(.0,.014,t)*(1.-S(.988,1.,t));
        const double linea=Bulto((a-.14)*52.);
        const double ventana=S(.68,.988,FMath::Cos(ang))*.76;
        const double pos=Tau*(3.4*u-s.T*.18);
        const double liquido=.42+.58*S(-.88,.04,FMath::Cos(pos));
        const FColor mezcla=Mez(C(0xC2DFDD),C(0x753F3A),ventana*liquido);
        const FColor base=Luz(Mez(mezcla,C(0x427D96),linea),.91+.21*Bulto((a-.06)*27.));
        return {punto(u,ang,.355*(.95+.05*orilla)),base};
    },true);
    for(int k=0;k<4;k++){
        const double u=.028+.043*k;
        if(u<inicio+.009)continue;
        const double a=(k%2==0?.26:-.22);
        // Pequeñas aberturas laterales, con reborde visible.
        Pano(g,24,5,1,[&](double q,double s0)->FPunto{
            const double r=.015+.985*s0;
            const V p=punto(u+.011*r*FMath::Cos(q*Tau),a+.322*r*FMath::Sin(q*Tau),
                .359+.014*Bulto((r-.82)*9.));
            return {p,s0<.69?C(0x493735):C(0x91ACAF)};
        },true);
    }
    if(frente>.997)e.Rotulo(punto(.204,.10,.344),TEXT("Drenaje temporal"),-1,-2.07,Acero);
}

static void Cierre(FAstraDibujo& e,const FEstado& s)
{
    const double intensidad=S(.494,.56,s.U);
    if(intensidad<.012||s.Partes<.002)return;
    for(double z:{41.61,44.16,46.73,49.08,51.96}){
        TArray<V> arco;
        for(int i=0;i<=56;i++)arco.Add(Alambre(s,z,Tau*i/56.));
        e.Tubo(arco,.058*intensidad,0x8EA2AC,12);
        const V p=Alambre(s,z,.25*Tau);
        const double r=.075*intensidad;
        e.Bola(p+V(.06,.038,.0),V(2.8*r,r,1.35*r),0x647985,FRotator(9.,0.,0.),14);
        for(int i=0;i<3;i++){
            const V q=p+V(.13*i-.074,.097,.0);
            e.Tubo({q+V(-.049,0.,-.076),q+V(.04,0.,.083)},.04*intensidad,0xD0DBE0,8);
        }
    }
}

static void Camara(const FEstado& s,V& centro,double& alto,double& giro,double& elev)
{
    // Primero se reconoce el nacimiento en la subclavia. El recorrido por la
    // pared acelera después para que su rótulo conserve margen en el encuadre.
    const double f=s.Fase==3?.10*S(.08,.47,s.U)+.90*S(.83,1.,s.U):S(0.,1.,s.U);
    const auto entre=[&](V a,double h,double yaw,double pitch,V b,double k,double az,double el){
        centro=a+(b-a)*f;alto=L(h,k,f);giro=L(yaw,az,f);elev=L(pitch,el,f);
    };
    const V inicial(0.,9.04,46.6),acceso(0.,9.11,46.38),abierto(1.1,8.74,45.93);
    switch(s.Fase){
    case 0:entre(inicial,30.2,-99.,13.,inicial,24.8,-90.,20.);break;
    case 1:entre(inicial,24.8,-90.,20.,acceso,23.3,-92.,20.);break;
    case 2:entre(acceso,23.3,-92.,20.,abierto,24.6,-83.,18.);break;
    case 3:
        // Plano posterior independiente. +X, la izquierda anatómica, se ve a
        // la izquierda de la pantalla. El corazón quedaría delante de la cámara.
        entre(V(2.15,4.44,49.16),24.6,78.,-21.,V(1.75,7.67,45.56),17.2,98.,-18.);
        break;
    case 4:entre(abierto,24.6,-83.,18.,acceso,23.3,-90.,20.);break;
    case 6:{
        const double muestra=S(0.,.56,s.U)*(1.-S(.69,1.,s.U));
        centro=acceso+V(-.83,-.56,-.07)*muestra;
        alto=23.3-.92*muestra;
        giro=-92.-4.4*muestra;
        elev=20.-2.4*muestra;
        break;
    }
    case 7:entre(abierto,24.6,-83.,18.,V(1.28,6.86,45.19),18.85,-89.,14.);break;
    default:entre(acceso,23.3,-90.,20.,inicial,26.7,-98.,14.);break;
    }
}
static void Rotular(FAstraDibujo& e,const FEstado& s)
{
    auto anterior=[&](int lado,double x,double z){
        const FBorde b=Esternon(z);
        const double u=FMath::Clamp(x/b.Ancho,0.,1.);
        const double y=L(.5*(b.Frente+b.Fondo),b.Frente,FMath::Pow(1.-FMath::Pow(u,2./.68),.37));
        return s.Hueso(lado,x,y,z);
    };
    auto sitio=[&](double z){return V(0.,s.Ypiel(0.,z)+.06,z);};
    switch(s.Fase){
    case 0:
        e.Rotulo(sitio(54.12),TEXT("Escotadura yugular"),-1,1.,Marfil);
        e.Rotulo(sitio(46.95),TEXT("Línea media"),1,.0,Ocre);
        e.Rotulo(PielLocal(s,-1,5.24,43.1),TEXT("Piel"),-1,-.4,Menta);
        break;
    case 1:break; // El acceso conserva los rótulos vinculados al punto móvil.
    case 2:
        e.Rotulo(Brazo(s,-1,46.07)+V(0.,.263,0.),TEXT("Separador"),-1,.1,Acero);
        e.Rotulo(anterior(1,1.14,47.57),s.Brecha>.15?TEXT("Mitad izquierda"):TEXT("Esternón"),1,.6,Marfil);
        if(s.Brecha>.54)e.Rotulo(FSeccionSaco(s,1,44.45).Sitio(.09),TEXT("Pericardio"),-1,-1.,Menta);
        break;
    case 3:{
        if(s.U<.85)e.Rotulo(Subclavia[6]-V(0.,.37,0.),TEXT("Subclavia izq."),-1,.5,Marfil);
        const double z=L(49.61,44.18,S(.02,.94,s.U));
        e.Rotulo(Mamaria(z)-V(0.,.143,0.),TEXT("Mamaria izq."),-1,-.1,Ocre);
        const double zn=L(46.03,49.69,S(.83,.97,s.U));
        e.Rotulo(V(-.25,Esternon(zn).Fondo,zn),TEXT("Esternón"),1,.2,Marfil);
        if(s.U>=.47)e.Rotulo(V(-3.91,8.97,44.12),TEXT("Cartílago costal"),1,-.6,Menta);
        break;
    }
    case 4:
        if(s.U<.494){
            e.Rotulo(anterior(-1,.61,47.4),TEXT("Esternón"),-1,.4,Marfil);
#if __has_include("AstraInjerto.h")
            if(s.Brecha>.57){
                const double t=.8*FMath::Frac(s.T/.8);
                const double latido=t>.19&&t<.48?Cuad(FMath::Sin(.5*Tau*(t-.19)/.29)):0.;
                const V centro=V(2.868,6.907,47.115)+V(-.047,-.067,.005)*latido;
                e.Rotulo(centro+V(.0,.14,.0),TEXT("Injerto"),1,.35,Ocre);
            }else
#endif
            e.Rotulo(PielLocal(s,1,.055,43.7),TEXT("Borde cutáneo"),1,-.4,Menta);
        }else if(s.U<.845){
            e.Rotulo(Alambre(s,46.73,.25*Tau),TEXT("Alambre esternal"),-1,.1,Acero);
            e.Rotulo(anterior(1,.27,43.31),TEXT("Esternón"),1,-.5,Marfil);
        }else{
            e.Rotulo(PielLocal(s,1,.02,46.42),TEXT("Cierre cutáneo"),1,.1,Menta);
        }
        break;
    case 6:
        if(s.MuestraSierra()>.985){
            e.Rotulo(EjeSierra(s,.44)+V(.0,1.,.35),TEXT("Sierra esternal"),-1,.28,Acero);
            e.Rotulo(Guarda(s,.98),TEXT("Protector"),-1,1.43,Marfil);
        }
        if(s.Transparente())
            e.Rotulo(FSeccionSaco(s,-1,43.94).Sitio(.092),TEXT("Pericardio"),1,-.89,Menta);
        else e.Rotulo(anterior(1,.99,43.94),TEXT("Esternón"),1,-.89,Marfil);
        if(s.Division()>.16&&s.Barrido()>.37)e.Rotulo(CentroDivision(s,48.37),TEXT("División media"),1,.78,Ocre);
        else e.Rotulo(CentroDivision(s,48.37),TEXT("Línea media"),1,.78,Ocre);
        break;
    case 7:{
        const double abre=s.SacoAbierto();
        if(e.Frase==3){
            e.Rotulo(ReferenciaFrenico(s,44.83),TEXT("Frénico der. (guía)"),-1,.25,Ocre);
            e.Rotulo(FSeccionSaco(s,1,46.4).Sitio(.012),TEXT("Pericardio"),1,.87,Menta);
            e.Rotulo(V(.51,8.46,Cupula(.51,8.46)),TEXT("Diafragma"),1,-1.43,Marfil);
            break;
        }
        e.Rotulo(FSeccionSaco(s,-1,45.44).Sitio(abre>.20?.016:.20),
                 abre>.20?TEXT("Borde pericárdico"):TEXT("Pericardio"),-1,.33,Menta);
        if(abre<.56){
            e.Rotulo(anterior(1,.31,47.8),TEXT("Esternón"),1,.72,Marfil);
            e.Rotulo(Brazo(s,-1,42.67)+V(.0,.25,.0),TEXT("Separador"),-1,-1.22,Acero);
        }else{
#if __has_include("AstraInjerto.h")
            const V anteriorLatido=V(3.50339,7.15338,44.40012)+V(-.03869,-.31739,.04788)*LatidoSaco(s);
            e.Rotulo(anteriorLatido,TEXT("Corazón"),1,-.47,Ocre);
#endif
            e.Rotulo(FSeccionSaco(s,1,47.39).Sitio(.015),TEXT("Pericardio"),1,1.07,Menta);
        }
        break;
    }
    default:
        e.Rotulo(sitio(46.64),TEXT("Cicatriz"),1,.3,Ocre);
        e.Rotulo(PielLocal(s,-1,3.79,43.05),TEXT("Piel vecina"),-1,-.5,Menta);
        break;
    }
}
} // Pared
} // AstraAccesoTorax

#include "AstraSoporteTorax.inl"
#include "AstraApoyoDatos.inl"
#include "AstraAtlasPared.inl"

namespace AstraAccesoTorax
{
FVector MamariaOriginal(double Z){return Pared::Mamaria(Z);}
FVector DorsoEsternon(double Z){return FVector(-.25,Pared::Esternon(Z).Fondo,Z);}
FVector ParedProfunda(double X,double Z,double Apertura)
{
    using namespace Pared;
    FEstado s(3,.85,0.);
    s.Brecha=Sat(Apertura);
    double profundidad=0.;
    if(Entorno().Intercostal(X,Z,profundidad))return s.Hueso(1,X,profundidad,Z);
    // Convertir el punto parasternal a una coordenada en el mismo paño que une las costillas.
    if(X<1.55){
        const auto b=Esternon(Z);
        return s.Hueso(1,FMath::Max(.16,X),b.Fondo+.096,Z);
    }
    V anterior=V::ZeroVector;
    for(int j=0;j<=6;++j){
        double inf=0.,sup=.77;
        for(int k=0;k<11;k++){
            const double t=.5*(inf+sup);
            if(CurvaV(Costales[j],7,t).X<X)inf=t;else sup=t;
        }
        V p=CurvaV(Costales[j],7,.5*(inf+sup));
        if(j>0&&(p.Z<=Z||j==6)){
            const double u=Sat((anterior.Z-Z)/FMath::Max(.01,anterior.Z-p.Z));
            const V q=anterior+(p-anterior)*u;
            return s.Hueso(1,q.X,q.Y-.095,q.Z);
        }
        anterior=p;
    }
    return s.Hueso(1,X,anterior.Y,Z);
}
void Lecho(FAstraDibujo& E,double Apertura,double Segundos,bool Frente,bool UnLado,bool YaDibujada)
{
    using namespace Pared;
    FEstado s(3,.85,Segundos);
    s.Aire=0.; // mismo lecho inmóvil a ambos lados del corte de cámara
    const auto& datos=Entorno();
    s.Brecha=Sat(Apertura);
    s.Partes=s.Brecha;
    M& g=E.Piel[0];
    for(int lado:{-1,1}){
        if(UnLado&&lado<0)continue;
        if(Frente||s.Brecha>.00001||!AstraParedVascular::Disponible())MedioEsternon(g,s,lado);
        if(!datos.Valida)Costillas(g,s,lado);
    }
    if(datos.Valida){
        for(const auto& gr:datos.Partes){
            // Desde la cavidad despejamos el arco interpuesto para
            // conservar la vista de la pared y de los dos orígenes subclavios.
            if(!Frente&&AstraParedVascular::Disponible()&&
                (gr.Clase==7||gr.Id==1293||gr.Id==1321||gr.Id==1260))continue;
            if((gr.Clase==7&&Frente)||(gr.Clase==5&&YaDibujada))continue;
            if(UnLado&&gr.Vertices[0].X<0.)continue;
            // Desde atrás la aorta descendente pasaría delante del campo de estudio.
            if(gr.Clase==8&&(gr.Id==980||gr.Id==1014||(!Frente&&gr.Id==878)))continue;
            const int32 primero=g.C.Num();
            FAnatomiaRegional::Agregar(g,gr,&s);
            if(AstraParedVascular::Disponible()){
                for(int32 i=primero;i<g.C.Num();i++){
                    if(gr.Clase<=2){
                        const V q=g.V[i];
                        auto t=Mez(g.C[i],C(gr.Clase==1?0xB6ADA5:0xD9BAA7),.52+.24*FMath::Sin(q.Z*4.8+q.X*5.3));
                        t.A=188;g.C[i]=t;
                    }else if(gr.Clase<=4){
                        auto t=Mez(g.C[i],C(0xA2685A),.26);t.A=189;g.C[i]=t;
                    }else g.C[i].A=190;
                }
            }
            const double luz=gr.Clase==8||(gr.Clase==6&&gr.Id==1014)?.49:gr.Clase==7?.68:YaDibujada&&gr.Clase<=4?.55:1.;
            if(luz<.999)for(int32 i=primero;i<g.C.Num();++i){
                const uint8 tipo=g.C[i].A;
                g.C[i]=Luz(g.C[i],luz);g.C[i].A=tipo;
            }
        }
        return;
    }
    Perfil(g,70,24,V(0.,1.,0.),1.,false,[&](double t)->FTramo{
        const V p=CurvaV(Subclavia,UE_ARRAY_COUNT(Subclavia),t);
        const double r=.388-.052*S(.69,1.,t);
        return {p,r,r,Luz(C(0xB6473D),1.+.05*FMath::Cos(Tau*(t*2.+Segundos/.8)))};
    });
}

void Construir(FAstraDibujo& E,int32 Fase,double U,double Segundos,
               FVector& CentroCM,double& AltoCM,double& GiroGrados,double& ElevGrados,const Seguimiento* Enlace)
{
    using namespace Pared;
    const FEstado s(FMath::Clamp(Fase,0,7),FMath::IsFinite(U)?Sat(U):0.,FMath::IsFinite(Segundos)?Segundos:0.);
    Camara(s,CentroCM,AltoCM,GiroGrados,ElevGrados);
    const int32 activa=E.Capa;
    E.Capa=0;
    M& g=E.Piel[0];
    const Seguimiento normal;
    const auto& op=Enlace?*Enlace:normal;
    if(s.Fase==1){
        Tejido::Lente(s,CentroCM,AltoCM,GiroGrados,ElevGrados,op.Cerca,Enlace?op.VistaDeLaLupa:0.);
        if(op.Esqueleto){
            for(int lado:{-1,1}){MedioEsternon(g,s,lado);Costillas(g,s,lado);}
            const auto b=Esternon(AstraInstantePiel::Nivel);
            const V punto=s.Hueso(1,.01,b.Frente+.11,AstraInstantePiel::Nivel);
            for(int j=-7;j<=7;++j){
                const double z=AstraInstantePiel::Nivel+j*.86;
                E.Tubo({s.Hueso(1,0.,Esternon(z).Frente+.13,z),s.Hueso(1,0.,Esternon(z+.44).Frente+.13,z+.44)},.067,0xFFDB87,8);
            }
            E.Bola(punto,V(.307,.159,.307),0x5FF6D3,FRotator::ZeroRotator,16);
            CentroCM=punto;AltoCM=24.6;GiroGrados=-90.;ElevGrados=9.;
            E.Capa=activa;return;
        }
    }
    const bool dentro=s.Fase==3;
    if(s.Brecha>.00001||s.Transparente()){
        Mediastino(g,s);
#if __has_include("AstraInjerto.h")
        AstraInjerto::EnTorax(E,s.T,s.Fase==4);
        E.Capa=0;
#endif
        Saco(E,s);
        GuiaFrenico(E,s);
    }
    const int reserva=dentro?42000:s.Partes>.0001?80000:53000;
    g.V.Reserve(g.V.Num()+reserva);g.N.Reserve(g.N.Num()+reserva);
    g.C.Reserve(g.C.Num()+reserva);g.I.Reserve(g.I.Num()+6*reserva);
    for(int lado:{-1,1}){
        if(!dentro)Superficie(g,s,lado);
        if(dentro||s.Partes>.0001){
            MedioEsternon(s.Transparente()?E.Piel[1]:g,s,lado);
            Costillas(g,s,lado);
        }
    }
    if(s.Fase==2&&s.Brecha>.00001&&AstraParedVascular::Disponible())
        AstraParedVascular::ContraPared(g,s.Brecha,s.T,s.Aire);
    else if(dentro||s.Brecha>.00001)Vasos(g,s);
    if(!dentro){
        ReferenciaMedia(E,s);
        LineaMedia(g,s);
    }
    if(s.Fase==1){
        const double sangre=op.Visible<0.?AstraInstantePiel::Punto(s.U):op.Visible;
        Tejido::Hendidura(g,s);
        Tejido::Herramienta(E,g,s);
        Tejido::Halo(E,s,op.Cerca,op.Plano,sangre,op.Detalle);
        Tejido::Apoyo(E,g,s,op);
        if(!op.Mapa)Tejido::Nombres(E,s,op.Cerca,op.Plano,sangre);
    }
    if(s.Fase==6||s.Fase==2)Division(g,s);
    if(s.Fase==6){const int inicio=g.C.Num();Sierra(E,g,s);HerramientaQ(g,inicio,s);}
    if(s.Fase==6)IndicadorPlano(E,s);
    if(s.Fase==2||s.Fase==7){const int inicio=g.C.Num();Separador(E,g,s);HerramientaQ(g,inicio,s);}
    if(s.Fase==4){DrenajeVisible(E,s);Cierre(E,s);}
    Rotular(E,s);
    E.Capa=activa;
}
}

#include "AstraPielTorax.inl"
