"""Una vista por directorio. Una carpeta con SKILL.md es una skill completa."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import unicodedata


def normalizar(s: str) -> str:
    plano = unicodedata.normalize("NFKD", s.casefold())
    return " ".join(re.findall(r"\w+", "".join(c for c in plano if not unicodedata.combining(c)).replace("_", " ")))


def nombre_valido(texto: str) -> bool:
    return bool(texto and not texto.startswith(".") and texto.strip() == texto and
                not re.search(r'[<>:"/\\|?*\x00-\x1f]|[. ]$', texto) and
                not re.match(r"(?i)^(con|nul|prn|aux|com[1-9]|lpt[1-9])(?:\.|$)", texto))


def leer_presentacion(path: Path) -> dict[str, str]:
    try:
        if not path.is_file() or path.is_symlink() or path.stat().st_size > 32768:
            return {}
        obj = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(obj, dict):
            return {}
        return {k: v.strip() for k, v in obj.items() if isinstance(v, str) and len(v) <= 1300}
    except (OSError, ValueError):
        return {}


def titulo_de_skill(folder: Path) -> str:
    try:
        f = folder / "agents" / "openai.yaml"
        if f.is_file() and not f.is_symlink():
            with f.open(encoding="utf-8-sig") as flujo:
                meta = flujo.read(8192)
            m = re.search(r"(?m)^\s*display_name:\s*([^\r\n]+)", meta)
            if m:
                return m[1].strip(" \t'\"")[:104] or folder.name
    except (OSError, UnicodeError):
        pass
    return folder.name


def video_local(relativa: str, videos: Path | None = None) -> Path | None:
    """Sólo MP4 locales del directorio Videos, nunca una orden o una URL."""
    if not relativa or ":" in relativa or ".." in Path(relativa).parts:
        return None
    try:
        base = (videos or Path.home() / "Videos").resolve()
        if Path(relativa).anchor:
            return None
        p = (base / relativa).resolve(strict=True)
        if p.suffix.lower() == ".mp4" and p.is_file() and p.is_relative_to(base):
            return p
    except (ValueError, RuntimeError, OSError):
        pass
    return None


@dataclass
class Entrada:
    path: Path
    clase: str
    clave: str
    titulo: str
    info: dict[str, str] = field(default_factory=dict)
    hijos: list[Entrada] = field(default_factory=list)
    skills: int = 0
    pdf: int = 0
    texto: str = ""

    def admite(self, q: str) -> bool:
        return not q or q in self.texto or any(h.admite(q) for h in self.hijos)

    def resumen(self) -> str:
        n = sum(h.clase == "category" for h in self.hijos)
        valores = []
        if n:
            valores.append(f"{n} carpeta" + ("s" if n != 1 else ""))
        if self.skills:
            valores.append(f"{self.skills} skill" + ("s" if self.skills != 1 else ""))
        if self.pdf:
            valores.append(f"{self.pdf} PDF")
        if not valores:
            return "Carpeta vacía" if not self.hijos else f"{len(self.hijos)} archivo" + ("s" if len(self.hijos) != 1 else "")
        return "  ·  ".join(valores)


class Vitrinas:
    def __init__(self, base: Path, excluidas: set[str], ocultos: set[str]) -> None:
        self.raiz = base.resolve()
        self.por_clave: dict[str, Entrada] = {}
        self.excluidas = excluidas
        self.ocultos = ocultos
        self.directorios = set()
        self.principal = self._carpeta(self.raiz)

    def _carpeta(self, folder: Path) -> Entrada:
        clave = folder.relative_to(self.raiz).as_posix() if folder != self.raiz else ""
        nodo = Entrada(folder, "category", clave, folder.name, leer_presentacion(folder / ".vitrina.json"))
        self.por_clave[clave] = nodo
        nodo.texto = normalizar(" ".join([clave, nodo.info.get('titulo', ''), nodo.info.get('descripcion', '')]))
        try:
            lista = sorted(folder.iterdir(), key=lambda p: p.name.casefold())
        except OSError:
            return nodo
        for p in lista:
            if p.name.startswith(".") or p.name.lower() in self.ocultos or p.name.lower() in self.excluidas:
                continue
            try:
                if p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction()):
                    continue
                rel = p.relative_to(self.raiz).as_posix()
                if p.is_dir():
                    if p.resolve() != p or p in self.directorios:
                        continue
                    self.directorios.add(p)
                    if (p / "SKILL.md").is_file() and not (p / "SKILL.md").is_symlink():
                        h = Entrada(p, "skill", rel, titulo_de_skill(p), skills=1)
                        h.pdf = sum(1 for k in p.rglob("*.pdf") if k.is_file())
                        h.texto = normalizar(rel + " " + h.titulo)
                    else:
                        h = self._carpeta(p)
                elif clave and p.is_file() and p.suffix.lower() in {".py", ".txt", ".md", ".pdf"}:
                    es_pdf = p.suffix.lower() == ".pdf"
                    h = Entrada(p, "pdf" if es_pdf else "doc", rel, p.name, pdf=int(es_pdf), texto=normalizar(rel))
                else:
                    continue
            except (OSError, RuntimeError):
                continue
            nodo.hijos.append(h)
            nodo.skills += h.skills
            nodo.pdf += h.pdf
        nodo.hijos.sort(key=lambda n: (n.clase != "category", n.clase != "skill", n.path.name.casefold()))
        return nodo

    def carpeta(self, clave: str | None) -> Entrada:
        if not clave:
            return self.principal
        return self.por_clave[clave.replace("\\", "/")]

    def visibles(self, clave: str | None, consulta: str) -> list[Entrada]:
        carpeta = self.carpeta(clave)
        q = normalizar(consulta)
        if q and carpeta.clave and q in carpeta.texto:
            return list(carpeta.hijos)
        return [x for x in carpeta.hijos if x.admite(q)]

    def destino(self, clave: str | None, nombre: str) -> Path | None:
        """Comprobar el destino de creación también si el árbol cambió tras el refresco."""
        if not nombre_valido(nombre) or nombre.lower() in self.excluidas or nombre.lower() in self.ocultos:
            return None
        try:
            base = self.carpeta(clave).path
            p = base / nombre
            if not base.is_dir() or p.is_symlink() or p.resolve() != p or not p.is_relative_to(self.raiz):
                return None
            return p
        except (KeyError, OSError, RuntimeError, ValueError):
            return None
