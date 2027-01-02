#pragma once
#include "CoreMinimal.h"
struct FAstraDibujo;
struct FAstraPiel;

// El eje X positivo cae a la izquierda del paciente. Z crece hacia la cabeza.
// Las piezas 884 y 893 dan origen y extremos. El corredor entre cartílagos
// y las ramas submilimétricas son adaptaciones didácticas documentadas.
namespace AstraParedVascular {
    bool Disponible();
    FVector Arteria(int Lado,double Z);
    FVector SobrePared(int Lado,double XAbsoluta,double Z,double Apertura=0.,double Saliente=0.);
    FVector EnApertura(int Lado,FVector P,double Apertura);
    FVector Rama(int Lado,double Z,double Signo,double D);
    // Bifurcación común del modelo izquierdo. El mismo nudo se usa al intervenir.
    // Conserva la conexión de las subclavias al estudiar la entrada desde la cavidad.
    void SeccionDelArco(FAstraPiel& G);
    void Origenes(FAstraDibujo& E);
    void Colateral(FAstraPiel& G,double Apertura,FVector Ancla);
    // Las dos terminales permanecen en el lecho al liberar la mamaria.
    void Distales(FAstraPiel& G,int Lado,int Indice,double Z,double Apertura,double Radio);
    void Paquete(FAstraDibujo& E,double Apertura,double T,double Liberada,bool IzquierdaExterna);
    void Acabado(FAstraPiel& G,int32 Desde,int32 Hasta,double Saliente,bool Vaso=true);
    // Vista desde la cavidad. El ángulo es independiente de la postura del resto de la app.
    void Posterior(FAstraDibujo& E,double Apertura,double T,bool Orientar);
    void ContraPared(FAstraPiel& G,double Apertura,double T,double Aire);
    bool Pruebas();
}
