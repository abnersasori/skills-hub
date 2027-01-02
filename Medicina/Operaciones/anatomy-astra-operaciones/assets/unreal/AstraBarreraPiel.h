#pragma once
// Modelo local y determinista. No depende de Unreal ni de la posición del ratón.
// Todos los largos internos están en mm. Los tiempos y las cantidades de la fuga
// son relativos y sirven para comparar el mismo defecto, nunca para estimar mL.
// La topología, los relojes y los coeficientes no proceden de un paciente.
namespace AstraBarrera
{
inline double Recorta(double x){return x<0.?0.:(x>1.?1.:x);}
inline double Suave(double a,double b,double x){const double q=Recorta((x-a)/(b-a));return q*q*(3.-2.*q);}
inline double Interp(double a,double b,double u){return a+(b-a)*u;}
struct Perfil
{
    // Medias independientes del tórax a 50 MHz. Wang y cols., tabla 3.
    // El subcutáneo se representa sólo en parte. No se infiere su espesor.
    double Epidermis=.1039,Dermis=1.9559,SubcutaneoVisible=1.36;
    // Las proporciones internas sitúan el asa, la rama y los dos plexos de
    // ESTE fragmento. La sección pasa por sus ejes, no por toda la red corporal.
    double Base()const{return Epidermis+Dermis;}
    double Fondo()const{return Base()+SubcutaneoVisible;}
    double Asa()const{return Epidermis+Dermis*.013;}
    double Rama()const{return Epidermis+Dermis*.166;}
    double Retorno()const{return Epidermis+Dermis*.222;}
    double Superficial()const{return Epidermis*.36;}
    double ConAsa()const{return Epidermis+Dermis*.069;}
    double ConRama()const{return Epidermis+Dermis*.193;}
    double Nivel(double x)const{
        x=Recorta(x);
        return x<.33?Interp(0.,Superficial(),x/.33):x<.66?Interp(Superficial(),ConAsa(),(x-.33)/.33):Interp(ConAsa(),ConRama(),(x-.66)/.34);
    }
    bool Valido()const{return Epidermis>0.&&Dermis>0.&&SubcutaneoVisible>0.&&Asa()<ConAsa()&&ConAsa()<Rama()&&ConRama()<Retorno();}
};
enum class Caso {Corte,Presion,Aspirar,Control,Oseo};
struct Ensayo
{
    Caso Modo=Caso::Corte;
    double T=0.,Profundidad=1.;
    Perfil Zona{};
};
struct Muestra
{
    double T=0.,Profundidad=0.,Asa=0.,Rama=0.,Medula=0.;
    double Contacto=0.,Punta=0.,Aspirador=0.,Cierre=0.,Escape=0.;
    double Salida=0.,Retirada=0.,Reserva=0.;
    // Tratamos el flujo retirado por la punta por separado del desplazamiento
    // local bajo la gasa. La suma nunca puede superar lo que hay en el campo.
    double Aspirada=0.,FlujoAspirado=0.;
};
inline Ensayo Escena(int n,double u)
{
    u=Recorta(u);
    Ensayo e;
    if(n>=9&&n<=12)e.T=((n-9)+u)*.25;
    else if(n>=13&&n<=15)e.T=1.;
    else if(n==16){e.Modo=Caso::Presion;e.T=u;}
    else if(n>=17&&n<=20){e.Modo=n<19?Caso::Aspirar:Caso::Control;e.T=((n-17)%2+u)*.5;}
    else if(n>=21&&n<=23){e.Modo=Caso::Oseo;e.T=n==21?.23*u:n==22?.23+.27*u:.5+.5*u;}
    return e;
}
inline Muestra Fuente(const Ensayo& e,double t)
{
    const Perfil& p=e.Zona;
    Muestra f;f.T=Recorta(t);
    const bool hueso=e.Modo==Caso::Oseo,comprime=e.Modo==Caso::Presion,control=e.Modo==Caso::Control;
    const bool aspirar=e.Modo==Caso::Aspirar||control;
    if(hueso){
        f.Contacto=Suave(.589,.61,t)*(1.-Suave(.796,.82,t));
        // Incluye el control local del hueso por el equipo. No atribuir a la
        // gasa por sí sola un cierre definitivo al retirarla.
        f.Cierre=.96*Suave(.602,.785,t);
        f.Medula=.67*Suave(.044,.145,t);
        f.Escape=f.Medula*(1.-.79*f.Contacto)*(1.-f.Cierre);
        return f;
    }
    double d=Recorta(e.Profundidad);
    if(e.Modo==Caso::Corte)
        d*=.33*Suave(.045,.172,t)+.33*Suave(.274,.39,t)+.34*Suave(.581,.689,t);
    f.Profundidad=p.Nivel(d);
    // El daño sólo comienza al llegar a cada vaso representado, no al pasar
    // de una categoría de piel a la siguiente. Conductancias relativas elegidas.
    f.Asa=.22*Suave(p.Asa(),p.Asa()+.012*p.Dermis,f.Profundidad);
    f.Rama=.78*Suave(p.Rama(),p.Rama()+.016*p.Dermis,f.Profundidad);
    if(comprime){
        f.Contacto=Suave(.24,.273,t)*(1.-Suave(.813,.853,t));
        f.Cierre=.42*Suave(.27,.80,t);
    }
    if(aspirar){
        f.Punta=Suave(.018,.112,t)*(1.-Suave(.5,.61,t));
        f.Aspirador=Suave(.117,.147,t)*(1.-Suave(.487,.512,t));
        if(control){
            f.Contacto=Suave(.204,.249,t)*(1.-Suave(.466,.514,t));
            f.Cierre=.982*Suave(.236,.485,t);
        }
    }
    f.Escape=(f.Asa+f.Rama)*(1.-.83*f.Contacto)*(1.-f.Cierre);
    return f;
}
inline Muestra Resolver(const Ensayo& e)
{
    const double hasta=Recorta(e.T);
    Muestra fin=Fuente(e,hasta);
    // Todo ensayo de comprobación arranca con la misma cantidad en el surco.
    // V(t)=V(0)+integral(fuga)-integral(retirada). El aspirador no figura
    // en la ecuación de la fuga. Paso fijo y resto para avance y rebobinado.
    double salida=0.,retirada=0.,aspirada=0.;
    if(e.Modo!=Caso::Corte&&e.Modo!=Caso::Oseo)
        salida=.32*(fin.Asa+fin.Rama);
    constexpr int pasos=320;
    for(int j=0;j<pasos;++j){
        const double ini=double(j)/pasos;
        if(ini>=hasta)break;
        const double sig=double(j+1)/pasos,b=sig<hasta?sig:hasta;
        const Muestra v=Fuente(e,.5*(ini+b));
        salida+=(b-ini)*v.Escape;
        const double capacidad=(b-ini)*(3.4*v.Aspirador+(e.Modo==Caso::Oseo?2.1:1.33)*v.Contacto);
        const double disponible=salida-retirada;
        const double extraida=disponible<capacidad?disponible:capacidad;
        if(capacidad>0.&&v.Aspirador>0.)
            aspirada+=extraida*(3.4*v.Aspirador*(b-ini)/capacidad);
        retirada+=extraida;
    }
    fin.Salida=salida;fin.Retirada=retirada;fin.Reserva=salida-retirada;
    fin.Aspirada=aspirada;
    const double extraccion=3.4*fin.Aspirador;
    const double demanda=extraccion+1.33*fin.Contacto;
    fin.FlujoAspirado=demanda>0.&&fin.Reserva<1.e-8?extraccion*Recorta(fin.Escape/demanda):extraccion;
    return fin;
}
inline double Visible(const Ensayo& e,const Muestra& f)
{
    return Recorta(f.Reserva/(e.Modo==Caso::Oseo?.275:.61));
}
}
