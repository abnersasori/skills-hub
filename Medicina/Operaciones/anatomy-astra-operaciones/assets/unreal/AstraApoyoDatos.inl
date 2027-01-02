// Pared posterior. Se incluye tras AstraSoporteTorax.inl y antes de AstraAtlasPared.inl.
// Las 2 rejillas preservan la asimetría anatómica, los cortes y el mismo sistema de ejes.
namespace AstraAccesoTorax::PielDocente { static FVector Derecha884(double z); }
namespace AstraParedVascular {
namespace Impl {
using namespace AstraAccesoTorax::Pared;
constexpr int NX=145,NZ=217;
constexpr double Limite=54.5,Inferior=36.5;
static const V Prof(0.,1.,0.);
static double Hash(int32 n){
    uint32 a=uint32(n)*0xD1B54A35u;a^=a>>16;a*=0x85ebca6bu;a^=a>>13;
    return double(a&65535u)/65535.;
}
static double Onda(double p){return FMath::Sin(p);}
struct FZona {
    TArray<V> Eje,Pos,Norm;
    TArray<FColor> Col;
    TArray<uint8> Rigidez;
    TArray<int32> Indices;
    // Sólo para el control de la terminación, antes de la entrada al abdomen.
    bool MargenCompleto=true;
    bool Abrir(FMemoryReader& ar,int lado){
        TArray<uint8> en;
        Eje.Reserve(NZ);Pos.Reserve(NX*NZ);Norm.Reserve(NX*NZ);Col.Reserve(NX*NZ);en.Reserve(NX*NZ);
        for(int k=0;k<NZ;k++){
            int16 x=0,y=0;ar<<x<<y;
            if(x*lado<300||x*lado>11500||y<500||y>25600)return false;
            Eje.Add(V(x*.0005,y*.0005,Inferior+k/12.));
        }
        for(int j=0;j<NZ;j++)for(int i=0;i<NX;i++){
            int16 y=0;uint8 rojo=0,verde=0,azul=0,cl=0,visible=0,duro=0;
            ar<<y<<rojo<<verde<<azul<<cl<<visible<<duro;
            if(y< -1400||y>7200||(cl!=232&&cl!=234))return false;
            const double z=Inferior+j/12.,x=lado*i/12.;
            double prof=.002*y;
            // Evitar que sobresalga la unión del xifoides reconstruido durante
            // el plano posterior. Se mantiene la superficie de corte en el frente.
            if(FMath::Abs(x)<1.36&&z>38.21&&z<41.06){
                const auto est=AstraAccesoTorax::Pared::Esternon(z);
                const double m=S(38.24,38.52,z)*(1.-S(40.58,41.05,z))*
                    (1.-S(.94,1.35,FMath::Abs(x)));
                const double objetivo=est.Fondo+.081*Cuad(x)-.117;
                prof-=m*FMath::Max(.0,prof-objetivo);
            }
            // Mantener el mismo plano en el reborde de los cartílagos y en la
            // pared abdominal ventral. El atlas termina aquí. Se prolonga la
            // envoltura sobre los dos recorridos para que penetren en el tejido.
            const double ax=FMath::Abs(x);
            const double cae=(1.-S(37.95,39.50,z))*(1.-S(5.67,8.02,ax));
            const double expone=S(.025,.64,ax);
            const double nervio=.022*Onda(13.1*x+2.53*z)+.014*Onda(31.2*z-11.4*x)+.012*Onda(24.57*x);
            prof-=cae*expone*(.076+.085*Onda(ax*1.86-.71)+nervio);
            // El origen de las continuaciones se apoya en el tejido profundo.
            // No se desplaza el extremo del vaso que entregó el atlas.
            const double apoyo=S(38.21,39.11,z)*(1.-S(39.26,39.48,z))*
                (1.-S(.14,.62,FMath::Abs(ax-1.373)));
            prof=L(prof,10.023+.107*(39.2-z),apoyo);
            const double labio=1.-S(36.50,36.76,z);
            const double contorno=.154+.17*S(.27,3.84,ax)+expone*(.072*Onda(2.73*x)+.027*Onda(8.2*x)+.018*Onda(17.61*x));
            const double zReal=z-labio*contorno;
            Rigidez.Add(duro);
            const double lateral=S(2.84,5.18,ax)*(1.-S(10.65,11.9,ax));
            const double lamina=duro/255.;
            const double perfil=lamina*lamina*(3.-2.*lamina);
            const double arco=Onda(9.31*z-3.7*ax+.824*Onda(1.53*ax+.7*z));
            prof+=lateral*(.076-.159*perfil+.027*arco*perfil+.014*Onda(22.*z-5.1*ax));
            // Cubrir las crestas del intercostal en el acercamiento desde la cavidad.
            // Al suavizar las caras del atlas por separado las crestas atravesaban
            // el paño. El refuerzo queda limitado a la ventana entre los cartílagos.
            // El soporte sigue al músculo. Su malla original no se deforma.
            const double ventana=S(39.5,41.,z)*(1.-S(49.85,52.85,z));
            const double faja=S(2.21,3.64,ax)*(1.-S(7.5,10.35,ax));
            prof-=ventana*(.084*lateral+.044*faja);
            prof+=.135*labio*labio;
            const bool incluir=visible||(z<39.45&&ax<=8.9);
            if(z<=39.3&&ax<=6.4&&!incluir)MargenCompleto=false;
            Pos.Add(V(x,prof,zReal));en.Add(incluir?255:0);
            const auto a=FLinearColor::FromSRGBColor(FColor(rojo,verde,azul,255)).ToFColor(false);
            FColor c=Luz(a,1.-.19*S(5.57,10.41,FMath::Abs(x)));c.A=181;Col.Add(c);
        }
        for(int j=0;j<NZ;j++)for(int i=0;i<NX;i++){
            const int n=j*NX+i;
            const V du=Pos[i<NX-1?n+1:n]-Pos[i>0?n-1:n];
            const V dv=Pos[j<NZ-1?n+NX:n]-Pos[j>0?n-NX:n];
            Norm.Add(((du^dv)*double(lado)).GetSafeNormal());
            if(i==NX-1||j==NZ-1)continue;
            auto tri=[&](int a,int b,int c){
                if(!en[a]||!en[b]||!en[c])return;
                Indices.Add(a);Indices.Add(lado>0?c:b);Indices.Add(lado>0?b:c);
            };
            tri(n,n+1,n+NX+1);tri(n,n+NX+1,n+NX);
        }
        return !ar.IsError()&&Indices.Num()>80000;
    }
    double Y(double x,double z)const{
        const double a=FMath::Clamp(12.*FMath::Abs(x),0.,NX-1.000001);
        const double b=FMath::Clamp(12.*(z-Inferior),0.,NZ-1.000001);
        const int i=int(a),j=int(b),k=j*NX+i;
        return L(L(Pos[k].Y,Pos[k+1].Y,a-i),L(Pos[k+NX].Y,Pos[k+NX+1].Y,a-i),b-j);
    }
    FColor Tinte(double x,double z)const{
        const double u=FMath::Clamp(12.*FMath::Abs(x),.0,NX-1.000001);
        const double v=FMath::Clamp(12.*(z-Inferior),.0,NZ-1.000001);
        const int i=int(u),j=int(v),k=j*NX+i;
        return Mez(Mez(Col[k],Col[k+1],u-i),Mez(Col[k+NX],Col[k+NX+1],u-i),v-j);
    }
    V Centro(double z)const{
        if(z<=Inferior)return Eje[0];
        if(z>=Limite)return Eje.Last();
        const double b=(z-Inferior)*12.;
        const int j=FMath::Clamp(int(b),0,NZ-2);
        return FMath::Lerp(Eje[j],Eje[j+1],b-j);
    }
};
struct FCampo {
    FZona Lado[2];
    bool Listo=false;
    FCampo(){
        TArray<uint8> b;
        if(!FFileHelper::LoadFileToArray(b,*AstraDatos::Ruta(TEXT("operacion/apoyo43.bin")))||
           b.Num()!=505192||FMemory::Memcmp(b.GetData(),"ASPAR043",8))return;
        FMemoryReader ar(b,true);ar.Seek(8);
        uint16 ancho=0,alto=0;uint32 peso=0;
        ar<<ancho<<alto<<peso;
        if(ancho!=NX||alto!=NZ||peso!=8||!Lado[0].Abrir(ar,-1)||!Lado[1].Abrir(ar,1))return;
        Listo=!ar.IsError()&&ar.Tell()==ar.TotalSize();
        if(Listo)UE_LOG(LogTemp,Display,TEXT("ASTRA APOYO43 pares=884,893 triangulos=%d"),
            (Lado[0].Indices.Num()+Lado[1].Indices.Num())/3);
    }
};
static const FCampo& Datos(){static const FCampo f;return f;}
static const FZona& Zona(int lado){return Datos().Lado[lado>0?1:0];}
static V Original(int lado,double z){
    V p=lado>0?Mamaria(z):AstraAccesoTorax::PielDocente::Derecha884(z);
    // Z es la abscisa de las secciones. La interpolación cúbica de XY
    // suaviza sus extremos, pero no debe volver a interpolar también Z.
    p.Z=z;return p;
}
static double Desplazamiento(int lado,double z){
    return (lado>0?6.50:4.10)*(.51+.49*S(38.3,42.2,z)*(1.-S(49.,54.3,z)))*
           S(36.2,38.48,z)*(1.-S(54.05,55.40,z));
}
static V Transformar(int lado,V p,double fraccion,bool vascular){
    if(fraccion<=0.)return p;
    const double k=1.-S(2.8,15.7,FMath::Abs(p.X));
    // Hasta el borde alto del manubrio la arteria comparte todo el movimiento
    // de la pared. Por encima, pierde desplazamiento de forma gradual antes
    // del ostio subclavio. Las coordenadas de los orígenes no se modifican.
    const double dx=vascular&&p.Z>54.05?
        Desplazamiento(lado,54.05)*(1.-S(54.05,lado>0?57.04:56.54,p.Z)):Desplazamiento(lado,p.Z);
    p.X+=lado*(fraccion*k*dx);
    return p;
}
// Campo de visibilidad del tejido. La huella se obtiene de las curvas del
// atlas en reposo. Al retirar la arteria desaparece la sombra que producía.
// Densidad de la tabla de ramas 50 muestras por cm, sin textura de la foto.
static V Vena(int lado,double z,double apertura);
// Continuaciones didácticas desde el extremo real del tramo 884/893.
// 0 sigue la pared ventral hacia el recto. 1 sigue el reborde costal.
// Referencias NBK537337 y PMID 40728769. No se dibuja un vaso colgando
// dentro de la cavidad ni se afirma haber segmentado el abdomen individual.
static V Continuacion(int lado,int rama,double u){
    const V origen=Original(lado,39.20);
    const double plano=rama?1.91:2.38;
    const double z=39.2-plano*u+.064*Onda(7.11*u)+lado*.042*Onda(4.7*u)*u;
    const double ladoX=(rama?4.23:-.27)*u+.107*Onda(10.2*u)+.113*Onda(4.81*u);
    const double x=FMath::Abs(origen.X)+ladoX+.11*lado*Onda(6.*u)*u;
    const double superficie=Zona(lado).Y(x,z);
    const double radio=L(.108,.035,u);
    const double espesor=radio*(.75+.085*Onda(13.*u+lado));
    const double y=L(origen.Y,superficie-espesor+.165*S(.678,.969,u),S(.0,.158,u));
    return V(lado*x,y,z);
}
static V SecundariaInferior(int lado,int rama,int j,double v){
    const double u0=j*.203;
    const V a=Continuacion(lado,rama,u0);
    const double signo=(rama&&j==2)?-1.:1.;
    const double x=FMath::Abs(a.X)+(.34+.115*j)*v+(rama?-.052:.04)*Onda(v*(5.4+j));
    const double z=a.Z-.45*signo*v+.043*Onda(6.2*v+j)*v;
    return V(lado*x,L(a.Y,Zona(lado).Y(x,z)-.027+.113*S(.55,.98,v),S(.0,.34,v)),z);
}
struct FPenumbra {
    static constexpr int U=335,H=880,Sx=50;
    static constexpr double Z0=36.5;
    TArray<uint8> Tabla[2];
    FPenumbra(){
        for(int lado:{-1,1}){
            auto& tab=Tabla[lado>0?1:0];tab.SetNumZeroed(U*H);
            const auto poner=[&](const V& p,double ancho,double intensidad,double dx,double dz){
                const double x=(FMath::Abs(p.X)+dx*lado)*Sx,z=(p.Z-Z0+dz)*Sx;
                const int i0=FMath::RoundToInt(x),j0=FMath::RoundToInt(z);
                const double inv=1./Cuad(ancho*Sx);
                const int m=FMath::CeilToInt(ancho*(2.46*Sx));
                const double f=255.*FMath::Clamp(intensidad,.0,.98);
                for(int j=FMath::Max(0,j0-m);j<=FMath::Min(int(H-1),j0+m);j++)
                for(int i=FMath::Max(0,i0-m);i<=FMath::Min(int(U-1),i0+m);i++){
                    const double d=(Cuad(x-i)+Cuad(z-j))*inv;
                    auto& muestra=tab[j*U+i];
                    muestra=FMath::Max(muestra,uint8(f/(1.+.66*d+.72*d*d)));
                }
            };
            int j=-1;
            for(const double z0:{46.68,51.11,49.01,44.24,42.18,46.06,43.07,48.24,50.75}){
                ++j;
                const double z=z0+(lado<0?.16*Onda(4.*z0):0.);
                const double dir=(j==2||j==4||j==5||j==7)?-1.:1.;
                const double dfin=dir>0.?1.76+.19*Onda(z):1.35+.166*Onda(4.*z);
                for(int i=0;i<=114;i++){
                    const double v=i/114.;
                    const V p=Rama(lado,z,dir,v*dfin);
                    poner(p,(.082+(j<5?.037:.0))*(1.18-.22*v),.88-.19*v,.033,-.051);
                    poner(p,(.15+(j<5?.027:.0))*(1.08-.14*v),.40-.13*v,.061,-.074);
                }
                const V final=Rama(lado,z,dir,dfin);
                for(const int sg:{-1,1}){
                    const double largo=dir>0.?1.2+.72*Hash(j*217+sg):.58+.31*Hash(j*17+sg+71);
                    for(int k=1;k<=51;k++){
                        const double v=k/51.;
                        const double x=FMath::Max(.14,FMath::Abs(final.X)+dir*largo*v+.055*Onda(7.3*v));
                        const double h=final.Z+.23*Onda(3.7*v)+sg*(.082*Onda(9.3*v)+.62*v);
                        poner(V(lado*x,.0,h),.083-.03*v,.61*(1.-v),.026,-.024);
                    }
                }
            }
            // La penumbra y el eje de la rama se toman de una única curva.
            for(int k=0;k<2;k++){
                for(int d=0;d<=160;d++){
                    const double u=d/160.;
                    const V p=Continuacion(lado,k,u);
                    poner(p,.132-.045*u,.79*(1.-S(.61,.96,u)),.025,-.031);
                    poner(p,.233-.066*u,.41*(1.-S(.61,.96,u)),.047,-.062);
                }
                for(int h=1;h<=3;h++)for(int d=0;d<=30;d++){
                    const double v=d/30.;
                    poner(SecundariaInferior(lado,k,h,v),.066,.63*(1.-v),.014,-.018);
                }
            }
            if(lado>0){
                M detalle;
                const V inicio=Rama(1,44.24,1.,.967);
                Colateral(detalle,0.,inicio);
                for(int k=0;k<detalle.V.Num();k+=3){
                    const V p=detalle.V[k];
                    const double y=Zona(1).Y(p.X,p.Z);
                    const double intensidad=S(.0,.084,y-p.Y);
                    poner(p,.088,intensidad*.79,.032,-.051);
                    poner(p,.144,intensidad*.40,.049,-.071);
                }
            }
        }
    }
    double Muestra(int lado,double x,double z)const{
        const auto& tabla=Tabla[lado>0?1:0];
        const double dx=Sx*x,dz=Sx*(z-Z0);
        if(dx<0.||dx>=U-1.||dz<0.||dz>=H-1.)return 0.;
        const int i=int(dx),j=int(dz),k=j*U+i;
        return L(L(tabla[k],tabla[k+1],dx-i),L(tabla[k+U],tabla[k+U+1],dx-i),dz-j)/255.;
    }
};
static const FPenumbra& Penumbra(){static const FPenumbra mapa;return mapa;}
// Canales propios para el material de la pared. La vena acompañante y la
// arteria actúan a distancias distintas y el tono se conserva en el fondo.
static FColor Tejido(const FColor& base,double luz,double dorado,uint8 clase){
    const double paleta=FMath::Clamp((base.R-base.B)*.0068+.033+dorado,.02,.983);
    return FColor(base.R,uint8(255.*paleta),uint8(255.*FMath::Clamp(luz,.054,1.)),clase);
}
static double Abrigo(int lado,double x,double z,double dx,double fijacion,double vena){
    const double venosa=(x-vena-.013*lado);
    const double a=dx-.032*lado;
    const double sombra=1.-.843/(1.+.79*Cuad(Cuad(a/.182)));
    const double cielo=1.-.24/(1.+Cuad(a/.326));
    const double satelite=1.-.525/(1.+Cuad(Cuad(venosa/.102)));
    const double tramo=S(39.7,40.71,z)*(1.-S(51.,52.59,z));
    const double red=Penumbra().Muestra(lado,x,z);
    return L(1.,cielo*sombra,fijacion)*(1.-tramo*(1.-satelite))*(1.-red*L(.95,.13+.87*fijacion,S(39.1,39.65,z)));
}

static void Cubierta(M& g,int lado,double apertura,double libre){
    double venas[NZ];
    for(int k=0;k<NZ;k++)venas[k]=FMath::Abs(Vena(lado,Inferior+k/12.,0.).X);
    const FZona& f=Zona(lado);
    const int base=g.V.Num();
    g.V.Reserve(base+f.Pos.Num());g.N.Reserve(base+f.Pos.Num());g.C.Reserve(base+f.Pos.Num());
    for(int i=0;i<f.Pos.Num();++i){
        const auto& p=f.Pos[i];const double z=p.Z;
        const double x=FMath::Abs(p.X);
        const auto& eje=f.Eje[i/NX];
        const double dx=x-FMath::Abs(eje.X);
        const double sosten=(lado<0?1.:1.-libre*S(40.7,41.3,z)*(1.-S(49.,53.4,z)))*
            S(38.20,39.50,z)*(1.-S(52.70,54.20,z));
        const double bordeBajo=.43+.57*S(36.32,36.79,z);
        const double factor=bordeBajo*Abrigo(lado,x,z,dx,sosten,venas[i/NX]);
        const double apoyo=f.Rigidez[i]/255.;
        const double inter=S(1.83,5.44,x);
        const double filamento=Onda(2.12*x+.57*z+.826*Onda(2.7*z)+.34*lado);
        const double pliegue=inter*4.*apoyo*(1.-apoyo);
        const double gel=inter*(.95-.3*S(6.8,11.33,x));
        const double amarillo=gel*(.29-.648*apoyo+.067*filamento)-.14*(1.-S(.6,1.28,x));
        const double tono=1.-gel*.234*(1.-apoyo)-.171*pliegue-.115*inter*S(6.8,10.42,x);
        const double blanco=1.+.126*(1.-S(.60,1.50,x));
        const FColor c=Tejido(Luz(f.Col[i],blanco),factor*tono,amarillo,181);
        V n=f.Norm[i];
        if(apertura>0.){
            // Normal de la superficie deformada. La matriz inversa transpuesta evita
            // que la luz parezca fija cuando cada lado de la pared cambia su orientación.
            const double u=FMath::Clamp((x-2.8)/12.9,.0,1.);
            const double gradX=-apertura*6.*u*(1.-u)/12.9*Desplazamiento(lado,z);
            const double gradZ=lado*apertura*(1.-S(2.8,15.7,x))*25.*(Desplazamiento(lado,z+.02)-Desplazamiento(lado,z-.02));
            n.X/=1.+gradX;n.Z-=gradZ*n.X;n.Normalize();
        }
        g.Vertice(Transformar(lado,p,apertura,false),n,c);
    }
    g.I.Reserve(g.I.Num()+f.Indices.Num());
    for(const int j:f.Indices)g.I.Add(j+base);
    if(apertura>0.)g.MarcarReposo(base,f.Pos);
}
}
bool Disponible(){return Impl::Datos().Listo;}
FVector Arteria(int Lado,double Z){
    using namespace Impl;
    if(!Disponible()||Z>=54.22||Z<=39.20)return Original(Lado,Z);
    const V p=Zona(Lado).Centro(Z);
    if(Z>53.75||Z<39.32){
        const double k=S(39.20,39.32,Z)*(1.-S(53.75,54.22,Z));
        return FMath::Lerp(Original(Lado,Z),p,k);
    }
    return p;
}
FVector EnApertura(int Lado,FVector P,double Apertura){return Impl::Transformar(Lado,P,Apertura,true);}
FVector SobrePared(int Lado,double XAbsoluta,double Z,double Apertura,double Saliente){
    using namespace Impl;
    if(!Disponible()){
        V p=AstraAccesoTorax::ParedProfunda(FMath::Abs(XAbsoluta),Z,Apertura);p.X*=Lado;return p-Prof*Saliente;
    }
    return Transformar(Lado,V(Lado*FMath::Abs(XAbsoluta),Zona(Lado).Y(XAbsoluta,Z)-Saliente,Z),Apertura,false);
}

