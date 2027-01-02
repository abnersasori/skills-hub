// Segundo encuadre en el mismo componente de malla y en el mismo fotograma.
// Los vértices se proyectan primero desde la cámara de referencia. Se vuelve a
// proyectar ese rectángulo al espacio de la cámara principal conservando su Z.
// No se guarda un vídeo auxiliar, no se leen píxeles ni se abren más ventanas.
namespace MarcoPiel {
struct Recuadro {
    const double X,Y,W,H;
    Recuadro(double a,double b,double w,double h):X(a),Y(b),W(w),H(h){}
    explicit Recuadro(const FAstraOperacion& o):
        X(o.PW+27.),Y(o.PY-.5*o.PH+60.),W(o.An-o.PW-54.),H(o.PH*.518){}
};
struct Proyeccion {
    V O,F,D,A;
    double centroX,centroY,focal,distancia;
    V Sitio(double x,double y,double h)const{
        return O+(F+D*((x-centroX)/focal)+A*((centroY-y)/focal))*(distancia*h);
    }
};
inline void Insertar(FAstraPiel& principal,const FAstraPiel& panel3D,const Lente& cam,const Recuadro& caja,const Proyeccion& p){
    if(panel3D.V.IsEmpty()||cam.Alto<1.e-8)return;
    const int32 base=principal.V.Num();
    const double x=caja.X-2.,y=caja.Y-2.,w=caja.W+4.,h=caja.H+4.;
    const FColor fondo=AstraColor(0x101920).ToFColor(false);
    principal.Vertice(p.Sitio(x,y,.42),-p.F,fondo);
    principal.Vertice(p.Sitio(x+w,y,.42),-p.F,fondo);
    principal.Vertice(p.Sitio(x+w,y+h,.42),-p.F,fondo);
    principal.Vertice(p.Sitio(x,y+h,.42),-p.F,fondo);
    for(int i=0;i<2;i++){
        principal.Cara(base,base+1+i,base+2+i);principal.Cara(base,base+2+i,base+1+i);
    }
    const FRotator rot(-cam.Eleva,cam.Giro,0.);
    const FRotationMatrix marco(rot);
    const V a=marco.GetScaledAxis(EAxis::Z),r=marco.GetScaledAxis(EAxis::Y),f=rot.Vector();
    const double u=h/cam.Alto;
    principal.V.Reserve(principal.V.Num()+panel3D.V.Num());
    principal.N.Reserve(principal.N.Num()+panel3D.V.Num());
    principal.C.Reserve(principal.C.Num()+panel3D.V.Num());
    principal.I.Reserve(principal.I.Num()+panel3D.I.Num());
    const int32 b=principal.V.Num();
    // El borde está dos unidades bajo la máscara del panel. La distancia
    // queda acotada aun cuando el estudiante acerca o gira el modelo grande.
    for(int j=0;j<panel3D.V.Num();++j){
        const V q=panel3D.V[j]-cam.Centro;
        const double den=(q|f)/cam.Alto;
        const double k=u/FMath::Max(.55,1.+.27*den);
        const double px=x+FMath::Clamp(w*.5+(q|r)*k,0.,w);
        const double py=y+FMath::Clamp(h*.5-(q|a)*k,0.,h);
        const double d=.307+.118*den/(1.+FMath::Abs(den));
        const V n=panel3D.N[j];
        const V normal=p.F*(n|f)+p.D*(n|r)+p.A*(n|a);
        principal.Vertice(p.Sitio(px,py,d),normal,panel3D.C[j]);
    }
    for(int j:panel3D.I)principal.I.Add(b+j);
}
inline Momento Detalle(double p){
    // Solo el paso corto de la operación usa este reloj. Antes de cruzar el
    // punto central el asa permanece intacta. Tras cruzarlo se ve el cambio.
    const double golpe=TiempoAsa(p);
    Momento m(12,0.);
    if(p<FaseHoja(0.)){m.N=11;m.U=Suave(.095,FaseHoja(0.),p);}
    else if(golpe<.25){m.N=12;m.U=golpe*4.;}
    else if(golpe<.50){m.N=13;m.U=(golpe-.25)*4.;}
    else{m.N=14;m.U=FMath::Min(1.,(golpe-.5)*1.58+.21*Suave(FaseHoja(1.),.386,p));}
    m.T=golpe;
    m.P=p;
    return m;
}
} // MarcoPiel
#include "AstraRecipiente.inl"
bool OP::EsPasoBorde()const{
    return !FichasBorde.IsEmpty()&&TienePiel()&&Es(TEXT("incision"));
}
bool OP::DobleBorde()const{
    if(ClaseBorde&&!PruebaPiel)return Frase!=7&&Frase!=8;
    return EsPasoBorde();
}
void OP::InsertarBorde(FAstraDibujo& e,FVector ojo,FVector frente,FVector der,FVector arriba,double focal,double distancia){
    using namespace MarcoPiel;
    if(!DobleBorde())return;
    const Momento m=ClaseBorde?Momento(Frase,U):Detalle(U);
    FAstraDibujo aux;aux.Inicia();
    Lente cam;
    if(!ClaseBorde||m.Red()||m.Laboratorio())Lupa(aux,m,Reloj,cam,true);
    else Campo(aux,m,Reloj,cam,true,m.N<4||m.N==24);
    const Recuadro r(*this);
    const Proyeccion proy{ ojo,frente,der,arriba,.5*An,.5*Al,focal,distancia };
    if(ClaseBorde&&m.Ensayo()){
        const double w=r.W*Aspiracion::FraccionCaja;
        Insertar(e.Piel[0],aux.Piel[0],cam,Recuadro(r.X+w+2.,r.Y,r.W-w-2.,r.H),proy);
        FAstraDibujo equipo;equipo.Inicia();Lente foco;
        Aspiracion::Aparato(equipo,m,foco);
        Insertar(e.Piel[0],equipo.Piel[0],foco,Recuadro(r.X,r.Y,w-2.,r.H),proy);
    }else Insertar(e.Piel[0],aux.Piel[0],cam,r,proy);
}
void OP::MostrarBorde(P& p){
    using namespace TintaPuente;
    using namespace MarcoPiel;
    const Recuadro r(*this);const bool cine=Cine(p);
    const double y=PY-PH*.5,x=r.X,t=r.Y+r.H,w=r.W;
    const double fondo=y+PH;
    p.Caja(PW,y,An-PW,r.Y-y,panel);
    p.Caja(PW,r.Y,27.,r.H,panel);p.Caja(r.X+w,r.Y,27.,r.H,panel);
    p.Caja(PW,t,An-PW,fondo-t,panel);
    p.Caja(PW,y,1.,PH,surco);
    const Momento m=ClaseBorde?Momento(Frase,U):Detalle(U);
    const bool mapa=ClaseBorde&&m.N<4;
    const bool osamenta=mapa||(ClaseBorde&&m.N==24);
    const bool doble=ClaseBorde&&!mapa&&m.N>=11&&m.N<=14;
    const FString cabeza=!ClaseBorde?TEXT("BAJO LA PUNTA   /   PIEL EN CORTE"):
        osamenta?TEXT("BAJO LA PIEL   /   ESTERNÓN"):m.Laboratorio()?TEXT("PIEL   /   PERFIL DE REFERENCIA"):
        m.Red()?TEXT("DERMIS   /   RAMA LESIONADA"):m.N==9?TEXT("TÓRAX   /   REGIÓN DE REFERENCIA"):
        m.Ensayo()?TEXT("ASPIRACIÓN   /   HERIDA"):TEXT("TÓRAX   /   PUNTO DE ORIGEN");
    const FString modo=!ClaseBorde?(FMath::Abs(U-Centro)<.055?TEXT("CÁMARA LENTA"):TEXT("MODELO LOCAL")):m.N==17?(m.U<.56?TEXT("REBOBINANDO"):TEXT("MISMO INICIO")):doble?TEXT("CÁMARA LENTA"):
        m.Ensayo()?(m.B?TEXT("ESCENA  B"):TEXT("ESCENA  A")):m.N==5&&U<.40?TEXT("REBOBINANDO"):TEXT("MODELO 3D");
    Franja(p,x,y+17.,w,cabeza,modo,m.N==17?ambar:agua);
    p.Caja(x,t-1.,w,1.5,surco);
    const double base=t+17.,libre=fondo-base-15.;
    if(!ClaseBorde){
        const TCHAR* titulo=nullptr;const TCHAR* pista=nullptr;
        if(U<.14){
            titulo=TEXT("La piel está intacta");
            pista=TEXT("Arriba está la epidermis. Debajo está la dermis, con pequeños vasos. El hueso sigue cubierto.");
        }else if(AstraInstantePiel::Punto(U)<.0001&&U<.315){
            titulo=TEXT("Mirá la marca en el pecho");
            pista=TEXT("A la derecha se amplía el punto por donde va a pasar la hoja. El capilar se curva bajo la superficie.");
        }else if(U<.316){
            titulo=TEXT("Se abre un vaso de la dermis");
            pista=TEXT("La gota en el pecho y la sangre entre los bordes representan el mismo punto de la herida.");
        }else if(U<.559){
            titulo=TEXT("Dos bordes, una misma incisión");
            pista=TEXT("La marca sigue el borde al separarse la piel. En profundidad se distingue el tejido graso y después el esternón.");
        }else if(U<.781){
            titulo=TEXT("¿De dónde sale la sangre?");
            pista=TEXT("La epidermis no tiene vasos. En la dermis, la rotura de una rama deja salir sangre. La ampliación muestra el mecanismo.");
        }else{
            titulo=TEXT("El esternón sigue entero");
            pista=TEXT("Se abrió la piel. El hueso es otra estructura, más profunda, con su propio aporte de sangre.");
        }
        p.Txt(x,base,titulo,21.,papel,true,w);
        p.Parrafo(x,base+41.,w,pista,16.4,gris,4);
        if(!cine)p.Boton(x,fondo-69.,w,48.,TEXT("Seguir la incisión hasta el capilar     B"),TEXT("op.borde"),true,14.);
        else Ficha(p,x,fondo-99.,w,80.,TEXT("DOS ESCALAS"),TEXT("El círculo marca la región ampliada. La sección es una reconstrucción anatómica."),agua,14.);
        return;
    }
    const auto& ficha=FichasBorde[Frase];
    p.Txt(x,base,ficha.Clave,20.6,papel,true,w);
    p.Parrafo(x,base+39.,w,m.N==15?FString(TEXT("El líquido va por el tubo al recipiente. El aire sale hacia el vacío. El vaso puede seguir sangrando.")):ficha.Detalle,16.2,gris,3);
    const double b=base+libre-89.;
    if(m.Ensayo()){
        const auto ens=m.Muestra();
        const double eq=w*Aspiracion::FraccionCaja;
        p.Caja(x+eq-2.,r.Y,4.,r.H,surco);
        p.Txt(x+9.,r.Y+6.,TEXT("Aire"),12.4,agua,true,.42*eq);
        p.Txt(x+.54*eq,r.Y+6.,TEXT("Líquido"),12.4,ambar,true,.45*eq);
        p.Txt(x+11.,t-29.,TEXT("Recolector en corte"),12.1,papel,true,eq-15.);
        const auto s=AstraBarrera::Resolver(ens);
        auto nivel=[&](int j,const TCHAR* nombre,double v,uint32 col){
            const double largo=w-256.,fila=b+26.*j;
            p.Txt(x,fila,nombre,13.5,papel,true,236.);
            p.Caja(x+239.,fila+6.,largo,8.,surco);
            p.Caja(x+239.,fila+6.,largo*Recorta(v),8.,col);
        };
        nivel(0,TEXT("Salida desde el vaso"),s.Escape,sangre);
        nivel(1,TEXT("Sangre en la herida"),AstraBarrera::Visible(ens,s),ambar);
        p.Txt(x,b+57.,TEXT("Niveles relativos    ·    Sin unidades clínicas"),12.1,tenue,false,w);
    }else if(m.N==9){
        Dato(p,x,b,w*.42,TEXT("EPIDERMIS"),TEXT("0,1039 mm"),ambar,18.6);
        Dato(p,x+.42*w,b,.58*w,TEXT("DERMIS"),TEXT("1,9559 mm"),sangre,18.6);
        p.Txt(x,b+59.,TEXT("Wang y cols.  ·  Tabla 3  ·  Ecografía de tórax a 50 MHz"),12.2,gris,false,w);
    }else{
        const FString aviso=osamenta?TEXT("El esqueleto se ve por transparencia virtual. La piel lo cubre."):
            m.Laboratorio()?TEXT("Esquema de preparación. La muestra publicada es independiente del modelo."):
            m.Red()?TEXT("La red se forma en una brecha de la pared. El paso de sangre puede continuar dentro del vaso."):
            (m.N>=11&&m.N<=14)?TEXT("La punta y el vaso comparten el instante del paso por el círculo. El detalle es una simulación."):
            TEXT("El círculo está unido al borde de piel. La raya dorada indica el plano que se amplía.");
        Ficha(p,x,b,w,84.,osamenta?TEXT("ORIENTACIÓN"):m.N==6?TEXT("LABORATORIO"):TEXT("CÓMO LEER LAS VISTAS"),aviso,agua,13.7);
    }
}

