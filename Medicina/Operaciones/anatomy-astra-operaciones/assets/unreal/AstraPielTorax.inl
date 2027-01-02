// Operación / bypass piel. Incluir tras AstraAccesoTorax.cpp, fuera de sus espacios
// de nombres. E ya está iniciado. No cambia el estado de las otras fases del bypass.
//
// El campo y sus anclas se expresan en centímetros del mismo atlas que Pared.
// Los poros, la película de sangre y la gasa ilustran un mecanismo. Ninguno de
// ellos expresa una medición individual, una pérdida en ml o una respuesta clínica.
// La única fuente de la evolución del sangrado es el reloj externo del capítulo.
namespace AstraAccesoTorax {
namespace PielDocente {
using namespace Pared;
constexpr double Nivel=46.25;
constexpr uint32 SangreClara=0xFF9281;
constexpr uint32 TelaClara=0xD1EDF1;
struct FCamara {
    V Centro;
    double Alto,Giro,Elevacion;
};
static FCamara Entre(const FCamara& a,const FCamara& b,double k){
    return {a.Centro+(b.Centro-a.Centro)*k,L(a.Alto,b.Alto,k),L(a.Giro,b.Giro,k),L(a.Elevacion,b.Elevacion,k)};
}
static double Entrada(double x){return FMath::IsFinite(x)?Sat(x):0.;}

// El marcador se adapta a la piel (2247) incluso al respirar. La abertura
// que se ve en el paño estéril no abre la superficie del paciente.
static V SitioPiel(const FEstado& s,double x,double z){
    return PielLocal(s,x<0.?-1:1,FMath::Abs(x),z);
}
static FCamara DesdePiel(FAstraDibujo& e,double u,double segundos){
    FEstado s(0,u,segundos);
    s.Campo=.92+.08*S(.0,.22,u);
    auto& g=e.Piel[0];
    for(int lado:{-1,1})Superficie(g,s,lado);
    const double viaje=S(.21,.95,u),cerca=S(.39,.94,u);
    const V punto=SitioPiel(s,0.,Nivel);
    // El trazo se apaga antes del plano de detalle. No hay un instrumento
    // suspendido ni una incisión anticipada en esta introducción.
    const double guia=(1.-S(.42,.74,u))*S(0.,.11,u);
    if(guia>.019)for(int j=0;j<19;++j){
        const double z=38.83+j*.802;
        if(FMath::Abs(z+.17-Nivel)<1.13)continue;
        const V arriba(0.,.055,0.);
        e.Tubo({SitioPiel(s,0.,z)+arriba,SitioPiel(s,0.,z+.33)+arriba},.036*guia,0xFBE1A5,9);
    }
    // El centro del círculo coincide con el que se continúa en el corte celular.
    const double radio=L(.86,.295,cerca)*(1.+.034*FMath::Cos(4.2*segundos));
    for(int j=0;j<2;++j){
        TArray<V> halo;halo.Reserve(65);
        const double r=radio*(j?.842:1.);
        for(int i=0;i<=64;++i){
            const double a=Tau*i/64.;
            halo.Add(SitioPiel(s,r*FMath::Cos(a),Nivel+r*FMath::Sin(a))+V(0.,.041,0.));
        }
        e.Tubo(halo,radio*(j?.018:.042),j?0xFFEBBB:0x53DEC9,8);
    }
    e.Bola(punto+V(0.,.05,0.),V(.078,.047,.078)*radio,0xFDE7AF,FRotator::ZeroRotator,16);
    if(u<.46){
        e.Rotulo(SitioPiel(s,0.,54.08),TEXT("Escotadura yugular"),-1,.6,Marfil);
        e.Rotulo(SitioPiel(s,0.,41.42),TEXT("Línea media"),-1,-.52,Ocre);
    }else{
        e.Rotulo(SitioPiel(s,-L(2.02,.92,cerca),Nivel+.74),TEXT("Piel intacta"),-1,.31,Marfil);
    }
    e.Rotulo(punto+V(0.,.061,0.),TEXT("Sobre el esternón"),1,.26,Menta);
    // Interpolación geométrica del campo para que el acercamiento termine suave.
    return {V(0.,L(9.66,punto.Y,viaje),L(46.41,Nivel,viaje)),
            23.6*FMath::Pow(4.31/23.6,viaje),L(-99.,-87.,viaje),L(14.,7.,viaje)};
}

// Se mira desde la cavidad hacia la pared anterior. Se retiran el corazón y el
// saco de la línea de visión. La izquierda de la persona queda a la izquierda.
#include "AstraPiel884.inl"
static FCamara ParedInterior(FAstraDibujo& e,double u,double segundos){
    FEstado s(3,u,segundos);
    auto& g=e.Piel[0];
    const bool realzada=AstraParedVascular::Disponible();
    if(realzada)AstraParedVascular::Posterior(e,0.,segundos,false);
    else{
    const auto& atlas=Entorno();
    for(int lado:{-1,1}){
        MedioEsternon(g,s,lado);
        if(!atlas.Valida)Costillas(g,s,lado);
    }
    if(atlas.Valida){
        // Clavículas, cartílagos, arcos e intercostales del mismo lecho.
        // No duplicar la subclavia de Vasos ni superponer la aorta al esternón.
        for(const auto& grupo:atlas.Partes)if(grupo.Clase<=4)
            FAnatomiaRegional::Agregar(g,grupo,&s);
    }
    Vasos(g,s);
    VasosPiel(g,s,u);
    }
    const int base=g.V.Num();
    Diafragma(g,s);
    // Buscar en la propia malla 431 reconstruida. El relieve de fibras modifica
    // la altura tabulada y la etiqueta debe permanecer sobre el tejido visible.
    V anclaDiafragma(3.81,3.32,Cupula(3.81,3.32));
    double distancia=1.e9;
    for(int j=base;j<g.V.Num();++j){
        const V& p=g.V[j];const double d=Cuad(p.X-3.81)+Cuad(p.Y-3.32);
        if(d<distancia){distancia=d;anclaDiafragma=p;}
    }
    const V toracica=AstraParedVascular::Arteria(1,46.31)-V(0.,.143,0.);
    const V cuerpo=realzada?AstraParedVascular::SobrePared(1,.57,45.17):DorsoEsternon(45.17);
    const V xifoides=realzada?AstraParedVascular::SobrePared(-1,.27,39.63):DorsoEsternon(39.63);
    e.Rotulo(toracica,TEXT("Torácica interna izq."),-1,.63,Ocre);
    if(u<.59)e.Rotulo(anclaDiafragma,TEXT("Diafragma"),-1,-.28,Menta);
    else{
        const V rama=realzada?AstraParedVascular::Rama(1,46.06,-1.,.93):FMath::Lerp(Mamaria(44.3),V(.88,DorsoEsternon(44.71).Y-.051,44.71),.5)+V(0.,-.195,-.049);
        e.Rotulo(rama,TEXT("Rama esternal · modelo"),-1,-.67,Menta);
    }
    e.Rotulo(cuerpo,TEXT("Cuerpo del esternón"),1,.88,Marfil);
    if(u<.50)e.Rotulo(xifoides,TEXT("Xifoides"),1,-.61,Marfil);
    else e.Rotulo(AstraParedVascular::Arteria(-1,46.08)-V(0.,.135,0.),TEXT("Torácica interna der."),1,-.88,Ocre);
    // Mirada superior moderada para ver a la vez la cúpula y el extremo inferior
    // del esternón, sin ocultar el xifoides detrás del diafragma.
    if(realzada)return Entre({V(.1,7.43,44.38),17.94,90.,13.2},
          {V(.18,7.80,44.79),12.89,94.7,10.},S(.08,.94,u));
    return Entre({V(.78,6.97,44.28),16.32,84.,15.1},
                 {V(.91,7.03,43.51),14.28,97.,19.1},S(.12,.91,u));
}

// Las irregularidades se generan en la superficie medial del cuerpo esternal
// 506. Las coordenadas del poro acompañan a ese mismo borde al separar la pared.
static double Muestra(int i,int j,uint32 c){
    uint32 v=uint32(i)*0x9E3779B9u+uint32(j)*0x85EBCA77u+c;
    v=(v^(v>>16))*0x21f0aaadu;v=(v^(v>>15))*0x735a2d97u;
    return double(v^(v>>15))/4294967296.;
}
struct FPorosidad {double A,Z;};
static FPorosidad Poro(int i,int j){
    return {(i+.15+.70*Muestra(i,j,371u))/8.,
            Nivel+(j+.15+.70*Muestra(i,j,137u))/6.5};
}
struct FHuella {
    FPorosidad Donde;
    double Ancho,Carga;
};
static const FHuella* Origenes(){
    static const FHuella sitios[]={
        {Poro(4,1),.135,1.},{Poro(2,-4),.101,.82},{Poro(5,5),.086,.77},
        {Poro(3,7),.075,.66},{Poro(5,-7),.102,.88},{Poro(2,3),.067,.57},
        {Poro(4,-2),.076,.73},{Poro(3,-9),.061,.49}};
    return sitios;
}
constexpr int Fuentes=8;
struct FRelieve {double Altura;FColor Color;};
// Sección de una red esponjosa. Las trabéculas cortas, los espacios
// medulares y los puntos de rezumado están en las coordenadas del esternón.
// Geometría ilustrativa. La referencia SEM (PMID 1104794) fue preparada
// sin médula. No inferimos del aspecto seco una luz ni un flujo en vivo.
static double CampoMedular(double x,double z,uint32 clave){
    const int i=FMath::FloorToInt(x),j=FMath::FloorToInt(z);
    const double u=S(.0,1.,x-i),v=S(.0,1.,z-j);
    return 2.*L(L(Muestra(i,j,clave),Muestra(i+1,j,clave),u),
        L(Muestra(i,j+1,clave),Muestra(i+1,j+1,clave),u),v)-1.;
}
static FRelieve Trabeculas(double a,double z){
    // Milímetros locales aproximados. El corte se curva con la pieza 506.
    const double x=16.5*a,h=10.*(z-Nivel);
    const double placa=CampoMedular(.35*x-.113*h,.24*h+.19*x,723u);
    const double grano=CampoMedular(x*2.45,h*2.65,555u);
    const double val=.036*grano+.056*placa;
    const double ancho=CampoMedular(.37*x,.42*h,10351u);
    const double bajo=.098+.024*ancho+.009*grano,alto=.902+.027*placa+.01*grano;
    const double borde=S(bajo-.032,bajo+.05,a)*(1.-S(alto-.052,alto+.033,a));
    const FColor cortical=Luz(C(0xE5CEA9),.922+val+.038*ancho);
    if(borde<.000001)return {.004*grano,cortical};
    // Dos familias de láminas entrelazadas en el corte. Las variaciones
    // a diferente escala evitan que se repita una celda a lo largo del hueso.
    const double xx=x+.47*CampoMedular(.31*x,.21*h,2183u)+.119*CampoMedular(x,h,645u);
    const double zz=h+.38*CampoMedular(.28*x,.25*h,1489u)+.129*CampoMedular(1.13*x,.83*h,5637u);
    const double c=CampoMedular(.982*xx+.58*zz,.84*zz-.59*xx,3213u);
    const double d=CampoMedular(1.07*xx-.73*zz,1.17*zz+.77*xx,28579u);
    const double e=CampoMedular(1.88*xx+.57*zz,1.67*zz-.54*xx,6523u);
    const double f=CampoMedular(.53*xx-.61*zz,.55*zz+.62*xx,577u);
    const double p1=c+.22*d+.156*e+.12*f;
    const double p2=d+.18*e+.15*grano;
    const double fondo=FMath::Clamp(.46+.27*f+.16*placa+.21*ancho,.0,1.);
    const double red1=1.-S(.036+.08*fondo,.166+.18*fondo,FMath::Abs(p1));
    const double red2=(1.-S(.034,.229,FMath::Abs(p2)))*S(-.25,.45,c+.51*placa);
    const double red3=.71*S(.12,.58,e+.35*grano)*S(.035,.53,f)*(1.-S(.29,.72,FMath::Abs(d)));
    // Mantener cada ostio donde lo busca la simulación existente.
    double poro=0.;
    const auto* sitios=Origenes();
    for(int i=0;i<Fuentes;i++){
        const double dz=10.*(z-sitios[i].Donde.Z);
        if(FMath::Abs(dz)>1.18)continue;
        const double dx=16.5*(a-sitios[i].Donde.A);
        poro=FMath::Max(poro,1.-S(.028,.32+.078*ancho,dx*dx+dz*dz));
    }
    const double red=Sat(1.-(1.-red1)*(1.-red2)*(1.-red3))*(1.-poro);
    const double valle=Sat(.23+.48*FMath::Abs(p1)+.18*grano+.33*poro);
    const double altura=.019*red-.024*valle+.006*grano+.009*ancho+.004*e;
    const FColor estroma=Mez(C(0x6B2722),C(0xBE744C),fondo);
    const FColor medula=Mez(estroma,C(0x51181D),.62*valle);
    const FColor lamina=Mez(C(0xC9936A),C(0xF4D9AE),Sat(.69+.4*placa+.15*grano));
    FColor color=Luz(Mez(medula,lamina,red),.97+.22*grano+.08*f);
    color.A=red>.61?234:231;
    return {L(.004*grano,altura,borde),Mez(cortical,color,borde)};
}

// Refinar sólo las caras centrales de la sección ya construida. El contorno,
// el espesor y la posición proceden de los vértices de MedioEsternon. Los
// demás planos continúan usando la resolución original del atlas.
struct FCara {
    static constexpr int Filas=130,Columnas=14,Desde=36,Hasta=85;
    static constexpr int NX=138,NY=(Hasta-Desde)*9;
    V Fondo[Filas+1],Frente[Filas+1];
    void Leer(M& g,const FEstado& s){
        const int v0=g.V.Num(),i0=g.I.Num();
        MedioEsternon(g,s,1);
        const int base=g.V.Num()-(Filas+1)*(Columnas+1);
        const bool esperado=g.V.Num()-v0==(31+Columnas+1)*(Filas+1)&&
                             g.I.Num()-i0==(30+Columnas)*Filas*6;
        for(int j=0;j<=Filas;++j){
            if(esperado){
                Fondo[j]=g.V[base+j*(Columnas+1)];
                Frente[j]=g.V[base+j*(Columnas+1)+Columnas];
            }else{
                const double z=L(38.385,54.214,double(j)/Filas);
                const auto b=Esternon(z);
                Fondo[j]=s.Hueso(1,0.,b.Fondo,z);Frente[j]=s.Hueso(1,0.,b.Frente,z);
                // Si una revisión cambia la topología, se conserva su superficie.
                Fondo[j].X-=.052;Frente[j].X-=.052;
            }
        }
        if(esperado){
            const int primerIndice=g.I.Num()-(Filas-Desde)*Columnas*6;
            g.I.RemoveAt(primerIndice,(Hasta-Desde)*Columnas*6,EAllowShrinking::No);
        }
    }
    V Sitio(double a,double z)const{
        const double f=Sat((z-Fondo[0].Z)/(Fondo[Filas].Z-Fondo[0].Z))*Filas;
        const int k=FMath::Min(Filas-1,int(f));
        const V p=Fondo[k]+(Frente[k]-Fondo[k])*a;
        const V q=Fondo[k+1]+(Frente[k+1]-Fondo[k+1])*a;
        return p+(q-p)*(f-k);
    }
    double Z(double v)const{return L(Fondo[Desde].Z,Fondo[Hasta].Z,v);}
};
// Sólo texturas sintéticas de relieve en memoria, sin precalcular sangre ni guardar cuadros.
struct FPatron {
    TArray<FRelieve> Puntos;
    FPatron(const FCara& c){
        Puntos.Reserve((FCara::NX+1)*(FCara::NY+1));
        for(int j=0;j<=FCara::NY;++j)for(int i=0;i<=FCara::NX;++i){
            const double v=double(j)/FCara::NY;
            FRelieve muestra=Trabeculas(double(i)/FCara::NX,c.Z(v));
            muestra.Altura*=S(0.,.033,v)*(1.-S(.967,1.,v));
            Puntos.Add(muestra);
        }
    }
};
static double Mancha(double a,double z,double carga){
    if(carga<.001)return 0.;
    double mayor=0.;
    const auto* huellas=Origenes();
    for(int j=0;j<Fuentes;++j){
        const auto& f=huellas[j];
        const double dv=z-f.Donde.Z;
        if(FMath::Abs(dv)>.59)continue;
        const double da=1.72*(a-f.Donde.A)+.042*FMath::Sin(15.*dv+j)*dv;
        const double r=f.Ancho*(.47+1.27*carga);
        const double d=(da*da+Cuad(dv*(dv<0.?.68:1.13)))/(r*r);
        mayor=FMath::Max(mayor,f.Carga*(1.-S(.22,1.45,d)));
    }
    return mayor*FMath::Sqrt(carga);
}
static void Canto(M& g,const FCara& c,double visible){
    static const FPatron patron(c);
    int indice=0;
    Pano(g,FCara::NX,FCara::NY,-1,[&](double a,double v)->FPunto{
        const auto& m=patron.Puntos[indice++];
        const double z=c.Z(v);
        V p=c.Sitio(a,z);p.X-=m.Altura;
        const double sangre=Mancha(a,z,visible);
        const FColor tono=Mez(m.Color,C(0x731820),sangre*.91);
        return {p,tono};
    });
}
// La forma húmeda crece en los centros de la misma trama. El acúmulo tiñe el
// lecho, mientras que la fuente instantánea alimenta el menisco en cada poro.
static V Rezumar(FAstraDibujo& e,const FCara& c,double tiempo,double escape,double visible,double contacto){
    const auto* huellas=Origenes();
    V principal=c.Sitio(huellas[0].Donde.A,huellas[0].Donde.Z);
    for(int j=0;j<Fuentes;++j){
        const auto& f=huellas[j];
        const double flujo=Sat(escape*f.Carga),resto=Sat(visible*f.Carga);
        const double pulso=1.+.054*FMath::Sin(3.81*tiempo+j*2.517)*flujo;
        const double r=f.Ancho*FMath::Sqrt(.75*flujo+.47*resto)*pulso;
        if(r<.008)continue;
        const double alto=(.017+r*(.42+.49*flujo))*(1.-.88*contacto);
        const V origen=c.Sitio(f.Donde.A,f.Donde.Z);
        const double largo=r*(1.14+.57*resto);
        const V centro=origen+V(.009,0.,-.39*r*resto);
        e.Bola(centro,V(alto,r,largo),j%3==1?0xA41D27:0x95131F,FRotator::ZeroRotator,23);
        if(j==0)principal=centro-V(alto,0.,0.);
        if(alto>.024){
            const V brillo=centro+V(-.86*alto,.30*r,.38*largo);
            e.Bola(brillo,V(.052*alto,.112*r,.066*largo),0xF7B49E,FRotator::ZeroRotator,10);
        }
    }
    return principal;
}

// La gasa entra y sale sujeta desde el lado anterior. La cara en contacto
// permanece en el plano del hueso al comprimirse el espesor de las fibras.
struct FGasa {
    const FCara& Cara;
    double Lejos,Presion,Tinte;
    FGasa(const FCara& c,double u,double escape,double visible):
        Cara(c),Lejos(1.-S(.012,.2,u)+S(.60,.794,u)),
        Presion(S(.20,.278,u)*(1.-S(.554,.60,u))),
        Tinte(S(.205,.474,u)*Sat(1.2*visible+.54*escape)){}
    V Hilo(double a,double v,double capa)const{
        const double x=2.*a-1.,y=2.*v-1.;
        const double cruce=Cuad(Cuad(x))*Cuad(Cuad(y));
        const double z=Nivel+1.67*y*(1.-.061*cruce)+.025*FMath::Sin(9.5*a+1.4*v);
        const double b=.95*x*(1.-.12*cruce)+.023*FMath::Cos(13.*v+2.*a);
        const V p=Cara.Sitio(.5,z);
        const double onda=.030*FMath::Cos(8.2*a-4.7*v)+.023*FMath::Sin(23.*a+6.1*v);
        const double tejido=.0055*FMath::Cos(Tau*24.*a)*FMath::Cos(Tau*39.*v);
        const double pliegue=.077*Bulto((x-.31)*5.1)*Bulto((y-.23)*3.4);
        const double espesor=.468-.201*Presion+onda+tejido-pliegue-.032*cruce;
        const V traslado(-.91*Lejos,7.43*Lejos,3.06*Lejos);
        return p+V(-.031-capa*espesor-.044*cruce,b,0.)+traslado;
    }
    FColor Algodon(double a,double v)const{
        const double urdimbre=FMath::Cos(Tau*24.*a),trama=FMath::Cos(Tau*39.*v);
        const double borde=FMath::Min(FMath::Min(a,1.-a),FMath::Min(v,1.-v));
        const double fibra=.945+.052*urdimbre+.042*trama+.064*trama*urdimbre-.10*(1.-S(0.,.024,borde));
        const double n=.062*FMath::Sin(79.*v+41.*a)+.048*FMath::Cos(77.*a-28.*v);
        const double mancha=Mancha(L(-.048,1.048,a),Nivel+3.34*(v-.5),.87);
        const FColor tono=Mez(C(0xE7EBDF),C(0xA33338),Tinte*S(.008,.64,mancha+n)*.79);
        return Luz(tono,fibra);
    }
    void Dibujar(M& g)const{
        if(Lejos>.985)return;
        Pano(g,96,156,-1,[&](double a,double v)->FPunto{return {Hilo(a,v,1.),Algodon(a,v)};});
        Pano(g,21,33,1,[&](double a,double v)->FPunto{return {Hilo(a,v,0.),C(0xBAC1B9)};});
        for(int k=0;k<4;++k){
            const bool vertical=k<2;
            const double lado=double(k&1);
            Pano(g,vertical?92:56,16,(k==0||k==3)?1:-1,[&](double f,double h)->FPunto{
                const double a=vertical?lado:f,v=vertical?f:lado;
                const double surco=.5+.5*FMath::Cos(Tau*4.*h);
                V p=Hilo(a,v,h);p[vertical?1:2]+=(lado-.5)*.037*surco;
                return {p,Luz(Algodon(a,v),.72+.21*surco)};
            });
        }
        // Dos ramas convergen sobre el pliegue del mismo paño y continúan fuera de campo.
        const V punta=Hilo(.65,.613,1.);
        for(int lado:{-1,1}){
            Perfil(g,34,14,V(0.,0.,1.),.53,true,[&](double f)->FTramo{
                const double abre=.063+.099*S(.044,.35,f)+.083*f;
                const V p=punta+V(-.022-.678*f,.013+8.21*f,lado*abre+3.56*f);
                const double ancho=L(.054,.121,S(.0,.28,f));
                return {p,ancho,.052+.032*f,C(0x9AADB7)};
            });
        }
    }
};

static FCamara Campo(FAstraDibujo& e,int plano,double u,double segundos,double escape,double visible){
    const bool resumen=plano==4,control=plano==3;
    FEstado s(2,.86,segundos);
    s.Aire=0.;
    s.Brecha=resumen?L(.86,1.,S(.0,.81,u)):.86;
    M& g=e.Piel[0];
    // Mismo saco aún cerrado de la fase de separación. No hay extrapolación
    // de la salida de la herida al líquido pericárdico ni al corazón.
    Mediastino(g,s);
    Saco(e,s);
    V tejido=PielLocal(s,-1,.03,47.83);
    for(int lado:{-1,1}){
        const int inicio=g.V.Num();
        Superficie(g,s,lado);
        if(lado<0){
            // El labio del lado derecho comparte la parametrización de Superficie.
            // Tomar una muestra del tejido subcutáneo directamente de esa superficie.
            const int fila=FMath::RoundToInt(float((47.83-36.25)*147./19.1));
            const int indice=inicio+88*183+20*fila+6;
            if(g.V.IsValidIndex(indice))tejido=g.V[indice];
        }
        if(lado<0)MedioEsternon(g,s,lado);
        Costillas(g,s,lado);
    }
    if(AstraParedVascular::Disponible())AstraParedVascular::ContraPared(g,s.Brecha,s.T,s.Aire);
    else Vasos(g,s);
    FCara cara;cara.Leer(g,s);
    Canto(g,cara,visible);
    const double contacto=control?S(.176,.20,u)*(1.-S(.60,.628,u)):0.;
    const V foco=Rezumar(e,cara,segundos,escape,visible,contacto);
    const V central=cara.Sitio(.5,Nivel);
    if(resumen){
        Separador(e,g,s);
        const V piel=PielLocal(s,1,.12,48.03);
        e.Rotulo(tejido,TEXT("Tejido subcutáneo"),-1,.71,Ocre);
        e.Rotulo(FSeccionSaco(s,-1,44.54).Sitio(.27),TEXT("Saco pericárdico"),-1,-.61,Menta);
        e.Rotulo(piel,TEXT("Borde de piel"),1,.88,Marfil);
        e.Rotulo(cara.Sitio(.72,44.42),TEXT("Borde del esternón"),1,-.84,Ocre);
        return Entre({V(1.37,9.1,46.24),17.83,-65.,14.2},
                     {V(1.21,8.53,46.11),20.88,-76.,17.2},S(.08,.86,u));
    }
    const FCamara detalle{central,5.21,-35.7,7.6};
    const FCamara ubicacion{V(1.96,9.18,46.23),13.46,-70.6,15.8};
    const FCamara cam=control?detalle:Entre(ubicacion,detalle,S(.085,.593,u));
    if(!control&&u<.287){
        e.Rotulo(s.Hueso(-1,.22,Esternon(47.64).Frente,47.64),TEXT("Mitad derecha"),-1,.51,Marfil);
        e.Rotulo(cara.Sitio(.94,47.09),TEXT("Mitad izquierda"),1,.84,Marfil);
        e.Rotulo(FSeccionSaco(s,-1,44.38).Sitio(.14),TEXT("Pericardio"),-1,-.67,Menta);
        return cam;
    }
    const FGasa gasa(cara,u,escape,visible);
    if(control)gasa.Dibujar(g);
    const bool cubre=control&&gasa.Lejos<.163;
    e.Rotulo(cara.Sitio(.942,48.06),TEXT("Capa compacta"),1,.075,Marfil);
    e.Rotulo(cara.Sitio(.43,44.37),TEXT("Hueso esponjoso"),-1,-.075,Ocre);
    if(cubre){
        e.Rotulo(gasa.Hilo(.22,.67,1.),contacto>.95?TEXT("Gasa en contacto"):TEXT("Gasa"),-1,.37,TelaClara);
    }else{
        if(escape>.13)e.Rotulo(foco,TEXT("Puntos de rezumado"),-1,.18,SangreClara);
        else if(visible>.06)e.Rotulo(foco,TEXT("Sangre visible"),-1,.18,SangreClara);
        else e.Rotulo(foco,TEXT("Espacio medular"),-1,.18,Ocre);
    }
    return cam;
}
} // PielDocente

void PielTorax(FAstraDibujo& E,int32 Plano,double U,double Segundos,double Escape,double Visible,
               FVector& CentroCM,double& AltoCM,double& GiroGrados,double& ElevGrados){
    const int32 previa=E.Capa;
    E.Capa=0;
    const int32 plano=FMath::Clamp(Plano,0,4);
    const double u=PielDocente::Entrada(U);
    const double tiempo=FMath::IsFinite(Segundos)?Segundos:0.;
    const PielDocente::FCamara cam=plano==0?PielDocente::DesdePiel(E,u,tiempo):
        plano==1?PielDocente::ParedInterior(E,u,tiempo):
        PielDocente::Campo(E,plano,u,tiempo,PielDocente::Entrada(Escape),PielDocente::Entrada(Visible));
    CentroCM=cam.Centro;AltoCM=cam.Alto;
    GiroGrados=cam.Giro;ElevGrados=cam.Elevacion;
    E.Capa=previa;
}
} // AstraAccesoTorax
