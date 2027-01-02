// Incluir al final de AstraCoronariaFocal.cpp, fuera de su espacio de nombres.
// Datos en coordenadas del atlas. Lectura educativa de vasos y ultrasonido.
#include "AstraInjerto.h"
#include "AstraLatido.h"
#include "AstraAccesoTorax.h"

namespace AstraInjerto
{
FVector SalidaAlta(){return FVector(2.959,1.941,54.200);}
namespace GeometriaPuente
{
namespace CF=AstraCoronariaFocal::Detalle;
using V=FVector;
using Piel=FAstraPiel;
using Color=FColor;
constexpr double Pi=3.14159265358979323846;
constexpr double Tau=Pi*2.;
constexpr double Lesion=5.275;
constexpr double UnionDA=7.20;
constexpr double Semieje=.173;
// Estaciones en la parte proximal del trayecto. Aquí la pulsación distal no
// afecta al punto de medida ni al corte usado para comparar radios.
constexpr double SitioSensor=5.70;
constexpr double SitioCalibre=6.410;
constexpr double Relacion=.80;
constexpr int32 Muestras=16;
constexpr uint32 Cian=0x76F6E2;
constexpr uint32 Calido=0xFFD68B;
constexpr uint32 Blanco=0xEAFAF7;
constexpr uint32 Rosa=0xFFA296;
inline double S(double a,double b,double x){return CF::Suave(a,b,x);}
inline double K(double x){return CF::Unitaria(x);}
inline double F(double x){return CF::Frac(x);}
inline double Sq(double x){return x*x;}
inline double L(double a,double b,double t){return a+(b-a)*t;}
inline V L(V a,V b,double t){return a+(b-a)*t;}
inline V Unidad(V p){return p.GetSafeNormal(1.e-15);}
inline V Perp(V p,V t){return Unidad(p-t*(t|p));}
inline Color T(uint32 rgb,uint8 familia=241){return CF::Material(CF::Pigmento(rgb),familia);}
inline Color Mez(Color a,Color b,double t){return CF::Mezcla(a,b,K(t));}
inline Color Luz(Color a,double t){return CF::Luz(a,t);}
inline double Tiempo(double t){return std::isfinite(t)?t:0.;}

struct Nodo
{
    double s;
    V p,d;
    double r;
};
// Intersecciones en Arco de la pieza 1081, ajustadas al centro de sus contornos.
// d es el desplazamiento del mismo corte en el máximo del ciclo de coronaria_focal.bin.
static const Nodo EjeDA[]={

    {-0.050,V(3.458077,2.207003,47.560122),V(-0.083231,0.031327,-0.023070),0.184488},
    {0.200,V(3.681726,2.308636,47.509013),V(-0.103196,0.031891,-0.028869),0.179894},
    {0.450,V(3.899205,2.424535,47.462168),V(-0.123790,0.031058,-0.034796),0.177489},
    {0.700,V(4.104154,2.557046,47.416607),V(-0.144704,0.027994,-0.041383),0.177512},
    {0.950,V(4.292868,2.710913,47.358833),V(-0.166290,0.023085,-0.048396),0.174677},
    {1.200,V(4.453977,2.884821,47.284380),V(-0.185647,0.013630,-0.054530),0.167885},
    {1.450,V(4.598474,3.072644,47.205228),V(-0.202958,0.001106,-0.060980),0.167372},
    {1.700,V(4.715239,3.274795,47.111730),V(-0.216139,-0.013494,-0.064043),0.163527},
    {1.950,V(4.821001,3.479999,47.016072),V(-0.229036,-0.028768,-0.068117),0.160657},
    {2.200,V(4.886686,3.691944,46.902974),V(-0.232928,-0.045843,-0.067923),0.156011},
    {2.450,V(4.934436,3.902658,46.778888),V(-0.233389,-0.064038,-0.067404),0.154592},
    {2.700,V(4.942475,4.113037,46.641515),V(-0.228770,-0.080774,-0.063529),0.151904},
    {2.950,V(4.948518,4.323212,46.505319),V(-0.224019,-0.098083,-0.060200),0.150405},
    {3.200,V(4.978453,4.495118,46.335475),V(-0.219692,-0.113238,-0.055686),0.147006},
    {3.450,V(5.034627,4.655971,46.154089),V(-0.217363,-0.125972,-0.050228),0.142431},
    {3.700,V(5.096945,4.837390,45.991759),V(-0.215022,-0.139799,-0.045428),0.144608},
    {3.950,V(5.153739,5.024437,45.835175),V(-0.212054,-0.154450,-0.040912),0.143143},
    {4.200,V(5.195432,5.218100,45.681261),V(-0.208686,-0.170113,-0.036956),0.137375},
    {4.300,V(5.206964,5.299870,45.622891),V(-0.207461,-0.176845,-0.035737),0.136344},
    {4.400,V(5.216695,5.383224,45.565848),V(-0.205952,-0.182961,-0.033854),0.134908},
    {4.500,V(5.227311,5.465765,45.509190),V(-0.203866,-0.188957,-0.031648),0.133705},
    {4.600,V(5.237484,5.548823,45.454286),V(-0.201982,-0.195169,-0.029738),0.131508},
    {4.700,V(5.248123,5.632202,45.400150),V(-0.200026,-0.201667,-0.028025),0.129195},
    {4.800,V(5.258666,5.714999,45.345960),V(-0.197962,-0.208354,-0.026417),0.127347},
    {4.900,V(5.263334,5.795308,45.288806),V(-0.194968,-0.214509,-0.024056),0.123540},
    {5.000,V(5.266228,5.858068,45.212938),V(-0.192845,-0.218785,-0.020806),0.126554},
    {5.100,V(5.270167,5.907169,45.125030),V(-0.190236,-0.221996,-0.016747),0.130871},
    {5.200,V(5.275244,5.956103,45.037801),V(-0.187138,-0.225335,-0.012617),0.134239},
    {5.275,V(5.279842,5.992430,44.971148),V(-0.184757,-0.227486,-0.009329),0.135536},
    {5.400,V(5.294486,6.054316,44.863354),V(-0.181361,-0.231793,-0.004408),0.135512},
    {5.500,V(5.302194,6.101724,44.775850),V(-0.178797,-0.234216,-0.000105),0.135525},
    {5.600,V(5.306246,6.147829,44.687782),V(-0.176104,-0.237023,0.004061),0.137654},
    {5.700,V(5.302104,6.181767,44.594297),V(-0.172334,-0.239171,0.008849),0.136394},
    {5.800,V(5.299009,6.218728,44.502282),V(-0.168965,-0.241427,0.013458),0.136171},
    {5.900,V(5.296051,6.257448,44.410766),V(-0.165723,-0.243827,0.017984),0.136818},
    {6.000,V(5.292425,6.297648,44.319345),V(-0.162582,-0.246042,0.022571),0.137215},
    {6.100,V(5.290969,6.337675,44.227665),V(-0.159194,-0.248620,0.027113),0.137064},
    {6.200,V(5.290426,6.377548,44.135763),V(-0.155590,-0.250947,0.031833),0.137265},
    {6.300,V(5.291842,6.416123,44.042527),V(-0.153034,-0.252752,0.036402),0.137602},
    {6.400,V(5.296645,6.449965,43.948558),V(-0.149791,-0.254958,0.041048),0.138041},
    {6.500,V(5.302989,6.482765,43.854600),V(-0.146887,-0.256488,0.045797),0.138570},
    {6.600,V(5.313559,6.508668,43.759309),V(-0.144732,-0.257449,0.050407),0.137530},
    {6.700,V(5.324934,6.523815,43.661457),V(-0.142274,-0.257612,0.055391),0.135729},
    {6.800,V(5.341910,6.528988,43.562951),V(-0.140522,-0.257585,0.060140),0.135565},
    {6.900,V(5.371440,6.527236,43.466297),V(-0.139910,-0.256335,0.064654),0.136803},
    {7.000,V(5.403866,6.525139,43.371790),V(-0.138941,-0.254273,0.069464),0.138025},
    {7.100,V(5.436049,6.525204,43.278437),V(-0.139014,-0.252695,0.073598),0.139147},
    {7.200,V(5.468127,6.523620,43.185448),V(-0.138438,-0.250669,0.078126),0.139232},
    {7.300,V(5.494947,6.534269,43.090740),V(-0.137311,-0.250129,0.082655),0.137079},
    {7.400,V(5.512064,6.540452,42.991791),V(-0.137093,-0.246832,0.087420),0.138038},
    {7.500,V(5.517874,6.542794,42.891662),V(-0.134907,-0.245664,0.092663),0.142243},
    {7.600,V(5.512752,6.543442,42.792327),V(-0.131561,-0.244679,0.098239),0.144753},
    {7.700,V(5.498048,6.546669,42.692441),V(-0.126647,-0.246478,0.103789),0.147026},
    {7.800,V(5.477570,6.557877,42.594390),V(-0.122845,-0.244862,0.109585),0.147560},
    {7.900,V(5.453207,6.571326,42.499194),V(-0.118698,-0.244062,0.115261),0.146897},
    {8.000,V(5.431773,6.588668,42.403158),V(-0.114597,-0.243966,0.120837),0.143864},
    {8.100,V(5.411473,6.606301,42.306821),V(-0.110778,-0.243539,0.126406),0.141706},
    {8.200,V(5.393916,6.628161,42.210358),V(-0.107683,-0.242995,0.131804),0.137977},
    {8.300,V(5.384490,6.646306,42.111946),V(-0.103788,-0.242577,0.137441),0.131889},
    {8.400,V(5.391028,6.661397,42.013070),V(-0.100707,-0.242821,0.142723),0.129926},
    {8.500,V(5.403729,6.675184,41.913301),V(-0.099369,-0.240800,0.147881),0.125629},
    {8.600,V(5.420151,6.685548,41.815499),V(-0.097714,-0.238717,0.153042),0.119668},
    {8.820,V(5.457591,6.690111,41.599222),V(-0.095467,-0.235118,0.163625),0.110807},
    {9.040,V(5.470010,6.645420,41.388973),V(-0.092568,-0.226349,0.174792),0.105620},
    {9.260,V(5.465930,6.540470,41.193266),V(-0.091291,-0.213968,0.185367),0.102684},
    {9.480,V(5.467655,6.416396,41.011625),V(-0.091984,-0.200368,0.194674),0.101627},
    {9.700,V(5.522276,6.276492,40.850892),V(-0.096188,-0.185201,0.201507),0.098568},
    {9.920,V(5.625222,6.139641,40.715122),V(-0.103793,-0.172399,0.206270),0.094680},
    {10.140,V(5.710948,6.011291,40.561949),V(-0.110792,-0.159474,0.211569),0.090158},
    {10.360,V(5.746614,5.863796,40.401107),V(-0.113959,-0.144419,0.219367),0.081980},
    {10.580,V(5.802449,5.712155,40.256706),V(-0.119154,-0.130154,0.225821),0.077744},
    {10.800,V(5.896717,5.550609,40.140567),V(-0.129122,-0.115571,0.228001),0.069846},
    {11.020,V(6.046351,5.402970,40.077082),V(-0.142037,-0.104114,0.227318),0.065048},
    {11.240,V(6.244688,5.328426,40.022502),V(-0.156973,-0.098660,0.224133),0.055594},
    {11.360,V(6.355104,5.287801,39.998875),V(-0.165001,-0.095576,0.222824),0.035882},
};
inline V Hermite(V a,V b,V va,V vb,double u)
{
    return L(a,b,u*u*(3.-2.*u))+(va*(1.-u)-vb*u)*(u*(1.-u));
}
inline Nodo Muestra(const Nodo* nodos,int32 cuenta,double s,double pulso)
{
    int32 i=0,j=cuenta-1;
    while(j-i>1){const int32 m=(i+j)/2; if(nodos[m].s>s)j=m;else i=m;}
    const Nodo& a=nodos[i];const Nodo& b=nodos[j];const Nodo& z=nodos[i>0?i-1:i];
    const Nodo& c=nodos[j+1<cuenta?j+1:j];
    const double ds=b.s-a.s,u=K((s-a.s)/ds);
    const V va=(b.p-z.p)*(ds/(b.s-z.s)),vb=(c.p-a.p)*(ds/(c.s-a.s));
    const V d=L(a.d,b.d,u);
    return {s,Hermite(a.p,b.p,va,vb,u)+d*pulso,d,L(a.r,b.r,u)};
}
inline Nodo DA(double s,double pulso)
{
    return Muestra(EjeDA,int32(sizeof(EjeDA)/sizeof(EjeDA[0])),s,pulso);
}
struct Ruta
{
    TArray<Nodo> puntos;
    double fin=0.;
    void Punto(V p,double r,V d=V::ZeroVector)
    {
        if(puntos.Num()>0)fin+=(p-puntos.Last().p).Size();
        puntos.Add(Nodo{fin,p,d,r});
    }
    Nodo Leer(double s,double pulso)const{return Muestra(puntos.GetData(),puntos.Num(),s,pulso);}
    V Tangente(double s,double pulso)const{return Unidad(Leer(s+.015,pulso).p-Leer(s-.015,pulso).p);}
};
// Orientación según las normales, antes de la inversión de FAstraPiel::Cara.
inline void Tri(Piel& g,int32 a,int32 b,int32 c)
{
    const V n=(g.V[b]-g.V[a])^(g.V[c]-g.V[a]);
    if((n|n)<1.e-23)return;
    if((n|(g.N[a]+g.N[b]+g.N[c]))>=0.)g.Cara(a,b,c);
    else g.Cara(a,c,b);
}
inline void Par(Piel& g,int32 a,int32 b,int32 c,int32 d){Tri(g,a,b,c);Tri(g,a,c,d);}
template<class Generar>
static void Tela(Piel& g,int32 m,int32 n,Generar generar)
{
    const int32 b=g.V.Num();
    for(int32 i=0;i<=m;++i)
    {
        for(int32 j=0;j<=n;++j)
        {
            generar(i,j,double(j)/n);
            if(i==0 || j==0)continue;
            const int32 k=b+i*(n+1)+j;
            Par(g,k-n-2,k-n-1,k,k-1);
        }
    }
}
inline double Destello(double s,double t,double periodo)
{
    // La punta es corta, la estela es larga. Solo codifica sentido, no velocidad medida.
    const double q=F((s-t)/periodo+.78)-.78;
    return Sq(CF::Mayor(0.,1.-Sq(q*(q>0.?17.:4.3))));
}
struct Marco
{
    V p,t,a,n;
    double r,s;
    V Radio(double x)const{return a*std::cos(x)+n*std::sin(x);}
};
inline Marco EnDA(double s,double pulso)
{
    const Nodo c=DA(s,pulso);
    const V t=Unidad(DA(s+.035,pulso).p-DA(s-.035,pulso).p);
    // El eje lateral de la unión queda separado de la rama 1096 y del miocardio.
    const V a=Perp(L(-CF::U,V(-.46,.89,0.),S(5.66,6.87,s)),t);
    return {c.p,t,a,t^a,c.r,s};
}
inline V TangenteAlta(){return Unidad(V(-.294,.698,-1.));}
inline V OrigenETE(){return V(.050,-2.522,46.600);}
inline V NormalETE(){return Unidad(V(.1829,.2843,.9411));}
inline V ProyectaETE(V p){const V n=NormalETE();return p-n*((p-OrigenETE())|n);}
inline V SobreDA(double s,double pulso,double radio)
{
    const Marco f=EnDA(s,pulso);return f.p+f.n*radio;
}
// Marco de la superficie anterior, calculado sobre la pieza 1081 de la DA.
// En esta zona el eje transversal no coincide con el eje de llegada de la mamaria.
struct CampoAnterior
{
    V centro,t,n,a;
    CampoAnterior()
    {
        centro=DA(UnionDA,0.).p;
        t=Unidad(V(.057,.071,-.996));
        n=Perp(V(.2545,.9635,.0832),t);
        a=n^t;
    }
    V Lugar(double x,double s,double h)const{return centro+x*a+s*t+h*n;}
    V Local(V p)const{const V q=p-centro;return V(q|a,q|t,q|n);}
};
inline const CampoAnterior& Campo()
{
    static const CampoAnterior fijo;
    return fijo;
}
// Centros y pendientes locales de la superficie de la pieza miocárdica del atlas.
// Se evita superponer las zonas de contacto a la DA o a sus ramas adyacentes.
struct Asiento
{
    double x,s,h,dx,ds;
    V d;
    V Punto(double pulso)const{return Campo().Lugar(x,s,h)+d*pulso;}
    V Normal()const{return Unidad(Campo().n-Campo().a*dx-Campo().t*ds);}
};
static const Asiento Contactos[]={
    {-1.2970,-0.9000,-0.1249,+0.3831,+0.4792,V(-0.24625,-0.22786,+0.00374)},
    {-1.2970,-0.2600,+0.1111,+0.3846,+0.2958,V(-0.23365,-0.24326,+0.02996)},
    {-1.2970,+0.3800,+0.2358,+0.4510,+0.1005,V(-0.21956,-0.24980,+0.05953)},
    {-1.2970,+1.0200,+0.2400,+0.4281,-0.1563,V(-0.21001,-0.24124,+0.09290)},
    {+1.2840,-0.4900,+0.3739,+0.2515,+0.0073,V(-0.06126,-0.30796,+0.07735)},
    {+1.0950,+0.4930,+0.2398,+0.1415,-0.1069,V(-0.05306,-0.28290,+0.12257)},
    {+1.0950,+1.0470,+0.1164,-0.0254,-0.2117,V(-0.03019,-0.26426,+0.16320)},
    {+1.0950,+1.5800,-0.0508,-0.0988,-0.3415,V(-0.03499,-0.23387,+0.19450)}
};
struct RelojVentricular
{
    AstraLatido::Ciclo latido;
    RelojVentricular(){latido.Resolver();}
};
static const AstraLatido::Ciclo& Modelo()
{
    static const RelojVentricular basal;
    return basal.latido;
}
inline double Acortamiento(double segundos)
{
    const auto& c=Modelo();
    const double volumen=c.En(Tiempo(segundos)).V[AstraLatido::VI];
    return K((c.R.VTD-volumen)/CF::Mayor(c.R.VTD-c.R.VTS,.00001));
}
inline double AperturaAV(double segundos,bool izquierda)
{
    const auto& c=Modelo();
    const int32 zona=izquierda?AstraLatido::AI:AstraLatido::AD;
    // La valva acompaña el flujo. Se atenúa el salto discreto del modelo de
    // diodo ideal alrededor de las transiciones y se conserva el cierre.
    return .5*c.Valvula(zona,segundos)+.25*(c.Valvula(zona,segundos-.008)+c.Valvula(zona,segundos+.008));
}
struct Estado
{
    int32 fase;
    double u,tiempo,pulso,camino;
    bool puente,caso,y,torax,eco;
    bool circuito=false,red=false;
    // Paso 19 y su ampliación T. El resto de las
    // escenas, incluidos los laboratorios, conserva la ventana anterior.
    bool dosVias=false;
    double localizar=0.;
    double injertoT=0.,nativaT=0.,distalT=0.;
    // campo mantiene la DA a la vista durante la explicación exterior.
    // adherencia regula el movimiento del tejido próximo, sin detener el ventrículo.
    double campo=0.,adherencia=0.,cabezal=0.,libre=0.,unionVisible=1.,hilo=1.,pulsoGlobal=0.;
    double PulsoDA(double s)const
    {
        return L(pulsoGlobal,pulso,S(3.95,5.8,s)*S(10.68,9.14,s));
    }
    bool acabadoPared=false;
    double espasmo=0.,ventana=0.;
    double lesion=0.,abrirDA=0.,abrirUnion=0.,resaltar=0.,flujo=0.,riesgo=0.,sensor=0.;
    Estado(int32 f,double progreso,double segundos,bool enTorax=false)
        :fase(f),u(K(Tiempo(progreso))),tiempo(Tiempo(segundos)),pulso(CF::Contraccion(tiempo)),
         camino(CF::Desplazamiento(tiempo)),puente(f!=0 && f!=6 && f!=16),caso(f==8||f==9),y(f==9),
         torax(enTorax),eco(f==6||f==7||f==10||f==11)
    {
        lesion=caso?0.:1.;
        if(f==12||f==13)
        {
            espasmo=f==12?S(0.,.50,u):1.-S(.20,.69,u);
            ventana=f==12?S(.05,.32,u):1.;
            resaltar=1.;
        }
        if(eco)pulso=Acortamiento(tiempo);
        pulsoGlobal=pulso;
        injertoT=nativaT=distalT=camino;
        if(torax || eco)return;
        if(f==0)
        {
            abrirDA=S(.23,.438,u)*(1.-S(.78,.90,u));
            riesgo=1.-S(.0,.29,abrirDA);resaltar=1.;
        }
        if(f==1 || f==14 || f==15)
        {
            const double a=f==15?S(.08,.46,u):0.;
            unionVisible=f==15?S(.36,.54,u):0.;
            libre=1.-(.885*a+.115*unionVisible);
            hilo=f==15?S(.48,.84,u):0.;
            campo=f==1?S(.69,1.,u):1.;
            resaltar=1.;
            if(f==1)riesgo=1.-S(0.,.28,u);
            if(f==14)
            {
                cabezal=S(.08,.35,u);adherencia=S(.31,.435,u);
            }
            if(f==15)
            {
                // El encuadre ya excluye el instrumento al recuperar el latido
                // local. Se termina el plano del cabezal antes de esa transición.
                cabezal=1.-S(.81,.834,u);adherencia=1.-S(.836,.968,u);
            }
            pulso=pulsoGlobal*(1.-.84*adherencia);
        }
        if(f==2)
        {
            abrirUnion=S(.26,.58,u);
            campo=1.;resaltar=1.;flujo=S(.32,.65,u);
        }
        if(f==3)
        {
            abrirUnion=1.-S(.69,.99,u);abrirDA=S(.0,.115,u)*(1.-S(.69,.99,u));
            resaltar=1.;flujo=1.;
        }
        if(f==4){resaltar=1.;flujo=1.;sensor=S(.025,.204,u)*(1.-S(.846,.99,u));}
        if(f==5){resaltar=1.;flujo=1.;}
        if(f==16){resaltar=1.;riesgo=1.;}
        if(caso){resaltar=1.;flujo=1.;}
    }
};
inline void Trazar(Piel& g,const Ruta& ruta,double pulso,uint32 rgb,int32 pasos,int32 n,
                    double avance=0.,double intensidad=0.,uint32 luz=Blanco,double periodo=1.96,
                    bool cerrar=false,uint8 familia=241)
{
    if(ruta.puntos.Num()<2)return;
    const Color c=T(rgb,familia),l=T(luz,familia);
    const int32 b=g.V.Num();
    V a(1.,0.,0.);
    Nodo z{}; V t{},normal{};
    Tela(g,pasos,n,[&](int32 i,int32 j,double v)
    {
        if(j==0)
        {
            z=ruta.Leer(ruta.fin*i/pasos,pulso);
            t=ruta.Tangente(z.s,pulso);
            if(std::abs(a|t)>.98)a=V(0.,1.,0.);
            a=Perp(a,t);normal=t^a;
        }
        const double q=Tau*v;
        const V r=a*std::cos(q)+normal*std::sin(q);
        const double tono=.93+.068*std::sin(3.*q+z.s*1.6)+.036*std::sin(q*6.-z.s*4.7);
        g.Vertice(z.p+r*z.r,r,Mez(Luz(c,tono),l,intensidad*Destello(z.s,avance,periodo)));
    });
    if(cerrar)
    {
        for(int32 j=0;j<2;++j)
        {
            const int32 k=b+j*pasos*(n+1);
            for(int32 h=1;h<n-1;++h)
            {
                if(j)g.Cara(k,k+h,k+h+1);
                else g.Cara(k,k+h+1,k+h);
            }
        }
    }
}
static Ruta Subclavia(bool estrecha)
{
    Ruta r;
    r.Punto(V(2.173,-.892,53.),.394);
    r.Punto(V(2.198,-.843,53.5),.393);
    r.Punto(V(2.195,-.793,54.),.393);
    r.Punto(V(2.186,-.760,54.32),.390);
    r.Punto(V(2.173,-.725,54.61),estrecha?.312:.39);
    r.Punto(V(2.161,-.694,54.92),estrecha?.130:.39);
    r.Punto(V(2.161,-.662,55.12),estrecha?.101:.39);
    r.Punto(V(2.189,-.626,55.34),estrecha?.188:.39);
    r.Punto(V(2.27,-.55,55.72),.385);
    r.Punto(V(2.49,-.423,56.245),.384);
    r.Punto(V(2.90,-.242,56.731),.38);
    r.Punto(V(3.50,-.071,57.092),.38);
    r.Punto(V(4.10,.021,57.239),.38);
    r.Punto(V(4.70,.106,57.206),.38);
    r.Punto(V(5.30,.180,57.065),.38);
    r.Punto(V(5.90,.168,56.734),.38);
    r.Punto(V(6.50,.148,56.391),.38);
    r.Punto(V(7.38,.080,55.93),.37);
    r.Punto(V(8.42,-.185,55.42),.35);
    return r;
}
static Ruta Arco()
{
    Ruta r;
    // Continúa en la porción ascendente que ya contiene el archivo focal.
    r.Punto(V(.47,2.51,50.12),1.145);
    r.Punto(V(.54,2.437,50.82),1.127);
    r.Punto(V(.81,2.135,51.54),1.107);
    r.Punto(V(1.213,1.454,52.155),1.096);
    r.Punto(V(1.640,.460,52.496),1.077);
    r.Punto(V(2.029,-.689,52.565),1.047);
    r.Punto(V(2.299,-1.814,52.400),1.036);
    r.Punto(V(2.392,-2.744,51.929),1.032);
    r.Punto(V(2.407,-3.461,51.089),1.027);
    r.Punto(V(2.375,-3.77,50.15),1.01);
    return r;
}
static Ruta MamariaProximal(bool ciega)
{
    Ruta r;
    r.Punto(V(4.016,.212,57.20),.148);
    r.Punto(V(3.864,.377,56.70),.148);
    r.Punto(V(3.665,.621,56.20),.148);
    if(ciega){r.Punto(V(3.612,.706,56.05),.132);r.Punto(V(3.58,.751,55.97),.042);return r;}
    r.Punto(V(3.470,.932,55.70),.148);
    r.Punto(V(3.281,1.267,55.20),.148);
    r.Punto(V(3.112,1.602,54.70),.147);
    r.Punto(SalidaAlta()-TangenteAlta()*.11,.147);
    r.Punto(SalidaAlta(),.147);
    return r;
}
static V RaizY(){return V(2.868,5.866,49.005);}
static Ruta Safena()
{
    Ruta r;
    r.Punto(V(.73,3.55,49.57),.201);
    r.Punto(V(.861,4.32,49.625),.209);
    r.Punto(V(1.672,5.195,49.428),.203);
    r.Punto(RaizY(),.197);
    r.Punto(V(4.155,6.036,48.17),.192);
    r.Punto(V(5.017,6.056,47.135),.187,V(-.024,-.024,0.));
    r.Punto(V(5.906,6.138,45.860),.182,V(-.117,-.106,0.));
    r.Punto(V(6.276,6.412,44.530),.178,V(-.194,-.20,.008));
    r.Punto(V(6.315,6.612,43.491),.174,V(-.221,-.204,.055));
    r.Punto(V(6.835,6.623,42.935),.165,V(-.237,-.215,.078));
    r.Punto(V(7.570,5.861,42.566),.16,V(-.264,-.168,.09));
    r.Punto(V(8.046,4.556,42.36),.159,V(-.324,-.062,.11));
    r.Punto(V(8.065,3.392,42.048),.152,V(-.338,.014,.12));
    r.Punto(V(7.882,2.614,41.561),.143,V(-.34,.064,.124));
    r.Punto(V(7.541,2.297,41.353),.118,V(-.339,.0999,.1288));
    return r;
}

// Unión término-lateral. El orificio se define en la pared de la DA, una vez
// para el exterior y otra para la luz. El último anillo del injerto reutiliza
// esas dos curvas. No hay discos enfrentados ni tubos cerrados que se crucen.
struct MarcoVaso
{
    Marco f;
    double h=0.,c=Pi*.5,placa=0.,encaje=0.;
    Color pared{},luz{};
    double espasmo=0.;
    double opuesto=-1.;
    double Derecha()const{return opuesto<0.?c:opuesto;}
};
struct Extremos
{
    V ext,interior,n;
};
inline double Apertura(double u){return .5*Pi*(1.-K(u));}
inline double AnguloPuente(const Estado& e)
{
    if(!e.dosVias)return Apertura(e.abrirUnion);
    // Una ventana central conserva los dos hombros externos donde se
    // ve cosida la mamaria. Antes de cubrir la DA se cierra el injerto.
    return Apertura(S(.18,1.,e.abrirUnion)*(1.-.50*S(.0,.087,e.u)));
}
inline double AnguloReborde(const Estado& e)
{
    const double c=AnguloPuente(e);
    return e.dosVias?CF::Mayor(c,1.215*S(.0,.050,e.u)):c;
}
inline double BiselInterior(double s)
{
    // El injerto entra oblicuo. Si ambos perímetros coinciden en todas
    // las estaciones longitudinales, la pared se invierte en el talón.
    // Se empareja la luz con estaciones un poco más distales de la
    // misma DA. No varían su eje, radio ni estrechez. En la punta, cero.
    const double talon=UnionDA-Semieje;
    if(s<talon)return .086*S(talon-.30,talon,s);
    return .043*CF::Mayor(0.,1.-(s-UnionDA)/Semieje);
}
inline double AnguloBoca(double u,double c)
{
    // Una misma partición angular en ambas paredes, también cuando cambie
    // el corte. Los índices 16 y 48 coinciden con sus labios móviles.
    if(u<=.25)return 4.*u*c;
    if(u>=.75)return Pi-4.*(1.-u)*c;
    return c+(Pi-2.*c)*(u-.25)*2.;
}
inline double RadioLuz(double r){return CF::Menor(CF::R*CF::Esc,.75*r);}
inline Extremos Arteria(const Marco& f,double ang,double placa)
{
    const V n=f.Radio(ang);
    const double k=CF::Mayor(0.,std::cos(ang));
    return {f.p+n*f.r,f.p+n*RadioLuz(f.r)-f.a*(placa*k*k),n};
}
struct Encuentro
{
    Marco eje;
    double pulso;
    V llegada,lateral,frente,centro;
    explicit Encuentro(double valor):eje(EnDA(UnionDA,valor)),pulso(valor)
    {
        llegada=Unidad(eje.t*.763-eje.a*.647);
        frente=eje.n;
        lateral=frente^llegada;
        centro=eje.p+eje.a*eje.r;
    }
    Extremos Borde(double ang,bool bisel=false)const
    {
        const double s=UnionDA+Semieje*std::cos(ang);
        const Marco marco=EnDA(s,pulso);
        const double h=std::asin(Relacion*std::sin(ang));
        Extremos r=Arteria(marco,h,0.);
        if(bisel)r.interior=Arteria(EnDA(s+BiselInterior(s),pulso),h,0.).interior;
        r.n=Unidad(r.n+(lateral*std::cos(ang)+frente*std::sin(ang))*1.45);
        return r;
    }
    Ruta Trayecto(bool y,double libre=0.)const
    {
        Ruta r;
        if(y)
        {
            r.Punto(RaizY(),.146);
            r.Punto(V(2.756,6.158,48.664),.145);
            r.Punto(V(2.704,6.331,48.16),.143);
        }
        else
        {
            r.Punto(SalidaAlta(),.147);
            r.Punto(SalidaAlta()+TangenteAlta()*.11,.147);
            r.Punto(V(2.818,2.300,53.700),.147);
            r.Punto(V(2.680,2.679,53.200),.147);
            r.Punto(V(2.539,3.086,52.700),.146);
            r.Punto(V(2.370,3.822,52.020),.146);
            r.Punto(V(2.326,4.697,51.209),.145);
            r.Punto(V(2.384,5.583,50.316),.144);
            r.Punto(V(2.545,6.147,49.378),.143);
            r.Punto(V(2.668,6.437,48.189),.142);
        }
        r.Punto(V(2.868,6.907,47.115)+V(-.047,-.067,.005)*pulso,.141);
        r.Punto(V(3.21,7.408,46.224)+V(-.084,-.14,.020)*pulso,.139);
        r.Punto(V(3.66,7.650,45.476)+V(-.092,-.203,.046)*pulso,.136);
        r.Punto(V(4.208,7.586,44.698)+V(-.106,-.247,.062)*pulso,.132);
        // En la vista de exposición se deja el extremo libre separado del vaso.
        // La transición modifica las últimas estaciones del mismo trayecto.
        const auto& campo=Campo();
        const V desplazamiento=campo.a*.352-campo.t*.272+campo.n*.667;
        const V direccion=Unidad(-.41*campo.a+.849*campo.t+.34*campo.n);
        auto extremo=[&](double d,double radio)
        {
            const V delta=desplazamiento-(direccion-llegada)*CF::Menor(d,.383);
            r.Punto(centro-llegada*d+delta*(libre*S(1.42,.26,d)),radio);
        };
        extremo(1.073,.124);
        extremo(.654,.114);
        extremo(.368,.111);
        extremo(.158,.111);
        extremo(0.,eje.r*Relacion);
        return r;
    }
};
// Un trazador proximal se refiere al arco medido desde la subclavia. Uno
// distal sigue la unión móvil. Las dos expresiones son inversas en la zona
// intermedia, incluso si el reloj cambia de signo o se detiene.
inline double DeltaArco(const Ruta& r)
{
    static const double reposo=Encuentro(0.).Trayecto(false).fin;
    return r.fin-reposo;
}
inline double ArcoConLatido(const Ruta& r,double distancia)
{
    const double delta=DeltaArco(r);
    return distancia+delta*K((distancia-2.60)/(2.50-delta));
}
inline double ArcoReposo(const Ruta& r,double distancia)
{
    return distancia-DeltaArco(r)*K((distancia-2.60)/2.50);
}
inline Extremos Perfil(const MarcoVaso& r,double a,const Encuentro* entrada,bool bisel=false,const Marco* interno=nullptr)
{
    if(!entrada)
    {
        Extremos x=Arteria(r.f,a,r.placa);
        if(interno)x.interior=Arteria(*interno,a,r.placa).interior;
        return x;
    }
    const V n=r.f.Radio(a);
    // En el ejemplo de vasoespasmo la pared se repliega. Se conserva el
    // área del anillo de la pared en la sección ideal y varía la de la luz.
    const double interna=r.f.r*.739;
    const double paso=interna*(1.-.705*r.espasmo);
    const double externa=std::sqrt(Sq(r.f.r)-Sq(interna)+Sq(paso));
    Extremos x{r.f.p+n*externa,r.f.p+n*paso,n};
    if(r.encaje>0.)
    {
        const Extremos y=entrada->Borde(a,bisel);
        const V centro=entrada->centro;
        x.ext+=r.encaje*(y.ext-centro-n*r.f.r);
        x.interior+=r.encaje*(y.interior-centro-n*(r.f.r*.739));
        x.n=Unidad(L(n,y.n,S(.48,1.,r.encaje)));
    }
    return x;
}
inline double Frente(const MarcoVaso& r,int32 j,double u)
{
    if(j==0)return L(-Pi,-r.h,u);
    if(j==1)return L(r.h,CF::Mayor(r.h,r.c),u);
    return L(Pi-r.Derecha(),Pi,u);
}
static void Conducto(Piel& g,const TArray<MarcoVaso>& arcos,const Encuentro* entrada,bool dosVias=false,double pulso=0.,bool acabadoPared=false)
{
    const int32 pasos=arcos.Num()-1;
    if(pasos<1)return;
    TArray<Marco> internos;
    if(dosVias&&!entrada)
    {
        internos.Reserve(arcos.Num());
        for(const MarcoVaso& r:arcos)
        {
            const double d=BiselInterior(r.f.s);
            internos.Add(d>0.?EnDA(r.f.s+d,pulso):r.f);
        }
    }
    auto forma=[&](int32 i,double a)
    {
        return Perfil(arcos[i],a,entrada,dosVias,internos.Num()?&internos[i]:nullptr);
    };
    // La cara que mira al observador retrocede de manera continua. Los dos
    // labios longitudinales se prolongan por el injerto, sin cerrar su boca.
    for(int32 sector=0;sector<3;++sector)
    {
        const int32 n=sector==0?(dosVias&&entrada?4:2)*Muestras:Muestras;
        const int32 b=g.V.Num();
        for(int32 i=0;i<=pasos;++i)
        {
            const MarcoVaso& r=arcos[i];
            const double corte=sector==2?r.Derecha():r.c;
            const bool visible=sector==0 || (corte>1.e-6 && (sector==2 || corte>r.h+1.e-7));
            for(int32 j=0;j<=n;++j)
            {
                const double u=double(j)/n;
                double a=Frente(r,sector,u);
                if(dosVias&&entrada&&sector==0&&r.encaje>0.)
                    a=L(a,-Pi+AnguloBoca(u,arcos[0].c),S(.58,1.,r.encaje));
                const Extremos x=forma(i,a);
                const double v=.941+.068*std::cos(3.*a+.76*r.f.s)+.029*std::sin(8.*a-4.26*r.f.s);
                Color pared=Luz(r.pared,v);
                Color interior=r.luz;
                if(dosVias)
                {
                    // El pliegue pertenece a la pared. No se superponen
                    // discos, ligaduras ni tubos a la luz comunicada.
                    const double distancia=entrada?arcos[0].f.s-r.f.s:
                        (std::abs(a)<1.35?.139*std::abs(std::sqrt(
                         Sq((r.f.s-UnionDA)/Semieje)+Sq(std::sin(a)/Relacion))-1.):1.);
                    const double borde=S(.066,.015,distancia),linea=S(.024,.0,distancia);
                    pared=Mez(pared,T(0xFFAB88),.54*borde);
                    pared=Mez(pared,T(0x973E37),.73*linea);
                    interior=Mez(interior,T(0x6E2935),.39*linea);
                }
                if(acabadoPared){
                    // Sólo cambia la cara exterior. Respetar el color de la luz,
                    // los bordes de corte y los trazadores de sangre de la vista doble.
                    if(entrada){
                        pared=Mez(pared,T(0xDF8179),.83);
                        pared.A=182;
                    }else{
                        pared=Mez(pared,T(0xB95A4A),.35);
                        pared.A=183;
                    }
                }
                g.Vertice(x.ext,x.n,pared);
                const double brillo=.76+.206*CF::Mayor(0.,-std::sin(a));
                g.Vertice(x.interior,-x.n,Luz(interior,brillo));
                if(!i||!j)continue;
                const MarcoVaso& anterior=arcos[i-1];
                if(!visible && ((sector==2?anterior.Derecha():anterior.c)<1.e-6 ||
                    (sector==1&&anterior.c<=anterior.h+1.e-7)))continue;
                const int32 k=b+2*(i*(n+1)+j),m=k-2*(n+1);
                Par(g,m-2,m,k,k-2);
                Par(g,m-1,m+1,k+1,k-1);
            }
        }
    }
    for(int32 lado=0;lado<2;++lado)
    {
        bool previo=false;
        for(int32 i=0;i<=pasos;++i)
        {
            const MarcoVaso& r=arcos[i];
            if(lado==0 && r.h>r.c+.000001){previo=false;continue;}
            const double corte=lado==0?r.c:r.Derecha();
            const double a=lado==0?corte:Pi-corte;
            const Extremos v=forma(i,a);
            const V normal=Unidad(r.f.n*std::cos(corte)-r.f.a*((lado==0?1.:-1.)*std::sin(corte)));
            const int32 b=g.V.Num();
            // Tres tonos distinguen la pared seccionada de la íntima y del relieve de la placa.
            const double espesor=(v.interior-v.ext).Size();
            const double w=entrada||(dosVias&&r.placa==0.)?0.:K((espesor-(r.f.r-RadioLuz(r.f.r)))/.065);
            const double d=CF::Menor(.74,.026/CF::Mayor(espesor,.001));
            const Color placa=Mez(T(0xF3BA8E,233),T(0xFFD665,233),w);
            const V sitios[]={v.ext,L(v.ext,v.interior,.18*d),L(v.ext,v.interior,d),L(v.ext,v.interior,.88),v.interior};
            const Color valores[]={T(0xFAC7A7,233),T(0xD56C52,233),T(0xA83D36,233),placa,T(0xFFDEB0,233)};
            for(int32 k=0;k<5;++k)
            {
                g.Vertice(sitios[k],normal,valores[k]);
                if(k>0 && previo && (corte<.5*Pi-1.e-5 || (lado==0?arcos[i-1].c:arcos[i-1].Derecha())<.5*Pi-1.e-5))
                    Par(g,b+k-6,b+k-5,b+k,b+k-1);
            }
            previo=true;
        }
    }
}

// En el circuito el tiempo acumulado puede seguir siendo positivo durante un
// retroceso. Las marcas son simétricas, sin flechas ni colas de signo prefijado.
inline double MarcaFlujo(const Estado& v,double s,double t,double periodo)
{
    if(!v.circuito)return Destello(s,t,periodo);
    periodo=4.*.336;
    const double d=std::remainder(s-t,periodo);
    return Sq(CF::Mayor(0.,1.-Sq(d/(.112*periodo))));
}
static void Principal(Piel& g,const Estado& e)
{
    const Color media=T(0xE16F51),lumen=T(0x82243C),brillo=T(Calido);
    TArray<MarcoVaso> anillos;
    anillos.Reserve(225);
    const double c=AnguloPuente(e);
    const double q=std::asin(Relacion*std::sin(c));
    const double ce=AnguloReborde(e);
    const double qe=std::asin(Relacion*std::sin(ce));
    auto Poner=[&](double s,double h)
    {
        const Marco f=EnDA(s,e.PulsoDA(s));
        const double k=CF::Abombamiento((s-Lesion)/CF::Esc)*CF::Esc*e.lesion;
        const double borde=S(.53,.29,std::abs(s-Lesion));
        const double cerca=S(.77,.34,std::abs(s-UnionDA));
        double corte=Apertura(e.abrirDA*S(.815,.472,std::abs(s-Lesion)));
        if(e.abrirUnion>0.)
        {
            const double x=S(1.04,.59,std::abs(s-UnionDA));
            corte=L(corte,L(.5*Pi,q,S(0.,e.dosVias?.18:.21,e.abrirUnion)),x);
        }
        const double avance=(e.circuito?1.12:3.58)*e.nativaT;
        const double trazo=MarcaFlujo(e,e.circuito?s-UnionDA:s,avance,1.37);
        const double peso=(1.-.48*e.lesion*S(5.2,5.39,s))*(1.-S(7.0,7.38,s));
        const double j=MarcaFlujo(e,s-UnionDA,e.distalT*(e.circuito?1.35:3.7),1.56)*S(7.05,7.5,s);
        Color p=Mez(media,T(0xE5A147),borde*.68*e.lesion);
        Color l=Mez(lumen,T(0xBB3B42),.32*std::sin(1.83*s)+.39);
        const double mostrar=e.caso?.0:e.flujo;
        p=Mez(p,brillo,trazo*peso*.76*mostrar);
        p=Mez(p,T(Cian),j*.67*mostrar);
        l=Mez(l,brillo,trazo*peso*.55*mostrar);
        l=Mez(l,T(Cian),j*.45*mostrar);
        if(e.puente && e.resaltar>0.)p=Mez(p,T(0xFFC391),e.resaltar*cerca*.15);
        MarcoVaso anillo{f,h,corte,k,0.,p,l};
        if(e.dosVias&&std::abs(s-UnionDA)<.65)
        {
            // Solo el labio que recibe la mamaria conserva más superficie.
            // Su límite en la boca coincide con el del injerto en movimiento.
            anillo.opuesto=corte;
            const double ala=CF::Menor(h+.54,qe+.135*S(qe,qe-.14,h));
            anillo.c=L(corte,CF::Mayor(corte,ala),S(.65,.222,std::abs(s-UnionDA)));
        }
        anillos.Add(anillo);
    };
    auto Serie=[&](double a,double b,int32 n)
    {
        for(int32 j=0;j<n;++j)Poner(L(a,b,double(j)/n),0.);
    };
    Serie(-.05,4.2,29);Serie(4.2,Lesion,40);Serie(Lesion,6.1,38);
    Serie(6.1,UnionDA-Semieje,29);
    const int32 cantidadBoca=(e.dosVias?4:2)*Muestras;
    for(int32 j=0;j<cantidadBoca;++j)
    {
        const double t=double(j)/cantidadBoca;
        const double a=e.dosVias?Pi-AnguloBoca(t,ce):Pi*(1.-t);
        Poner(UnionDA+Semieje*std::cos(a),e.puente?std::asin(Relacion*e.unionVisible*std::sin(a)):0.);
    }
    Serie(UnionDA+Semieje,8.52,34);Serie(8.52,11.36,29);
    Poner(11.36,0.);
    Conducto(g,anillos,nullptr,e.dosVias,e.pulso,e.acabadoPared);
    if(e.fase==15 && e.unionVisible>1.e-6 && e.unionVisible<.999999)
    {
        // Volumen de la pared en el breve intervalo de fusión explicativa.
        Tela(g,2,4*Muestras,[&](int32 i,int32,double u)
        {
            const double t=Tau*u;
            const auto f=EnDA(UnionDA+Semieje*std::cos(t),e.pulso);
            const double a=std::asin(Relacion*e.unionVisible*std::sin(t));
            const auto borde=Arteria(f,a,0.);
            const V n=Unidad(-f.t*std::cos(t)-f.Radio(a+.5*Pi)*std::sin(t));
            g.Vertice(L(borde.ext,borde.interior,.5*i),n,T(i==1?0xBA5849:0xF2B193,233));
        });
    }
}
static void Injerto(Piel& g,const Estado& e,const Encuentro& boca,const Ruta& r)
{
    const double c=AnguloPuente(e);
    const double ce=AnguloReborde(e);
    const double avance=(e.fase==8?-1.:1.)*e.injertoT*(e.circuito?1.35:3.7);
    const int32 n=int32(r.fin*10.)+24;
    TArray<MarcoVaso> anillos;
    anillos.Reserve(n+20);
    V frente=boca.frente;
    // Transporte desde la unión para no introducir giros entre anillos.
    auto Anillo=[&](double s)
    {
        const double distancia=r.fin-s;
        const Nodo z=r.Leer(s,0.);
        const V t=r.Tangente(s,0.);
        frente=Perp(frente,t);
        const double tramo=S(.95,3.08,s)*S(1.38,3.41,distancia);
        // La constricción central solicitada se reproduce de forma exacta.
        // Se conserva la ligera irregularidad del músculo fuera de ese tramo.
        const double lejos=S(.13,.46,std::abs(s-SitioCalibre));
        const double espasmo=e.espasmo*tramo*L(1.,.96+.04*std::sin(s*2.88),lejos);
        const double mostrar=e.ventana*S(.94,1.94,s)*S(1.41,2.41,distancia);
        const V visible=Perp(L(frente,Perp(V(.342,.925,.163),t),mostrar),t);
        const Marco f{z.p,t,visible^t,visible,z.r,s};
        const double h=S(.55,0.,distancia)*S(.0,.79,1.-e.libre);
        const double abrir=S(1.72,1.02,distancia);
        const double onda=MarcaFlujo(e,e.circuito?-ArcoReposo(r,distancia):-distancia,avance,1.56);
        Color p=Mez(T(0xE88469),T(0xFFAD71),e.resaltar*.48);
        const Color b=T(e.fase==8?0xFFE474:Cian);
        p=Mez(p,b,onda*.94*e.flujo);
        const Color sangre=Mez(T(0xA1283E),b,onda*.56*e.flujo);
        p=Mez(p,T(0xE68062),.45*espasmo);
        const double corte=L(.5*Pi,c,abrir)+(ce-c)*S(.206,.042,distancia);
        anillos.Add(MarcoVaso{f,0.,corte*(1.-mostrar),0.,h,p,sangre,espasmo});
    };
    for(int32 i=0;i<=n;++i)
    {
        const double distancia=i<=20?.032*i:L(.640,r.fin,double(i-20)/(n-20));
        const double s=r.fin-distancia;
        if(e.ventana>0. && i>20 && s<SitioCalibre && anillos.Last().f.s>SitioCalibre)
            Anillo(SitioCalibre);
        Anillo(s);
    }
    Conducto(g,anillos,&boca,e.dosVias,0.,e.acabadoPared);
    // El borde del extremo libre deja ver la pared y la luz. La cara terminal
    // se retira al terminar de compartir el borde interno y externo con la DA.
    if(e.libre>1.e-6)
    {
        const auto& anillo=anillos[0];
        Tela(g,3,4*Muestras,[&](int32 i,int32,double u)
        {
            const auto v=Perfil(anillo,Tau*u,&boca);
            const double k=i/3.;
            const V p=L(v.ext,v.interior,k)+anillo.f.t*(.0035*std::sin(Pi*k));
            const V bordeLibre=Unidad(anillo.f.t+v.n*(.57-1.14*k));
            g.Vertice(p,bordeLibre,T(i==0?0xE07967:i==1?0xF6BA9C:i==2?0xCB6555:0xECA184,233));
        });
    }
}

// En el corte de los dos aportes la hebra queda sujeta a las dos caras
// exteriores. Cada extremo se oculta dentro de su pared. Se representan
// los mismos 17 puntos ilustrativos de la escena contigua, con el grosor
// ampliado a escala de lectura. El interior queda libre para los trazadores.
static void SuturaDosVias(Piel& g,const Estado& v,const Encuentro& b,const Ruta& r,double alto)
{
    const double c=AnguloReborde(v);
    const double apertura=.5*Pi-CF::Menor(c,1.215);
    const double referencia=CF::Acota(.0051,.0106,alto*.00268);
    constexpr int32 pasos=16;
    auto pared=[&](double d,double ang)
    {
        const Nodo q=r.Leer(r.fin-d,0.);
        const Marco f{q.p,b.llegada,b.lateral,b.frente,q.r,q.s};
        const MarcoVaso anillo{f,0.,c,0.,S(.55,0.,d)};
        return Perfil(anillo,ang,&b);
    };
    for(int32 i=0;i<17;++i)
    {
        const double medio=(i+.62)*Tau/17.;
        const double margen=std::abs(std::remainder(medio-.5*Pi,Tau))-apertura;
        // Un punto del lado anterior solo se descubre cuando sus dos
        // extremos tienen pared. Los que pertenecen al corte se retiran.
        const double aparece=std::sin(medio)>0.?S(.062,.107,v.u):1.;
        const double vis=L(S(.183,.245,margen)*aparece,1.,S(.922,.948,v.u));
        if(vis<.04)continue;
        V centro[pasos+1],normal[pasos+1];
        double radio[pasos+1];
        for(int32 j=0;j<=pasos;++j)
        {
            const double z=2.*j/pasos-1.;
            const double ang=medio+.059*z;
            Extremos cara;
            if(j<pasos/2)
            {
                // Los últimos anillos de la mamaria son rectos y usan el
                // mismo marco transportado y el mismo encaje que Injerto.
                const double d=-.048*z;
                cara=pared(d,ang);
                // La dirección radial del tubo deja de ser la normal junto
                // al bisel. Usar las dos tangentes de la pared ya encajada.
                const V t=Unidad(pared(d+.0001,ang).ext-pared(d-.0001,ang).ext);
                const V a=Unidad(pared(d,ang+.001).ext-pared(d,ang-.001).ext);
                cara.n=Unidad(L(b.Borde(ang).n,Unidad(t^a),S(.0,.645,-z)));
            }else{
                const double s=UnionDA+(Semieje+.045*z)*std::cos(ang);
                const double h=std::asin((Relacion+.036*z)*std::sin(ang));
                cara=Arteria(EnDA(s,b.pulso),h,0.);
                cara.n=Unidad(L(b.Borde(ang).n,cara.n,S(.0,.59,z)));
            }
            normal[j]=cara.n;
            const double extremo=Sq(Sq(z));
            radio[j]=referencia*vis*(1.-.34*extremo);
            centro[j]=cara.ext+cara.n*(.80*radio[j]-CF::Mayor(.008,2.72*radio[j])*extremo);
        }
        V a=V::ZeroVector,n=V::ZeroVector;
        Tela(g,pasos,9,[&](int32 j,int32 k,double u)
        {
            if(k==0)
            {
                const V tangente=Unidad(centro[j<pasos?j+1:j]-centro[j>0?j-1:j]);
                n=Perp(normal[j],tangente);
                a=tangente^n;
            }
            const V radial=n*std::cos(Tau*u)+a*std::sin(Tau*u);
            const Color hilo=Mez(T(0x183953,255),T(0x5497BE,255),S(.03,1.,radial|normal[j]));
            g.Vertice(centro[j]+radial*radio[j],radial,hilo);
        });
    }
}

// Línea exterior de monofilamento representada con espesor ampliado.
// La parte visible sigue el contorno común y se oculta con la pared del corte.
static void Sutura(Piel& g,const Estado& v,const Encuentro& b,double alto)
{
    const double visible=S(3.82,2.51,alto);
    if(v.hilo<1.e-5 || visible<.001)return;
    constexpr int32 cantidad=17;
    const double delta=Tau/cantidad;
    const double recorte=Apertura(v.abrirUnion);
    for(int32 i=0;i<cantidad;++i)
    {
        const double zona=v.hilo*cantidad-i;
        if(zona<.001)continue;
        const double a0=(i+.29)*delta;
        const double k=S(.0,.65,zona);
        const double central=a0+delta*.33;
        const double distancia=std::abs(std::remainder(central-.5*Pi,Tau));
        const double recortado=.5*Pi-recorte;
        const double mostrar=(1.-S(.0,.085,v.abrirUnion)*
            S(recortado+.192,recortado-.041,distancia))*k*visible;
        if(mostrar<.025)continue;
        Ruta curva;
        for(int32 j=0;j<=10;++j)
        {
            const double t=j*.1;
            const double ang=a0+delta*(.65*t+.044*std::sin(Pi*t));
            const double x=std::cos(ang),y=std::sin(ang);
            const double h=std::asin(Relacion*y);
            const auto n=EnDA(UnionDA+Semieje*x,b.pulso);
            const V normal=n.Radio(h);
            const V borde=n.p+normal*n.r;
            const V salida=Unidad(n.t*x+n.Radio(h+.5*Pi)*y);
            const V inj=Unidad(b.lateral*x+b.frente*y);
            const double z=t*2.-1.;
            const V p=borde+(z<0.?b.llegada*(.046*z):salida*(.043*z));
            const V arriba=Unidad(L(inj,normal,S(.26,.74,t)));
            const double relieve=.0105-.015*Sq(Sq(z));
            const double r=.00495*mostrar*(.93+.08*std::sin(Pi*t));
            curva.Punto(p+arriba*relieve,r);
        }
        Trazar(g,curva,0.,0x336892,10,7,0.,0.,Blanco,1.,false,255);
    }
}


struct Hoja
{
    int32 indice;
    bool mitral;
    V cerrada,abierta;
};
// Mismos grupos de la revisión ACORON03. En cada valva se separan la base
// del anillo, el borde móvil y las cuerdas. Ejes ajustados a sus inserciones.
inline int32 CodigoAV(int32 i)
{
    if(i>=631&&i<2225)return 1937;
    if(i>=12428&&i<13222)return 1947;
    if(i>=2225&&i<3958)return 1938;
    if(i>=13222&&i<14261)return 1948;
    if(i>=14753&&i<15706)return 1951;
    return 0;
}
static Hoja PrepararValva(int32 i,int32 pieza,const CF::FArchivo& datos)
{
    const bool izquierda=pieza==1937||pieza==1947;
    const V punto=datos.Puntos[i].P;
    const V centro=izquierda?V(2.4647,-.4180,43.9644):V(-.9927,2.8089,43.9406);
    const V x0=izquierda?V(-.7343,.6664,-.1289):V(-.5883,.7363,-.3342);
    const V y0=izquierda?V(.1441,.3387,.9298):V(.0311,.4336,.9006);
    const V z0=izquierda?V(-.6633,-.6642,.3447):V(-.8081,-.5194,.2780);
    const double grados=pieza==1937?134.:pieza==1947?-46.:pieza==1938?141.:pieza==1948?-90.:11.;
    const double ang=grados*Pi/180.;
    const V eje=x0*std::cos(ang)+y0*std::sin(ang),lon=y0*std::cos(ang)-x0*std::sin(ang);
    const V delta=punto-centro;
    const double x=delta|eje,y=delta|lon,h=delta|z0,r=std::sqrt(Sq(x)+Sq(y));
    auto Peso=[&](int32 inicio,int32 fin,double radio)
    {
        double m=radio*radio;
        for(int32 j=inicio;j<fin;++j)
        {
            const V q=datos.Puntos[j].P-punto;
            if(std::abs(q.Z)>radio)continue;
            m=CF::Menor(m,q|q);
        }
        return S(0.,radio,std::sqrt(m));
    };
    const double anillo=S(1.61,.99,r),libre=S(1.81,.27,x);
    const double fijar=izquierda?(S(1.18,.53,x)*S(1.76,1.35,std::abs(y))):(S(1.52,.87,x)*S(1.77,1.37,r));
    const double angulo=S(1.81,.66,std::abs(y)),curvo=K(std::abs(y)/1.74);
    const double f=S(-3.8,-1.1,h)*Peso(0,357,1.25)*(.08+.92*Peso(izquierda?15706:17313,izquierda?17313:21114,.355));
    const double ajuste=pieza==1937?.289:pieza==1947?.235:pieza==1938?.135:pieza==1948?.50:.535;
    const double ap=(izquierda?.813:.747)*S(1.80,.44,r)*(.84+.16*angulo);
    const double cl=-ajuste*(1.-.22*Sq(curvo))-(izquierda?0.:.113*std::exp(-Sq((y-.05)/.41)));
    const double z=f*anillo*libre*(1.-.46*Sq(curvo));
    return {i,izquierda,eje*(f*cl*fijar)+z0*(.217*z),eje*(f*ap*anillo)-z0*(.647*z)};
}
struct FValvas
{
    TArray<Hoja> hojas;
    FValvas()
    {
        const auto& d=CF::Archivo();
        if(!d.Listo)return;
        hojas.Reserve(6200);
        for(int32 i=631;i<15706;++i)
        {
            const int32 codigo=CodigoAV(i);
            if(codigo)hojas.Add(PrepararValva(i,codigo,d));
        }
    }
};
inline V SegmentoVI(){return V(6.647,.902,44.288);}
inline double Movilidad(V p)
{
    return S(2.71,.96,(p-SegmentoVI()).Size());
}
static void ContrasteAV(Piel& g,int32 b,const Estado& e)
{
    static const FValvas hojas;
    const auto& datos=CF::Archivo();
    const double mitral=AperturaAV(e.tiempo,true);
    const double tricuspide=AperturaAV(e.tiempo,false);
    for(const Hoja& h:hojas.hojas)
    {
        const int32 q=b+h.indice;
        g.V[q]+=L(h.cerrada,h.abierta,h.mitral?mitral:tricuspide);
        const double cerca=K((h.cerrada-h.abierta).Size()/.46);
        const double peso=S(42.7,44.65,datos.Puntos[h.indice].P.Z)*.56+.44*cerca;
        const Color tejido=Mez(g.C[q],T(0x995048,234),.72*(1.-peso));
        g.C[q]=Mez(tejido,T(h.mitral?0xFFD79A:0xDCB79E,234),peso*(h.mitral?.74:.25));
        g.C[q].A=234;
        g.N[q]=V::ZeroVector;
    }
    for(int32 i=0;i<datos.Indices.Num();i+=3)
    {
        const int32 a=datos.Indices[i];
        if(!CodigoAV(a))continue;
        const int32 q=datos.Indices[i+1],r=datos.Indices[i+2];
        const V n=(g.V[b+q]-g.V[b+a])^(g.V[b+r]-g.V[b+a]);
        g.N[b+a]+=n;g.N[b+q]+=n;g.N[b+r]+=n;
    }
    for(const Hoja& h:hojas.hojas)
    {
        V& n=g.N[b+h.indice];
        n=(n|n)>1.e-18?Unidad(n):datos.Puntos[h.indice].N;
    }
}
struct Relieve
{
    V surco=V::ZeroVector,canal=V::ZeroVector;
    double brillo=1.,campo=0.;
};
struct Contexto
{
    TArray<Relieve> piel;
    Contexto()
    {
        const auto& datos=CF::Archivo();
        if(!datos.Listo)return;
        piel.Reserve(datos.Puntos.Num());
        for(const auto& x:datos.Puntos)
        {
            Relieve r;
            if(x.Tipo<=1)
            {
                const V p=x.P;
                // Textura fija al tejido, independiente de la cámara y del latido.
                const double fino=CF::Ruido(p.X*13.+p.Z*4.7,p.Y*12.7+p.Z*8.);
                const double veta=std::sin(9.*p.X+8.*p.Y+16.*p.Z+fino*1.6);
                r.brillo=.927+.114*fino+.028*veta;
            }
            if((x.Tipo==1||(x.Tipo>=2 && x.Pieza!=1081))
                && x.P.Z>=41.10 && x.P.Z<47.2 && x.P.Y>4.04 && x.P.X>3.60 && x.P.X<7.40)
            {
                // Se retira el lecho en la ventana didáctica para que el tejido
                // adyacente de la malla cerrada no tape el interior de la arteria.
                // Mezclar estaciones vecinas evita escalones cuando cambia la
                // estación más cercana. Las ramas conservan espesor en el surco.
                double peso=0.,arco=0.;
                V punto=V::ZeroVector,direccion=V::ZeroVector;
                for(const auto& a:EjeDA)
                {
                    if(a.s<4.1 || a.s>8.62)continue;
                    const V normal=Unidad(L(CF::Ojo,V(.834,.480,.268),S(5.68,6.78,a.s)));
                    const V delta=x.P-a.p;
                    const double z=delta|normal;
                    const double d=(delta|delta)-z*z;
                    if(d>1.18)continue;
                    const double w=std::exp(-14.8*(d+.09*z*z))*S(1.18,.89,d);
                    peso+=w;arco+=w*a.s;
                    punto+=a.p*w;direccion+=normal*w;
                }
                if(peso>1.e-10)
                {
                    const double s=arco/peso;
                    const V delta=x.P-punto*(1./peso);
                    const V n=Unidad(direccion*(1./peso));
                    const double h=delta|n;
                    const double b=(delta-n*h).Size();
                    const double retirar=S(.77,.328,b)*S(1.25,.86,h)*S(8.57,8.13,s)*S(4.21,4.61,s);
                    const double fondo=x.Tipo==1?.819*h+.459:.707*h+.346;
                    r.surco=-n*(retirar*CF::Mayor(0.,fondo));
                    r.brillo*=1.-retirar*.158;
                }
            }
            // Exposición local para la vista exterior de la unión. Los apoyos
            // quedan fuera del canal y la amplitud global permanece intacta.
            if(x.P.Z>39. && x.P.Z<47. && x.P.Y>3.)
            {
                const V q=Campo().Local(x.P);
                const double peso=S(2.86,1.61,std::abs(q.X))*S(3.08,1.92,std::abs(q.Y))*S(1.56,.66,std::abs(q.Z));
                r.campo=peso;
                if(x.Tipo==1 || x.Pieza>1081)
                {
                    const double abrir=S(.77,.245,std::abs(q.X))*S(1.68,.872,std::abs(q.Y))*S(.98,.72,q.Z);
                    const double fondo=x.Tipo==1?.82*q.Z+.155:.64*q.Z+.101;
                    r.canal=-Campo().n*(abrir*CF::Mayor(0.,fondo));
                }
            }
            piel.Add(r);
        }
        // En ramas muy finas, regularizar solo el desplazamiento del
        // descubrimiento didáctico. Así un pliegue del lecho no colapsa
        // las caras del vaso. Se calcula una sola vez al cargar el atlas.
        for(int32 paso=0;paso<6;++paso)
        {
            bool cambio=false;
            for(int32 j=0;j<datos.Indices.Num();j+=3)
            {
                const int32 k=datos.Indices[j];
                if(datos.Puntos[k].Tipo<2 || datos.Puntos[k].Pieza==1081)continue;
                const int32 l=datos.Indices[j+1],m=datos.Indices[j+2];
                V& a=piel[k].surco;V& b=piel[l].surco;V& c=piel[m].surco;
                if((a|a)+(b|b)+(c|c)<1.e-8)continue;
                const V d=datos.Puntos[l].P-datos.Puntos[k].P;
                const V f=datos.Puntos[m].P-datos.Puntos[k].P;
                const V antes=d^f,despues=(d+b-a)^(f+c-a);
                const double ref=antes|antes,area=despues|despues;
                if(ref<1.e-19 || (area>=.026*ref && area<=29.*ref))continue;
                const V normal=area>1.e-22?Unidad(despues):Unidad(antes);
                const V db=(f+c-a)^normal,dc=normal^(d+b-a),da=-db-dc;
                const double objetivo=std::sqrt(ref)*(area<ref?.198:5.);
                const double pasoArea=(objetivo-std::sqrt(area))/CF::Mayor(1.e-15,(da|da)+(db|db)+(dc|dc));
                a+=da*pasoArea;b+=db*pasoArea;c+=dc*pasoArea;
                cambio=true;
            }
            if(!cambio)break;
        }
    }
};
// El archivo ACORON03 cierra con seis triángulos el extremo de la aorta
// ascendente. En las vistas con arco retomamos su perímetro de ocho puntos.
static constexpr int32 AnilloAorta[]={21415,21416,21423,21430,21433,21428,21425,21414};
inline bool ArcoVisible(const Estado& e)
{
    return !e.torax && (e.fase<=1 || e.fase==4 || e.fase==5 || e.fase==7 || e.caso ||
                          e.fase==12 || e.fase==13 || e.fase==16 || e.localizar>0.);
}
inline bool BocaAorta(int32 i)
{
    return i>=21414 && i<=21433 && CF::Archivo().Puntos[i].P.Z>50.;
}
static V RadialAorta(V p)
{
    return Unidad(V(p.X-.47,p.Y-2.51,.038));
}
static void ContinuarArco(Piel& g,int32 base)
{
    if(!CF::Archivo().Listo)return;
    const Ruta ruta=Arco();
    const Color rojo=T(0xA94844);
    constexpr int32 n=32,m=55;
    V a(1.,0.,0.),t{},b{};Nodo z{};
    Tela(g,m,n,[&](int32 i,int32 j,double u)
    {
        if(j==0)
        {
            z=ruta.Leer(ruta.fin*i/m,0.);
            t=ruta.Tangente(z.s,0.);a=Perp(a,t);b=t^a;
        }
        const int32 l=base+AnilloAorta[(j/4)%8],h=base+AnilloAorta[(j/4+1)%8];
        const double q=Tau*u-.422,w=(j%4)*.25;
        const V radial=a*std::cos(q)+b*std::sin(q);
        const V inicio=L(g.V[l],g.V[h],w);
        const V tangente=V(-.019,-.052,1.);
        const double paso=S(0.,1.20,z.s);
        const V punto=L(inicio+tangente*z.s,z.p+radial*z.r,paso);
        const V normal=Unidad(L(RadialAorta(inicio),radial,paso));
        const Color c=Mez(Mez(g.C[l],g.C[h],w),Luz(rojo,.957+.043*std::cos(4.*q-z.s*1.5)),paso);
        g.Vertice(punto,normal,c);
    });
    // El extremo opuesto se reconoce como una sección de vaso.
    Tela(g,3,n,[&](int32 i,int32,double u)
    {
        const double q=Tau*u-.422;
        const V radial=a*std::cos(q)+b*std::sin(q);
        const V p=z.p+radial*(z.r*(i==0?1.:.81))-t*(i==2?.19:i==3?.71:0.);
        g.Vertice(p,i<2?t:-radial,T(i==0?0xB4493E:i==1?0xE99A82:0x632437));
    });
    const int32 fila=g.V.Num()-n-1;
    for(int32 j=1;j<n-1;++j)g.Cara(fila,fila+j,fila+j+1);
}
// Recorte plano para el sector ETE. Se interpola la arista de cada triángulo
// en el instante actual, sin desplazar el haz para seguir a la pared que late.
static void Recortar(Piel& g,int32 a,int32 b,int32 c,double da,double db,double dc)
{
    if(da<=0. && db<=0. && dc<=0.){g.Cara(a,b,c);return;}
    if(da>0. && db>0. && dc>0.)return;
    const int32 ii[]={a,b,c,a};
    const double dd[]={da,db,dc,da};
    int32 fila[5]={},cantidad=0;
    for(int32 j=0;j<3;++j)
    {
        const int32 p=ii[j],q=ii[j+1];
        if(dd[j]<=0.)fila[cantidad++]=p;
        if((dd[j]<=0.)==(dd[j+1]<=0.))continue;
        const double z=dd[j]/(dd[j]-dd[j+1]);
        fila[cantidad++]=g.V.Num();
        const V pos=L(g.V[p],g.V[q],z),normal=Unidad(L(g.N[p],g.N[q],z));
        g.Vertice(pos,normal,Mez(g.C[p],g.C[q],z));
    }
    for(int32 k=2;k<cantidad;++k)g.Cara(fila[0],fila[k-1],fila[k]);
}
// Apoyo local del vaso visible en dos_vias. El relieve y la oclusión se
// calculan sobre los vértices reales de ACORON03. No se crea una segunda
// superficie por debajo del vaso ni se toca la posición de su eje.
struct ApoyoDA
{
    struct Estacion{V q;double s,r;};
    struct Vecino
    {
        double distancia=1.e5,altura=0.,s=0.,radio=0.,escala=1.;
    };
    struct Punto
    {
        double delta=0.,sombra=0.,tono=0.,rama=0.;
        V normal=V::ZeroVector;
    };
    TArray<Punto> trama[2];

