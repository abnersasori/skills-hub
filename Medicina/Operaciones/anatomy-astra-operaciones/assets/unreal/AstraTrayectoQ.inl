// De la pared torácica a la descendente anterior. Una sola arteria, una sola raíz.
// La geometría en reposo sigue la pieza 893. Las ramitas, los clips, la disección y
// la interpolación entre recorridos son didácticos. No simulan una maniobra quirúrgica.
namespace OperacionAstra { FVector DesplazamientoBase(double t); }
namespace AstraQuirofano {
namespace RutaT {
static V MamariaEnPared(double z){return AstraParedVascular::Arteria(1,z);}
constexpr double Nace=57.2,Corte=40.85,Rama=46.68;
static constexpr uint32 Sangre=0xBF5142,Cobre=0xE0875F,Hilo=0xDFBE9E,Marca=0x4FF3DA;
static double Levanta(double x){return S(x,10.32,10.95);}
static double Suelta(double x){return S(x,11.6,11.93);}
static double Desvio(double x){return S(x,13.94,14.96);}
static double Altura(double z){return (Nace-z)/(Nace-Corte);}
static double Apertura(double z){
    return 6.50*(.51+.49*S(z,38.3,42.2)*(1.-S(z,49.,54.3)))*S(z,36.2,38.48)*(1.-S(z,54.05,55.40));
}
static V ViaVieja(double z,bool frente){
    V a=MamariaEnPared(z);
    if(frente&&AstraParedVascular::Disponible())return AstraParedVascular::EnApertura(1,a,1.);
    if(frente)a.X+=Apertura(z)*(1.-S(z,50.2,54.2));return a;
}
// El lecho no se desplaza con la arteria. El límite proximal queda fijo incluso al rebobinar.
static V Antes(double z,double x){
    const double d=Levanta(x)*S(z,Corte,Corte+2.7)*(1.-S(z,50.3,53.5));
    const double f=Suelta(x)*(1.-S(z,Corte,45.62));
    return MamariaEnPared(z)+V(-.26*d-.47*f,-.445*d-.49*f,.47*f);
}
struct Camino{
    Puntos p;TArray<double> radios;
    explicit Camino(double x,double t){
        // Correspondencia por longitud. Los puntos altos de la misma arteria se conservan
        // exactamente; los demás dejan la pared antes de aproximarse a la coronaria.
        constexpr int N=124;
        const double avance=Desvio(x),pulso=AstraCircuitoPuente::Contraccion(t);
        p.Reserve(N+1);radios.Reserve(N+1);
        static const TArray<double> dist=[](){
            TArray<double> d;d.Add(0.);V anterior=MamariaEnPared(Nace);
            for(int i=1;i<=124;i++){
                const V sig=MamariaEnPared(L(Nace,Corte,i/124.));d.Add(d.Last()+(sig-anterior).Size());anterior=sig;
            }
            for(double& k:d)k/=d.Last();
            return d;
        }();
        Puntos curva;TArray<double> grosores;
        if(avance>0.)AstraInjerto::MuestrearMamaria(pulso,1.,dist,curva,grosores);
        for(int i=0;i<=N;i++){
            const double a=double(i)/N,z=L(Nace,Corte,a);
            const V origen=Antes(z,x);
            double r=.147-.022*S(a,.53,1.);
            V b=origen;
            if(avance>0.){
                const V nuevo=curva[i];r=grosores[i];
                // Una curva anterior evita atravesar el miocardio al mover el extremo libre.
                const double d=S(a,.285,.88)*4.*avance*(1.-avance);
                b=L(origen,nuevo,avance)+V(.32*d,1.94*d,-.09*d);
                if(!i)b=MamariaEnPared(Nace);
            }
            p.Add(b);radios.Add(L(.147-.022*S(a,.53,1.),r,avance));
        }
    }
    V EnZ(double z)const{return En(p,Altura(z));}
    V EjeZ(double z)const{return (EnZ(z-.06)-EnZ(z+.06)).GetSafeNormal();}
    void Arteria(D& e,double x,double t)const{
        M& g=e.Piel[0];const FColor rojo=C(0xD86A4D),luz=C(0xF39E68);
        TArray<V> normal,binormal;
        V previo=X;
        for(int i=0;i<p.Num();++i){
            const V dir=(p[FMath::Min(i+1,p.Num()-1)]-p[FMath::Max(i-1,0)]).GetSafeNormal();
            const V d=(dir^previo).GetSafeNormal();previo=d^dir;normal.Add(previo);binormal.Add(d);
        }
        const double paso=1.-S(x,11.13,11.55);
        const int inicio=g.V.Num();
        Tela(g,36,p.Num()-1,[&](double a,double v){
            const int k=FMath::RoundToInt(v*(p.Num()-1));
            const double r=radios[k]*(1.+.012*std::cos(Tau*(t/.8-.93*v))*paso+.007*std::sin(21.*a+49.*v));
            return p[k]+(normal[k]*std::cos(a*Tau)+binormal[k]*std::sin(a*Tau))*r;
        },[&](double a,double v,V pt){
            const double raya=std::pow(.5+.5*std::cos(Tau*a*4.+4.*v+.2*std::sin(56.*v)),7.);
            const double f=.95+.029*std::cos(97.*v)+.013*std::cos(pt.X*23.+pt.Z*84.);
            return Ton(Mez(rojo,luz,.18*raya+.43*Desvio(x)),f);
        });
        if(AstraParedVascular::Disponible()){
            AstraParedVascular::Acabado(g,inicio,g.V.Num(),.88);
            TArray<V> reposo;reposo.Reserve(g.V.Num()-inicio);
            for(int i=inicio;i<g.V.Num();i++){
                const int j=(i-inicio)/37;
                const double v=double(j)/(p.Num()-1);
                reposo.Add(MamariaEnPared(L(Nace,Corte,v))+(g.V[i]-p[j]));
            }
            g.MarcarReposo(inicio,reposo);
        }
        if(x>10.9){
            const V extremo=p.Last(),d=EjeZ(Corte);
            Disco(g,extremo,d,radios.Last(),0xEE9A71,24,.089);
            Disco(g,extremo-d*.002,d,.09,0x682119,24);
        }
    }
};
static void Clip(D& e,V centro,V eje,double r,double cierre,bool aplicar=false){
    const int primerMetal=e.Piel[0].C.Num();
    // Dos brazos articulados y bisagra de titanio en el lado profundo de la rama.
    if(cierre<=0.)return;
    const Base sitio(centro,eje,Y);
    const bool terminal=FMath::Abs(eje.Z)>.88;
    const V guia=terminal?V(-.46,-.77,-.43).GetSafeNormal():V(.09,-.72,.68).GetSafeNormal();
    const double entra=S(cierre,.0,.32),sale=S(cierre,.67,1.);
    const double tramo=terminal?3.90:2.42;
    // El metal se acerca desde el mismo lado que el aplicador. Las ramas
    // abarcan el vaso, se cierran y permanecen al retirar la herramienta.
    const V apartar=guia*tramo*(1.-entra);
    const Base base(centro+apartar,eje,sitio.ez);
    const V c=base(0.,0.,-1.46*r);
    const double angulo=L(2.49,1.075,S(cierre,.33,.62));
    for(double lado:{-1.,1.}){
        const V punta=base(0.,lado*r*angulo,1.3*r);
        const V medio=base(0.,lado*r*(angulo*.48+.6),-.76*r);
        e.Tubo({c,medio,punta},.29*r,0xA4BFD1,12);
        e.Tubo({medio+base.ez*(.24*r),punta+base.ez*(.15*r)},.08*r,0xE6F6FC,8);
        e.Bola(punta,V(.294*r),0xD2E2EF,FRotator::ZeroRotator,8);
    }
    Eje(e,c-base.ex*(r*.36),c+base.ex*(r*.36),r*.38,0x9BADBA,14);
    if(aplicar&&cierre<1.){
        const V retirar=guia*tramo*sale;
        const V cabeza=c+retirar+guia*(5.7*r);
        const V normal=(base.ex^guia).GetSafeNormal();
        const double abre=S(cierre,.60,.73);
        for(double lado:{-1.,1.}){
            const V u=base(0.,lado*r*(angulo+.64+abre),.73*r)+retirar;
            const V v=base(0.,lado*r*(angulo*.62+.81+abre),-1.42*r)+retirar;
            const V w=cabeza+normal*(lado*.39*r);
            Eje(e,u,v,.35*r,0xDDE5EC,12,.55*r);
            Eje(e,v,w,.52*r,0x859DAE,12,.74*r);
            Eje(e,v-base.ex*(r*.52),u-base.ex*(r*.34),.085*r,0xDFEFF7,8);
        }
        Eje(e,cabeza-base.ex*r,cabeza+base.ex*r,.83*r,0xC7D5DD,12);
        Eje(e,cabeza,cabeza+guia*r*3.,1.08*r,0xBBCFDA,16,1.35*r);
        Eje(e,cabeza+guia*r*3.,cabeza+guia*6.,1.34*r,0x4D677D,16,1.50*r);
    }
    for(int i=primerMetal;i<e.Piel[0].C.Num();i++)e.Piel[0].C[i].A=193;
}
// Tejido en torno a la pieza real, incluidas conexiones esquemáticas a los espacios intercostales.
static void Fondo(D& e,double x,bool frente,double t){
    M& g=e.Piel[0];
    if(AstraParedVascular::Disponible()){
        AstraParedVascular::Paquete(e,frente?1.:0.,t,S(x,8.54,10.79),true);
    }else{
    const FColor base=C(0x905042),adiposo=C(0xEBB07F);
    const auto piel=[&](double a,double z){
        V p=ViaVieja(z,frente);
        const double w=a*(.61+.09*std::cos(z*2.2)+.045*std::sin(z*7.9));
        return p+V(w,.135+.22*a*a+.022*std::sin(z*10.+4.*a)+.016*std::sin(17.*a-13.*z),0.);
    };
    Tela(g,26,122,[&](double a,double v){return piel(2.*a-1.,L(frente?52.90:54.14,39.24,v));},
        [&](double a,double v,V pt){
            const double f=std::pow(2.*a-1.,2.),fib=.49+.21*std::sin(pt.X*34.+v*89.)+.25*std::cos(a*101.-v*72.);
            return Ton(Mez(base,adiposo,.45*f+.22*fib),.61+.42*f+.18*fib);
        },true);
    for(int j=0;j<172;++j){
        const double z=L(40.15,52.53,H(311+j)),lado=j%2?1.:-1.;
        const V p=piel(lado*(.44+.43*H(j+615)),z);
        e.Bola(p,V(.048+.13*H(j),.065+.066*H(j+11),.105+.21*H(j+603)),
               (j%4==0?0xD08C60:j%4==1?0xCB8654:j%4==2?0xB46D4E:0xCF8752),FRotator(11.*lado,0.,0.),8);
        if(j%2||frente)continue;
        const double soltar=S(x,8.33+.32*H(j),8.86+.20*H(j));
        const V fibra=piel(lado*(.73+H(j+22)*.21),z+.24);
        const V unionP=MamariaEnPared(z)+V(.102*lado,-.087,0.);
        const V camino=L(unionP,p,soltar);
        e.Tubo(Cable(fibra,L(fibra,p,.53)-Y*.07,camino-.09*Y,camino,5),.008+.005*H(j+417),Hilo,5);
    }
    }
    if(x>=4.&&x<=8.34){
        // Ilustración del sentido del flujo sobre el tejido, distinta del color del vaso.
        for(int j=0;j<10;++j){
            const double z=L(55.87,40.81,Frac(.23*t+.1*j));
            const V a=MamariaEnPared(z)-Y*.169;
            e.Bola(a,V(.046,.047,.086),Oro,FRotator::ZeroRotator,9);
        }
    }
}


static V AnclaRama(double z,double lado,double d,bool frente){
    if(AstraParedVascular::Disponible()){
        const V p=AstraParedVascular::Rama(1,z,lado,d);
        return frente?AstraParedVascular::EnApertura(1,p,1.):p;
    }
    // La rama se dirige a la pared, no se prolonga en el vacío.
    return ViaVieja(z,frente)+V(lado*d,.05*d+.24*S(d,.52,2.34),.102*std::sin(4.*d)+.12*d);
}
static void Ramas(D& e,const Camino& c,double x,double t,bool frente){
    int j=-1;
    const bool manto=AstraParedVascular::Disponible();
    for(double z:{Rama,51.11,49.01,44.24,42.18,46.06,43.07,48.24,50.75}){
        if(!manto&&j==4)break;
        const int iniRama=e.Piel[0].C.Num();
        ++j;const double lado=j==2||j==4||j==5||j==7?-1.:1.,r=j>4?.033:j?.042:.064;
        const double k=x-(manto?.076*(j%4):.105*j);
        const double iz=S(k,9.06,9.45),de=S(k,9.50,9.91),divide=S(k,10.08,10.36);
        const V tallo=c.EnZ(z),eje=c.EjeZ(z);
        const auto ramal=[&](double d){
            const V pared=AnclaRama(z,lado,d,frente);
            if(d>.62){
                // La movilización se extingue antes de la siguiente bifurcación.
                const double cede=divide*(manto?1.-S(d,.63,.94):1.);
                return pared+V(.11*lado*cede,0.,.04*cede);
            }
            const V normal=((eje^Y).GetSafeNormal())*lado;
            const V lib=tallo+normal*(d-.065*divide)+V(0.,.05*d,.102*std::sin(4.*d)+.12*d);
            return L(pared,lib,S(k,10.18,10.78))-.02*Y*divide;
        };
        if(manto&&j==3)AstraParedVascular::Colateral(e.Piel[0],frente?1.:0.,ramal(.967));
        const V inicio=ramal(.62),fin=ramal(.622);
        if(!divide||k<10.30){
            e.Tubo({inicio,fin},r*(1.-.88*divide),Sangre,12);
        }
        Puntos trozo;
        for(int i=0;i<=14;i++)trozo.Add(ramal(L(.063,.62,i/14.)));
        e.Tubo(trozo,r,Sangre,14);
        // Las terminales se insertan en el mismo paño costal que se abre después.
        // Los ramos mediales terminan antes de la línea media. Nada queda suspendido.
        const double tramo=manto?(lado>0?1.76+.19*std::sin(z):1.35+.166*std::sin(4.*z)):(lado>0?2.18:1.03);
        const auto apoyo=[&](double largo,double h){
            if(manto)return AstraParedVascular::SobrePared(1,FMath::Max(.18,MamariaEnPared(z).X+lado*largo),z+h,frente?1.:0.,-.045);
            return AstraAccesoTorax::ParedProfunda(MamariaEnPared(z).X+lado*largo,z+h,frente?1.:0.);
        };
        const V a0=ramal(.622),a1=ramal(.903);
        const V desemboca=apoyo(tramo,!j?-.80:.31);
        const V div=manto?ramal(tramo):!j?L(ramal(1.51),desemboca,.69)-Y*.158-Z*.17:L(ramal(tramo*.9),desemboca,.46)-Y*.105;
        Puntos fija;
        if(manto)for(int i=0;i<=24;i++)fija.Add(ramal(L(.622,tramo,i/24.)));
        else fija=Cable(a0,a1,div-X*(.22*lado)-Y*.082,div,14);
        e.Tubo(fija,r,0xAF4939,12);
        if(manto){
            AstraParedVascular::Acabado(e.Piel[0],iniRama,e.Piel[0].C.Num(),.74);
            AstraParedVascular::Distales(e.Piel[0],1,j,z,frente?1.:0.,r);
        }else for(double l:{-1.,1.}){
            const V destino=apoyo(tramo+(lado>0?.71:.09),!j?-.95+.34*l:.27+.49*l);
            const Puntos finRama=Cable(div,div+X*(lado*.18)+Z*(l*.146),destino-Y*.22-X*(.13*lado),destino,10);
            for(int j2=1;j2<finRama.Num();j2++){
                const double rr=.78-.048*(j2-1);
                Eje(e,finRama[j2-1],finRama[j2],r*rr,0xA34437,8,r*(rr-.045),false);
            }
        }
        if(!frente&&x>6.&&x<11.&&!manto){
            // La fascia sigue el cambio de plano desde la arteria hasta la pared.
            Tela(e.Piel[0],16,8,[&](double a,double v){
                V q=En(fija,a);
                const double d=2.*v-1.;
                return q+Y*(.062+.078*d*d+.013*std::sin(31.*a+5.*v))+Z*(d*(.079+.12*a));
            },[&](double a,double v,V){
                return Ton(C(0xB06A51),.83+.088*std::sin(a*17.-v*55.));
            },true);
        }
        const V d=(ramal(.47)-ramal(.36)).GetSafeNormal();
        if(iz>0.)Clip(e,ramal(.417),d,r,iz,!j);
        if(de>0.)Clip(e,En(fija,.201),(En(fija,.23)-En(fija,.175)).GetSafeNormal(),r,de,!j);
        if(!j&&k>9.98&&k<10.68){
            // Hojas de separación en el espacio entre cierres. Se apartan antes de movilizar.
            const double subir=S(k,9.98,10.13)*(1.-S(k,10.34,10.61));
            const V bisagra=AnclaRama(Rama,1.,.62,false)-Y*(.66+2.05*(1.-subir));
            for(double l:{-1.,1.}){
                const V punta=bisagra+Y*.873+Z*(l*L(.245,-.048,S(k,10.08,10.26))+.031)+X*(l*.016);
                Eje(e,bisagra,punta,.047,0xC9D8E0,12,.012);
                Eje(e,bisagra,bisagra-(punta-bisagra)*3.,.049,0x657F94,10,.106);
            }
            Eje(e,bisagra-X*.072,bisagra+X*.072,.062,0x98A9B9,12);
        }
        if(k>=6.91&&k<=8.21){
            const double a=Frac(t*.68+.14*j);
            const V p=(a<.29?ramal(L(.18,.62,a/.29)):En(fija,(a-.29)/.71))-Y*(r+.018);
            e.Bola(p,V(.061,.036,.035),Oro,FRotator::ZeroRotator,9);
        }
    }
}
static void Munon(D& e,const Camino& c,double x,double t,bool frente){
    const double a=Suelta(x);
    const V fijo=ViaVieja(Corte,frente)-Z*(.084*a),libre=c.p.Last();
    Puntos baja{fijo};
    for(int i=1;i<=18;i++)baja.Add(ViaVieja(L(Corte-.084*a,39.21,i/18.),frente));
    // Antes de dividir, la pared de la arteria y la del extremo que se
    // quedará en el tórax comparten el mismo material húmedo.
    auto& piel=e.Piel[0];
    const int inicio=piel.C.Num();
    e.Tubo(baja,.125,0xBD5140,24);
    if(AstraParedVascular::Disponible()){
        AstraParedVascular::Acabado(piel,inicio,piel.C.Num(),.88);
    }
    Disco(e.Piel[0],fijo,Z,.125,0xBD5543);
    Clip(e,ViaVieja(Corte-.32,frente),-Z,.121,S(x,11.13,11.43),true);
    if(x<11.02||x>15.67)return;
    const V d=c.EjeZ(Corte+.51),s=c.EnZ(Corte+.51);
    // Pinza temporal. El contacto permanece en la misma estación al levantar el vaso.
    const double sujetar=S(x,11.11,11.50),salir=S(x,15.11,15.65);
    const V mano=frente?V(-.25,1.,-.26).GetSafeNormal():V(-.22,-1.,-.17).GetSafeNormal();
    const V pinza=(mano^d).GetSafeNormal();
    const V asidero=s+mano*(.875+2.4*(1.-sujetar)+1.95*salir);
    for(double l:{-1.,1.}){
        const double ancho=.122+.19*(1.-sujetar+salir);
        const V contacto=asidero-mano*1.17+pinza*ancho*l;
        const V eje=asidero+mano*.39+pinza*l*.10;
        e.Tubo({contacto,contacto+mano*.57,asidero+pinza*l*.054,eje},.043,0xA7BCC9,12);
        const V codo=eje+mano*1.46;
        Eje(e,eje,codo,.115,0x697D90,12,.094);
        Eje(e,codo,codo+(mano*.64-X*.74+Z*.17)*22.,.096,0x627685,12,.13);
    }
    Eje(e,asidero-d*.105,asidero+d*.105,.097,0xDAE4EA,16);
    if(x>11.405&&x<11.92){
        // Las hojas se encuentran en el extremo inferior, por debajo de la pinza.
        const double aproxima=S(x,11.405,11.55)*(1.-S(x,11.655,11.92));
        const double cerrar=S(x,11.535,11.633);
        const V punto=MamariaEnPared(Corte)-Y*(1.41*(1.-aproxima));
        const V avance=V(.96,-.41,-.27).GetSafeNormal();
        const V bisagra=punto+avance*.61;
        const V alto=(avance^Y).GetSafeNormal();
        for(double l:{-1.,1.}){
            const V punta=bisagra-avance*.95+alto*(l*L(.334,-.026,cerrar))+Y*(.022*l);
            Eje(e,bisagra,punta,.042,0xD9E3E5,14,.009);
            Eje(e,bisagra,bisagra+(bisagra-punta)*3.42,.05,0x667989,11,.095);
        }
        Eje(e,bisagra-Y*.078,bisagra+Y*.078,.073,0xBACFDE,15);
    }
    if(x<11.53)return;
    const V eje=frente?V(.12,1.,.13):-Y;
    const double radio=.285+.298*S(x,12.03,12.56)-.27*S(x,15.,15.46);
    Marcador(e,libre,eje,radio,t,Marca);
    Aro3(e,c.EnZ(Corte+.18),c.EjeZ(Corte+.18),.142,.029,Marca);
}
static void Raiz(D& e,V punto,double t,bool frente){
    const V mira=frente?V(.12,1.,.09):-Y;
    Marcador(e,punto+mira*(frente?.31:.56),mira,.70,t,Oro);
    Aro3(e,MamariaEnPared(56.25),MamariaEnPared(56.35)-MamariaEnPared(56.15),.165,.038,Oro);
}

static Cam Pared(D& e,int n,double u,double t){
    const double x=n+u;
    const bool frente=n>=13;
    const Camino camino(x,t);
    const V punta=camino.p.Last(),raiz=camino.p[0];
    const V foco=AnclaRama(Rama,1.,.54,false);
    AstraAccesoTorax::Lecho(e,frente?1.:0.,t,frente);
    if(!frente&&n>=6)AstraParedVascular::Origenes(e);
    if(frente){
        AstraInjerto::AntesDeConectar(e,t);
        e.Capa=0;e.Rotulos.Reset();
    }
    Fondo(e,x,frente,t);
    camino.Arteria(e,x,t);
    Ramas(e,camino,x,t,frente);
    Munon(e,camino,x,t,frente);
    const Cam pared{V(.42,5.94,48.59),23.87,86.3,-11.};
    const Cam atras{V(.39,7.39,46.48),16.83,92.,-6.};
    const Cam alta{V(4.12,1.22,55.96),5.83,116.,-12.};
    // Observar la cara inferior del nacimiento sin que la subclavia oculte
    // su propia rama. Los centros y el alto siguen el ensayo de visibilidad.
    const auto verOrigen=[&](const Cam& base,double h){
        return Cam{L(base.Centro,alta.Centro,h),L(base.Alto,alta.Alto,h),L(base.Giro,alta.Giro,h),L(base.Eleva,alta.Eleva,h)};
    };
    const Cam arriba{V(.67,5.32,48.73),24.4,114.,-9.};
    const Cam costilla{V(2.43,7.90,46.48),9.20,96.,-11.};
    const Cam detalle{foco,2.81,102.,-14.};
    const Cam tijera{foco,1.84,103.,-22.};
    const Cam paredBaja{V(1.72,8.24,43.33),10.76,93.,-10.};
    const Cam abajo{MamariaEnPared(Corte)+V(-.13,-.19,.12),3.31,104.,-15.};
    const Cam frenteAbierto{V(2.63,4.52,48.66),22.80,-68.,10.};
    const Cam delante{V(3.28,4.24,48.74),22.53,-73.,10.};
    const Cam puntaAmplia{AstraInjerto::PuntoDA(t,6.68)+V(-.52,.20,.34),6.36,-73.,10.};
    const auto paredCorta=[&](double z){
        e.Rotulo(AstraParedVascular::SobrePared(1,.41,z),TEXT("Esternón"),1,.12,Perla);
    };
    const auto origen=[&](){
        Raiz(e,raiz,t,frente);
        e.Rotulo(raiz,TEXT("Origen fijo"),frente?-1:1,.18,Oro);
        e.Rotulo(V(6.03,.12,56.67),TEXT("Subclavia izq."),frente?1:-1,-.13,Perla);
    };
    if(n==4||n==5){
        paredCorta(49.13);
        e.Rotulo(AstraParedVascular::SobrePared(-1,4.86,43.94),TEXT("Cartílago costal"),1,-.55,Azul);
        if(n==4){
            e.Rotulo(AstraParedVascular::Arteria(1,47.73),TEXT("Mamaria izquierda"),-1,.82,Marca);
            if(AstraParedVascular::Disponible())e.Rotulo(AstraParedVascular::Arteria(-1,48.81),TEXT("Mamaria derecha"),1,.68,Perla);
        }
        else{
            const double z=L(51.70,44.32,S(u,.05,.84));
            e.Rotulo(camino.EnZ(z),TEXT("Mamaria izquierda"),-1,.23,Marca);
            Marcador(e,camino.EnZ(z),-Y,.52,t,Marca);
        }
        return n==4?Via(pared,atras,S(u,.04,.98)*.57):Via(Via(pared,atras,.57),atras,S(u,.03,.75));
    }
    // El arco oblicuo indica el límite del recorte anatómico.
    if(AstraParedVascular::Disponible()&&
        ((n==6&&u<.387)||(n==7&&u>.139&&u<.495)||(n==12&&u>.478))){
        e.Rotulo(V(2.38,-3.88,52.20),TEXT("Aorta · corte virtual"),1,-.33,Perla);
    }
    if(n==6){
        const double h=S(u,.02,.55),z=L(46.82,56.34,h);
        const V v=camino.EnZ(z);
        Marcador(e,v,-Y,.51,t,Marca);
        e.Rotulo(v,TEXT("Torácica interna"),h>.89?1:-1,-.58,Marca);
        if(h>.885)origen();else if(h<.45)paredCorta(49.13);
        if(h>.89)e.Rotulo(V(7.18,.775,55.60),TEXT("Clavícula izq."),-1,-.24,Perla);
        return verOrigen(Cam{atras.Centro,atras.Alto,113.,atras.Eleva},h);
    }
    if(n==7){
        const double d=S(u,.0,.805);
        if(u<.105)origen();
        else if(d>=.36){
            e.Rotulo(AnclaRama(Rama,1.,1.54,false),TEXT("Rama de la pared"),-1,.62,Oro);
            if(AstraParedVascular::Disponible())
                e.Rotulo(AnclaRama(46.06,-1.,.94,false),TEXT("Rama esternal"),-1,-.48,Perla);
            else e.Rotulo(AnclaRama(44.24,1.,1.23,false),TEXT("Otra rama"),-1,-.48,Perla);
            paredCorta(45.15);
        }
        e.Rotulo(camino.EnZ(L(55.32,47.5,d)),TEXT("Mamaria"),d<.36?-1:1,-.22,Marca);
        return Via(verOrigen(arriba,1.-S(u,.0,.42)),costilla,S(u,.43,.90));
    }
    if(n==8){
        e.Rotulo(AnclaRama(Rama,1.,1.02,false),TEXT("Rama lateral"),-1,.35,Oro);
        e.Rotulo(camino.EnZ(Rama+.67),TEXT("Arteria principal"),1,.08,Marca);
        e.Rotulo(MamariaEnPared(Rama-.64)+V(.36,.15,0.),TEXT("Tejido de sostén"),-1,-.24,Hilo);
        return Via(costilla,detalle,S(u,.02,.46));
    }
    if(n==9||n==10){
        const V a=camino.EnZ(Rama);
        if(x<10.43){
            e.Rotulo(camino.EnZ(Rama-.63),TEXT("Tronco intacto"),1,.07,Marca);
            if(x>9.26)e.Rotulo(AnclaRama(Rama,1.,.417,false),TEXT("Cierre junto al vaso"),1,.39,Azul);
            e.Rotulo(AnclaRama(Rama,1.,.84,false),x>9.64?TEXT("Cierre hacia la pared"):TEXT("Rama pequeña"),-1,.28,Oro);
            if(n==10)e.Rotulo(AnclaRama(Rama,1.,.62,false),TEXT("Separación"),-1,-.44,Perla);
        }else{
            e.Rotulo(a,TEXT("Vaso liberado"),1,.38,Marca);
            e.Rotulo(AnclaRama(Rama,1.,1.12,false),TEXT("Rama en la pared"),-1,-.21,Oro);
        }
        const Cam suelta{foco-V(.22,.27,0.),3.03,132.,-10.};
        return Via(Via(detalle,tijera,S(x,9.06,9.75)),suelta,S(x,10.36,10.91));
    }
    if(n==11){
        const double v=S(u,.02,.41);
        if(u<.35)e.Rotulo(camino.EnZ(L(Rama,41.5,v)),TEXT("Hacia abajo"),1,.32,Marca);
        else{
            e.Rotulo(camino.EnZ(Corte+.84),TEXT("Mamaria"),1,.15,Marca);
            e.Rotulo(MamariaEnPared(Corte-.63),TEXT("Queda en la pared"),-1,-.19,Hilo);
            if(u>.60)e.Rotulo(punta,TEXT("Extremo libre"),1,-.29,Marca);
            else if(u>.25)e.Rotulo(MamariaEnPared(Corte+.51),TEXT("Pinza temporal"),-1,.31,Azul);
        }
        return Via(Via(Cam{foco-V(.22,.27,0.),3.03,132.,-10.},paredBaja,S(u,.0,.18)),abajo,S(u,.18,.41));
    }
    if(n==12){
        e.Rotulo(punta,TEXT("Punta libre"),-1,-.16,Marca);
        if(u>.52)origen();
        if(u<.50)e.Rotulo(MamariaEnPared(Corte-.51),TEXT("Resto en la pared"),1,-.28,Hilo);
        else e.Rotulo(camino.EnZ(47.76),TEXT("Misma arteria"),-1,-.22,Marca);
        return Via(abajo,arriba,S(u,.04,.59));
    }
    if(n==13||n==14){
        origen();
        e.Rotulo(punta,TEXT("Punta libre"),-1,-.26,Marca);
        const V v=AstraInjerto::PuntoDA(t,7.20);
        if(n==13){
            // Pulso de referencia proximal. La pinza mantiene cerrado el extremo libre.
            const double latido=AstraCircuitoPuente::Contraccion(t);
            Aro3(e,camino.EnZ(55.85),camino.EjeZ(55.85),.18+.063*latido,.026,Oro);
        }
        if(n==13)e.Rotulo(V(4.2,6.76,44.86),TEXT("Corazón"),1,.13,Coral);
        else{e.Rotulo(v,TEXT("Coronaria"),1,-.41,Coral);Marcador(e,v,Y,.52,t,Coral);}
        const Cam raizFrontal{V(3.46,1.85,54.26),10.41,-69.,9.};
        const double inicio=e.Id==TEXT("by_conducto")?S(x,13.13,13.70):1.;
        return Via(Via(raizFrontal,frenteAbierto,inicio),delante,S(x,13.64,14.81));
    }
    if(u<.47){
        e.Rotulo(punta,TEXT("Punta del puente"),-1,-.16,Marca);
        e.Rotulo(AstraInjerto::PuntoDA(t,5.275),TEXT("Estrechez"),1,.25,Oro);
        e.Rotulo(AstraInjerto::PuntoDA(t,7.20),TEXT("Más allá"),1,-.48,Perla);
        return Via(delante,puntaAmplia,S(u,.01,.46));
    }
    return puntaAmplia;
}
} // RutaT

void Trayecto(D& e,int n,double u,double t,V& centro,double& alto,double& giro,double& eleva){
    Cam vista{};
    const auto escena=[&](int fase,double progreso){
        Cam cm;AstraInjerto::Construir(e,fase,progreso,t,cm.Centro,cm.Alto,cm.Giro,cm.Eleva);return cm;
    };
    if(n==0||n==19||n==20||n==21){
        const double v=n==0?.31:n==19?L(.014,.23,S(u,.0,.35)):
                       n==20?L(.23,.40,S(u,.41,.97)):L(.40,.614,S(u,.03,.96));
        const V puntos=OperacionAstra::DesplazamientoBase(t);
        AstraInjerto::Caudal(e,3,v,t,puntos.X,puntos.Y,puntos.Z,vista.Centro,vista.Alto,vista.Giro,vista.Eleva);
        if(n==0)vista.Alto*=1.+.28*S(u,.60,1.);
    }
    else if(n==1)vista=escena(0,L(0.,.128,S(u,.06,.94)));
    else if(n==2)vista=escena(0,L(.128,.658,S(u,.02,.77)));
    else if(n==3)vista=escena(0,L(.658,1.,S(u,.0,.78)));
    else if(n<15|| (n==15&&u<.47))vista=RutaT::Pared(e,n,u,t);
    else if(n==15){
        const Cam cm=escena(1,1.);
        const V da=AstraInjerto::PuntoDA(t,6.68)+V(-.52,.20,.34);
        vista=Via(Cam{da,6.36,-73.,10.},cm,S(u,.47,.93));
        double radio=0.;
        const V extremo=AstraInjerto::RecorridoMamaria(AstraCircuitoPuente::Contraccion(t),1.,1.,radio);
        Marcador(e,extremo,V(.30,1.,.12),.327,t,Verde);
    }
    else if(n==16)vista=escena(15,L(.0,.32,S(u,.01,.87)));
    else if(n==17)vista=escena(15,L(.32,1.,S(u,.00,.94)));
    else if(n==18)vista=escena(2,S(u,.07,.92));
    else{
        // Mismo corazón del corte, con las dos entradas anatómicas visibles.
        const double latido=AstraCircuitoPuente::Contraccion(t);
        escena(5,.36);
        const double encuadre=S(u,.0,.31);
        if(encuadre>.42)AstraAccesoTorax::HombroIzquierdo(e);
        e.Capa=0;e.Rotulos.Reset();
        const V raiz=AstraAccesoTorax::MamariaOriginal(57.2);
        const auto dir=[&](double f){double r=0.;return AstraInjerto::RecorridoMamaria(latido,0.,f,r);};
        const V p=dir(1.),q=dir(.58);
        const Cam detalle{AstraInjerto::PuntoDA(t,6.27)+V(-.35,.17,.16),4.22,-134.,15.};
        const Cam todo{V(2.64,4.52,48.66),22.80,-72.,10.};
        vista=Via(detalle,todo,S(encuadre,.25,1.));
        vista.Giro=L(detalle.Giro,todo.Giro,S(encuadre,.0,.42));
        RutaT::Raiz(e,raiz,t,true);
        e.Rotulo(raiz,TEXT("Origen en la subclavia"),1,.39,Oro);
        e.Rotulo(q,TEXT("Mamaria izquierda"),-1,.34,Verde);
        e.Rotulo(p,TEXT("Unión con la coronaria"),1,-.24,Perla);
        const double f=S(u,.31,.84);
        Marcador(e,dir(f),V(.38,1.,.20),.65,t,Verde);
        for(int i=0;i<19;i++){
            const double z=Frac(.181*t+i/19.);
            e.Bola(dir(z)+V(.053,.147,.035),V(.071),Verde,FRotator::ZeroRotator,10);
        }
    }
    centro=vista.Centro;alto=vista.Alto;giro=vista.Giro;eleva=vista.Eleva;
}
}
