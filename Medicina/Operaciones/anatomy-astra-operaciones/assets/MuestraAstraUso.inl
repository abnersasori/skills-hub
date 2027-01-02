// C++17 para incluir DESPUÉS de la cabecera generada por anatomia.py.
// El receptor decide el color y registra el ID. Los índices son locales.
// El atlas está en reposo. Las curvas son muestras de un solo instante.
#pragma once
namespace MuestraAstra {
template<class AgregarVertice, class AgregarCara>
inline bool EmitirPieza(unsigned id, AgregarVertice vertice, AgregarCara cara) {
    for (const auto& p : Piezas) {
        if (p.id != id) continue;
        for (unsigned i=0; i<p.nv; ++i) {
            const auto& q = Vertices[p.vert0+i];
            vertice(q.x, q.y, q.z);
        }
        for (unsigned i=0; i<p.nt; ++i) {
            const auto& q = Caras[p.tri0+i];
            cara(q.a, q.b, q.c);
        }
        return true;
    }
    return false;
}
// Elegir pared o injerto para la misma arteria. La posición 0 sigue en la subclavia.
// Incluir este consumidor en el módulo de prueba del proyecto.
template<class Seccion>
inline void EmitirInjerto(Seccion f) {
    constexpr unsigned n=sizeof(injerto)/sizeof(injerto[0]);
    for (unsigned i=0; i<n; ++i) {
        const auto& q=injerto[i];
        f(i, q.x, q.y, q.z, q.r);
    }
}
} // MuestraAstra
