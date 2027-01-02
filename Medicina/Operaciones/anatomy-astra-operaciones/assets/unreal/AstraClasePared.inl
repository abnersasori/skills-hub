// Una sola referencia espacial por vista. En las cámaras invertidas el +X del atlas
// (izquierda de la persona) aparece a la izquierda de la pantalla al iniciar la vista.
namespace AtlasPared {
using Vec=FVector;
constexpr int Inicio[]={0,4,6,8,10,13,16,19,22};
constexpr const TCHAR* Grupos[]={TEXT("Orientación"),TEXT("Ramas"),TEXT("Imagen"),TEXT("Apertura"),
    TEXT("Hueso"),TEXT("Origen"),TEXT("Desvío"),TEXT("Unión")};
constexpr int Cantidad=UE_ARRAY_COUNT(Grupos);
static_assert(UE_ARRAY_COUNT(Inicio)==Cantidad+1);
constexpr uint32 Marfil=0xF4DFC7,Salmon=0xFF9973,Menta=0x77EDDB;
inline const TCHAR* Punto(int n){
    if(n==0||n==8||n==9||n==12)return TEXT("Por delante   /   Recreación");
    if(n>=10&&n<=11)return TEXT("Borde óseo   /   Modelo local");
    if(n>=18)return TEXT("Puente   /   Reconstrucción");
    if(n==7)return TEXT("Costillas   /   Modelo anatómico");
    return TEXT("Desde dentro   /   Atlas y reconstrucción");
}
inline double F(double t){return FMath::SmoothStep(.04,.96,t);}
inline double Entre(double a,double b,double t){return a+(b-a)*t;}
constexpr double HastaBorde=.689439254766262; // Apertura 0,86 al pasar a la lupa
inline double Abrir(const OP& o){
    if(!o.ClasePared)return o.Es(TEXT("separador"))?FMath::SmoothStep(.07,.88,o.U):0.;
    if(o.Frase<9||o.Frase>=13)return 0.;
    if(o.Frase==9)return FMath::SmoothStep(.07,.88,HastaBorde*o.U);
    return o.Frase==12?Entre(.86,1.,FMath::SmoothStep(.0,.81,o.U)):.86;
}
inline void Interna(FAstraDibujo& e,int n,double u,double reloj,MarcoPiel::Lente& cam){
    using namespace AstraParedVascular;
    const double k=F(u);
    Posterior(e,0.,reloj,false);
    const auto central=SobrePared(1,.02,46.418);
    const auto sitio=Arteria(1,46.43);
    const auto telon=Vec(.0,central.Y,46.36);
    if(n<=3){
        const double s=n==1?-.335*(1.-k):n==2?k*.71:.71+.29*k;
        cam={telon-Vec(.0,.0,1.16*(1.-s)),Entre(17.76,12.9,s),Entre(88.,93.,s),Entre(-2.,4.,s)};
        e.Rotulo(SobrePared(1,.18,48.67),TEXT("Esternón"),1,.79,Marfil);
        if(n==1){
            e.Rotulo(SobrePared(1,4.9,44.32),TEXT("Pared izquierda"),-1,-.66,Menta);
            e.Rotulo(SobrePared(-1,4.97,44.32),TEXT("Pared derecha"),1,-.63,Menta);
        }else{
            for(int lado:{-1,1})
                e.Rotulo(Arteria(lado,lado>0?47.87:46.57)-Vec(0.,.13,0.),lado>0?TEXT("Torácica interna izq."):TEXT("Torácica interna der."),-lado,lado>0?.48:.1,lado>0?Salmon:Marfil);
            e.Rotulo(SobrePared(1,4.02,44.31),TEXT("Tejido de sostén"),-1,-.59,Menta);
        }
    }else if(n<=6){
        const double llega=n==4?k*.887:n==5?.887+.113*k:1.;
        const double detalle=n==6?FMath::SmoothStep(.0,.621,u):0.;
        const Vec nudo=Rama(1,44.24,1.,.967);
        const auto punto=FMath::Lerp(sitio+Vec(-.29,.02,.0),nudo+Vec(.268,.018,.03),detalle);
        cam={FMath::Lerp(telon,punto,llega),
             Entre(12.90,4.95-2.13*detalle,llega),93.+llega*7.92-11.83*detalle,4.+llega*6.3-7.8*detalle};
        if(n==6&&detalle>.34){
            e.Rotulo(Arteria(1,44.79)-Vec(0.,.135,0.),TEXT("Torácica interna"),1,.58,Salmon);
            e.Rotulo(nudo,TEXT("Tronco común"),1,-.43,Menta);
            e.Rotulo(Rama(1,44.24,1.,1.51),TEXT("Rama lateral"),-1,-.41,Marfil);
            return;
        }
        e.Rotulo(Arteria(1,47.11)-Vec(0.,.13,0.),TEXT("Arteria"),-1,.67,Salmon);
        if(detalle<.5)e.Rotulo(Rama(1,46.06,-1.,.74),TEXT("Hacia el esternón"),1,-.42,Menta);
        e.Rotulo(Rama(1,46.68,1.,.95),TEXT("Rama lateral"),-1,.05,Marfil);
        if(n>=5)e.Rotulo(SobrePared(1,sitio.X+.61,45.76),TEXT("Fascia"),-1,-.76,Marfil);
    }else{
        cam={Vec(5.67,5.6,46.92),12.6,74.-10.*k,6.2};
        e.Rotulo(SobrePared(1,3.13,47.22),TEXT("Región paraesternal"),1,.52,Marfil);
        e.Rotulo(Rama(1,46.68,1.,1.33),TEXT("Rama de la pared"),1,-.53,Menta);
    }
}
}
bool OP::CargarPared(TArray<FAstraTexto>& caps){
    const auto v=AstraDatos::Leer(TEXT("operacion/pared.json"));
    if(!v||!AstraParedVascular::Disponible())return false;
    FAstraTexto c;c.Id=TEXT("by_pared");c.Grupo=TEXT("Operación");c.Seccion=TEXT("bypass");
    c.Titulo=v->GetStringField(TEXT("titulo"));c.Duracion=v->GetNumberField(TEXT("duracion"));
    c.Bajada=TEXT("La pared torácica desde ambos lados. Arterias torácicas internas, ramas, esternón e injerto.");
    const auto& reloj=v->GetArrayField(TEXT("inicio"));const auto& planos=v->GetArrayField(TEXT("planos"));
    if(planos.Num()!=AtlasPared::Inicio[AtlasPared::Cantidad]||reloj.Num()!=planos.Num()||
       !FMath::IsFinite(c.Duracion)||c.Duracion<1.)return false;
    TArray<LeccionPiel> lecciones;
    for(int i=0;i<planos.Num();i++){
        const auto& r=planos[i]->AsObject();const double seg=reloj[i]->AsNumber();
        if(!r||!FMath::IsFinite(seg)||seg>=c.Duracion||(!i&&seg!=0.)||(i&&seg<=c.Inicio.Last()))return false;
        auto& f=lecciones.AddDefaulted_GetRef();
        f.Grupo=int(r->GetNumberField(TEXT("grupo")));f.Local=int(r->GetNumberField(TEXT("local")));
        if(f.Grupo<0||f.Grupo>=AtlasPared::Cantidad||i<AtlasPared::Inicio[f.Grupo]||i>=AtlasPared::Inicio[f.Grupo+1])return false;
        f.Titulo=r->GetStringField(TEXT("titulo"));f.Clave=r->GetStringField(TEXT("pista"));
        f.Detalle=r->GetStringField(TEXT("lectura"));f.Limite=r->GetStringField(TEXT("limite"));
        f.Enlace=r->GetStringField(TEXT("url"));f.Fuente=r->GetStringField(TEXT("fuente"));
        f.Pregunta=r->GetStringField(TEXT("pregunta"));
        f.Destino=r->GetStringField(TEXT("destino"));const FString voz=r->GetStringField(TEXT("voz"));
        if(!f.Enlace.StartsWith(TEXT("https://"))||voz.IsEmpty()||f.Local<0)return false;
        if(f.Destino==TEXT("piel")?!FichasPiel.IsValidIndex(f.Local):!PorID.Contains(f.Destino))return false;
        c.Frases.Add(voz);c.Inicio.Add(seg);
    }
    FichasPared=MoveTemp(lecciones);caps.Add(MoveTemp(c));return true;
}
bool OP::PanelPared()const{
    if(ClasePared)return true;
    if(!Pasos.IsValidIndex(Actual)||ClasePiel||ClaseQ||ClaseT||ClaseEco||Demostracion||
       Enlace>=0||!AstraParedVascular::Disponible())return false;
    return Es(TEXT("esternon"))||Es(TEXT("separador"))||Es(TEXT("mamaria"))||Es(TEXT("conducto"));
}
int OP::FotoPared()const{
    if(ClasePared){
        switch(Frase){
            case 1:case 2:case 3:case 13:case 17:return 1;
            case 4:case 5:case 14:return 2;
            case 6:case 15:return 5;
            case 7:return 6;
            default:return 0;
        }
    }
    return Es(TEXT("mamaria"))?(Frase==3?2:Frase==4?5:1):0;
}
bool OP::IniciarPared(A& a,int n){
    const int32* ix=a.Indice.Find(TEXT("by_pared"));
    if(!ix||!FichasPared.IsValidIndex(n))return false;
    const double tiempo=a.Capitulos[*ix].Inicio[n];
    const bool misma=Activa(a)&&ClasePared;
    const Registro antes=misma?VueltaPiel:(Activa(a)&&PanelPared()?Guardar(a):Registro{});
    Busca.Cancelar();Visitando=false;a.Salir=false;Panel.Reset();PruebaPiel=false;
    if(FAstraCaminos::Activo(a))a.Caminos.Reset();
    if(misma){a.Pausa=false;a.MoverTiempo(tiempo);}else a.Ver(*ix,tiempo);
    VueltaPiel=antes;Pieza=-1;Foco=0.;Estado.Reset();
    a.Zoom=Acercar=1.;a.Giro=a.Elevacion=0.;
    ActualizarPiel(a,0.);return true;
}
void OP::GeometriaPared(FAstraDibujo& e,FVector& centro,double& alto,double& giro,double& eleva){
    const int n=Frase;
    if(n==0||n==8||n==9){
        AstraAccesoTorax::Construir(e,n==9?2:6,n==0?.032*U:n==8?.032+.968*U:AtlasPared::HastaBorde*U,Reloj,centro,alto,giro,eleva);
        if(n==0)alto*=1.04-.04*AtlasPared::F(U);
    }else if(n<=7){
        MarcoPiel::Lente lente;
        AtlasPared::Interna(e,n,U,Reloj,lente);
        centro=lente.Centro;alto=lente.Alto;giro=lente.Giro;eleva=lente.Eleva;
    }else if(n<=12){
        auto ens=AstraBarrera::Escena(n==10?21:23,U);
        ens.T=n==10?.5*U:n==11?.5+.5*U:1.;
        const auto fuga=AstraBarrera::Resolver(ens);
        AstraAccesoTorax::PielTorax(e,n-8,U,Reloj,fuga.Escape,AstraBarrera::Visible(ens,fuga),centro,alto,giro,eleva);
    }else{
        // En el atlas y el paso de cirugía se reutiliza la MISMA curva y el mismo instrumento.
        static constexpr double fases[]={6.,7.,8.,11.,12.,13.,14.,16.,18.,19.};
        double v=AtlasPared::Entre(fases[n-13],fases[n-12],FMath::Min(.999999,U));
        // El hilo ya está en pantalla al pronunciar su nombre. Los puntos
        // continúan hasta cerrar el borde y después se abre la vista interna.
        if(n==19)v+=1.482*FMath::SmoothStep(.693,1.,U);
        if(n==20)v=U<.48?AtlasPared::Entre(17.482,18.,U/.48):AtlasPared::Entre(18.,18.645,(U-.48)/.52);
        if(n==21)v=18.645+1.99*FMath::SmoothStep(.0,.996,U);
        AstraQuirofano::Trayecto(e,int(v),v-int(v),Reloj,centro,alto,giro,eleva);
    }
}

