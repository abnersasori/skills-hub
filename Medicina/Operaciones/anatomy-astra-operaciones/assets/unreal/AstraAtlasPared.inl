
FVector Rama(int Lado,double Z,double Signo,double D){
    using namespace Impl;
    const V eje=Arteria(Lado,Z);
    // La forma del ramo común se lee en la fig. 5 de Spindler y cols.
    // El paso D parametriza la trayectoria, no es una cota del preparado.
    if(Lado>0&&Z==44.24&&Signo>0.&&Disponible()){
        const double d=.365*D+1.1*FMath::Max(.0,D-1.09);
        const double x=eje.X+d;
        const double h=Z-.052*S(.2,1.,D)-.217*S(.96,1.214,D)
          +.092*S(1.21,1.48,D)-.089*S(1.49,1.82,D)+.012*Onda(17.*D)*S(.65,1.14,D);
        const double y=Zona(1).Y(x,h);
        const double m=FMath::Min(eje.Y-.004,y-.119);
        return V(x,L(L(eje.Y,m,S(.08,.89,D)),y-.108,S(1.03,1.6,D))-.035*Onda(9.*D)*S(1.,1.6,D),h);
    }
    const double x=FMath::Max(.12,FMath::Abs(eje.X)+Signo*D);
    const double ang=Onda(Z*11.27+Signo*2.76+Lado*1.83);
    const double h=Z+D*(.104+.239*ang)+
        Onda(4.12*D)*(.039+.051*ang)+.058*Onda(7.8*D+ang)*S(.38,.96,D);
    const double tejido=Disponible()?Zona(Lado).Y(x,h):eje.Y+.19;
    const double fondo=L(eje.Y,tejido-.067,S(.22,1.38,D))-.057*Onda(3.11*D);
    return V(Lado*x,FMath::Min(fondo,tejido-.054),h);
}
void Acabado(FAstraPiel& G,int32 Desde,int32 Hasta,double Saliente,bool Vaso){
    using namespace Impl;
    // Pigmentación en la pared del vaso. El canal de perfil selecciona
    // el lóbulo húmedo de M_AstraPared.
    for(int32 i=Desde;i<Hasta;i++){
        const V p=G.V[i];
        const double v=.45*Onda(21.*p.X-2.6*p.Z+14.35*p.Y)+.31*Onda(44.*p.Y+13.46*p.Z)+.24*Onda(25.3*p.Z+2.4*p.X);
        const double m=.5+.32*v+.12*Onda(7.4*p.X+6.9*p.Z);
        FColor a=Vaso?Mez(C(0xC96560),C(0xE89A8A),m):Mez(C(0xB97967),C(0xF1D3A9),m);
        auto t=Mez(G.C[i],a,Saliente);
        t.A=Vaso?182:185;
        G.C[i]=t;
    }
}
namespace Impl {
template<typename F>
static void Ramal(M& g,int n,int anillos,const F& centro,double r0,double r1,uint32 claro,uint32 oscuro,
                  double semilla,bool vena=false,double aplana=1.,uint8 clase=231){
    V ejeX(0.,1.,0.),ejeY(0.,0.,1.),p(0.,0.,0.);
    double anterior=-1.,ancho=.0;
    FColor a=C(claro),b=C(oscuro);
    Pano(g,anillos,n,1,[&](double u,double t)->FPunto{
        if(t!=anterior){
            anterior=t;
            p=centro(t);
            const V d=(centro(FMath::Min(1.,t+.46/n))-centro(FMath::Max(0.,t-.46/n))).GetSafeNormal();
            ejeX-=d*(d|ejeX);if(!ejeX.Normalize())d.FindBestAxisVectors(ejeX,ejeY);
            ejeY=(d^ejeX).GetSafeNormal();
            ancho=L(r0,r1,t)*(1.+.034*Onda(t*11.4+semilla)+.023*Onda(t*45.08+semilla)+.009*Onda(t*135.14+semilla));
        }
        const double k=Tau*u;
        const double ond=.014*Onda(k*3.+t*17.)+.010*Onda(k*5.-t*26.1)+.012*Onda(k*2.+semilla);
        const double radio=ancho*(1.+ond);
        const V normal=ejeX*(aplana*FMath::Cos(k))+ejeY*Onda(k);
        const double raya=Onda(k*4.+t*4.3+semilla+.22*Onda(t*72.));
        const double medida=.49+.19*Onda(t*16.51+semilla)+.11*Onda(t*43.11+semilla+k)+.11*raya+.29*normal.Y;
        auto c=Luz(Mez(a,b,medida),1.-.27*S(.0,.92,normal.Y));
        c.A=vena?184:clase==234?186:r0>.089?182:183;
        return {p+normal*radio,c};
    },true);
}
static V Vena(int lado,double z,double apertura){
    const V a=Arteria(lado,z);
    const double d=.37+.122*S(47.2,51.1,z)+.052*Onda(z*1.53+lado)+.029*Onda(z*4.8);
    const double x=FMath::Abs(a.X)-d;
    const double y=Zona(lado).Y(x,z);
    const double termina=.26*(1.-S(39.86,41.04,z))+.321*S(51.14,52.29,z);
    return Transformar(lado,V(lado*x,y-.137+termina,z),apertura,true);
}
static void Satelites(M& g,int lado,double apertura,double t){
    // El acompañamiento venoso ilustra la relación medial de la 1368.
    // Su curso y afluentes no se identifican como una segmentación individual.
    const auto vena=[&](double v){return Vena(lado,L(52.39,39.75,v),apertura);};
    Ramal(g,174,12,vena,.123,.046,0xAC7A80,0x5C3547,3.54+lado,true,.57);
    for(int k=0;k<4;k++){
        const double z=42.15+2.41*k+.24*lado;
        const V a=Vena(lado,z,.0);
        auto curva=[&](double v){
            const double x=FMath::Abs(a.X)-v*(.61+.128*k);
            const double h=z+.51*v+.061*Onda(v*5.4)+.12*k*v;
            const auto p=SobrePared(lado,x,h,.0,.02-.10*S(.72,1.,v));
            return Transformar(lado,FMath::Lerp(a,p,S(0.,.23,v)),apertura,true);
        };
        Ramal(g,21,7,curva,.028,.002,0xA75C65,0x6A4251,z,true,.72);
    }
    // Tejido ramificado, de escala inferior al tronco. Sus terminaciones
    // entran en la envolvente, nunca se prolongan por delante de ella.
    for(int k=0;k<22;k++){
        const int w=631*k+1105*lado+5451;
        const double z=39.7+12.45*Hash(w);
        const double x=4.35+4.39*Hash(w+3);
        const double largo=.82+1.45*Hash(w+9);
        const double dz=1.42*(Hash(w+5)-.5);
        const double r=.014+.009*Hash(w+7);
        auto recorrido=[&](double v){
            const double borde=.053*(1.-S(.0,.14,v))+.045*S(.76,1.,v);
            const double h=z+dz*v+.047*Onda(17.*v+w)+.089*Onda(7.1*v+w);
            return SobrePared(lado,x+largo*(v-.5),h,apertura,.006-borde);
        };
        Ramal(g,26,6,recorrido,r*.54,.002,0xBB5E54,0xA05F51,z);
    }
}
static void Bifurca(M& g,int lado,double apertura){
    for(int k=0;k<2;k++){
        const auto linea=[&](double u){
            return Transformar(lado,Continuacion(lado,k,u),apertura,true);
        };
        Ramal(g,73,14,linea,.108,.035,0xDE8D7A,0xB85E51,5.7+k);
        for(int j=1;j<4;j++){
            const auto q=[&](double v){
                return Transformar(lado,SecundariaInferior(lado,k,j,v),apertura,true);
            };
            Ramal(g,18,7,q,.044,.012,0xD37F72,0xAA594B,4.7+k);
        }
    }
}
static void Tronco(M& g,int lado,double apertura,double tiempo){
    auto posicion=[&](double u){return EnApertura(lado,Arteria(lado,L(lado>0?57.2:56.70,39.20,u)),apertura);};
    const double r=.146+.0016*Onda(Tau*tiempo/.8);
    Ramal(g,211,26,posicion,r,.124,0xE99787,0xBC5252,2.6*lado);
}
// Alturas, trayectorias y ostios compartidos por las vistas de pared y del injerto.
// Una interpolación lineal de Y recortaba la rama donde la fascia cambia
// de pendiente. Interpolamos su separación normal al plano de muestreo
// y la sumamos al relieve de cada punto. Solo la punta entra en el paño.
static V FondoRamillete(int lado,int j,int sgn,double z,double dir,const V& base,double v){
    const double largo=dir>0.?1.2+.72*Hash(j*217+sgn):.58+.31*Hash(j*17+sgn+71);
    const double radio=FMath::Abs(base.X);
    const double adelanto=dir>0.?largo:FMath::Max(.028,FMath::Min(largo,.81*radio));
    const double x=FMath::Max(.056,radio+dir*adelanto*v+.049*Onda(7.3*v));
    const double h=base.Z+(.158+.103*Onda(z*13.))*Onda(3.7*v)+sgn*((.046+.031*Onda(z*6.83))*Onda(9.3*v)+.62*v);
    const auto& a=Zona(lado);
    const double separacion=a.Y(radio,base.Z)-base.Y;
    const double y=a.Y(x,h)-L(separacion,.054,S(.0,.27,v))+.14*S(.66,.97,v);
    return V(lado*x,y,h);
}
static double AnchoRama(double z,double dir){
    return dir>0.?1.76+.19*Onda(z):1.35+.166*Onda(4.*z);
}
static double LadoRama(int j){return (j==2||j==4||j==5||j==7)?-1.:1.;}
static void Secundarios(M& g,int lado,double apertura){
    int j=-1;
    for(const double z0:{46.68,51.11,49.01,44.24,42.18,46.06,43.07,48.24,50.75}){
        ++j;
        const double z=z0+(lado<0?.16*Onda(4.*z0):0.);
        const double dir=LadoRama(j);
        const double dfin=AnchoRama(z,dir);
        const double r=j==0?.061:j<5?.048:.033;
        auto tronco=[&](double v){return EnApertura(lado,Rama(lado,z,dir,v*dfin),apertura);};
        const bool comun=lado>0&&j==3;
        Ramal(g,comun?68:33,12,tronco,r,.59*r,0xE5876C,0xBF5B51,z);
        if(comun)Colateral(g,apertura,EnApertura(1,Rama(1,44.24,1.,.967),apertura));
        Distales(g,lado,j,z,apertura,r);
    }
}



// Tejido areolar entre el lecho y la adventicia. El surco y los tabiques se
// resuelven como paños continuos de borde irregular, sin esferas alineadas.
// Tejido de apoyo en la parte alta. Sólo las orillas óseas y el eje
// del vaso proceden del atlas. Las capas visibles son una representación
// del tejido conjuntivo y adiposo que rodea al paquete, sin atribuirle
// a un donante una fascia individual ni usar la imagen como textura.
struct FAnclasAltas {
    static constexpr int NZona=33;
    V Primera[NZona],Clavicula[NZona];
    explicit FAnclasAltas(int lado){
        const auto& atlas=Entorno();
        const double tope=lado>0?57.2:56.70;
        for(int k=0;k<NZona;k++){
            const double z=L(52.37,tope,k/(NZona-1.));
            const V arteria=Arteria(lado,z);
            const V busca=arteria+V(.76*lado,.34,-.37);
            Primera[k]=busca;Clavicula[k]=arteria+V(-.46*lado,1.06,-.32);
            double minP=100.,minC=100.;
            for(const auto& grupo:atlas.Partes){
                const bool primera=grupo.Id==(lado>0?556:661);
                if(!primera&&grupo.Id!=(lado>0?565:689))continue;
                const V objetivo=primera?busca:arteria+V(-.68*lado,1.14,-.33);
                double& mejor=primera?minP:minC;
                for(const V& p:grupo.Vertices){
                    const double d=Cuad(p.X-objetivo.X)+.93*Cuad(p.Y-objetivo.Y)+1.92*Cuad(p.Z-objetivo.Z);
                    if(d<mejor){
                        mejor=d;
                        (primera?Primera[k]:Clavicula[k])=p;
                    }
                }
            }
        }
        for(auto* lista:{Primera,Clavicula})for(int s=0;s<5;s++){
            V a=lista[0];
            for(int k=1;k<NZona-1;k++){
                const auto actual=lista[k];
                lista[k]=.273*(a+lista[k+1])+.454*actual;
                a=actual;
            }
        }
    }
    const V Limite(double t,bool lateral)const{
        const auto* banda=lateral?Primera:Clavicula;
        const double j=t*(NZona-1.);
        const int k=FMath::Min(int(j),NZona-2);
        return FMath::Lerp(banda[k],banda[k+1],j-k);
    }
};
static void LechoAlto(M& g,int lado,double apertura){
    static const FAnclasAltas derecha(-1),izquierda(1);
    const FAnclasAltas& anclas=lado>0?izquierda:derecha;
    const double cima=lado>0?57.2:56.70;
    const auto campo=[&](double u,double t)->FPunto {
        const double z=L(52.37,cima,t);
        const V a=Arteria(lado,z);
        const double s=S(.04,.44,t);
        const double h=FMath::Abs(u);
        const double dir=u>0.?1.:-1.;
        const double rel=S(.12,1.,h);
        const double r=Onda(22.13*u-26.1*t+lado)+.68*Onda(49.5*u+56.8*t)+.41*Onda(79.7*u+115.3*t+lado);
        const double labio=S(.08,.62,h)*(1.-S(.63,.99,h));
        const double ancho=(u<.0?1.44:1.70)+.19*Onda(9.*t+lado)+.101*Onda(27.74*t+dir);
        const double x=FMath::Abs(a.X)+ancho*u;
        const double espesor=.147+.023*r+.07*Onda(12.67*t+u*9.32);
        V bajo(lado*x,Zona(lado).Y(x,z)+.054,z);
        V superior(lado*x,a.Y+espesor+.19*h-.13*labio-.13*h*dir,z-.24*rel);
        const auto fondo=anclas.Limite(t,u>0.);
        const double ajuste=S(.29,1.,h)*(.94+.06*S(.71,1.,t));
        superior=FMath::Lerp(superior,fondo,ajuste);
        superior.Z-=rel*.062*r;
        superior.Y+=.041*r*labio;
        const V p=FMath::Lerp(bajo,superior,s);
        const double color=.44+.22*r+.19*Onda(t*11.7+u*6.34);
        const FColor base=Mez(Zona(lado).Tinte(x,z),Mez(C(0xB37A4C),C(0xE8CC99),color),s);
        const double v=1.-.67/(1.+Cuad(Cuad((x-FMath::Abs(a.X))/.197)));
        const double ambiente=v*(1.-.48*rel-.22*S(.90,1.,t));
        const auto c=Tejido(base,ambiente,-.18+.17*r,187);
        return {Transformar(lado,p,apertura,true),c};
    };
    Pano(g,54,117,lado,[&](double u,double t){return campo(2.*u-1.,t);});
}


static void Vaina(M& g,int lado,double apertura,double libre){
    for(const int j:{-1,1}){
        Pano(g,29,497,j*lado,[&](double u,double t)->FPunto{
            const double z=L(52.55,39.16,t);
            const double h=z+.038*Onda(11.*z+4.*u)*S(.0,.5,u);
            const V centro=Arteria(lado,h);
            const double ondea=.073*Onda(h*5.47+lado*1.2)+.032*Onda(h*11.25+j)+.012*Onda(15.*h+lado*j);
            const double anch=.568+.101*j+ondea+.113*Onda(h*2.69+4.1*lado);
            const double dx=.094+u*anch+.009*Onda(17.*h+6.*u);
            const double x=FMath::Abs(centro.X)+j*dx;
            const double y=Zona(lado).Y(x,h);
            const double altura=S(.0,.27,u)*(1.-S(.38,.97,u));
            const double sostener=1.-libre*S(40.57,42.34,h)*(1.-S(50.12,52.3,h));
            const double relief=altura*(.064+.027*Onda(8.*h+3.3*u)+.019*Onda(16.*h-6.8*u)+.017*Onda(24.*h+10.*u)+.013*Onda(37.3*h+21.7*u));
            const double velar=S(.0,.06,t)*(1.-S(.887,1.,t))*(.44+.56*sostener);
            const double expuesto=S(.12,.77,u);
            const double manto=L(centro.Y+.063,y+.015,S(.0,.792,u))-relief*(1.-.63*expuesto);
            const V b(lado*x,L(y+.038,L(manto,y+.025,S(.648,.962,u)),velar),h);
            const double osc=.14*Onda(h*8.21+u)+.16*Onda(24.*h-11.*u)+.264*Onda(h*3.4);
            FColor c=Mez(C(j>0?0xC18254:0xAC7060),C(0xF5D39F),.45+osc+.18*altura);
            c=Luz(c,.86+.064*Onda(17.8*h-16.2*u)+.127*altura-.23*Bulto(u*3.11));
            const auto vena=Vena(lado,h,.0);
            const double apoya=Abrigo(lado,x,h,j*dx,velar*sostener,FMath::Abs(vena.X));
            const double banda=(.34+.66*expuesto)*(.51+.49*expuesto);
            c=Mez(c,Zona(lado).Tinte(x,h),banda);
            c=Tejido(c,apoya,(-.153-.157*Onda(12.*h+1.77*u)+.077*Onda(34.*h+u*11.73))*(1.-banda),187);
            return {Transformar(lado,b,apertura,true),c};
        });
    }
    for(int k=0;k<(lado<0?36:76);k++){
        const int j=71*k+lado*479;
        const double z=40.08+11.81*Hash(j);
        const double signo=Hash(j+1)>.42?1.:-1.;
        const double h=.21+.37*Hash(j+2);
        const double alto=(-.49+.98*Hash(j+3));
        const double r=.001+.002*Hash(j+4);
        const V a=Arteria(lado,z)+V(signo*lado*.079,.093,0.);
        const double semilla=Hash(j+5)*Tau;
        auto fibra=[&](double u){
            const double x=FMath::Abs(a.X)+signo*h*u;
            const double f=z+u*alto+.067*Onda(6.9*u+semilla)*u;
            const double y=Zona(lado).Y(x,f);
            const double v=L(a.Y+.202*libre,y+.024,S(.0,.89,u));
            const V p(lado*x,v-.007*Onda(u*4.7+semilla)*Onda(UE_DOUBLE_PI*u),f);
            return Transformar(lado,p,apertura,true);
        };
        Ramal(g,15,5,fibra,r,.14*r,0xDEB5A7,0xBD967C,z,false,.73,234);
    }
}
}
void Distales(FAstraPiel& G,int Lado,int Indice,double Z,double Apertura,double Radio){
    using namespace Impl;
    const double direccion=LadoRama(Indice);
    const V inicio=Rama(Lado,Z,direccion,AnchoRama(Z,direccion));
    for(int sgn:{-1,1}){
        auto curva=[&](double v){
            return EnApertura(Lado,FondoRamillete(Lado,Indice,sgn,Z,direccion,inicio,v),Apertura);
        };
        Ramal(G,40,9,curva,.67*Radio,.002,0xD16C58,0xAF4744,Z);
    }
}
// Se sigue el relieve del plano fascial. No se proyectan píxeles de la foto
// ni se infieren su escala, lado o flujo. La implantación la decide el atlas.
void Colateral(FAstraPiel& G,double Apertura,FVector Ancla){
    using namespace Impl;
    static constexpr double puntos[][2]={
      {0.,.0},{.043,.055},{.109,.080},{.252,.094},{.427,.076},{.545,.086},
      {.591,.128},{.585,.203},{.54,.288},{.566,.365},{.656,.398},{.757,.363},
      {.790,.291},{.806,.214},{.862,.126},{1.01,.113},{1.19,.155},{1.34,.21}
    };
    const V inicio=Rama(1,44.24,1.,.967);
    auto centro=[&](double t){
        constexpr int cant=UE_ARRAY_COUNT(puntos);
        const double j=FMath::Clamp(t*(cant-1.),.0,cant-1.);
        const int i=FMath::Min(int(j),cant-2);
        const double v=j-i;
        const auto interp=[&](int eje){
            const double m=puntos[FMath::Max(i-1,0)][eje],p=puntos[i][eje];
            const double q=puntos[i+1][eje],n=puntos[FMath::Min(i+2,cant-1)][eje];
            return p+.5*v*(q-m+v*((2.*m-5.*p+4.*q-n)+v*(3.*(p-q)-m+n)));
        };
        const double x=inicio.X+interp(0),h=inicio.Z+interp(1);
        const double y=Zona(1).Y(x,h)-.123-.034*Onda(21.*t)+.197*S(.78,1.,t);
        const V p(x,L(inicio.Y,y,S(.0,.26,t)),h);
        const V delta=Ancla-EnApertura(1,inicio,Apertura);
        return EnApertura(1,p,Apertura)+delta*(1.-S(.0,.3,t));
    };
    Ramal(G,89,14,centro,.046,.006,0xE48472,0xBD5344,8.35);
    const V raiz=centro(.65);
    const auto continuar=[&](double v){
        const double x=inicio.X+.747+.55*v;
        const double h=inicio.Z+.364+.286*v+.062*Onda(v*8.);
        const V p=SobrePared(1,x,h,Apertura,.076-.154*S(.58,1.,v));
        return FMath::Lerp(raiz,p,S(.0,.39,v));
    };
    Ramal(G,27,10,continuar,.027,.004,0xDC977C,0xA75D50,94.2);
}
void Origenes(FAstraDibujo& E){
    using namespace AstraAccesoTorax::Pared;
    if(!Disponible()||!Entorno().Valida)return;
    auto& g=E.Piel[0];
    // Las ramas superiores son las del atlas. La sección del arco comparte
    // los centros y radios con la reconstrucción de la vista anterior.
    SeccionDelArco(g);
    for(const auto& gr:Entorno().Partes){
        if(gr.Id!=1260&&gr.Id!=1293&&gr.Id!=1321)continue;
        const int inicio=g.V.Num();
        FAnatomiaRegional::Agregar(g,gr,nullptr);
        for(int j=inicio;j<g.C.Num();j++){
            const auto p=g.V[j];
            const double roce=(gr.Id==1260?.92:.57);
            const double desvanecer=.37+.63*S(49.7,52.48,p.Z)*(1.-.83*S(57.3,59.55,p.Z));
            g.C[j]=Luz(g.C[j],roce*desvanecer);g.C[j].A=190;
        }
    }
}
void Paquete(FAstraDibujo& E,double Apertura,double T,double Liberada,bool IzquierdaExterna){
    using namespace Impl;
    if(!Disponible())return;
    auto& g=E.Piel[0];
    for(int lado:{-1,1}){
        const bool externa=lado>0&&IzquierdaExterna;
        const double libre=lado>0?Liberada:0.;
        Cubierta(g,lado,Apertura,libre);
        if(Apertura<.92||!IzquierdaExterna){
            LechoAlto(g,lado,Apertura);
            Satelites(g,lado,Apertura,T);
            Vaina(g,lado,Apertura,libre);
            Bifurca(g,lado,Apertura);
        }
        if(!externa){
            Tronco(g,lado,Apertura,T);
            Secundarios(g,lado,Apertura);
        }
    }
}
void ContraPared(FAstraPiel& G,double Apertura,double T,double Aire){
    using namespace Impl;
    const int32 inicio=G.V.Num();
    for(int lado:{-1,1}){
        Tronco(G,lado,Apertura,T);
        Secundarios(G,lado,Apertura);
    }
    for(int j=inicio;j<G.V.Num();++j){
        auto& p=G.V[j];p.Y+=Aire*S(28.,39.,p.Z)*(1.-S(47.,57.,p.Z));
    }
}
void Posterior(FAstraDibujo& E,double Apertura,double T,bool Orientar){
    using namespace Impl;
    AstraAccesoTorax::Lecho(E,Apertura,T,false);
    Paquete(E,Apertura,T,0.,false);
    if(!Orientar)return;
    for(int lado:{-1,1}){
        V p=EnApertura(lado,Arteria(lado,46.72),Apertura);
        E.Rotulo(p-Prof*.123,lado>0?TEXT("Torácica interna izq."):TEXT("Torácica interna der."),-lado,.33,Ocre);
    }
    E.Rotulo(SobrePared(1,.5,44.9,Apertura),Apertura<.04?TEXT("Esternón"):TEXT("Mitad izquierda"),1,-.55,Marfil);
    E.Rotulo(EnApertura(1,Rama(1,46.06,-1.,.8),Apertura),TEXT("Rama esternal"),-1,-.4,Menta);
}
bool Pruebas(){
    using namespace Impl;
    if(!Disponible())return false;
    const V salida=Rama(1,44.24,1.,.967);
    if(!Rama(1,44.24,1.,0.).Equals(Arteria(1,44.24),.0001)||salida.ContainsNaN())return false;
    if((salida-Arteria(1,44.24)).Size()>.62)return false;
    for(int lado:{-1,1}){
        if(!Zona(lado).MargenCompleto)return false;
        // Las 36 terminales comparten origen, se ven continuas y se
        // entierran una única vez al final. Comprobar los dos lados.
        int indiceRama=0;
        for(const double z0:{46.68,51.11,49.01,44.24,42.18,46.06,43.07,48.24,50.75}){
            const int n=indiceRama++;
            const double z=z0+(lado<0?.16*Onda(4.*z0):0.);
            const double direccion=LadoRama(n);
            const V inicio=Rama(lado,z,direccion,AnchoRama(z,direccion));
            for(int signo:{-1,1}){
                bool entro=false;
                for(int k=0;k<=80;k++){
                    const V p=FondoRamillete(lado,n,signo,z,direccion,inicio,k/80.);
                    if((!k&&!p.Equals(inicio,.000001))||p.ContainsNaN())return false;
                    const double distancia=Zona(lado).Y(p.X,p.Z)-p.Y;
                    if((k<53&&distancia<.039)||(k==80&&distancia>-.072))return false;
                    if(entro&&distancia>.00001)return false;
                    if(distancia<-.00001)entro=true;
                    for(int j=0;j<=4;j++){
                        const V q=SobrePared(lado,FMath::Abs(p.X),p.Z,j*.25,distancia);
                        if(!q.Equals(EnApertura(lado,p,j*.25),.00001))return false;
                    }
                }
            }
        }
        // Dos ramas terminales a cada lado, seis ramificaciones secundarias
        // y once posiciones de apertura. El extremo distal queda cubierto.
        for(int k=0;k<=1;k++){
            for(int j=0;j<=3;j++){
                const V nacimiento=j==0?Original(lado,39.2):Continuacion(lado,k,j*.203);
                for(int n=0;n<=64;n++){
                    const double u=n/64.;
                    const V a=j==0?Continuacion(lado,k,u):SecundariaInferior(lado,k,j,u);
                    if(!n&&!a.Equals(nacimiento,.000001))return false;
                    if(a.ContainsNaN()||a.Z<36.77||a.Z>39.31||lado*a.X<.3||lado*a.X>6.23)return false;
                    const V lecho(lado*FMath::Abs(a.X),Zona(lado).Y(a.X,a.Z),a.Z);
                    if(n==64&&a.Y-lecho.Y<.06)return false;
                    for(int pos=0;pos<=10;pos++){
                        const V p=Transformar(lado,a,pos*.1,true);
                        const V s=Transformar(lado,lecho,pos*.1,false);
                        if(FMath::Abs(p.X-s.X)>.00001||FMath::Abs(p.Z-s.Z)>.00001)return false;
                    }
                }
            }
        }
        const double maxz=lado>0?57.2:56.70;
        if(!Arteria(lado,maxz).Equals(Original(lado,maxz),.0000001))return false;
        if(!Arteria(lado,39.2).Equals(Original(lado,39.2),.0000001))return false;
        for(int j=0;j<=360;j++){
            const double z=L(39.2,maxz,double(j)/360.);
            const V p=Arteria(lado,z);
            if(p.ContainsNaN()||p.X*lado<1.2||FMath::Abs(p.Z-z)>.0001)return false;
            if(j>0&&(p-Arteria(lado,z-(maxz-39.2)/360.)).Size()>.22)return false;
            if(z<39.50||z>53.99)continue;
            for(int b=0;b<=10;b++){
                const V v=EnApertura(lado,p,b*.1);
                const V borde=SobrePared(lado,0.,z,b*.1);
                const V tejido=SobrePared(lado,FMath::Abs(p.X),z,b*.1);
                if(FMath::Abs(v.X-tejido.X)>.0001||(v.X-borde.X)*lado<1.0)return false;
                if(z<42.6||z>49.94)continue;
                if((v.X-borde.X)*lado<1.9||(tejido-v).Size()>.40)return false;
                if((EnApertura(lado,Rama(lado,z,1.,0.),b*.1)-v).Size()>.004)return false;
            }
        }
    }
    return true;
}
} // AstraParedVascular