    static Vecino Cercano(const TArray<Estacion>& eje,V p)
    {
        Vecino r;
        for(int32 j=1;j<eje.Num();++j)
        {
            const auto& a=eje[j-1];const auto& b=eje[j];
            const V d=b.q-a.q,f=p-a.q;
            const double den=d.X*d.X+d.Y*d.Y;
            if(den<1.e-12)continue;
            const double u=K((d.X*f.X+d.Y*f.Y)/den);
            const double h=Sq(f.X-d.X*u)+Sq(f.Y-d.Y*u);
            if(h>=r.distancia)continue;
            r.distancia=h;r.altura=a.q.Z+d.Z*u;
            r.s=L(a.s,b.s,u);r.radio=L(a.r,b.r,u);
            r.escala=1.+d.Z*d.Z/den;
        }
        r.distancia=std::sqrt(r.distancia);r.escala=std::sqrt(r.escala);
        return r;
    }

    ApoyoDA()
    {
        const auto& datos=CF::Archivo();
        const auto& campo=Campo();
        for(int32 k=0;k<2;++k)
        {
            auto& m=trama[k];
            m.SetNum(datos.Puntos.Num());
            const Ruta r=Encuentro(double(k)).Trayecto(false);
            TArray<Estacion> ad,am;
            for(int32 j=0;j<=80;++j)
            {
                const double s=4.03+.06*j;
                const Nodo z=DA(s,k);
                ad.Add(Estacion{campo.Local(z.p),s,z.r});
            }
            for(int32 j=0;j<=60;++j)
            {
                const double d=.06*j;
                const Nodo z=r.Leer(r.fin-d,0.);
                am.Add(Estacion{campo.Local(z.p),d,z.r});
            }
            auto pos=[&](int32 j){const auto& x=datos.Puntos[j];return x.P+x.D*k;};
            for(int32 i=0;i<m.Num();++i)
            {
                const auto& x=datos.Puntos[i];
                if(x.Tipo!=1&&!(x.Tipo>=2&&x.Pieza>1081))continue;
                const V q=campo.Local(pos(i));
                if(std::abs(q.X)>=3.||q.Y<=-3.85||q.Y>=1.94||std::abs(q.Z)>=2.45)continue;
                const Vecino d=Cercano(ad,q);
                if(x.Tipo!=1)
                {
                    // Conservar el trayecto de las ramas pequeñas en la
                    // pared, salvo en la franja de la DA que se descubre.
                    // La pieza 1096 también pasa por detrás de la mamaria.
                    m[i].rama=.57*S(x.Pieza==1096?.52:.30,.10,d.distancia);
                    continue;
                }
                const Vecino a=Cercano(am,q);
                // La pared externa apoya en el lecho sin invadir la luz.
                // En la mamaria se conserva libre el trayecto hacia arriba.
                const double hd=d.altura-.922*d.radio*d.escala;
                const double ha=a.altura-.874*a.radio*a.escala;
                const double zona=S(4.17,4.57,d.s)*S(8.72,8.27,d.s);
                const double wd=S(.39,.139,d.distancia)*zona*S(.50,.29,std::abs(q.Z-hd));
                const double wa=S(.50,.135,a.distancia)*S(1.88,1.13,a.s)*S(.135,.56,a.s)*S(.53,.32,std::abs(q.Z-ha));
                const double cara=S(-.04,.29,x.N|campo.n);
                const double delta=CF::Acota(-.27,.27,L(L(q.Z,ha,wa),hd,wd)-q.Z)*cara;
                Punto& v=m[i];
                v.delta=delta;
                // El borde de la sombra se ensancha y pierde intensidad en
                // el tramo libre. Permanece adherido al tejido durante el latido.
                const double hueco=CF::Mayor(0.,ha-q.Z-delta);
                const double junto=zona*S(.54,.15,std::abs(q.Z+delta-hd));
                const double cerca=S(3.55,2.73,a.s)*S(.69,.14,std::abs(ha-q.Z-delta));
                const double sa=cerca*std::exp(-Sq(a.distancia/(a.radio+.068+.38*hueco)));
                const double sd=junto*std::exp(-Sq(d.distancia/(d.radio+.069)));
                v.sombra=K(cara*CF::Mayor(sd,.88*sa));
                v.tono=cara*CF::Mayor(junto*S(.53,.16,d.distancia),
                    .83*cerca*S(.42,.135,a.distancia)*S(1.94,.92,a.s));
            }
            // Una corrección común a cada triángulo impide invertir sus
            // caras, incluso en el fondo del surco interventricular.
            TArray<int32> cerca;
            for(int32 j=0;j<datos.Indices.Num();j+=3)
            {
                const int32 a=datos.Indices[j],b=datos.Indices[j+1],c=datos.Indices[j+2];
                if(datos.Puntos[a].Tipo==1 && (std::abs(m[a].delta)>.00001||
                   std::abs(m[b].delta)>.00001||std::abs(m[c].delta)>.00001))cerca.Add(j);
            }
            for(int32 paso=0;paso<21;++paso)
            {
                bool cambio=false;
                for(int32 j:cerca)
                {
                    const int32 a=datos.Indices[j],b=datos.Indices[j+1],c=datos.Indices[j+2];
                    const V u=pos(b)-pos(a),v=pos(c)-pos(a),n=u^v;
                    const double den=n|n;
                    if(den<1.e-18)continue;
                    // La variación del producto de áreas es lineal, pues
                    // los tres desplazamientos son paralelos a la misma normal.
                    const double db=(campo.n^v)|n,dc=(u^campo.n)|n,da=-db-dc;
                    const double actual=den+da*m[a].delta+db*m[b].delta+dc*m[c].delta;
                    if(actual>=.205*den&&actual<=3.1*den)continue;
                    const double pasoArea=(CF::Acota(.235*den,3.*den,actual)-actual)/
                        CF::Mayor(1.e-20,da*da+db*db+dc*dc);
                    m[a].delta+=da*pasoArea;m[b].delta+=db*pasoArea;m[c].delta+=dc*pasoArea;
                    cambio=true;
                }
                if(!cambio)break;
            }
            auto nuevo=[&](int32 j){return pos(j)+campo.n*m[j].delta;};
            for(int32 j:cerca)
            {
                const int32 a=datos.Indices[j],b=datos.Indices[j+1],c=datos.Indices[j+2];
                V n=(nuevo(b)-nuevo(a))^(nuevo(c)-nuevo(a));
                const V previo=(pos(b)-pos(a))^(pos(c)-pos(a));
                if((previo|(datos.Puntos[a].N+datos.Puntos[b].N+datos.Puntos[c].N))<0.)n=-n;
                m[a].normal+=n;m[b].normal+=n;m[c].normal+=n;
            }
            for(Punto& v:m)if((v.normal|v.normal)>1.e-18)v.normal=Unidad(v.normal);
        }
    }
};
static void Corazon(Piel& g,const Estado& e,double nivelCorte=20.)
{
    const auto& datos=CF::Archivo();
    if(!datos.Listo)return;
    static const Contexto base;
    const int32 b=g.V.Num();
    const int32 cuenta=datos.Puntos.Num();
    const bool cortar=e.eco && nivelCorte<8.;
    TArray<double> plano;
    if(cortar)plano.Reserve(cuenta);
    const Color region=T(0xC686AD,232),rama=T(0xFF9968),foco=T(0xB06168);
    const V normal=NormalETE(),emisor=OrigenETE();
    const ApoyoDA* apoyo=nullptr;
    if(e.dosVias){static const ApoyoDA tejido;apoyo=&tejido;}
    const double pesoApoyo=apoyo?S(.0,.075,e.u)*(1.-S(.927,1.,e.u)):0.;
    for(int32 i=0;i<cuenta;++i)
    {
        const auto& x=datos.Puntos[i];
        const auto& t=base.piel[i];
        const double cambio=e.fase==11?Movilidad(x.P):0.;
        const double k=L(e.pulsoGlobal,e.pulso,t.campo)*(1.-.88*cambio);
        V p=x.P+x.D*k;
        const double seccion=CF::Mayor(e.abrirDA,e.abrirUnion);
        p+=t.surco*seccion+t.canal*(e.campo*(1.-seccion));
        V n=ArcoVisible(e) && BocaAorta(i)?RadialAorta(p):Unidad(L(x.N,x.N0,k));
        Color color=CF::Realce(x);
        if(apoyo&&x.Tipo==1)
        {
            const auto& a=apoyo->trama[0][i];const auto& b1=apoyo->trama[1][i];
            const double d=L(a.delta,b1.delta,k);
            p=L(p,x.P+x.D*k+Campo().n*d,pesoApoyo);
            const V superficie=L(a.normal,b1.normal,k);
            if((superficie|superficie)>.01)
                n=Unidad(L(n,superficie,pesoApoyo*.82*S(.0,.049,std::abs(d))));
            const double tono=L(a.tono,b1.tono,k)*pesoApoyo;
            if(tono>.001)
                color=Mez(color,T(0xBC7053,232),tono*(.265+.285*CF::Ruido(
                    x.P.X*12.7+x.P.Y*11.5,x.P.Z*11.4+x.P.X*9.8)));
            color=Luz(color,1.-.77*pesoApoyo*L(a.sombra,b1.sombra,k));
        }
        if(apoyo&&x.Tipo>=2&&x.Pieza>1081)
        {
            const double nivelRama=L(apoyo->trama[0][i].rama,apoyo->trama[1][i].rama,k);
            p+=t.surco*((nivelRama-seccion)*pesoApoyo);
        }
        if(x.Tipo==1 && e.riesgo>.0)color=Mez(color,region,e.riesgo*x.Peso*(.61+.065*std::sin(4.*e.tiempo)));
        if(x.Tipo==3 && !e.caso && e.fase!=16)color=Mez(color,rama,.31*Destello(x.Arco,e.camino*3.58,1.37));
        if(e.eco && x.Tipo==0 && x.P.Y<.85)color=Mez(color,foco,.24);
        if(e.fase==11 && x.Tipo==1)color=Mez(color,T(0xE9AD55,232),cambio*.55);
        const double atenuar=1.-e.resaltar*(x.Tipo<=1?.147:.105);
        g.Vertice(p,n,Luz(color,atenuar*t.brillo));
    }
    if(e.eco)ContrasteAV(g,b,e);
    if(cortar)for(int32 i=0;i<cuenta;++i)plano.Add(((g.V[b+i]-emisor)|normal)-nivelCorte);
    for(int32 i=0;i<datos.Indices.Num();i+=3)
    {
        const int32 a=datos.Indices[i],q=datos.Indices[i+1],c=datos.Indices[i+2];
        if(datos.Puntos[a].Pieza==1081 && !e.eco)continue;
        if(ArcoVisible(e) && BocaAorta(a) && BocaAorta(q) && BocaAorta(c))continue;
        if(cortar)Recortar(g,b+a,b+q,b+c,plano[a],plano[q],plano[c]);
        else g.Cara(b+a,b+q,b+c);
        if(e.riesgo>.05 && datos.Puntos[a].Tipo==1)
        {
            CF::FCorteTerritorial borde;
            borde.Arista(datos.Puntos[a],datos.Puntos[q],g.V[b+a],g.V[b+q]);
            borde.Arista(datos.Puntos[q],datos.Puntos[c],g.V[b+q],g.V[b+c]);
            borde.Arista(datos.Puntos[c],datos.Puntos[a],g.V[b+c],g.V[b+a]);
            borde.Dibujar(g,T(0xF4CBA1),e.riesgo*.017);
        }
    }
}
static void Flecha(Piel& g,V p,V t,V mirada,double grande,uint32 rgb)
{
    if(grande<.002)return;
    const V n=Perp(mirada,t),a=Unidad(n^t);
    // Indicador de lectura en la superficie. La estela interior se dibuja por separado.
    const V punta=p+t*(1.48*grande),cola=p-t*(.55*grande);
    for(int32 j:{-1,1})
    {
        const int32 i=g.V.Num();
        const V ala=cola+a*(j*.98*grande);
        const Color c=T(rgb,255);
        g.Vertice(punta,n,c);
        g.Vertice(ala,n,c);
        g.Vertice(ala-t*(.54*grande),n,c);
        g.Vertice(punta-t*(.74*grande),n,c);
        Par(g,i,i+1,i+2,i+3);
    }
}
static void Indicar(Piel& g,const Ruta& r,double t,double pulso,V mirada,double escala,uint32 rgb,int32 signo,double inicio=0.)
{
    const double avance=signo*t*3.70+inicio;
    for(double s=F(avance/2.12)*2.12;s<r.fin;s+=2.12)
    {
        const Nodo v=r.Leer(s,pulso);
        const V eje=r.Tangente(s,pulso)*signo;
        const V frente=Perp(mirada,eje);
        const double limite=S(0.,.44,s)*S(0.,.58,r.fin-s);
        Flecha(g,v.p+frente*(v.r+.018),eje,mirada,escala*limite,rgb);
    }
}
static void Particula(FAstraDibujo& e,V p,V dir,double r,uint32 color)
{
    if(r<.0007)return;
    e.Bola(p,V(r*1.8,r,r),color,dir.Rotation(),10);
}
static V CentroFlujo(const Estado& e,double s)
{
    const Marco a=EnDA(s,e.pulso);
    const double z=CF::Abombamiento((s-Lesion)/CF::Esc)*CF::Esc*e.lesion;
    return a.p-a.a*(z*.55)+a.n*.013;
}

// Solo circulación simulada. Los tres recorridos se animan por separado hasta
// la vecindad de la unión. Son indicadores de movimiento y no células a escala.
static void TrazasCircuito(FAstraDibujo& e,const Estado& v,const Ruta& r,V vista,double alto)
{
    const double ampliacion=CF::Acota(.012,.038,alto*.0083);
    auto marca=[&](V p,V t,V interno,double radio,double corte,double fin,uint32 tono)
    {
        const double a=S(.49,.91,corte);
        const double tam=ampliacion*(.92+.08*a)*fin*(1.-.64*4.*a*(1.-a));
        if(tam<.001)return;
        const V fuera=p+Perp(vista,t)*(radio+tam*.082);
        Particula(e,L(fuera,interno,a),t,tam,tono);
    };
    // Azul verdoso sobre el injerto. La marca cambia de plano cuando se
    // revela la pared interna. El sensor mantiene sus propios dos pulsos.
    constexpr double paso=.336;
    for(double d=paso*F(-v.injertoT*1.35/paso);d<11.70;d+=paso)
    {
        const double s=r.fin-ArcoConLatido(r,d);
        const Nodo punto=r.Leer(s,0.);
        const V t=r.Tangente(s,0.);
        const double corte=v.abrirUnion*S(1.72,1.02,d);
        const double w=S(.0,.149,d)*S(11.70,11.23,d)*(1.-.81*S(.87,1.,v.sensor)*S(.50,.245,std::abs(s-SitioSensor)));
        marca(punto.p,t,punto.p,punto.r,corte,w,0x9AFFF2);
    }
    // Dorado en el aporte nativo, blanco en el trayecto común. Un caudal
    // puede cambiar de sentido sin obligar a las otras ramas a seguirlo.
    for(int32 i=0;i<2;++i)
    {
        const double dT=i?v.distalT*1.35:-v.nativaT*1.12;
        const double largo=i?2.65:3.32;
        for(double d=paso*F(dT/paso);d<largo;d+=paso)
        {
            const double s=UnionDA+(i?d:-d);
            const auto a=EnDA(s,v.pulso);
            const double corte=CF::Mayor(v.abrirDA*S(.815,.472,std::abs(s-Lesion)),
                      v.abrirUnion*S(1.04,.59,d));
            const double w=S(0.,.16,d)*S(largo,largo-.44,d);
            marca(a.p,a.t,CentroFlujo(v,s),a.r,corte,w,i?0xEBFCFF:0xFFE4A1);
        }
    }
}

static void SeguirSangre(FAstraDibujo& e,const Estado& v,const Encuentro& b,const Ruta& r)
{
    if(v.abrirDA>.5 || (v.fase==3 && v.abrirUnion>.5))
    {
        const double delta=v.camino*1.12;
        for(double s=4.45+F(delta/.235)*.235;s<8.12;s+=.235)
        {
            const double amplitud=CF::Mayor(v.abrirDA*S(.85,.47,std::abs(s-Lesion)),
                v.fase==3?v.abrirUnion*S(.85,.51,std::abs(s-UnionDA)):0.);
            const double w=S(.62,.92,amplitud);
            if(w<=.01)continue;
            const V dir=Unidad(CentroFlujo(v,s+.013)-CentroFlujo(v,s-.013));
            for(int32 j=0;j<3;++j)
                Particula(e,CentroFlujo(v,s-.036*j),dir,w*(.014-.0037*j),j?0xF8B14E:0xFFF3B4);
        }
    }
    if(v.abrirUnion<.52 || !v.puente)return;
    auto punto=[&](double s)
    {
        // Esta trayectoria recorre la luz común y continúa en la DA distal.
        if(s<-.30)return r.Leer(r.fin+s,0.).p;
        if(s>.265)return EnDA(UnionDA+s,v.pulso).p+b.eje.a*.026;
        const V p=r.Leer(r.fin-.30,0.).p;
        const Marco q=EnDA(UnionDA+.265,v.pulso);
        return Hermite(p,q.p+b.eje.a*.026,b.llegada*.642,q.t*.531,(s+.30)/.565);
    };
    for(double s=-1.28+F(v.camino*1.35/.202)*.202;s<.89;s+=.202)
    {
        const double visible=S(.58,.96,v.abrirUnion)*S(-1.21,-.89,s)*S(.85,.59,s);
        if(visible<=.01)continue;
        const V dir=Unidad(punto(s+.015)-punto(s-.015));
        for(int32 j=0;j<4;++j)
            Particula(e,punto(s-.041*j)+b.frente*.014,dir,visible*(.017-.0036*j),j?0x59D8D1:0xB6FFEC);
    }
}

// Carcasa de bordes redondeados, orientada según el eje del vaso o la sonda.
static void Bisel(Piel& g,V centro,V a,V n,V t,V tam,uint32 color)
{
    const Color tinte=T(color,255);
    auto Sgn=[](double q,double ex){return std::copysign(std::pow(std::abs(q),ex),q);};
    Tela(g,12,20,[&](int32 i,int32,double u)
    {
        const double b=Pi*(i/12.-.5),q=Tau*u;
        const double x=std::cos(q)*std::cos(b),y=std::sin(q)*std::cos(b),z=std::sin(b);
        const V p=a*(tam.X*Sgn(x,.33))+n*(tam.Y*Sgn(y,.33))+t*(tam.Z*Sgn(z,.33));
        const V normal=Unidad(a*(Sgn(x,1.67)/tam.X)+n*(Sgn(y,1.67)/tam.Y)+t*(Sgn(z,1.67)/tam.Z));
        g.Vertice(centro+p,normal,tinte);
    });
}

// Cabezal educativo de dos ramas. Los asientos siguen la curvatura de la
// superficie medida. El espacio entre las dos ramas queda libre sobre la DA.
struct SeccionApoyo
{
    double alto,radio;
    uint32 rgb;
};
static const SeccionApoyo PerfilApoyo[]={
    { .042,.127,0x2C5969},{ .007,.157,0x38757B},{-.020,.194,0x5FA3A8},
    {-.018,.214,0xA5D7D5},{ .011,.221,0xC3E4DE},{ .032,.218,0xA6CBC9},
    { .061,.204,0x6DB7BB},{ .118,.185,0x72A4AA},{ .157,.166,0x82BAB8},
    { .175,.156,0x9DC1C5},{ .175,.125,0x53848F},{ .184,.121,0x355F78},
    { .217,.097,0x517E93},{ .220,.052,0x8EACB7}
};
inline V Retirada(const Estado& v)
{
    const auto& f=Campo();
    if(v.fase==15)return V::ZeroVector;
    const double k=1.-v.cabezal;
    return (-f.a*6.72+f.t*1.5)*S(.23,1.,k)+f.n*(2.38*S(.0,.44,k));
}
static void Apoyo(Piel& g,const Asiento& punto,V centro)
{
    const V n=punto.Normal(),t=Perp(Campo().t,n),a=n^t;
    constexpr int32 fin=int32(sizeof(PerfilApoyo)/sizeof(PerfilApoyo[0]))-1;
    Tela(g,fin,24,[&](int32 i,int32,double u)
    {
        const auto& z=PerfilApoyo[i];
        const auto& a0=PerfilApoyo[i?i-1:i];const auto& a1=PerfilApoyo[i<fin?i+1:i];
        const V radial=a*std::cos(Tau*u)+t*std::sin(Tau*u);
        const V normal=Unidad(radial*(a1.alto-a0.alto)-n*(a1.radio-a0.radio));
        g.Vertice(centro+n*z.alto+radial*z.radio,normal,T(z.rgb,255));
    });
    Bisel(g,centro+n*.266,a,n,t,V(.121,.087,.147),0x426E84);
    Bisel(g,centro+n*.340,a,n,t,V(.079,.014,.072),0xB8DBD7);
}
static void Estabilizador(Piel& g,const Estado& v)
{
    if(v.cabezal<.002)return;
    const auto& f=Campo();
    const V offset=Retirada(v);
    const V delta=DA(UnionDA,v.pulso).p-f.centro;
    auto P=[&](double x,double s,double h){return f.Lugar(x,s,h)+offset+delta;};
    const V centro=P(-.195,2.025,.658);
    for(int32 lado=0;lado<2;++lado)
    {
        const double j=lado?1.:-1.;
        Ruta soporte,tubo;
        for(int32 i=0;i<4;++i)
        {
            const auto& pie=Contactos[lado*4+i];
            const V p=pie.Punto(v.pulso)+offset;
            const V n=pie.Normal();
            Apoyo(g,pie,p);
            soporte.Punto(p+n*.264,.113);
            tubo.Punto(p+n*.282+f.a*(j*.111),.040);
        }
        const V curva=P(lado?.984:-1.254,lado?1.777:1.526,.425);
        soporte.Punto(curva,.118);
        tubo.Punto(curva+f.a*(j*.102)+f.n*.067,.043);
        const V esquina=P(lado?.667:-.89,1.988,.563);
        soporte.Punto(esquina,.133);
        soporte.Punto(centro,.155);
        tubo.Punto(esquina-f.t*.039+f.n*.136,.046);
        tubo.Punto(centro+f.t*(j*.104)+f.n*.16,.054);
        Trazar(g,soporte,0.,0x496F82,39,13,0.,0.,Blanco,1.,true,255);
        Trazar(g,tubo,0.,0x8ED6D1,42,9,0.,0.,Blanco,1.,true,255);
    }
    Bisel(g,centro,f.a,f.n,f.t,V(.328,.208,.233),0x385667);
    Bisel(g,centro+f.n*.172,f.a,f.n,f.t,V(.229,.069,.178),0xAEC6CC);
    Bisel(g,centro+f.n*.231,f.a,f.n,f.t,V(.142,.023,.064),0x668C9D);

    // El brazo se prolonga fuera del cuadro y deja libre el campo central.
    const V eje=Unidad(-f.a*.846+f.n*.426+f.t*.31);
    const V x=Perp(f.t,eje),y=eje^x;
    const V pivote=centro-f.a*.165+f.n*.073;
    constexpr int32 eslabones=10;
    Tela(g,eslabones*6,24,[&](int32 k,int32,double u)
    {
        const int32 i=k%6;
        const double s=.071*k;
        const double radios[]={.176,.215,.224,.224,.213,.188};
        const uint32 tonos[]={0x365262,0x94A3A9,0xC4CED0,0x85969F,0x718B9B,0x365360};
        const V n=x*std::cos(Tau*u)+y*std::sin(Tau*u);
        const V normal=Unidad(n+eje*(i==1?-.46:i==5?.46:0.));
        g.Vertice(pivote+eje*s+n*radios[i],normal,T(tonos[i],255));
    });
    Ruta linea;
    linea.Punto(centro+f.n*.197,.072);
    linea.Punto(pivote+eje*.346+f.n*.314,.069);
    linea.Punto(pivote+eje*1.43+f.n*.334,.071);
    linea.Punto(pivote+eje*4.1+f.n*.328,.07);
    Trazar(g,linea,0.,0x78AFB7,32,10,0.,0.,Blanco,1.,true,255);
}

inline V Medicion(const Ruta& r){return r.Leer(SitioSensor,0.).p;}
inline V RetiradaSensor(V a,V n,double k)
{
    // Toda la horquilla permanece rígida. Se desplaza por espacio libre a
    // un lado del conducto. En la vista de lectura el dorso rodea el vaso.
    return a*(5.23*(1.-S(0.,.602,k)))-n*(.405*(1.-S(.611,1.,k)));
}
static void Sensor(FAstraDibujo& e,const Estado& v,const Ruta& r)
{
    if(v.sensor<=.002)return;
    Piel& g=e.Piel[0];
    const V t=r.Tangente(SitioSensor,0.);
    const V n=Perp(V(.40,.893,.217),t),a=n^t;
    const double k=v.sensor;
    const V p=Medicion(r)+RetiradaSensor(a,n,k);
    // Los dos cristales quedan externos al conducto, enfrentados al reflector.
    auto P=[&](double x,double y,double z){return p+a*x+n*y+t*z;};
    auto Pieza=[&](double x,double y,double z,double dx,double dy,double dz,uint32 rgb)
    {
        Bisel(g,P(x,y,z),a,n,t,V(dx,dy,dz),rgb);
    };
    Pieza(.302,-.028,0.,.126,.177,.415,0x3E737B);
    Pieza(.308,-.016,0.,.106,.184,.356,0x5B99A4);
    Pieza(.448,-.079,0.,.153,.143,.267,0x306572);
    Pieza(.623,-.083,0.,.103,.119,.185,0xB5D4D9);
    Pieza(.938,-.083,0.,.305,.108,.157,0x285664);
    Pieza(1.224,-.083,0.,.104,.094,.121,0x477B87);
    // Nervio de apoyo exterior y conexión al cable. Al quedar detrás de la
    // arteria se distingue el borde de la horquilla a cada lado.
    Pieza(.028,-.263,0.,.359,.077,.338,0x367B8A);
    Pieza(.277,-.167,0.,.086,.122,.366,0x437E8B);
    Pieza(-.258,-.165,0.,.075,.118,.318,0x44818D);
    Pieza(-.256,-.247,0.,.065,.080,.348,0x80AFBA);
    Ruta cable;
    cable.Punto(P(1.265,-.083,0.),.082);
    cable.Punto(P(1.66,-.075,-.041),.078);
    cable.Punto(P(2.41,.029,-.160),.076);
    cable.Punto(P(4.94,.541,-.476),.075);
    Trazar(g,cable,0.,0x233B49,33,13,0.,0.,Blanco,1.,true,255);
    Pieza(-.258,-.012,0.,.069,.194,.276,0x89AAB4);
    Pieza(-.191,.014,0.,.016,.153,.218,0xDDEDF0);
    for(int32 j:{-1,1})
    {
        Pieza(.193,.018,.252*j,.034,.140,.098,0xB5F3ED);
        Pieza(.252,.159,.251*j,.064,.022,.076,0x81DFD5);
    }
    if(k>.992)
    {
        // Los dos sentidos del ultrasonido se representan sobre la cara
        // de lectura, separados de las marcas de caudal sobre el injerto.
        const double activo=S(.992,1.,k);
        for(int32 j=0;j<2;++j)
        {
            const double z=j==0?-.25:.25;
            const V x=P(.193,.179,z),y=P(-.183,.179,0.),w=P(.193,.179,-z);
            const double tiempo=e.Id==TEXT("by_sensor")?K((F(v.tiempo/3.85)-.075)/(j?.82:.58)):F(v.tiempo*.72+.5*j);
            const V q=tiempo<.5?L(x,y,tiempo*2.):L(y,w,2.*tiempo-1.);
            if(!j)e.Tubo({x,y,w},.0065*activo,0xB9E1DE,6);
            e.Bola(q,V(.022,.022,.022)*activo,j?Calido:Cian,FRotator::ZeroRotator,10);
        }
    }
}
// Cortes de la pared ya animada. Cada intervalo pertenece a una pared, no a
// la luz de una cavidad. La normal permanece fija respecto de la sonda.
struct FIntervalo
{
    double u,pendiente;
};
struct SeccionETE
{
    // El corte de este atlas supera 11.32 cm desde el transductor en
    // diástole. El margen adicional cubre también los cortes en transición.
    static constexpr int32 Filas=526;
    static constexpr double Paso=.029;
    static constexpr double Inicio=-2.;
    TArray<FIntervalo> bordes[2][Filas];
    const V normal=NormalETE();
    const V emisor;
    const V y=Perp(V(.270,.960,-.33),normal),x=y^normal;
    explicit SeccionETE(double nivel):emisor(OrigenETE()+normal*nivel){}
    void Cruce(int32 tejido,V p,V q)
    {
        p-=emisor;q-=emisor;
        double a=(p|y)-Inicio,b=(q|y)-Inicio;
        if(a>b){Swap(a,b);Swap(p,q);}
        if(b-a<1.e-8)return;
        const double d=((q-p)|x)/(b-a);
        const int32 i0=FMath::Max(0,int32(std::ceil(a/Paso-.5)));
        const int32 i1=FMath::Min(Filas,int32(std::ceil(b/Paso-.5)));
        for(int32 i=i0;i<i1;++i)
        {
            const double u=(p|x)+d*(Paso*(i+.5)-a);
            bordes[tejido][i].Add(FIntervalo{u,CF::Acota(-3.,3.,d)});
        }
    }
    void Sellar(Piel& g,bool segmento)
    {
        const Color exterior=T(0xDE8565,233),profundo=T(0xAB5248,233);
        for(int32 j=0;j<2;++j)for(int32 i=0;i<Filas;++i)
        {
            TArray<FIntervalo>& fila=bordes[j][i];
            if(fila.Num()<2 || fila.Num()%2)continue;
            fila.Sort([](const FIntervalo& a,const FIntervalo& b){return a.u<b.u;});
            const V inicio=emisor+y*(i*Paso+Inicio)+normal*(.0015*j);
            for(int32 k=1;k<fila.Num();k+=2)
            {
                const auto& a=fila[k-1];const auto& b=fila[k];
                if(b.u-a.u<.00005)continue;
                const double dx=CF::Menor((b.u-a.u)*.15,.5*Paso);
                const int32 h=g.V.Num();
                auto vertice=[&](V p)
                {
                    const double fino=CF::Ruido(p.X*4.8+p.Z*1.2,p.Y*4.5);
                    const double textura=.42+.31*fino+.057*std::sin(7.8*p.Y-8.35*p.X+2.*fino);
                    Color pigmento=Mez(profundo,exterior,textura);
                    if(segmento && j==1)pigmento=Mez(pigmento,T(0xF2AE62,233),.83*Movilidad(p));
                    g.Vertice(p,normal,pigmento);
                };
                vertice(inicio+x*(a.u-a.pendiente*dx));
                vertice(inicio+x*(b.u-b.pendiente*dx));
                vertice(inicio+y*Paso+x*(b.u+b.pendiente*dx));
                vertice(inicio+y*Paso+x*(a.u+a.pendiente*dx));
                Par(g,h,h+1,h+2,h+3);
            }
        }
    }
};
static void TejidoETE(Piel& g,int32 base,bool segmento=false,double nivel=0.)
{
    const auto& datos=CF::Archivo();
    if(!datos.Listo)return;
    SeccionETE seccion(nivel);
    const V n=seccion.normal,origen=seccion.emisor;
    for(int32 i=0;i<datos.Indices.Num();i+=3)
    {
        const int32 k=datos.Indices[i];
        const int32 tipo=datos.Puntos[k].Tipo;
        if(tipo>1||CodigoAV(k))continue;
        const V a=g.V[base+k],b=g.V[base+datos.Indices[i+1]],c=g.V[base+datos.Indices[i+2]];
        const double x=(a-origen)|n,y=(b-origen)|n,z=(c-origen)|n;
        if((x<0.&&y<0.&&z<0.) || (x>=0.&&y>=0.&&z>=0.))continue;
        auto corte=[](V p,V q,double u,double v){return L(p,q,u/(u-v));};
        if((x<0.)==(y<0.))seccion.Cruce(tipo,corte(c,a,z,x),corte(c,b,z,y));
        else if((x<0.)==(z<0.))seccion.Cruce(tipo,corte(b,a,y,x),corte(b,c,y,z));
        else seccion.Cruce(tipo,corte(a,b,x,y),corte(a,c,x,z));
    }
    seccion.Sellar(g,segmento);
}
// Centros y semiejes XY medidos en viscera.glb, piezas 2056 y 2054.
// La luz y la abertura frontal son convenciones para dejar ver el transductor.
struct Elipse
{
    double z,x,y,rx,ry;
};
static const Elipse Esofago[]={
    {38.,.487,-.627,.819,.610},{39.,.376,-1.099,.833,.561},{40.,.292,-1.499,.848,.548},
    {41.,.210,-1.876,.866,.518},{42.,.129,-2.166,.884,.495},{43.,.098,-2.405,.875,.524},
    {44.,.071,-2.586,.870,.494},{45.,.056,-2.706,.868,.504},{46.,.052,-2.778,.875,.489},
    {46.6,.050,-2.821,.879,.481},{47.,.049,-2.850,.881,.475},{48.,.040,-2.862,.870,.492},
    {49.,.042,-2.849,.870,.486},{50.,.051,-2.772,.864,.501},{51.,.060,-2.626,.858,.483},
    {52.,.061,-2.391,.859,.489},{53.,.062,-2.156,.861,.495},{54.,.062,-1.921,.861,.502},
    {55.,.057,-1.702,.857,.499},{56.,.033,-1.510,.870,.492}
};
static const Elipse Traquea[]={
    {51.35,.051,-1.480,1.037,.740},{52.,-.061,-1.341,1.148,.774},{53.,-.069,-1.102,1.039,.767},
    {54.,-.071,-.935,1.079,.733},{55.,-.076,-.764,1.059,.722},{56.,-.075,-.574,1.043,.718}
};
template<int32 N>
inline Elipse CentroTubo(const Elipse (&t)[N],double z)
{
    int32 i=0;
    while(i<N-2&&z>t[i+1].z)++i;
    const Elipse& a=t[i];const Elipse& b=t[i+1];
    const double k=K((z-a.z)/(b.z-a.z));
    return {z,L(a.x,b.x,k),L(a.y,b.y,k),L(a.rx,b.rx,k),L(a.ry,b.ry,k)};
}
static V CentroEso(double z)
{
    const Elipse q=CentroTubo(Esofago,z);
    return V(q.x,q.y,z);
}
static void ViaPosterior(Piel& g)
{
    const int32 n=124;
    for(int32 j=0;j<4;++j)
    {
        Tela(g,n,j<2?32:3,[&](int32 i,int32,double u)
        {
            const double z=L(38.,56.,double(i)/n);
            const Elipse r=CentroTubo(Esofago,z);
            const double abrir=S(41.,44.,z);
            const double h=1.41*abrir;
            const double ang=j<2?L(h,Tau-h,u):(j==2?h:Tau-h);
            const double k=j<2?double(j):u;
            const V v=V(std::cos(ang),std::sin(ang),0.);
            const double pliegue=.015*std::sin(11.*ang+.26*z)*k;
            const V dir=Unidad(V(v.X/r.rx,v.Y/r.ry,0.));
            const V punto=V(r.x+v.X*(r.rx-.15*k+pliegue),r.y+v.Y*(r.ry-.102*k+pliegue),z);
            const V normal=j<2?(j?-dir:dir):V(1.,0.,0.);
            const Color c=T(j==0?0xBF7365:j==1?0x843B43:0xF6B789,233);
            g.Vertice(punto,normal,Luz(c,.94+.061*std::sin(17.*ang+.68*z)+.03*std::cos(3.7*z)));
        });
    }
    for(int32 j=0;j<2;++j)
    {
        Tela(g,40,32,[&](int32 i,int32,double u)
        {
            const Elipse r=CentroTubo(Traquea,L(51.35,56.,i/40.));
            const double ang=Tau*u;
            const V p=V(r.x+(r.rx-.15*j)*std::cos(ang),r.y+(r.ry-.15*j)*std::sin(ang),r.z);
            const V normal=Unidad(V(std::cos(ang)/r.rx,std::sin(ang)/r.ry,0.))*(j?-1.:1.);
            g.Vertice(p,normal,T(j?0x4C4241:0xB48F7E,233));
        });
    }
    // Los bordes terminales muestran espesor de pared y dejan la luz abierta.
    for(int32 lado=0;lado<2;++lado)
    {
        const Elipse r=CentroTubo(Traquea,lado?56.:51.35);
        Tela(g,1,32,[&](int32 i,int32,double u)
        {
            const double ang=Tau*u;
            const V p=V(r.x+(r.rx-.15*i)*std::cos(ang),r.y+(r.ry-.15*i)*std::sin(ang),r.z);
            g.Vertice(p,V(0.,0.,lado?1.:-1.),T(0xE2B49D,233));
        });
    }
    for(int32 k=0;k<10;++k)
    {
        const Elipse r=CentroTubo(Traquea,51.52+.455*k);
        // Cartílagos abiertos hacia la membrana posterior, delante del esófago.
        Tela(g,32,8,[&](int32 i,int32,double u)
        {
            const double a=L(-.73,Pi+.73,i/32.),b=Tau*u;
            const V dir=Unidad(V(std::cos(a)/r.rx,std::sin(a)/r.ry,0.));
            const V caraAnillo=dir*std::cos(b)+V(0.,0.,std::sin(b));
            const V p=V(r.x+r.rx*std::cos(a),r.y+r.ry*std::sin(a),r.z);
            g.Vertice(p+dir*(.086*std::cos(b))+V(0.,0.,.143*std::sin(b)),caraAnillo,T(0xDBCCAD,233));
        });
    }
}

static V Referencia(int32 parte,double pulso)
{
    // Centros de las secciones de 1942, 1939, 1941, 1940 y borde de 1937.
    // La proyección elimina la componente normal al sector de lectura.
    switch(parte)
    {
        case 1:return ProyectaETE(V(1.1101,-1.2808,46.0190)+V(.0053,.0241,.0129)*pulso);
        case 2:return ProyectaETE(V(2.5867,.1869,45.2886)+V(-.0261,.1596,.0928)*pulso);
        case 3:return ProyectaETE(V(4.1620,2.1514,44.3890)+V(-.1162,.0718,.0893)*pulso);
        case 4:return ProyectaETE(V(-1.8619,2.1034,45.5743)+V(.051,-.0149,.0341)*pulso);
        case 5:return ProyectaETE(V(1.2053,4.8901,44.1363)+V(.1006,-.1342,.1443)*pulso);
        default:return OrigenETE();
    }
}
static V Haz(double u,double r)
{
    const V n=NormalETE(),f=Perp(V(.270,.960,-.33),n),x=f^n;
    const double a=L(-.887,.834,u);
    return OrigenETE()+(f*std::cos(a)+x*std::sin(a))*r+n*(.023*S(0.,.38,r));
}
static void Transductor(FAstraDibujo& e,const Estado& v)
{
    Piel& g=e.Piel[0];
    const V a(1.,0.,0.),n(0.,1.,0.),t(0.,0.,1.);
    Ruta cable;
    for(const Elipse& q:Esofago)if(q.z>=47.)cable.Punto(CentroEso(q.z),.275);
    Trazar(g,cable,0.,0x2B4556,42,20,0.,0.,Blanco,1.,true,255);
    const V centro=V(.05,-2.82,46.60);
    Bisel(g,centro,a,n,t,V(.455,.273,.790),0x263B44);
    Bisel(g,centro+t*.627,a,n,t,V(.39,.275,.071),0x96AFB9);
    Bisel(g,centro+t*.402,a,n,t,V(.447,.279,.059),0x567986);
    Bisel(g,centro+n*.247,a,n,t,V(.401,.043,.308),0x80B4BE);
    Bisel(g,centro+n*.281,a,n,t,V(.353,.017,.262),0x1DC9B7);
    Bisel(g,centro+a*.446-t*.034,a,n,t,V(.013,.062,.22),0x8AD3C8);
    const double amplitud=S(.055,.39,v.u);
    const double maxRadio=9.34;
    for(int32 i=0;i<=14;++i)
    {
        const double u=i/14.;
        const bool limite=i==0 || i==14;
        const double radio=limite?.026:.0085;
        const double largo=L(1.42,maxRadio,amplitud);
        e.Tubo({Haz(u,.06),Haz(u,largo)},radio,limite?0x80E4D0:0x488D91,6);
    }
    for(int32 j=0;j<3;++j)
    {
        const double u=F(v.tiempo*.47+j/3.);
        const double q=L(.19,L(1.42,maxRadio,amplitud),u);
        TArray<V> curva;
        for(int32 k=0;k<=35;++k)curva.Add(Haz(k/35.,q));
        e.Tubo(curva,.014*S(.0,.13,u)*S(1.,.83,u),0x7ADACD,6);
    }
    if(amplitud>.92)
    {
        const double u=F(v.tiempo*.373);
        e.Tubo({Haz(u,.16),Haz(u,maxRadio)},.019,0x9EF3D8,6);
    }
}
// Cámara en unidades del atlas. Mezcla logarítmica de altura. Los extremos
// de fases contiguas comparten tanto posición como ángulo.
struct Cam
{
    V centro;
    double alto,giro,elev;
};
static Cam Viaje(Cam a,Cam b,double k)
{
    if(k<=0.)return a;
    if(k>=1.)return b;
    const double radio=std::exp(L(std::log(a.alto),std::log(b.alto),k));
    const double z=std::abs(b.alto-a.alto)<.000001?k:K((radio-a.alto)/(b.alto-a.alto));
    return {L(a.centro,b.centro,z),radio,L(a.giro,b.giro,k),L(a.elev,b.elev,k)};
}
inline V Mirada(const Cam& c)
{
    const double g=c.giro*Pi/180.,h=c.elev*Pi/180.;
    return V(-std::cos(g)*std::cos(h),-std::sin(g)*std::cos(h),std::sin(h));
}
static Cam Camara(const Estado& v,const Encuentro& b,const Ruta& r,bool extremo=false)
{
    const V p=DA(Lesion,v.pulso).p;
    const V q=b.eje.p;
    const V medio=L(p,q,.49)+V(-.215,.18,.05);
    const V s=Medicion(r);
    const Cam total{V(2.12,2.85,45.65),17.48,-113.,12.};
    const Cam placa{p,1.374,-128.,26.211};
    const Cam superior{V(2.75,3.40,48.73),22.15,v.caso?-86.:-110.,6.};
    const Cam entrada{V(3.277,1.32,54.948),7.77,-111.,8.};
    const Cam llegada{q+V(-.64,.39,1.01),5.20,-134.,14.};
    const auto& campo=Campo();
    const Cam apoyada{q+campo.t*.243+campo.n*.226,4.535,-105.,7.5};
    const Cam extremos{q+campo.a*.119+campo.n*.278,2.27,-121.,12.};
    const Cam exterior{b.centro-b.llegada*.042,1.05,-135.,16.};
    const Cam unionCerca{b.centro-b.llegada*.072,1.23,-149.9,15.6};
    const Cam doble{medio,3.98,-136.,15.};
    const Cam medida{s,2.50,-115.,11.};
    const Cam intermedio{L(r.Leer(r.fin-4.65,0.).p,q,.47),6.32,-117.,13.};
    const double u=v.u;
    switch(v.fase)
    {
        case 16:return total;
        case 0:
        {
            const Cam cerca=Viaje(total,placa,S(.105,.406,u));
            return Viaje(cerca,superior,S(.745,1.,u));
        }
        case 1:
        {
            const Cam origen=Viaje(superior,entrada,S(0.,.27,u));
            const Cam descenso=extremo?
                Viaje(origen,Cam{V(2.95,5.22,49.612),17.50,-110.,9.},S(.34,.495,u)):
                Viaje(origen,Cam{V(2.95,5.22,49.612),12.36,-110.,9.},S(.39,.68,u));
            return Viaje(descenso,llegada,S(.68,1.,u));
        }
        case 14:return Viaje(llegada,apoyada,S(.0,.325,u));
        case 15:return Viaje(Viaje(apoyada,extremos,S(.02,.37,u)),exterior,S(.415,.815,u));
        case 2:return Viaje(exterior,unionCerca,S(.16,.60,u));
        case 3:
        {
            if(v.dosVias)
            {
                // En «ambos trayectos se encuentran» se ve el borde común
                // entre la mamaria y la DA, conservando los tres recorridos.
                const Cam reunion{medio+V(-.112,.074,-.087),4.14,-134.,15.};
                const Cam hilo{b.centro-b.llegada*.169,1.86,-144.,14.};
                const double detalle=S(.405,.482,u)*(1.-S(.536,.615,u));
                const Cam inicial=Viaje(unionCerca,reunion,S(.0,.092,u));
                const Cam normal=Viaje(Viaje(inicial,hilo,detalle),intermedio,S(.73,1.,u));
                if(v.localizar<=0.)return normal;
                const Cam raiz{V(2.63,4.52,48.66),22.80,-71.,10.};
                // Girar dentro del campo despejado antes de admitir las costillas.
                // El regreso recorre las mismas poses en orden inverso.
                Cam puente=Viaje(normal,raiz,S(.25,1.,v.localizar));
                puente.giro=L(normal.giro,raiz.giro,S(.0,.42,v.localizar));
                return puente;
            }
            return Viaje(Viaje(unionCerca,doble,S(.0,.092,u)),intermedio,S(.73,1.,u));
        }
        case 4:return Viaje(Viaje(intermedio,medida,S(.0,.28,u)),intermedio,S(.79,1.,u));
        case 5:return Viaje(Viaje(intermedio,superior,S(0.,.145,u)),total,S(.72,1.,u));
        case 6:
        case 7:
        {
            const Cam perfil{V(1.14,1.527,46.82),18.74,167.,12.};
            const Cam sector{V(1.84,2.19,45.26),16.32,181.,45.};
            return Viaje(perfil,sector,S(.075,.55,u));
        }
        case 8:
        {
            const Cam cuello{V(3.33,1.193,54.33),9.65,-81.,2.};
            // En la comparación entre ambos flujos la safena permanece en
            // cuadro. La vista sube al origen cuando la voz menciona la presión.
            return Viaje(Viaje(superior,cuello,S(.543,.690,u)),superior,S(.785,.921,u));
        }
        case 9:
        {
            const Cam compuesta{V(3.809,5.715,46.281),11.88,-117.,11.};
            return Viaje(Viaje(superior,compuesta,S(.138,.332,u)),superior,S(.525,.689,u));
        }
        case 10:
        case 11:return {V(1.71,2.46,44.72),14.69,-112.,70.};
        case 12:
        case 13:
        {
            const Cam tramo{r.Leer(SitioCalibre,0.).p,2.62,-110.,9.4};
            return v.fase==12?Viaje(superior,tramo,S(0.,.33,u)):tramo;
        }
        default:return total;
    }
}
static void ContextoSuperior(FAstraDibujo& e,const Estado& v,const Ruta& r,V vista,double alto,int32 base)
{
    Piel& g=e.Piel[0];
    const Ruta toracica=MamariaProximal(v.y);
    const Ruta sub=Subclavia(v.caso);
    ContinuarArco(g,base);
    if(v.fase==4)return;
    Trazar(g,sub,0.,0xD7654F,76,24,0.,0.,Blanco,1.,true);
    const int32 signo=v.fase==8?-1:1;
    const double movimiento=signo*v.camino*3.7+r.fin+toracica.fin;
    const uint32 destello=signo==1?Cian:0xFFE574;
    Trazar(g,toracica,0.,0xEB9065,38,18,movimiento,v.y?0.:.89*v.flujo,destello,1.56,v.y);
    const double escala=CF::Acota(.047,.151,.0098*alto);
    if(v.flujo>.0 && !v.y && alto>4.)
        Indicar(g,toracica,v.camino,0.,vista,escala,destello,signo,r.fin+toracica.fin);
    if(v.caso)
    {
        const Ruta vena=Safena();
        Trazar(g,vena,v.pulso,0xAE7988,142,18,v.camino*3.7,.88,0xB6DEFF,2.12);
        Indicar(g,vena,v.camino,v.pulso,vista,escala,0xB6E3FF,1);
        // La estrechez subclavia no desaparece al cambiar el aporte proximal.
        for(int32 j=0;j<2;++j)
        {
            const double ang=(j==0?0.:Pi);
            TArray<V> arco;
            for(int32 k=0;k<=12;++k)
            {
                const double h=ang+.43+2.28*k/12.;
                arco.Add(V(2.161,-.663,55.04)+V(std::cos(h),0.,std::sin(h))*.528);
            }
            e.Tubo(arco,.039,0xFFB76A,7);
        }
    }
}
static void Anclas(FAstraDibujo& e,const Estado& v,const Cam& c,const Encuentro& b,const Ruta& r)
{
    const V placa=SobreDA(Lesion,v.pulso,.035);
    const V boca=b.centro;
    const V distal=SobreDA(7.61,v.pulso,.071);
    const V puntoMedir=Medicion(r);
    const V vaso=r.Leer(r.fin-.479,0.).p;
    auto rot=[&](V p,const TCHAR* texto,int32 lado,double h,uint32 color)
    {
        e.Rotulo(p,texto,lado,h*c.alto,color);
    };
    if(v.fase==12||v.fase==13)
    {
        const V mitad=r.Leer(SitioCalibre,0.).p;
        rot(r.Leer(SitioCalibre-.845,0.).p,TEXT("Torácica interna"),-1,.254,Calido);
        if(v.fase==12 && c.alto>16.5)rot(boca,TEXT("Unión distal"),1,-.291,Blanco);
        if(v.fase==12 && v.u>=.38)rot(mitad,TEXT("Espasmo difuso"),1,.003,Rosa);
        if(v.fase==13)rot(mitad,v.u<.2?TEXT("Luz estrecha"):v.u<.69?TEXT("Cambio de calibre"):TEXT("Luz más amplia"),1,.003,v.u<.52?Rosa:Cian);
        return;
    }
    if(v.fase==10 || v.fase==11)
    {
        rot(Referencia(1,v.pulso),TEXT("Aurícula izquierda"),1,.32,Blanco);
        rot(Referencia(2,v.pulso),TEXT("Mitral"),1,.133,Calido);
        rot(Referencia(3,v.pulso),TEXT("Ventrículo izquierdo"),1,-.25,Blanco);
        if(v.fase==11)rot(ProyectaETE(SegmentoVI()),TEXT("Menor movilidad"),1,-.083,Calido);
        else rot(Referencia(5,v.pulso),TEXT("Ventrículo derecho"),-1,-.172,Blanco);
        return;
    }
    if(v.eco)
    {
        rot(CentroEso(49.18)+V(.20,0.,0.),TEXT("Esófago"),1,.25,Calido);
        rot(OrigenETE(),TEXT("Sonda ETE"),1,.037,Cian);
        if(v.u<.53)rot(V(.67,-.912,53.02+(v.fase==7?1.30*S(.21,.08,v.u):0.)),TEXT("Tráquea"),-1,.345,Blanco);
        if(v.u>=.258)
        {
            rot(Referencia(1,v.pulso),TEXT("Aurícula izquierda"),1,-.177,Rosa);
            rot(Haz(.69,6.83),TEXT("Haz de ultrasonido"),-1,-.194,Cian);
        }
        return;
    }
    if(v.caso)
    {
        if(c.alto>18.95 || v.fase==8)
            rot(V(2.162,-.656,55.055),TEXT("Estrechez subclavia"),-1,.30,Calido);
        if(v.fase==8)
        {
            if(c.alto>18.50)
            {
                rot(boca,TEXT("Descendente anterior"),-1,-.30,Rosa);
                rot(V(5.017,6.056,47.135),TEXT("Injerto de safena"),1,.016,0xB6E3FF);
            }
            const V flecha=c.alto>18.50?V(2.384,5.583,50.316):V(3.281,1.267,55.2);
            rot(flecha,TEXT("Flujo retrógrado"),1,.193,Calido);
        }
        else
        {
            rot(RaizY(),TEXT("Unión en Y"),-1,.18,Blanco);
            rot(V(5.906,6.138,45.860),TEXT("Injerto de safena"),1,.008,0xB6E3FF);
            rot(boca,TEXT("Flujo hacia la DA"),-1,-.288,Cian);
        }
        return;
    }
    switch(v.fase)
    {
        case 16:
        {
            const auto& datos=CF::Archivo();
            rot(SobreDA(6.32,v.pulso,.074),TEXT("Descendente anterior"),-1,.109,Calido);
            if(datos.Listo)
            {
                const auto& x=datos.Puntos[12138];
                rot(x.P+x.D*v.pulso,TEXT("Territorio de la DA"),1,-.205,0xF3BDDD);
            }
            break;
        }
        case 0:
            rot(placa,TEXT("Estrechez de la DA"),-1,.16,Calido);
            if(c.alto>11.)
            {
                const auto& datos=CF::Archivo();
                if(datos.Listo)
                {
                    const auto& x=datos.Puntos[12138];
                    rot(x.P+x.D*v.pulso,TEXT("Territorio en riesgo"),1,-.249,0xF3BDDD);
                }
            }
            else if(c.alto<3.)rot(SobreDA(5.54,v.pulso,.01),TEXT("Luz arterial"),1,-.163,Blanco);
            break;
        case 1:
            if(v.u<.49)
            {
                rot(V(4.016,.212,57.2),TEXT("Origen conservado"),1,.23,Cian);
                rot(V(2.195,-.793,54.),TEXT("Subclavia izquierda"),-1,.049,Calido);
            }
            if(v.u>.30)
            {
                const double avance=S(.39,.96,v.u);
                const double s=L(.054,r.fin-.736,avance);
                rot(r.Leer(s,0.).p,TEXT("Torácica interna"),-1,-.078,Cian);
            }
            if(e.Id==TEXT("by_conducto")&&v.u>.493)
                rot(r.Leer(r.fin,0.).p,TEXT("Extremo libre"),-1,-.305,Blanco);
            if(v.u>.82)
            {
                rot(placa,TEXT("Estrechez de la DA"),1,.108,Calido);
                rot(b.eje.p+b.eje.a*.10,TEXT("DA distal"),1,-.204,Calido);
            }
            break;
        case 14:
            if(v.u>.34)rot(Contactos[1].Punto(v.pulso)+Contactos[1].Normal()*.302,TEXT("Estabilizador"),1,.134,Cian);
            rot(b.eje.p+b.eje.a*.10,TEXT("DA expuesta"),-1,-.082,Calido);
            rot(r.Leer(r.fin,0.).p,TEXT("Extremo libre"),-1,.266,Blanco);
            break;
        case 15:
        case 2:
            if(v.fase==15 && v.u<.46)
            {
                if(v.u<.206)rot(Contactos[1].Punto(v.pulso)+Contactos[1].Normal()*.302,TEXT("Estabilizador"),1,.134,Cian);
                rot(r.Leer(r.fin,0.).p,TEXT("Extremo libre"),-1,.266,Blanco);
                rot(b.eje.p+b.eje.a*.10,TEXT("DA expuesta"),-1,-.082,Calido);
                break;
            }
            rot(vaso,TEXT("Injerto"),-1,.233,Cian);
            if(v.abrirUnion>.32)rot(boca,TEXT("Unión de las luces"),-1,-.109,Blanco);
            else if(v.hilo>.13)rot(b.Borde(.44).ext,TEXT("Sutura"),-1,-.109,Blanco);
            rot(distal,TEXT("DA distal"),1,-.26,Calido);
            break;
        case 3:
            if(v.dosVias){
                if(v.localizar>.63){
                    if(c.alto>17.)rot(MamariaProximal(false).Leer(0.,0.).p,TEXT("Origen en la subclavia"),1,.04,Calido);
                    rot(r.Leer(.4*r.fin,0.).p,TEXT("Torácica interna"),-1,.102,Cian);
                    rot(boca,TEXT("Unión distal"),1,-.14,Blanco);
                    break;
                }
                if(c.alto>3.20)rot(placa,TEXT("La placa permanece"),1,.18,Calido);
                else rot(SobreDA(6.815,v.pulso,.042),TEXT("DA nativa"),1,.081,Calido);
                rot(vaso,TEXT("Mamaria · injerto"),-1,.129,Cian);
                if(v.u>.044&&v.u<.911)
                    rot(b.Borde(.62*Tau/17.).ext,TEXT("Unión suturada"),-1,-.066,Blanco);
                rot(distal,TEXT("DA distal"),1,-.084,Calido);
                break;
            }
            if(v.red){
                rot(SobreDA(6.19,v.pulso,.055),TEXT("Coronaria nativa"),1,.239,Calido);
                rot(vaso,TEXT("Injerto"),-1,.101,Cian);
                rot(distal,TEXT("Flujo conjunto"),1,-.274,Blanco);
                break;
            }
            if(c.alto>3.2)rot(placa,TEXT("La placa permanece"),1,.30,Calido);
            rot(vaso,TEXT("Vía del puente"),-1,.101,Cian);
            rot(distal,TEXT("DA distal"),1,-.274,Blanco);
            break;
        case 4:
            if(v.sensor>.975)
            {
                const V t=r.Tangente(SitioSensor,0.);
                const V a=Perp(V(.40,.893,.217),t)^t;
                if(e.Id==TEXT("by_sensor")&&e.Frase>=3&&e.Frase<=5){
                    const V n=Perp(V(.40,.893,.217),t);
                    const V base=puntoMedir+a*.22+n*.171;
                    rot(base-t*.251,TEXT("Transductor A"),-1,.25,Cian);
                    rot(base+t*.251,TEXT("Transductor B"),-1,-.08,Calido);
                }else rot(puntoMedir+a*.309,TEXT("Sensor de flujo"),-1,.187,Cian);
                rot(puntoMedir-a*.23,TEXT("Reflector"),1,-.032,Blanco);
            }
            {
                const double seguir=S(6.32,2.50,c.alto);
                const double arco=L(r.fin-4.065,SitioSensor+.587,seguir);
                rot(r.Leer(arco,0.).p,TEXT("Injerto"),-1,-.25,Calido);
            }
            break;
        case 5:
            rot(r.Leer(r.fin-4.65,0.).p,TEXT("Torácica interna"),-1,.12,Cian);
            rot(boca,TEXT("Unión distal"),1,-.246,Blanco);
            if(c.alto>13.)rot(placa,TEXT("Placa"),1,.04,Calido);
            break;
        default:break;
    }
}

// Ilustración de las puntas de un portaagujas microvascular por encima del
// contorno ya suturado. La aguja se presenta sin penetrar la pared. El modelo
// mantiene la orientación y el tamaño en el sistema de coordenadas de la DA.
static void Portaagujas(FAstraDibujo& e,const Estado& v,const Encuentro& b)
{
    if(v.fase!=2||v.u<.135||v.u>.302)return;
    Piel& g=e.Piel[0];
    const double avance=S(.135,.203,v.u)*(1.-S(.255,.302,v.u));
    if(avance<.005)return;
    const V anterior=Unidad(V(.655,.694,.30));
    const V derecho=Unidad(V(.718,-.678,0.));
    const V superior=Unidad(derecho^anterior);
    const double ang=.25+.18*S(.193,.272,v.u);
    const V proy=Unidad(derecho*std::cos(ang)+superior*std::sin(ang));
    const V largo=Unidad(proy+anterior*.177);
    const V ancho=Unidad(largo^anterior);
    const V normal=Unidad(ancho^largo);
    // Vista oblicua del cuerpo metálico y las dos mandíbulas, con doble bisel.
    const V pinza=b.centro+derecho*.276+superior*.040+anterior*.726+largo*(.86*(1.-avance));
    auto p=[&](double x,double y,double z){return pinza+largo*x+ancho*y+normal*z;};
    for(int32 lado:{-1,1}){
        Tela(g,34,24,[&](int32 i,int32,double s){
            const double u=double(i)/34.,x=-.028+u*1.17;
            const double contorno=.65+.35*S(0.,.045,u);
            const double a=contorno*(.0075+.012*S(.0,.32,u)+.025*S(.23,.78,u));
            const double n=contorno*(.022+.046*S(.04,.52,u)+.021*S(.38,.85,u));
            const double corte=.0069+.008*S(.103,.442,u)*(1.-S(.43,.66,u));
            const double y=std::cos(Tau*s),z=std::sin(Tau*s);
            auto forma=[](double q,double pot){return std::copysign(std::pow(std::abs(q),pot),q);};
            const V nn=Unidad(ancho*(forma(y,1.53)/a)+normal*(forma(z,1.53)/n));
            const double brillo=.64+.22*std::abs(z)+.48*std::pow(std::abs(y*.707+z*.707),16.);
            const V pos=p(x,lado*(a+corte)+forma(y,.47)*a,forma(z,.47)*n);
            const uint32 metal=u<.114?0xBFC9C7:u<.147?0x688392:0x92AABD;
            g.Vertice(pos,nn,Luz(T(metal,255),brillo));
        });
        Bisel(g,p(-.027,.0138*lado,0.),ancho,normal,largo,V(.0066,.014,.004),0x9EB1B6);
        // La línea exterior y el bisel interior separan las dos piezas.
        Ruta guia;
        for(int32 j=0;j<=10;j++){
            const double q=j*.095;
            guia.Punto(p(q,lado*(.014+.014*S(.1,.31,q)+.023*S(.28,.90,q)),.021+.050*S(.05,.60,q)+.025*S(.43,.98,q)),.0028);
        }
        Trazar(g,guia,0.,0xBBD6DC,24,7,0.,0.,Blanco,1.,true,255);
    }
    // Aguja curvada. El extremo fino se distingue del extremo unido al hilo.
    Ruta aguja;
    auto arco=[&](double alpha){
        return p(.137*(std::cos(alpha)-1.),.137*std::sin(alpha),-.042*std::sin(alpha));
    };
    for(int32 j=0;j<=34;j++){
        const double u=j/34.;
        aguja.Punto(arco(L(-1.95,.824,u)),.0082*(.035+.965*S(.0,.27,u)));
    }
    Trazar(g,aguja,0.,0xE9F6FF,44,13,0.,0.,Blanco,1.,true,255);
    Ruta hebra;
    const V ojo=arco(.824);
    hebra.Punto(ojo,.0043);
    hebra.Punto(ojo-largo*.066+ancho*.064,.0044);
    hebra.Punto(ojo-largo*.127+ancho*.158+normal*.017,.0045);
    hebra.Punto(ojo-largo*.114+ancho*.235+normal*.051,.0045);
    hebra.Punto(ojo-largo*.049+ancho*.390+normal*.06,.0045);
    hebra.Punto(ojo-largo*.076+ancho*.674+normal*.137,.0045);
    Trazar(g,hebra,0.,0x407DAB,38,8,0.,0.,Blanco,1.,true,255);
    if(avance>.875){
        e.Rotulo(p(.151,.029,.008),TEXT("Portaagujas"),1,.308,Blanco);
        e.Rotulo(arco(-1.179),TEXT("Aguja curva"),1,-.02,Calido);
    }
}

static Cam Escena(FAstraDibujo& e,Estado v)
{
    // Si la toma anterior ya mostró la unión, respetar el estado alcanzado.
    // El pulso y la cámara siguen siendo los de la escena. La reproducción
    // interactiva normal conserva el proceso completo desde el primer punto.
    v.acabadoPared=e.Id==TEXT("by_pared")||e.Id==TEXT("by_trayecto")||e.Id==TEXT("by_conducto");
    bool retomaLuz=false;
#if WITH_EDITOR
    if(e.Retoma==FAstraDibujo::ERetoma::SuturaCompleta&&v.fase==15&&e.Id==TEXT("by_encuentro")&&e.Frase==4)
        v.hilo=1.;
    if(e.Retoma==FAstraDibujo::ERetoma::LuzAbierta&&v.fase==2&&e.Id==TEXT("by_union")&&e.Frase==2)
    {
        v.abrirUnion=1.;v.flujo=1.;retomaLuz=true;
    }
#endif
    v.dosVias=v.fase==3&&!v.red&&!v.torax&&(e.Id==TEXT("by_dos_vias")||(v.circuito&&e.Id==TEXT("by_trayecto")));
    if(v.dosVias)
    {
        // La pared debe cubrir la luz antes de que las ramas recobren
        // la posición de la vista exterior. Las marcas ya son externas.
        // En el paso 19 el origen se identifica al oír "desde la subclavia".
        // La lección T y las comparaciones conservan su propio reloj.
        if(e.Id==TEXT("by_dos_vias"))
            v.localizar=S(.281,.335,v.u)*(1.-S(.407,.461,v.u));
        const double ventana=(1.-S(.846,.945,v.u))*(1.-S(.11,.68,v.localizar));
        v.abrirDA*=ventana;v.abrirUnion*=ventana;
    }
    Piel& g=e.Piel[0];
    const int32 limite=g.V.Num()+(v.dosVias?120000:105000);
    g.V.Reserve(limite);g.N.Reserve(limite);g.C.Reserve(limite);
    g.I.Reserve(g.I.Num()+(v.dosVias?682000:520000));
    const Encuentro b(v.pulso);
    const Ruta r=b.Trayecto(v.y,v.libre);
    const Cam c=Camara(v,b,r,e.Id==TEXT("by_conducto"));
    const V vista=Mirada(c);
    if(v.fase==10||v.fase==11)
    {
        const int32 base=g.V.Num();
        Corazon(g,v,0.);
        TejidoETE(g,base,v.fase==11);
        if(!v.red){
        const V n=NormalETE(),f=Perp(V(.270,.960,-.33),n),x=f^n;
        const V origen=OrigenETE()+n*.055;
        Bisel(g,origen-f*.268,x,n,f,V(.43,.132,.262),0x466B76);
        Bisel(g,origen-f*.045,x,n,f,V(.341,.148,.059),0x75EFE1);
        // Solo las esquinas del sector para no cubrir los bordes móviles.
        for(double lado:{0.,1.})
            e.Tubo({Haz(lado,.18),Haz(lado,1.23)},.024,0x6FC4BB,6);
        }
    }
    else if(v.eco)
    {
        const double altura=12.80*(1.-S(.065,.255,v.u));
        const int32 base=g.V.Num();
        Corazon(g,v,altura);
        if(altura<7.70)TejidoETE(g,base,false,altura);
        if(v.puente)
        {
            // El perfil inicial deja reconocer el injerto. Después el mismo
            // plano aparta sus porciones anteriores para ver el sector completo.
            const int32 ini=g.V.Num(),indice=g.I.Num();
            Injerto(g,v,b,r);
            // Conservar el origen arterial en el perfil posoperatorio. El mismo
            // plano recorta el arco, la subclavia y la porción proximal.
            ContextoSuperior(e,v,r,vista,c.alto,base);
            if(altura<12.79)
            {
                const int32 fin=g.V.Num();
                TArray<int32> caras;
                caras.Append(g.I.GetData()+indice,g.I.Num()-indice);
                g.I.SetNum(indice,EAllowShrinking::No);
                TArray<double> alturas;
                alturas.Reserve(fin-ini);
                const V emisor=OrigenETE(),n=NormalETE();
                for(int32 i=ini;i<fin;++i)alturas.Add(((g.V[i]-emisor)|n)-altura);
                for(int32 i=0;i<caras.Num();i+=3)
                {
                    const int32 a=caras[i],d=caras[i+2],h=caras[i+1];
                    Recortar(g,a,d,h,alturas[a-ini],alturas[d-ini],alturas[h-ini]);
                }
            }
        }
        ViaPosterior(g);
        Transductor(e,v);
    }
    else
    {
        const int32 base=g.V.Num();
        Corazon(g,v);
        Principal(g,v);
        if(v.puente)Injerto(g,v,b,r);
        if(v.dosVias)SuturaDosVias(g,v,b,r,c.alto);
        else if(v.fase==15 || v.fase==2 || v.fase==3)Sutura(g,v,b,c.alto);
        if(!v.torax)
        {
            if(ArcoVisible(v))ContextoSuperior(e,v,r,vista,c.alto,base);
            if(v.localizar>.42)AstraAccesoTorax::HombroIzquierdo(e);
            if(!v.circuito && v.puente && v.flujo>0. && c.alto>4.)
            {
                const int32 signo=v.fase==8?-1:1;
                const double tam=CF::Acota(.044,.169,.0104*c.alto);
                Indicar(g,r,v.camino,0.,vista,tam,signo<0?0xFFE474:Cian,signo,r.fin);
            }
            if(v.circuito)TrazasCircuito(e,v,r,vista,c.alto);
            else if(v.abrirDA>.0 || v.abrirUnion>.0)SeguirSangre(e,v,b,r);
            if(v.fase==2&&!retomaLuz)Portaagujas(e,v,b);
            if(v.fase==4)Sensor(e,v,r);
            if(v.fase==14 || v.fase==15)Estabilizador(g,v);
            if(v.fase>=12 && v.ventana>.95)
            {
                const double s=SitioCalibre;
                const V t=r.Tangente(s,0.),n=Perp(vista,t),a=n^t;
                const V p=r.Leer(s,0.).p+n*.018;
                const double radio=r.Leer(s,0.).r;
                const double w=.006+radio*std::sqrt(1.-Sq(.739)+Sq(.739*(1.-.705*v.espasmo)));
                for(int32 j:{-1,1})
                {
                    const V foco=p+a*(j*w);
                    e.Tubo({foco+(a*(.071*j)-t*.052),foco,foco+(a*(.071*j)+t*.052)},
                         .009,v.espasmo>.46?Rosa:Cian,7);
                }
            }
        }
    }
    if(!v.torax)Anclas(e,v,c,b,r);
    return c;
}
} // GeometriaPuente

FVector RecorridoMamaria(double Pulso,double Libre,double U,double& Radio)
{
    using namespace GeometriaPuente;
    // Misma interpolación y mismo origen que en EnTorax. El latido ya
    // está aplicado en Trayecto. No se aplica una segunda vez al leer.
    static const Ruta alta=MamariaProximal(false);
    const Ruta baja=Encuentro(K(Tiempo(Pulso))).Trayecto(false,K(Tiempo(Libre)));
    const double s=K(Tiempo(U))*(alta.fin+baja.fin);
    const Nodo q=s<=alta.fin?alta.Leer(s,0.):baja.Leer(s-alta.fin,0.);
    Radio=q.r;
    return q.p;
}

// Un trayecto por estado físico. Las estaciones se leen sin reconstruir
// 125 veces la misma unión ni conservar una caché entre pacientes o fotogramas.
void MuestrearMamaria(double Pulso,double Libre,TConstArrayView<double> U,TArray<FVector>& Puntos,TArray<double>& Radios)
{
    using namespace GeometriaPuente;
    static const Ruta alta=MamariaProximal(false);
    const Ruta baja=Encuentro(K(Tiempo(Pulso))).Trayecto(false,K(Tiempo(Libre)));
    Puntos.Reset(U.Num());Radios.Reset(U.Num());
    for(double u:U){
        const double s=K(Tiempo(u))*(alta.fin+baja.fin);
        const Nodo q=s<=alta.fin?alta.Leer(s,0.):baja.Leer(s-alta.fin,0.);
        Puntos.Add(q.p);Radios.Add(q.r);
    }
}
double ContraccionETE(double Segundos)
{
    return GeometriaPuente::Acortamiento(Segundos);
}
DatoDeCiclo DatosETE(double Segundos)
{
    const auto& s=GeometriaPuente::Modelo().En(GeometriaPuente::Tiempo(Segundos));
    return {s.P[AstraLatido::AI],s.P[AstraLatido::VI],s.V[AstraLatido::VI],
        s.Q[AstraLatido::AI],s.Q[AstraLatido::VI],GeometriaPuente::AperturaAV(Segundos,true)};
}
double PresionAortaETE(double Segundos)
{
    return GeometriaPuente::Modelo().En(GeometriaPuente::Tiempo(Segundos)).P[AstraLatido::Aorta];
}
FVector ReferenciaETE(int32 Parte,double Segundos)
{
    return GeometriaPuente::Referencia(Parte,ContraccionETE(Segundos));
}
void PlanoETE(FAstraDibujo& E,double Segundos)
{
    GeometriaPuente::Corazon(E.Piel[0],GeometriaPuente::Estado(6,0.,Segundos),7.7);
    GeometriaPuente::ViaPosterior(E.Piel[0]);
}
void AntesDeConectar(FAstraDibujo& E,double Segundos)
{
    using namespace GeometriaPuente;
    const Estado v(0,0.,Segundos);
    Piel& g=E.Piel[0];
    const int32 base=g.V.Num();
    Corazon(g,v);
    Principal(g,v);
    ContinuarArco(g,base);
}
FVector PuntoDA(double Segundos,double S,double Radio)
{
    return GeometriaPuente::SobreDA(S,GeometriaPuente::CF::Contraccion(Segundos),Radio);
}
void EnTorax(FAstraDibujo& E,double Segundos,bool ConPuente,double Pulso,bool RamasAltas)
{
    GeometriaPuente::Estado v(ConPuente?5:0,0.,Segundos,true);
    if(Pulso>=0.)v.pulso=v.pulsoGlobal=FMath::Clamp(Pulso,0.,1.);
    GeometriaPuente::Escena(E,v);
    // El atlas aporta el arco. En la vista general hay que mantener el origen del
    // puente en la subclavia. La escena quirúrgica ya coloca esas dos ramas.
    if(RamasAltas&&ConPuente){
        using namespace GeometriaPuente;
        Trazar(E.Piel[0],Subclavia(false),0.,0xD7654F,76,24,0.,0.,Blanco,1.,true);
        Trazar(E.Piel[0],MamariaProximal(false),0.,0xEB9065,38,18);
    }
}
void Construir(FAstraDibujo& E,int32 Fase,double U,double Segundos,
               FVector& CentroCM,double& AltoCM,double& GiroGrados,double& ElevGrados)
{
    const auto Cam=GeometriaPuente::Escena(E,GeometriaPuente::Estado(FMath::Clamp(Fase,0,16),U,Segundos));
    CentroCM=Cam.centro;AltoCM=Cam.alto;GiroGrados=Cam.giro;ElevGrados=Cam.elev;
}
void Caudal(FAstraDibujo& E,int32 Fase,double U,double Segundos,
            double PasoInjerto,double PasoNativo,double PasoDistal,
            FVector& CentroCM,double& AltoCM,double& GiroGrados,double& ElevGrados,double PulsoRed)
{
    const int32 indice=FMath::Clamp(Fase,0,16);
    GeometriaPuente::Estado v(indice,U,Segundos);
    if(PulsoRed>=0.){
        v.red=true;
        v.pulsoGlobal=v.pulso=GeometriaPuente::K(PulsoRed);
    }
    if(indice==3 || indice==4)
    {
        v.circuito=true;
        v.injertoT=GeometriaPuente::Tiempo(PasoInjerto);
        v.nativaT=GeometriaPuente::Tiempo(PasoNativo);
        v.distalT=GeometriaPuente::Tiempo(PasoDistal);
    }
    const auto Cam=GeometriaPuente::Escena(E,v);
    CentroCM=Cam.centro;AltoCM=Cam.alto;GiroGrados=Cam.giro;ElevGrados=Cam.elev;
}
void Calibre(FAstraDibujo& E,double Espasmo,double Segundos,
             FVector& CentroCM,double& AltoCM,double& GiroGrados,double& ElevGrados)
{
    GeometriaPuente::Estado v(13,0.,Segundos);
    v.espasmo=GeometriaPuente::K(GeometriaPuente::Tiempo(Espasmo));
    v.ventana=1.;
    // La leyenda responde al calibre actual, sin suponer un sentido de cambio.
    v.u=v.espasmo>.67?0.:v.espasmo<.33?1.:.5;
    const auto cam=GeometriaPuente::Escena(E,v);
    CentroCM=cam.centro;AltoCM=cam.alto;GiroGrados=cam.giro;ElevGrados=cam.elev;
}
} // AstraInjerto
#include "AstraSeccionArco.inl"

