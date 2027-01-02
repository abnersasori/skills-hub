// Posiciones del mismo atlas en cm, sin reescalar los vasos entre escenas.
// La cuantización a 0,005 cm afecta la representación digital, no mide precisión clínica.
namespace AstraAccesoTorax { namespace Pared {
struct FGrupoAtlas {
    int32 Id=0,Clase=0;
    TArray<V> Vertices,Normales;
    TArray<FColor> Colores;
    TArray<uint16> Idx;
};
struct FAnatomiaRegional {
    TArray<FGrupoAtlas> Partes;
    bool Valida=false;
    FAnatomiaRegional(){
        TArray<uint8> bruto;
        if(!FFileHelper::LoadFileToArray(bruto,*AstraDatos::Ruta(TEXT("operacion/pared_toracica.bin")))||
           bruto.Num()!=574734||FMemory::Memcmp(bruto.GetData(),"ASPAR001",8))return;
        FMemoryReader ar(bruto,true);ar.Seek(8);
        int32 grupos=0;ar<<grupos;
        if(grupos!=47)return;
        Partes.Reserve(grupos);
        for(int32 k=0;k<grupos;++k){
            uint16 id=0,tipo=0;int32 nv=0,nt=0;
            ar<<id<<tipo<<nv<<nt;
            if(ar.IsError()||tipo>8||nv<3||nv>30000||nt<1||nt>40000||
                ar.Tell()+nv*12+nt*6>ar.TotalSize())return;
            FGrupoAtlas& gr=Partes.AddDefaulted_GetRef();
            gr.Id=id;gr.Clase=tipo;
            gr.Vertices.Reserve(nv);gr.Normales.Reserve(nv);gr.Colores.Reserve(nv);
            for(int32 i=0;i<nv;++i){
                int16 px=0,py=0,pz=0,nx=0,ny=0,nz=0;
                ar<<px<<py<<pz<<nx<<ny<<nz;
                const V punto(double(px)*.005,double(py)*.005,double(pz)*.005);
                const V normal=V(nx,ny,nz).GetSafeNormal();
                if(normal.IsNearlyZero())return;
                gr.Vertices.Add(punto);gr.Normales.Add(normal);
                const double moteado=.021*FMath::Sin(41.*punto.X+3.*punto.Y)+.018*FMath::Sin(26.*punto.Z-12.*punto.Y);
                const double estria=FMath::Sin(16.9*punto.X-9.1*punto.Z+2.2*FMath::Cos(6.*punto.Y));
                const double fibra=.06*estria+.029*FMath::Cos(39.*punto.X+12.*punto.Y-20.*punto.Z);
                const uint32 tono=tipo==0?0xE2C8A6:tipo==1?0xB7B8A7:tipo==2?0xDAB993:
                                  tipo==3?0x9D4C43:tipo==4?0x904338:tipo==7?0xBD4A40:0xCD5443;
                const double m=tipo==3||tipo==4?.95+fibra:.995+.012*estria;
                if(tipo==2&&ny==-32760&&nx==0&&nz==0){
                    // Superficie del corte ilustrativo, independiente de la cortical del atlas.
                    const double trama=.087*FMath::Sin(61.*punto.X+88.*punto.Z)+.082*FMath::Cos(159.*punto.X-37.*punto.Z);
                    gr.Colores.Add(Luz(C(0xC7A17A),.86+trama+moteado));
                }else gr.Colores.Add(Luz(C(tono),m+moteado));
            }
            gr.Idx.SetNumUninitialized(nt*3);
            ar.Serialize(gr.Idx.GetData(),nt*6);
            for(auto j:gr.Idx)if(j>=nv)return;
        }
        Valida=!ar.IsError()&&ar.Tell()==ar.TotalSize();
    }
    static void Agregar(M& g,const FGrupoAtlas& gr,const FEstado* estado){
        const int32 inicio=g.V.Num();
        const bool desplaza=estado&&estado->Brecha>.001&&gr.Clase<=4;
        if(!desplaza)g.V.Append(gr.Vertices);
        else for(const V& p:gr.Vertices){
            // El extremo acromial se mantiene. El esternal acompaña al manubrio.
            const int lado=p.X>0.?1:-1;
            double dx=estado->Hueco(lado,p.Z)*(1.-S(2.8,15.7,FMath::Abs(p.X)));
            if(gr.Clase==0||gr.Clase==3)dx=estado->Hueco(lado,53.)*(1.-S(1.6,9.1,FMath::Abs(p.X)));
            g.V.Add(p+V(lado*dx,0.,0.));
        }
        g.N.Append(gr.Normales);g.C.Append(gr.Colores);
        for(int32 i=0;i<gr.Idx.Num();i+=3)g.Cara(inicio+gr.Idx[i],inicio+gr.Idx[i+1],inicio+gr.Idx[i+2]);
    }
    bool Intercostal(double x,double z,double& profundidad)const{
        if(!Valida||x<1.6)return false;
        // Intersección de la semirrecta anterior con el intercostal interno izquierdo.
        // Conservar una posición en el espesor cuando hay dos caras.
        double fondo=1.e6,techo=-1.e6;
        for(const auto& gr:Partes)if(gr.Id==145){
            for(int32 i=0;i<gr.Idx.Num();i+=3){
                const V& a=gr.Vertices[gr.Idx[i]];
                const V& b=gr.Vertices[gr.Idx[i+1]];
                const V& c=gr.Vertices[gr.Idx[i+2]];
                if(x<FMath::Min3(a.X,b.X,c.X)||x>FMath::Max3(a.X,b.X,c.X)||
                   z<FMath::Min3(a.Z,b.Z,c.Z)||z>FMath::Max3(a.Z,b.Z,c.Z))continue;
                const double det=(b.X-a.X)*(c.Z-a.Z)-(c.X-a.X)*(b.Z-a.Z);
                if(FMath::Abs(det)<1.e-8)continue;
                const double u=((x-a.X)*(c.Z-a.Z)-(c.X-a.X)*(z-a.Z))/det;
                const double v=((b.X-a.X)*(z-a.Z)-(x-a.X)*(b.Z-a.Z))/det;
                if(u<0.||v<0.||u+v>1.)continue;
                const double y=a.Y+(b.Y-a.Y)*u+(c.Y-a.Y)*v;
                fondo=FMath::Min(fondo,y);techo=FMath::Max(techo,y);
            }
            break;
        }
        if(fondo<=0.||techo<fondo)return false;
        profundidad=L(fondo,techo,.36);return true;
    }
};
static const FAnatomiaRegional& Entorno(){
    static const FAnatomiaRegional Datos;
    return Datos;
}
} // Pared
bool AtlasParedListo(){return Pared::Entorno().Valida;}
void Cayado(FAstraDibujo& e){
    const auto& datos=Pared::Entorno();
    if(!datos.Valida)return;
    for(const auto& gr:datos.Partes)if(gr.Clase>=5&&gr.Clase!=6)
        Pared::FAnatomiaRegional::Agregar(e.Piel[0],gr,nullptr);
}
void HombroIzquierdo(FAstraDibujo& e){
    // El arco, el injerto y la porción proximal ya existen en la escena cardíaca.
    if(AtlasParedListo())Lecho(e,1.,0.,true,false,true);
}
} // AstraAccesoTorax

