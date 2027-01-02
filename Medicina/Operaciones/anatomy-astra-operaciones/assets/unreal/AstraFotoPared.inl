// La lámina original se conserva completa. Marcas sobre el panel, nunca sobre el archivo.
namespace AtlasPared {
struct Marco{
    const double X,Y,W,H;
    explicit Marco(const OP& o):X(o.PW+24.),Y(o.PY-.5*o.PH+53.),
        W(o.An-o.PW-48.),H(FMath::Min(o.PH-235.,o.PH*.606)){}
};
inline bool Injerto(const OP& o){
    return o.ClasePared?o.Frase>=16:o.Es(TEXT("conducto"));
}
inline bool Divide(const OP& o){
    return o.ClasePared?o.Frase==8:o.Es(TEXT("esternon"));
}
inline void Segunda(const OP& o,FAstraDibujo& e,MarcoPiel::Lente& cam){
    using namespace AstraParedVascular;
    const double b=Abrir(o);
    const bool unionVaso=Injerto(o);
    const bool detalle=o.ClasePared&&o.Frase>=10&&o.Frase<=11;
    if(o.ClasePared&&o.Frase==21){
        // El reloj y la contracción coinciden con la unión en primer plano.
        e.Id=TEXT("by_pared");
        AstraQuirofano::Trayecto(e,22,.322+.66*o.U,o.Reloj,cam.Centro,cam.Alto,cam.Giro,cam.Eleva);
        cam.Alto*=1.056;
        return;
    }
    Posterior(e,b,o.Reloj,false);
    const Vec centro(1.2*b,7.8,46.62);
    cam={centro,unionVaso?22.83:20.22+1.18*b,90.,-3.};
    if(unionVaso)cam.Centro.Z=48.22;
    if(!o.MarcasPared)return;
    if(!unionVaso){
        const double u=o.ClasePared?.032+.968*o.U:o.U;
        const double corte=Divide(o)?FMath::SmoothStep(.321,.569,u):b>0.?1.:0.;
        for(int i=0;i<24;i++){
            const int lado=i%2==0?-1:1;
            if(b<.002&&lado<0)continue;
            const double x=b<.002?0.:.061;
            const double z=53.92-.653*i;
            TArray<Vec> puntos;
            for(int j=0;j<=8;j++)puntos.Add(SobrePared(lado,x,z-.059*j,b,.075));
            e.Tubo(puntos,.04,corte>(i+.4)/24.?0xFFA367:0xFFE1AA,6);
        }
    }
    // Cada anillo se calcula alrededor de su ancla en el campo 3D. Al abrir,
    // el desplazamiento del borde se transmite al corredor y al anillo.
    auto anillo=[&](Vec p,double r,uint32 color){
        TArray<Vec> curva;
        for(int j=0;j<=44;j++){
            const double a=j*.14279966607;
            curva.Add(p+Vec(r*FMath::Cos(a),-.40,r*FMath::Sin(a)));
        }
        e.Tubo(curva,.054,color,7);
    };
    if(detalle)anillo(SobrePared(1,.063,46.25,b),1.07,Menta);
    else if(unionVaso){
        const double z=o.ClasePared?(o.Frase==16?40.62:55.70):o.Frase<2?55.69:40.62;
        anillo(Arteria(1,z),1.07,Menta);
    }else{
        for(int lado:{1,-1})anillo(EnApertura(lado,Arteria(lado,46.66),b),.79,Menta);
    }
}
inline const TCHAR* Guiar(const OP& o){
    const int n=o.Frase;
    if(o.ClasePared)return TEXT("");
    if(o.Es(TEXT("esternon"))){
        if(n<=1)return TEXT("La raya marca el centro del hueso. Cada anillo rodea una arteria que recorre la cara profunda de la pared.");
        if(n==2||n==3)return TEXT("La sierra se muestra aparte. Seguí la línea del modelo. Las dos arterias principales quedan a los lados.");
        return TEXT("La vista de la derecha despeja el corazón para mostrar la pared. El propio hueso y las ramas pequeñas también pueden sangrar.");
    }
    if(o.Es(TEXT("separador"))){
        if(n<=1)return TEXT("Las palas del separador actúan sobre el esternón. Los anillos siguen las arterias que continúan junto a la pared.");
        if(n<=3)return TEXT("Seguí el mismo borde desde las dos caras. En la vista interior, la izquierda del paciente queda a tu izquierda.");
        return TEXT("El pericardio envuelve el corazón. La arteria que se usará como puente se encuentra en la pared, cerca del esternón.");
    }
    if(o.Es(TEXT("mamaria"))){
        if(n<=1)return TEXT("Buscá primero la franja central y después los dos vasos rosados. La pieza se fotografió desde su cara interna.");
        if(n==2)return TEXT("El nacimiento se ve en el modelo. La disección solo muestra un tramo de las arterias que descienden junto al esternón.");
        if(n==3)return TEXT("Las flechas del estudio señalan troncos pequeños que se ramifican. El número y el trayecto de estas ramas pueden variar.");
        if(n==4)return TEXT("La flecha muestra una ramificación en la pieza. Los cierres y el instrumento se ven solamente en la recreación.");
        return TEXT("El puente se forma con una de las arterias de la pared. Se conserva su entrada superior de sangre. La foto muestra la anatomía previa.");
    }
    return n<=1?TEXT("El anillo rodea en el atlas el origen que permanece unido a la subclavia. Los dos paneles miran el tórax desde lados opuestos."):
        TEXT("En el recuadro, el anillo muestra la zona de donde viene el extremo móvil. El modelo grande muestra cómo cambia de recorrido.");
}
}
void OP::InsertarPared(FAstraDibujo& e,FVector ojo,FVector frente,FVector der,FVector arriba,double focal,double distancia){
    using namespace MarcoPiel;
    FAstraDibujo aux;aux.Inicia();Lente cam;
    AtlasPared::Segunda(*this,aux,cam);
    const AtlasPared::Marco r(*this);
    const Proyeccion proy{ ojo,frente,der,arriba,.5*An,.5*Al,focal,distancia };
    const int antes=e.Piel[0].V.Num();
    Insertar(e.Piel[0],aux.Piel[0],cam,Recuadro(r.X,r.Y,r.W,r.H),proy);
    // Al reproyectar las normales se conservan los milímetros y el campo de
    // fibras del modelo de origen. El fondo del recuadro tiene cuatro vértices.
    auto& principal=e.Piel[0];
    const auto& trozo=aux.Piel[0];
    const int inicio=antes+4;
    if(principal.V.Num()==inicio+trozo.V.Num()&&inicio>=principal.MapaLocal.Num()){
        principal.MapaLocal.Reserve(principal.V.Num());
        const int k=principal.MapaLocal.Num();
        if(inicio>k)principal.MapaLocal.Append(principal.V.GetData()+k,inicio-k);
        principal.MapaLocal.Append(trozo.MapaLocal);
        const int m=trozo.MapaLocal.Num();
        if(m<trozo.V.Num())principal.MapaLocal.Append(trozo.V.GetData()+m,trozo.V.Num()-m);
    }
}
void OP::MostrarPared(P& p){
    using namespace TintaPuente;
    const AtlasPared::Marco r(*this);
    const bool cine=Cine(p);
    const int foto=FotoPared();
    const double y=PY-.5*PH,x=r.X,w=r.W,t=r.Y+r.H,b=y+PH;
    const double pie=b-(cine||ClasePared||FichasPared.IsEmpty()?6.:56.);
    const double espacio=pie-t;
    const double l=FMath::Clamp(espacio*.076,12.8,15.8);
    const bool injerto=AtlasPared::Injerto(*this);
    if(foto)p.Caja(PW,y,An-PW,PH,panel);
    else{
        p.Caja(PW,y,An-PW,r.Y-y,panel);
        p.Caja(PW,r.Y,24.,r.H,panel);p.Caja(r.X+w,r.Y,24.,r.H,panel);
        p.Caja(PW,t,An-PW,b-t,panel);
    }
    p.Caja(PW,y,1.,PH,surco);
    const FString titulo=foto==6?TEXT("TÓRAX   /   TC SEGMENTADA"):foto?TEXT("DISECCIÓN   /   PARED ANTERIOR"):
        ClasePared&&Frase==21?TEXT("DEL ORIGEN AL CORAZÓN"):injerto?TEXT("ANTES DEL PUENTE"):TEXT("CARA INTERNA   /   VISTA 3D");
    Franja(p,x,y+17.,w,titulo,foto?TEXT("FIG. ")+FString::FromInt(foto):injerto?FString(TEXT("ATLAS")):FString(TEXT("MISMO INSTANTE")));
    if(foto){
        const auto rect=Cuadro(p,FString::Printf(TEXT("Pared43_Fig%d.png"),foto),x,r.Y,w,r.H);
        const double a=rect.Right-rect.Left,h=rect.Bottom-rect.Top;
        auto marca=[&](double px,double py,double radio,uint32 color){
            if(!MarcasPared)return;
            const double cx=rect.Left+px*a,cy=rect.Top+py*h,rr=FMath::Max(7.,a*radio);
            Aro(p,cx,cy,rr,0x0A151D,4.7,.86f);Aro(p,cx,cy,rr,color,2.1);
        };
        if(foto==1){
            const bool est=ClasePared?Frase==2:Frase<=1;
            if(est)marca(.492,.419,.050,0xFFDA96);
            if(!est||U>.51){
                marca(.389,.390,.030,agua);marca(.595,.363,.030,agua);
            }
        }else if(foto==2){marca(.118,.56,.034,agua);marca(.785,.645,.032,agua);}
        else if(foto==5)marca(.653,.521,.052,agua);
        else if(foto==6)marca(.18,.44,.053,0xFFDF9E);
        p.Txt(x,t+10.,TEXT("Spindler y cols.   ·   2017   ·   CC BY 4.0   ·   Marcas de Astra"),12.3,agua,true,w);
    }else{
        const bool foco=ClasePared&&(Frase==10||Frase==11);
        p.Txt(x,t+10.,ClasePared&&Frase==21?TEXT("Recorrido completo   /   Injerto unido"):injerto?TEXT("Anillo   /   Localización previa en la pared"):foco?TEXT("Anillo   /   Borde de hueso ampliado"):TEXT("Anillos   /   Arterias torácicas internas"),12.5,agua,true,w);
    }
    const FString texto=ClasePared?FichasPared[Frase].Detalle:FString(AtlasPared::Guiar(*this));
    const FString clave=ClasePared?FichasPared[Frase].Clave:
        foto==2?TEXT("Las ramas del esternón"):foto==5?TEXT("Una rama en primer plano"):
        foto?TEXT("Dos arterias junto al hueso"):injerto?TEXT("El vaso antes de moverlo"):TEXT("El centro y los dos lados");
    p.Txt(x,t+39.,clave,espacio<204.?17.7:20.6,papel,true,w);
    p.Parrafo(x,t+77.,w,texto,l,gris,3);
    if(espacio>196.){
        const FString nota=foto==6?TEXT("Reconstrucción de un estudio anatómico. El color identifica segmentos."):
            ClasePared&&(Frase==13||Frase==14||Frase==17)?TEXT("En el modelo, la aorta se recorta para ver la pared. La disección es de otra persona."):
            foto?TEXT("Muestra fijada de otra persona. Compará la disposición de las partes."):
            ClasePared&&Frase==21?TEXT("Los puntos turquesa siguen el puente en las dos vistas."):
            injerto?TEXT("El modelo conserva el extremo que nace en la subclavia."):TEXT("Vista desde el interior. El corazón se oculta para ver la pared.");
        p.Caja(x,pie-50.,w,1.,surco);p.Parrafo(x,pie-42.,w,nota,12.6,tenue,2);
    }
    if(!cine&&!ClasePared&&!FichasPared.IsEmpty())
        p.Boton(x,b-53.,w,41.,TEXT("Recorrer la pared y el injerto    V"),TEXT("op.pared"),true,13.8);
}

