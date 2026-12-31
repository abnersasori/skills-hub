#!/usr/bin/env python3w
"""Skills Hub — Vitrina Visual (estilo TV/Pantalla) + Lector de Skills y PDFs + Ejecutor en Vivo.

Sistema de archivos visual exclusivo para Skills de IA.
Ubicacion: Raiz portable del repositorio Skills Hub (APP_DIR)
"""

from __future__ import annotations

import ctypes
import json
import os
import queue
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import zipfile
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk
from typing import Any
from arbol_vitrinas import Vitrinas, normalizar, video_local

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

try:
    from pypdf import PdfReader  # type: ignore

    HAS_PYPDF = True
except Exception:
    PdfReader = None  # type: ignore
    HAS_PYPDF = False

try:
    from PIL import Image, ImageDraw, ImageOps, ImageTk  # type: ignore

    HAS_PIL = True
except Exception:
    Image = ImageDraw = ImageOps = ImageTk = None  # type: ignore
    HAS_PIL = False

# ---------------------------------------------------------------------------
# Constantes y rutas
# ---------------------------------------------------------------------------

APP_DIR = Path(__file__).resolve().parent
ASSETS_DIR = APP_DIR / "assets"
COVERS_DIR = ASSETS_DIR / "covers"
META_FILE = APP_DIR / "vitrina_meta.json"
ICON_PATH = ASSETS_DIR / "skill_app.ico"
MEMORY_ICON_PATH = ASSETS_DIR / "memory_folder.ico"

DESKTOP_SKILLS_DIR = Path(os.environ.get("SKILLS_HUB_DIR", str(APP_DIR))).resolve()
AI_SKILL_ROOTS = [
    Path.home() / ".gemini" / "config" / "skills",
    APP_DIR / ".agents" / "skills",
    Path.home() / ".claude" / "skills",
    Path.home() / ".codex" / "skills",
    Path.home() / ".agents" / "skills",
]
DEFAULT_CATEGORY = "Skills de manejo de memoria"
DEFAULT_SKILL = "limpieza-memoria-segura-windows"
DEFAULT_UNREAL_PROJECT = os.environ.get("SKILLS_UNREAL_PROJECT", str(Path.home() / "Documents" / "Anatomy Astra"))

DEFAULT_COVERS = {
    "cat:Skills de manejo de memoria": str(COVERS_DIR / "memory_category_cover.png"),
    "skill:Skills de manejo de memoria/limpieza-memoria-segura-windows": str(COVERS_DIR / "limpieza_skill_cover.png"),
}

# Paleta oscura moderna
BG = "#0e1117"
PANEL = "#161b26"
CARD = "#1f2636"
CARD_HOVER = "#263046"
CODE_BG = "#0b0f17"
BORDER = "#2b3448"
TEXT = "#e6edf3"
MUTED = "#8b949e"
ACCENT = "#38bdf8"
ACCENT_SOFT = "#172c44"
INDIGO = "#a5b4fc"
GREEN = "#22c55e"
GREEN_SOFT = "#132d22"
AMBER = "#f59e0b"
AMBER_SOFT = "#33250c"
RED = "#ef4444"
HIGHLIGHT_BG = "#5c4b00"
HIGHLIGHT_FG = "#fff3b0"

IGNORED_DESKTOP_DIRS = {"assets", "__pycache__", ".git", ".vscode"}
IGNORED_DESKTOP_FILES = {"skillshub.pyw", "vitrina_meta.json", "desktop.ini"}
INLINE_MD_RE = re.compile(r"(\[[^\]]+\]\([^)]+\)|\*\*[^*]+\*\*|`[^`]+`)")
ICO_SIZES = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]


# ---------------------------------------------------------------------------
# Utilidades de datos y graficos
# ---------------------------------------------------------------------------

def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines()
    end_idx = -1
    for i in range(1, min(len(lines), 80)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx == -1:
        return {}, text
    meta_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\r\n")
    meta: dict[str, str] = {}
    key: str | None = None
    buf: list[str] = []
    for ln in meta_lines:
        if ln.startswith((" ", "\t")) and key is not None:
            buf.append(ln.strip())
            continue
        if key is not None:
            meta[key] = " ".join(p for p in buf if p).strip().strip('"').strip("'")
            key, buf = None, []
        if ":" in ln:
            k, v = ln.split(":", 1)
            k, v = k.strip(), v.strip()
            if v in (">-", ">", "|", "|-"):
                key, buf = k, []
            else:
                meta[k] = v.strip('"').strip("'")
    if key is not None:
        meta[key] = " ".join(p for p in buf if p).strip().strip('"').strip("'")
    return meta, body


def disk_c_status() -> tuple[float, float]:
    du = shutil.disk_usage("C:\\")
    return du.free / (1024 ** 3), du.total / (1024 ** 3)


def count_synced_ai_roots(skill_name: str) -> tuple[int, int]:
    found = sum(1 for root in AI_SKILL_ROOTS if (root / skill_name / "SKILL.md").is_file())
    return found, len(AI_SKILL_ROOTS)


def find_skill_pdfs(skill_dir: Path) -> list[Path]:
    pdfs: list[Path] = []
    if not skill_dir.exists():
        return pdfs
    for root, dirs, files in os.walk(skill_dir):
        dirs[:] = [d for d in dirs if d.lower() not in (".git", "__pycache__")]
        for f in sorted(files):
            if f.lower().endswith(".pdf"):
                pdfs.append(Path(root) / f)
    return pdfs[:30]


def find_limpieza_script(selected_dir: Path | None) -> Path | None:
    if selected_dir is not None:
        cand = selected_dir / "scripts" / "limpieza_memoria.py"
        if cand.is_file():
            return cand
    fallback = DESKTOP_SKILLS_DIR / DEFAULT_CATEGORY / DEFAULT_SKILL / "scripts" / "limpieza_memoria.py"
    if fallback.is_file():
        return fallback
    for root in AI_SKILL_ROOTS:
        cand = root / DEFAULT_SKILL / "scripts" / "limpieza_memoria.py"
        if cand.is_file():
            return cand
    return None


def human_size(num_bytes: int) -> str:
    if num_bytes >= 1024 ** 3:
        return f"{num_bytes / (1024 ** 3):.2f} GB"
    if num_bytes >= 1024 ** 2:
        return f"{num_bytes / (1024 ** 2):.2f} MB"
    return f"{num_bytes / 1024:.1f} KB"


def slugify(name: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9áéíóúñÁÉÍÓÚÑ\-_ ]+", "", name).strip().lower()
    clean = re.sub(r"\s+", "-", clean)
    return clean or "nuevo-skill"


def format_table_block(rows_raw: list[str]) -> list[tuple[str, bool]]:
    parsed: list[list[str]] = []
    for raw in rows_raw:
        stripped = raw.strip().strip("|")
        cells = [c.strip() for c in stripped.split("|")]
        if all(re.fullmatch(r":?-+:?", c.replace(" ", "")) for c in cells if c):
            continue
        parsed.append(cells)
    if not parsed:
        return []
    cols = max(len(r) for r in parsed)
    for r in parsed:
        while len(r) < cols:
            r.append("")
    widths = [min(34, max(len(r[c].replace("**", "").replace("`", "")) for r in parsed)) for c in range(cols)]
    out: list[tuple[str, bool]] = []
    for i, r in enumerate(parsed):
        cells_fmt = []
        for c in range(cols):
            val = r[c].replace("**", "").replace("`", "")
            if len(val) > widths[c]:
                val = val[: widths[c] - 1] + "…"
            cells_fmt.append(val.ljust(widths[c]))
        out.append((" | ".join(cells_fmt), i == 0))
    return out


# ---------------------------------------------------------------------------
# Portapapeles nativo Windows CF_HDROP (Copiar archivos completos para Ctrl+V)
# ---------------------------------------------------------------------------

_CF_HDROP = 15
_GMEM_MOVEABLE = 0x0002
_GMEM_ZEROINIT = 0x0040

_u32 = ctypes.windll.user32
_k32 = ctypes.windll.kernel32
_sh32 = ctypes.windll.shell32

_u32.OpenClipboard.argtypes = [ctypes.c_void_p]
_u32.OpenClipboard.restype = ctypes.c_int
_u32.CloseClipboard.argtypes = []
_u32.CloseClipboard.restype = ctypes.c_int
_u32.EmptyClipboard.argtypes = []
_u32.EmptyClipboard.restype = ctypes.c_int
_u32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
_u32.SetClipboardData.restype = ctypes.c_void_p
_u32.GetClipboardData.argtypes = [ctypes.c_uint]
_u32.GetClipboardData.restype = ctypes.c_void_p
_u32.IsClipboardFormatAvailable.argtypes = [ctypes.c_uint]
_u32.IsClipboardFormatAvailable.restype = ctypes.c_int

_k32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
_k32.GlobalAlloc.restype = ctypes.c_void_p
_k32.GlobalLock.argtypes = [ctypes.c_void_p]
_k32.GlobalLock.restype = ctypes.c_void_p
_k32.GlobalUnlock.argtypes = [ctypes.c_void_p]
_k32.GlobalUnlock.restype = ctypes.c_int
_k32.GlobalFree.argtypes = [ctypes.c_void_p]
_k32.GlobalFree.restype = ctypes.c_void_p

_sh32.DragQueryFileW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_uint]
_sh32.DragQueryFileW.restype = ctypes.c_uint


def copy_files_to_clipboard(paths: list[Path], *, verificar_en_memoria: list[str] | None = None) -> tuple[bool, int]:
    """Coloca archivos reales en el portapapeles Windows como CF_HDROP (solo CF_HDROP).

    Permite pegar con Ctrl+V directo en ChatGPT/Codex, Claude, Gemini, WhatsApp o Explorer.
    """
    valid = [os.path.abspath(str(p)) for p in paths if Path(p).exists()]
    if not valid:
        return False, 0

    # DROPFILES struct: pFiles(I=20), pt.x(i=0), pt.y(i=0), fNC(I=0), fWide(I=1)
    header = struct.pack("<IiiII", 20, 0, 0, 0, 1)
    file_list = ("\x00".join(valid) + "\x00\x00").encode("utf-16le")
    payload = header + file_list

    hglobal = _k32.GlobalAlloc(_GMEM_MOVEABLE | _GMEM_ZEROINIT, len(payload))
    if not hglobal:
        return False, 0
    ptr = _k32.GlobalLock(hglobal)
    if not ptr:
        _k32.GlobalFree(hglobal)
        return False, 0
    try:
        ctypes.memmove(ptr, payload, len(payload))
    finally:
        _k32.GlobalUnlock(hglobal)

    if verificar_en_memoria is not None:
        try:
            recibidos = _archivos_hdrop(hglobal)
            verificar_en_memoria.extend(recibidos)
            return recibidos == valid, len(recibidos)
        finally:
            _k32.GlobalFree(hglobal)
    opened = False
    for _ in range(5):
        if _u32.OpenClipboard(None):
            opened = True
            break
        time.sleep(0.02)
    if not opened:
        _k32.GlobalFree(hglobal)
        return False, 0

    try:
        _u32.EmptyClipboard()
        res = _u32.SetClipboardData(_CF_HDROP, hglobal)
        if not res:
            _k32.GlobalFree(hglobal)
            return False, 0
        # Si SetClipboardData tuvo exito, Windows toma propiedad de hglobal (NO liberar).
        return True, len(valid)
    finally:
        _u32.CloseClipboard()


def _archivos_hdrop(hdrop: Any) -> list[str]:
    count = _sh32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0)
    files: list[str] = []
    for i in range(count):
        length = _sh32.DragQueryFileW(hdrop, i, None, 0)
        buf = ctypes.create_unicode_buffer(length + 1)
        _sh32.DragQueryFileW(hdrop, i, buf, length + 1)
        files.append(buf.value)
    return files


def read_clipboard_drop_files() -> list[str]:
    """Lee archivos CF_HDROP actuales en el portapapeles Windows (para verificacion)."""
    if not _u32.IsClipboardFormatAvailable(_CF_HDROP):
        return []
    opened = False
    for _ in range(5):
        if _u32.OpenClipboard(None):
            opened = True
            break
        time.sleep(0.02)
    if not opened:
        return []
    try:
        hdrop = _u32.GetClipboardData(_CF_HDROP)
        if not hdrop:
            return []
        return _archivos_hdrop(hdrop)
    finally:
        _u32.CloseClipboard()


def collect_skill_files(skill_dir: Path) -> list[Path]:
    """Reune SKILL.md y archivos dentro de scripts/, references/ y examples/."""
    files: list[Path] = []
    md = skill_dir / "SKILL.md"
    if md.is_file():
        files.append(md)
    for sub in ("scripts", "references", "examples", "agents", "assets"):
        sd = skill_dir / sub
        if sd.is_dir():
            for root, dirs, fns in os.walk(sd):
                dirs[:] = [d for d in dirs if d.lower() not in ("__pycache__", ".git")]
                for fn in sorted(fns):
                    if fn.lower().endswith(".pyc") or fn.lower() == "desktop.ini":
                        continue
                    files.append(Path(root) / fn)
    return files


def zip_skill_folder(skill_dir: Path) -> Path:
    """Empaqueta una carpeta completa de skill/categoria en %TEMP%\\SkillsHub_Share\\<nombre>.zip."""
    share_dir = Path(tempfile.gettempdir()) / "SkillsHub_Share"
    share_dir.mkdir(parents=True, exist_ok=True)
    zip_path = share_dir / f"{skill_dir.name}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, fns in os.walk(skill_dir):
            dirs[:] = [d for d in dirs if d.lower() not in ("__pycache__", ".git")]
            for fn in sorted(fns):
                if fn.lower().endswith(".pyc") or fn.lower() == "desktop.ini":
                    continue
                fp = Path(root) / fn
                arc = str(Path(skill_dir.name) / fp.relative_to(skill_dir))
                zf.write(fp, arcname=arc)
    return zip_path


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def load_vitrina_meta() -> dict[str, str]:
    data = dict(DEFAULT_COVERS)
    if META_FILE.is_file():
        try:
            loaded = json.loads(META_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data.update({str(k): (str((APP_DIR / str(v)).resolve()) if not os.path.isabs(str(v)) else str(v)) for k, v in loaded.items()})
        except Exception:
            pass
    return data


def save_vitrina_meta(meta: dict[str, str]) -> None:
    try:
        META_FILE.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def apply_windows_folder_icon(folder_path: Path, ico_path: Path) -> None:
    try:
        ini = folder_path / "desktop.ini"
        if ini.exists():
            subprocess.run(["attrib", "-s", "-h", str(ini)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        content = f"[.ShellClassInfo]\r\nIconResource={ico_path},0\r\n"
        ini.write_bytes(content.encode("ascii", errors="ignore"))
        subprocess.run(["attrib", "+s", "+h", str(ini)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["attrib", "+r", str(folder_path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["ie4uinit.exe", "-show"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def save_cover_and_optional_ico(src_img_path: Path, meta_key: str, folder_for_ico: Path | None = None) -> Path | None:
    """Copia la imagen seleccionada a assets/covers/ y si es categoria actualiza desktop.ini."""
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    safe_stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", meta_key).strip("_")[:60] or "cover"
    import hashlib
    safe_stem += "_" + hashlib.sha256(meta_key.encode("utf-8")).hexdigest()[:10]
    dest_png = COVERS_DIR / f"{safe_stem}.png"
    try:
        if HAS_PIL:
            img = Image.open(src_img_path).convert("RGBA")
            # Guardar portada 16:9 nitida sin deformar (fit o contain sobre fondo oscuro)
            fitted = ImageOps.fit(img, (440, 252), method=Image.LANCZOS) if src_img_path.suffix.lower() != ".ico" else None
            if fitted is not None:
                fitted.save(dest_png, "PNG")
            else:
                canvas = Image.new("RGBA", (440, 252), (14, 19, 32, 255))
                icon_scaled = ImageOps.contain(img, (180, 180), method=Image.LANCZOS)
                canvas.alpha_composite(icon_scaled, ((440 - icon_scaled.width) // 2, (252 - icon_scaled.height) // 2))
                canvas.save(dest_png, "PNG")

            if folder_for_ico is not None:
                sq = Image.new("RGBA", (256, 256), (14, 19, 32, 0))
                contained = ImageOps.contain(img, (236, 236), method=Image.LANCZOS)
                sq.alpha_composite(contained, ((256 - contained.width) // 2, (256 - contained.height) // 2))
                dest_ico = COVERS_DIR / f"{safe_stem}.ico"
                sq.save(dest_ico, format="ICO", sizes=ICO_SIZES)
                apply_windows_folder_icon(folder_for_ico, dest_ico)
            return dest_png
        else:
            dest_raw = COVERS_DIR / f"{safe_stem}{src_img_path.suffix.lower()}"
            shutil.copy2(src_img_path, dest_raw)
            return dest_raw
    except Exception as exc:
        messagebox.showerror("Error con imagen/ícono", str(exc))
        return None


def make_tv_screen_image(
    cover_path: str | None,
    accent_hex: str,
    badge_glyph: str,
    subtitle_short: str,
) -> Any:
    """Construye con Pillow la imagen de una pantalla/vitrina TV elegante (240x152 RGBA)."""
    W, H = 240, 152
    accent = hex_to_rgb(accent_hex)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    # Soporte minimalista de TV / vitrina debajo del bisel
    d.rounded_rectangle([108, 134, 132, 145], radius=3, fill=(38, 48, 68, 255))
    d.rounded_rectangle([76, 142, 164, 149], radius=4, fill=(52, 65, 92, 255), outline=accent + (180,), width=1)

    # Bisel exterior metalico de TV
    d.rounded_rectangle([4, 4, W - 4, 136], radius=14, fill=(13, 18, 30, 255), outline=accent + (225,), width=2)
    # Brillo sutil superior en el bisel
    d.rounded_rectangle([6, 6, W - 6, 134], radius=12, outline=(255, 255, 255, 28), width=1)

    # Pantalla interior 16:9
    SW, SH = W - 20, 118
    sx0, sy0 = 10, 10
    screen = Image.new("RGBA", (SW, SH), (16, 22, 38, 255))
    loaded = False
    if cover_path and os.path.isfile(cover_path):
        try:
            src = Image.open(cover_path).convert("RGBA")
            if cover_path.lower().endswith(".ico"):
                icon_fit = ImageOps.contain(src, (88, 88), method=Image.LANCZOS)
                screen.alpha_composite(icon_fit, ((SW - icon_fit.width) // 2, (SH - icon_fit.height) // 2))
            else:
                screen = ImageOps.fit(src, (SW, SH), method=Image.LANCZOS)
            loaded = True
        except Exception:
            loaded = False

    if not loaded:
        sd = ImageDraw.Draw(screen)
        for x in range(0, SW, 24):
            sd.line([(x, 0), (x, SH)], fill=accent + (28,), width=1)
        for y in range(0, SH, 24):
            sd.line([(0, y), (SW, y)], fill=accent + (22,), width=1)
        sd.ellipse([SW // 2 - 34, SH // 2 - 34, SW // 2 + 34, SH // 2 + 34], fill=accent + (38,), outline=accent + (180,), width=2)
        sd.text((SW // 2, SH // 2 - 2), badge_glyph, fill=(235, 245, 255, 255), anchor="mm")
        if subtitle_short:
            sd.text((SW // 2, SH - 14), subtitle_short[:20], fill=(180, 198, 224, 220), anchor="mm")

    # Reflejo cristalino diagonal tenue (vitrina)
    sheen = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sheen)
    shd.polygon([(0, 0), (SW * 0.52, 0), (SW * 0.16, SH), (0, SH)], fill=(255, 255, 255, 20))
    screen = Image.alpha_composite(screen, sheen)

    mask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, SW, SH], radius=8, fill=255)
    canvas.paste(screen, (sx0, sy0), mask)

    # Pequeño LED encendido abajo al centro del bisel
    d.ellipse([W // 2 - 3, 130, W // 2 + 3, 134], fill=accent + (255,))
    return ImageTk.PhotoImage(canvas)


# ---------------------------------------------------------------------------
# Aplicacion principal
# ---------------------------------------------------------------------------

class SkillsHubApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Skills Hub — Vitrina Visual de Skills y Lector PDF")
        self.root.geometry("1280x790")
        self.root.minsize(990, 640)
        self.root.configure(bg=BG)

        try:
            if ICON_PATH.is_file():
                self.root.iconbitmap(str(ICON_PATH))
        except Exception:
            pass

        self.vitrina_meta: dict[str, str] = load_vitrina_meta()
        self.vitrinas: Vitrinas
        self.rutas_arbol: dict[str, str] = {}
        self.root.bind("<F5>", lambda _e: self.refresh_all())
        self.root.bind("<Alt-Left>", self._back_from_tab)
        self.vitrina_category: str | None = None  # None = Vitrina Principal
        self.vitrina_photo_refs: list[Any] = []
        self.vitrina_cards_count: int = 0
        self.vitrina_last_cols: int = 0

        self.skill_nodes: dict[str, dict[str, Any]] = {}
        self.current_skill: dict[str, Any] | None = None
        self.current_raw_md: str = ""
        self.edit_mode: bool = False
        self.md_font_size: int = 11
        self.toc_entries: list[tuple[str, str]] = []
        self.categories_count: int = 0

        self.pdf_path: Path | None = None
        self.pdf_reader: Any = None
        self.pdf_pages_count: int = 0
        self.pdf_page_index: int = 0
        self.pdf_font_size: int = 11
        self.pdf_search_matches: list[int] = []

        self.runner_proc: subprocess.Popen[str] | None = None
        self.runner_queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self.runner_running: bool = False
        self._toast_after_id: str | None = None

        self._setup_styles()
        self._build_layout()
        self.md_text.tag_bind("md_link","<ButtonRelease-1>",self._pulsar_enlace)
        self.md_text.tag_bind("md_link","<Enter>",lambda e: self.md_text.configure(cursor="hand2"))
        self.md_text.tag_bind("md_link","<Leave>",lambda e: self.md_text.configure(cursor="xterm"))
        self.root.bind_all("<Control-Shift-C>", lambda _e: self.copy_active_files_ctrl_v())
        self.root.bind_all("<Control-Shift-c>", lambda _e: self.copy_active_files_ctrl_v())
        self.refresh_disk_badge()
        self.reload_tree(select_default=True)
        self.render_vitrina()
        self.root.after(100, self._poll_runner_queue)

    # ------------------------------------------------------------------
    # Estilos y helpers UI
    # ------------------------------------------------------------------

    def _setup_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(".", background=BG, foreground=TEXT, fieldbackground=PANEL, borderwidth=0)
        style.configure("TFrame", background=BG)
        style.configure(
            "Treeview",
            background=PANEL,
            foreground=TEXT,
            fieldbackground=PANEL,
            rowheight=26,
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.map("Treeview", background=[("selected", ACCENT_SOFT)], foreground=[("selected", ACCENT)])
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=PANEL,
            foreground=MUTED,
            padding=(14, 7),
            font=("Segoe UI Semibold", 9),
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", CARD), ("active", "#1d2433")],
            foreground=[("selected", ACCENT), ("active", TEXT)],
        )
        style.configure("Vertical.TScrollbar", background=PANEL, troughcolor=BG, borderwidth=0, arrowcolor=MUTED)

    def _mk_btn(
        self,
        parent: tk.Widget,
        text: str,
        cmd: Any,
        bg: str = CARD,
        fg: str = TEXT,
        active_bg: str = "#2a3347",
        padx: int = 10,
        pady: int = 5,
        font_size: int = 9,
    ) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=BORDER,
            cursor="hand2",
            font=("Segoe UI Semibold", font_size),
            padx=padx,
            pady=pady,
        )

    # ------------------------------------------------------------------
    # Layout principal
    # ------------------------------------------------------------------

    def _build_layout(self) -> None:
        # Barra superior
        top = tk.Frame(self.root, bg=PANEL, height=58, highlightthickness=1, highlightbackground=BORDER)
        top.pack(fill="x", side="top")
        top.pack_propagate(False)

        brand = tk.Frame(top, bg=PANEL)
        brand.pack(side="left", padx=16)
        tk.Label(brand, text="📺 Skills Hub", bg=PANEL, fg=ACCENT, font=("Segoe UI Bold", 15)).pack(side="left")
        tk.Label(brand, text="  Vitrina visual de Skills & Lector PDF", bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(
            side="left", pady=(4, 0)
        )

        # Buscador
        sbox = tk.Frame(top, bg=CODE_BG, highlightthickness=1, highlightbackground=BORDER)
        sbox.pack(side="left", padx=24, pady=12)
        tk.Label(sbox, text="🔍", bg=CODE_BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(8, 4))
        self.sidebar_search_var = tk.StringVar()
        self.sidebar_search_var.trace_add("write", lambda *_: self._on_search_changed())
        tk.Entry(
            sbox,
            textvariable=self.sidebar_search_var,
            bg=CODE_BG,
            fg=TEXT,
            insertbackground=ACCENT,
            relief="flat",
            font=("Segoe UI", 9),
            width=26,
        ).pack(side="left", padx=(0, 8), pady=5)

        rtop = tk.Frame(top, bg=PANEL)
        rtop.pack(side="right", padx=14)
        self._mk_btn(rtop, "📄 Abrir PDF", self.open_pdf_dialog, bg=ACCENT_SOFT, fg=ACCENT, padx=11).pack(
            side="left", padx=(0, 8)
        )
        self.disk_badge = tk.Label(
            rtop,
            text="C: calculando...",
            bg=GREEN_SOFT,
            fg=GREEN,
            font=("Segoe UI Semibold", 9),
            padx=12,
            pady=5,
            highlightthickness=1,
            highlightbackground="#1e4d36",
        )
        self.disk_badge.pack(side="left")

        body = tk.PanedWindow(self.root, orient="horizontal", bg=BORDER, sashwidth=2, bd=0)
        body.pack(fill="both", expand=True)

        # Sidebar
        sidebar = tk.Frame(body, bg=PANEL, width=285)
        body.add(sidebar, minsize=225, width=285)

        sb_hdr = tk.Frame(sidebar, bg=PANEL)
        sb_hdr.pack(fill="x", padx=12, pady=(12, 6))
        tk.Label(sb_hdr, text="EXPLORADOR DE SKILLS", bg=PANEL, fg=MUTED, font=("Segoe UI Semibold", 8)).pack(side="left")

        tw = tk.Frame(sidebar, bg=PANEL)
        tw.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.tree = ttk.Treeview(tw, show="tree", selectmode="browse")
        ts = ttk.Scrollbar(tw, orient="vertical", command=self.tree.yview)
        tx = ttk.Scrollbar(tw, orient="horizontal", command=self.tree.xview)
        tx.pack(side="bottom", fill="x")
        self.tree.configure(yscrollcommand=ts.set, xscrollcommand=tx.set)
        self.tree.pack(side="left", fill="both", expand=True)
        ts.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.bind("<Button-3>", self._on_tree_right_click)

        sb_btns = tk.Frame(sidebar, bg=PANEL)
        sb_btns.pack(fill="x", padx=10, pady=(4, 12))
        self._mk_btn(sb_btns, "+ Nueva Vitrina", self.create_new_vitrina, padx=8, pady=5).pack(
            side="left", fill="x", expand=True, padx=(0, 5)
        )
        self._mk_btn(sb_btns, "↻", self.refresh_all, padx=8, pady=5).pack(side="left")

        # Panel derecho (sin barra global encima de las pestañas)
        right = tk.Frame(body, bg=BG)
        body.add(right, minsize=650)

        # Banner de notificaciones no bloqueantes (toast, oculto hasta que ocurre una accion)
        self.toast_bar = tk.Label(
            right, text="", bg=GREEN_SOFT, fg=GREEN, font=("Segoe UI Semibold", 9),
            anchor="w", padx=14, pady=4, highlightthickness=1, highlightbackground="#1e4d36"
        )

        # Notebook (Tab 0 = Vitrina Visual TV!)
        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=(10, 12))

        self.tab_vitrina = tk.Frame(self.notebook, bg=BG)
        self.tab_reader = tk.Frame(self.notebook, bg=BG)
        self.tab_pdf = tk.Frame(self.notebook, bg=BG)
        self.tab_runner = tk.Frame(self.notebook, bg=BG)

        self.notebook.add(self.tab_vitrina, text="  📺 Vitrina de Skills  ")
        self.notebook.add(self.tab_reader, text="  📖 Lector de Skill (SKILL.md)  ")
        self.notebook.add(self.tab_pdf, text="  📄 Lector PDF Especializado  ")
        self.notebook.add(self.tab_runner, text="  ⚡ Acciones en Vivo  ")

        self._build_vitrina_tab()
        self._build_skill_reader_tab()
        self._build_pdf_reader_tab()
        self._build_runner_tab()

    # ------------------------------------------------------------------
    # Tab 0: Vitrina Visual TV / Pantallas (Sistema de Archivos de Skills)
    # ------------------------------------------------------------------

    def _build_vitrina_tab(self) -> None:
        nav = tk.Frame(self.tab_vitrina, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        nav.pack(fill="x", pady=(6, 8))

        self.nav_vitrinas = nav
        self.fila_ruta = tk.Frame(nav, bg=PANEL)
        self.fila_ruta.pack(side="top", fill="x")
        self.vitrina_back_btn = self._mk_btn(self.fila_ruta, "‹  Volver", self.vitrina_go_back, padx=10, pady=4, font_size=9)
        self.vitrina_back_btn.pack(side="left", padx=(8, 5), pady=6)
        self.vitrina_crumb_lbl = tk.Frame(self.fila_ruta, bg=PANEL)
        self.vitrina_actions_bar = tk.Frame(nav, bg=PANEL)
        self.vitrina_root_actions = tk.Frame(self.fila_ruta, bg=PANEL)
        self.vitrina_crumb_lbl.pack(side="left", fill="x", expand=True, padx=5)
        self.video_vitrina = None

        wrap = tk.Frame(self.tab_vitrina, bg=BG)
        wrap.pack(fill="both", expand=True)

        self.vitrina_canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0, bd=0)
        v_scroll = ttk.Scrollbar(wrap, orient="vertical", command=self.vitrina_canvas.yview)
        self.vitrina_inner = tk.Frame(self.vitrina_canvas, bg=BG)
        self.vitrina_window_id = self.vitrina_canvas.create_window((0, 0), window=self.vitrina_inner, anchor="nw")
        self.vitrina_canvas.configure(yscrollcommand=v_scroll.set)

        self.vitrina_canvas.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")

        self.vitrina_inner.bind(
            "<Configure>",
            lambda _e: self.vitrina_canvas.configure(scrollregion=self.vitrina_canvas.bbox("all")),
        )
        self.vitrina_canvas.bind("<Configure>", self._on_vitrina_resize)
        self.vitrina_canvas.bind("<Enter>", lambda _e: self._bind_mousewheel(True))
        self.vitrina_canvas.bind("<Leave>", lambda _e: self._bind_mousewheel(False))

    def _bind_mousewheel(self, bind: bool) -> None:
        if bind:
            self.root.bind_all("<MouseWheel>", self._on_vitrina_mousewheel)
        else:
            self.root.unbind_all("<MouseWheel>")

    def _on_vitrina_mousewheel(self, event: Any) -> None:
        try:
            self.vitrina_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass

    def _on_vitrina_resize(self, event: Any) -> None:
        self.vitrina_canvas.itemconfigure(self.vitrina_window_id, width=event.width)
        cols = max(1, (event.width - 20) // 282)
        if cols != self.vitrina_last_cols and self.vitrina_last_cols != 0:
            self.render_vitrina(force_cols=cols)

    def _back_from_tab(self, _event=None):
        if self.notebook.select() == str(self.tab_vitrina) and self.vitrina_category:
            self.vitrina_go_back()
            return "break"

    def vitrina_go_back(self) -> None:
        padre = (self.vitrina_category or "").rpartition("/")[0]
        self.enter_vitrina_category(padre)

    def enter_vitrina_category(self, category_name: str) -> None:
        clave = category_name.replace("\\", "/")
        nodo = self.vitrinas.por_clave.get(clave)
        if not nodo or not nodo.path.is_dir():
            self.refresh_all()
            self.show_toast("La carpeta cambió o ya no está disponible.", ok=False)
            return
        self.vitrina_category = nodo.clave or None
        self.render_vitrina()
        self.notebook.select(self.tab_vitrina)
        item = self.rutas_arbol.get(nodo.clave)
        if item:
            self.tree.item(item, open=True)
            self.tree.see(item)
            if self.tree.selection() != (item,):
                self.tree.selection_set(item)

    def _crumbs(self):
        barra = self.vitrina_crumb_lbl
        for w in barra.winfo_children():
            w.destroy()
        partes = (self.vitrina_category or "").split("/") if self.vitrina_category else []
        enlaces = [("Vitrina Principal", "")]
        for i, texto in enumerate(partes):
            enlaces.append((texto, "/".join(partes[:i + 1])))
        if len(enlaces) > 4:
            enlaces = [enlaces[0], ("…", enlaces[-3][1]), *enlaces[-2:]]
        for j, (titulo, clave) in enumerate(enlaces):
            actual = j == len(enlaces) - 1
            if j:
                tk.Label(barra, text=" › ", bg=PANEL, fg=MUTED, font=("Segoe UI", 12)).pack(side="left")
            texto = titulo if len(titulo) <= 29 else titulo[:26] + "…"
            if actual:
                self.vitrina_crumb_actual = tk.Label(barra, text=texto, bg=PANEL, fg=TEXT, font=("Segoe UI Bold", 10), anchor="w")
                self.vitrina_crumb_actual.pack(side="left")
            else:
                self._mk_btn(barra, texto, lambda c=clave: self.enter_vitrina_category(c),
                             bg=PANEL, fg=ACCENT, padx=3, pady=3, font_size=9).pack(side="left")

    def _abrir_video_local(self, relativo: str):
        archivo = video_local(relativo)
        if archivo:
            try:
                os.startfile(str(archivo))
                return
            except OSError:
                pass
        self.show_toast("No se pudo abrir el video de esta carpeta.", ok=False)

    def _presentar_carpeta(self, columnas: int) -> int:
        self.video_vitrina = None
        self.boton_qwen = None
        nodo = self.vitrinas.carpeta(self.vitrina_category)
        datos = nodo.info
        if not datos.get("descripcion"):
            return 0
        color = datos.get("acento", ACCENT)
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            color = ACCENT
        # La franja ocupa su propia fila, sin ensanchar las tarjetas.
        ancho = max(255, min(1080, columnas * 280 - 19))
        panel = tk.Frame(self.vitrina_inner, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        panel.grid(row=0, column=0, columnspan=columnas, padx=10, pady=(8, 5), sticky="nw")
        tk.Frame(panel, bg=color, width=4).pack(side="left", fill="y")
        cuerpo = tk.Frame(panel, bg=PANEL, padx=15, pady=11)
        cuerpo.pack(side="left", fill="both", expand=True)
        titulo = tk.Frame(cuerpo, bg=PANEL)
        titulo.pack(fill="x", anchor="w")
        boton = datos.get("video", "")
        if video_local(boton):
            self.video_vitrina = self._mk_btn(titulo, "▶  " + datos.get("boton", "Ver video")[:40],
                lambda p=boton: self._abrir_video_local(p), bg=ACCENT_SOFT, fg=ACCENT, padx=10, pady=5, font_size=9)
            self.video_vitrina.pack(side="right" if columnas > 1 else "bottom", anchor="w")
        tk.Label(titulo, bg=PANEL, fg=color, text=datos.get("titulo",nodo.titulo), font=("Segoe UI Bold",12),
                 wraplength=max(185,ancho - (230 if self.video_vitrina and columnas > 1 else 48)),
                 anchor="w", justify="left").pack(side="left")
        for campo,tono,tamano in [("descripcion",TEXT,10),("ejemplo","#b9c7db",9)]:
            if datos.get(campo):
                tk.Label(cuerpo, bg=PANEL, fg=tono, font=("Segoe UI",tamano), text=datos[campo],
                         wraplength=ancho-42, anchor="w", justify="left").pack(fill="x", anchor="w", pady=(5,0))
        if self.vitrina_category == "Agentes/Descomposición de tareas con restricciones":
            self.boton_qwen = self._mk_btn(cuerpo, "Usar Qwen", self._abrir_qwen, bg="#15493c", fg="#98f4d8", padx=14, pady=6, font_size=10)
            self.boton_qwen.pack(anchor="w", pady=(10, 0))
        return 1

    def _abrir_qwen(self) -> None:
        from panel_qwen import mostrar
        mostrar(self)

    def _build_vitrina_nav_actions(self) -> None:
        for barra in (self.vitrina_root_actions, self.vitrina_actions_bar):
            for w in barra.winfo_children():
                w.destroy()
            barra.pack_forget()
        self._crumbs()
        if self.vitrina_category is None:
            barra = self.vitrina_root_actions
            barra.pack(side="right", padx=8, pady=4, before=self.vitrina_crumb_lbl)
            self._mk_btn(barra, "+ Nueva Vitrina", self.create_new_vitrina, bg=ACCENT_SOFT, fg=ACCENT,
                         padx=10, pady=4, font_size=8).pack(side="left", padx=3)
            self._mk_btn(barra, "Abrir en Windows", self.open_desktop_skills_root, padx=8, pady=4, font_size=8).pack(side="left", padx=3)
            return
        barra = self.vitrina_actions_bar
        barra.pack(side="top", fill="x", padx=6, pady=(0,6))
        for texto,accion,bg,fg in (
            ("+ Carpeta", lambda: self.create_new_vitrina(self.vitrina_category), ACCENT_SOFT, ACCENT),
            ("+ Nuevo Skill", self.create_new_skill_in_category, ACCENT_SOFT, ACCENT),
            ("Agregar archivo", self.import_file_to_category, CARD, TEXT),
            ("Traer de IA", self.import_ai_skill_to_category, GREEN_SOFT, GREEN),
            ("Abrir en Windows", lambda: self._open_specific_folder(self.vitrinas.carpeta(self.vitrina_category).path), CARD, TEXT),
        ):
            self._mk_btn(barra,texto,accion,bg=bg,fg=fg,padx=9,pady=4,font_size=8).pack(side="left", padx=3)

    def render_vitrina(self, force_cols: int | None = None) -> None:
        for w in self.vitrina_inner.winfo_children():
            w.destroy()
        self.vitrina_photo_refs.clear()
        self.vitrina_cards_count = 0

        self._build_vitrina_nav_actions()
        q = self.sidebar_search_var.get().strip().lower()

        if self.vitrina_category is None:
            self.vitrina_back_btn.configure(state="disabled")
            cards = self._collect_root_vitrina_cards(q)
        else:
            self.vitrina_back_btn.configure(state="normal")
            cards = self._collect_category_vitrina_cards(self.vitrina_category, q)

        cw = self.vitrina_canvas.winfo_width()
        cols = force_cols if force_cols else (max(1, (cw - 20) // 282) if cw > 100 else 3)
        self.vitrina_last_cols = cols
        fila_inicial = self._presentar_carpeta(cols)

        if not cards:
            empty = tk.Frame(self.vitrina_inner, bg=CARD, highlightthickness=1, highlightbackground=BORDER, padx=26, pady=24)
            empty.grid(row=fila_inicial, column=0, padx=20, pady=20, sticky="w")
            tk.Label(
                empty,
                text=("No hay resultados en esta carpeta." if q else
                      "La carpeta está vacía. Creá una subcarpeta o agregá una skill." if self.vitrina_category else
                      "Creá la primera carpeta con + Nueva Vitrina."),
                bg=CARD, fg=MUTED, font=("Segoe UI", 10), justify="left",
            ).pack()
            return

        for idx, card_spec in enumerate(cards):
            r, c = divmod(idx, cols)
            self._create_tv_card_widget(self.vitrina_inner, card_spec, r + fila_inicial, c)
            self.vitrina_cards_count += 1

        self.vitrina_canvas.yview_moveto(0.0)

    def _collect_root_vitrina_cards(self, query: str) -> list[dict[str, Any]]:
        return self._collect_category_vitrina_cards("", query)

    def _collect_category_vitrina_cards(self, category_name: str, query: str) -> list[dict[str, Any]]:
        cards: list[dict[str, Any]] = []
        for nodo in self.vitrinas.visibles(category_name, query):
            item = nodo.path
            if nodo.clase == "category":
                meta_key = "cat:" + nodo.clave
                accent = nodo.info.get("acento", GREEN if "memoria" in item.name.lower() else ACCENT)
                if not re.fullmatch(r"#[0-9a-fA-F]{6}", accent):
                    accent = ACCENT
                cards.append({
                    "kind": "category", "title": nodo.titulo, "subtitle": nodo.resumen(),
                    "meta_key": meta_key, "cover_path": self.vitrina_meta.get(meta_key),
                    "accent": accent, "glyph": "TV", "path": item, "action_label": "Entrar",
                    "open_fn": lambda cn=nodo.clave: self.enter_vitrina_category(cn), "folder_for_ico": item,
                })
            elif nodo.clase == "skill":
                meta_key = "skill:" + nodo.clave
                scripts = len(list((item / "scripts").glob("*.py")))
                sub = "SKILL.md" + (f" · {scripts} script" + ("s" if scripts > 1 else "") if scripts else "")
                sub += f" · {nodo.pdf} PDF" if nodo.pdf else ""
                cards.append({
                    "kind": "skill", "title": nodo.titulo, "subtitle": sub, "meta_key": meta_key,
                    "cover_path": self.vitrina_meta.get(meta_key), "accent": ACCENT, "glyph": "AI",
                    "path": item, "action_label": "Abrir Skill",
                    "open_fn": lambda sd=item, cn=category_name: self._open_skill_from_vitrina(sd, cn),
                    "folder_for_ico": None,
                })
            elif item.is_file() and item.suffix.lower() == ".pdf":
                meta_key = f"file:{category_name}/{item.name}"
                cards.append({
                    "kind": "pdf",
                    "title": item.name,
                    "subtitle": f"PDF · {human_size(item.stat().st_size)}",
                    "meta_key": meta_key,
                    "cover_path": self.vitrina_meta.get(meta_key),
                    "accent": INDIGO,
                    "glyph": "PDF",
                    "path": item,
                    "action_label": "Leer PDF",
                    "open_fn": lambda p=item: self.load_pdf(p, switch_tab=True),
                    "folder_for_ico": None,
                })
            elif item.is_file() and item.suffix.lower() in (".md", ".txt", ".py"):
                meta_key = f"file:{category_name}/{item.name}"
                cards.append({
                    "kind": "doc",
                    "title": item.name,
                    "subtitle": f"{item.suffix.upper().lstrip('.')} · {human_size(item.stat().st_size)}",
                    "meta_key": meta_key,
                    "cover_path": self.vitrina_meta.get(meta_key),
                    "accent": AMBER,
                    "glyph": item.suffix.upper().lstrip("."),
                    "path": item,
                    "action_label": "Leer",
                    "open_fn": lambda p=item: self._open_doc_file(p),
                    "folder_for_ico": None,
                })
        return cards

    def _create_tv_card_widget(self, parent: tk.Widget, spec: dict[str, Any], row: int, col: int) -> None:
        card = tk.Frame(
            parent,
            bg=CARD,
            width=260,
            height=252,
            highlightthickness=1,
            highlightbackground=BORDER,
            cursor="hand2",
        )
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nw")
        card.grid_propagate(False)
        card.pack_propagate(False)

        # Pantalla TV renderizada con Pillow
        if HAS_PIL:
            photo = make_tv_screen_image(spec["cover_path"], spec["accent"], spec["glyph"], spec["subtitle"])
            self.vitrina_photo_refs.append(photo)
            screen_lbl = tk.Label(card, image=photo, bg=CARD, bd=0)
        else:
            screen_lbl = tk.Label(
                card, text=f"[ {spec['glyph']} ]", bg=CODE_BG, fg=spec["accent"],
                font=("Segoe UI Bold", 18), width=20, height=5,
                highlightthickness=2, highlightbackground=spec["accent"],
            )
        screen_lbl.pack(pady=(8, 4))

        # Titulo y subtitulo
        title_lbl = tk.Label(
            card, text=spec["title"], bg=CARD, fg=TEXT, font=("Segoe UI Bold", 9),
            anchor="center", wraplength=238, justify="center",
        )
        title_lbl.pack(fill="x", padx=8)
        sub_lbl = tk.Label(
            card, text=spec["subtitle"], bg=CARD, fg=MUTED, font=("Segoe UI", 8), anchor="center",
        )
        sub_lbl.pack(fill="x", padx=8, pady=(1, 4))

        # Botones compactos inferiores propios de ESTA tarjeta / skill
        brow = tk.Frame(card, bg=CARD)
        brow.pack(fill="x", padx=8, pady=(0, 6), side="bottom")
        if spec["kind"] == "skill":
            self._mk_btn(
                brow, "Abrir", spec["open_fn"],
                bg=ACCENT_SOFT, fg=spec["accent"], padx=7, pady=2, font_size=8
            ).pack(side="left", fill="x", expand=True, padx=(0, 3))
            self._mk_btn(
                brow, "📋 Copiar", lambda s=spec: self.copy_card_ctrl_v(s),
                bg=GREEN_SOFT, fg=GREEN, active_bg="#18402e", padx=7, pady=2, font_size=8
            ).pack(side="left", padx=(0, 3))
            self._mk_btn(
                brow, "📦", lambda s=spec: self._copy_specific_skill_zip(Path(s["path"])),
                bg=PANEL, fg=TEXT, padx=6, pady=2, font_size=8
            ).pack(side="left", padx=(0, 3))
            self._mk_btn(
                brow, "🖼️", lambda s=spec: self.choose_cover_for_card(s),
                bg=PANEL, fg=TEXT, padx=6, pady=2, font_size=8
            ).pack(side="left")
        else:
            self._mk_btn(
                brow, spec["action_label"], spec["open_fn"],
                bg=ACCENT_SOFT, fg=spec["accent"], padx=8, pady=2, font_size=8
            ).pack(side="left", fill="x", expand=True, padx=(0, 3))
            self._mk_btn(
                brow, "📋", lambda s=spec: self.copy_card_ctrl_v(s),
                bg=GREEN_SOFT, fg=GREEN, active_bg="#18402e", padx=7, pady=2, font_size=8
            ).pack(side="left", padx=(0, 3))
            self._mk_btn(
                brow, "🖼️ Ícono", lambda s=spec: self.choose_cover_for_card(s),
                bg=PANEL, fg=TEXT, padx=7, pady=2, font_size=8
            ).pack(side="left")

        # Doble clic abre y clic derecho muestra menu contextual de ESE skill/item
        def on_enter(_e: Any) -> None:
            card.configure(highlightbackground=spec["accent"])

        def on_leave(_e: Any) -> None:
            card.configure(highlightbackground=BORDER)

        for widget in (card, screen_lbl, title_lbl, sub_lbl):
            widget.bind("<Double-Button-1>", lambda _e, fn=spec["open_fn"]: fn())
            widget.bind("<Button-3>", lambda e, s=spec: self._show_card_context_menu(e, s))
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

    def _open_skill_from_vitrina(self, skill_dir: Path, category_name: str) -> None:
        info = {
            "type": "skill",
            "name": skill_dir.name,
            "skill_dir": skill_dir,
            "skill_md": skill_dir / "SKILL.md",
            "category": category_name,
        }
        self._load_skill_node(info)
        self.notebook.select(self.tab_reader)

    def _volver_a_guia(self):
        origen = getattr(self, "_guia_previa", None)
        if origen:
            self._load_skill_node(origen)

    def _open_doc_file(self, file_path: Path) -> None:
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            if self.current_skill and self.current_skill.get("skill_dir") and file_path.is_relative_to(self.current_skill["skill_dir"]):
                self._guia_previa = self.current_skill
                self.volver_a_skill.pack(side="right", padx=(0, 2))
            else:
                self._guia_previa = None
                self.volver_a_skill.pack_forget()
            self.current_skill = None
            self.ejecutar_qwen_lector.pack_forget()
            self.skill_title_lbl.configure(text=file_path.name)
            self.skill_desc_lbl.configure(text=str(file_path))
            self.sync_pill.configure(text=file_path.suffix.upper().lstrip("."), bg=AMBER_SOFT, fg=AMBER)
            if file_path.suffix.lower() == ".py":
                self.render_markdown(f"```python\n{content}\n```")
            else:
                self.render_markdown(content)
            self.notebook.select(self.tab_reader)
        except Exception as exc:
            messagebox.showerror("Error abriendo archivo", str(exc))

    def choose_cover_for_card(self, spec: dict[str, Any]) -> None:
        chosen = filedialog.askopenfilename(
            title=f"Elegir imagen o ícono para '{spec['title']}'",
            filetypes=[("Imágenes e íconos", "*.png *.jpg *.jpeg *.webp *.ico *.bmp"), ("Todos", "*.*")],
        )
        if not chosen:
            return
        saved = save_cover_and_optional_ico(
            Path(chosen), spec["meta_key"], folder_for_ico=spec.get("folder_for_ico")
        )
        if saved:
            self.vitrina_meta[spec["meta_key"]] = str(saved)
            save_vitrina_meta(self.vitrina_meta)
            self.render_vitrina()

    def create_new_vitrina(self, padre: str | None = None) -> None:
        name = simpledialog.askstring("Nueva carpeta" if padre else "Nueva Vitrina",
                                      "Nombre de la carpeta" if padre else "Nombre de la vitrina")
        if not name:
            return
        clean = name.strip()
        target = self.vitrinas.destino(padre, clean)
        if target is None:
            self.show_toast("Elegí un nombre válido para esta carpeta.", ok=False)
            return
        try:
            target.mkdir(exist_ok=False)
        except FileExistsError:
            self.show_toast("Ya existe una carpeta o un archivo con ese nombre.", ok=False)
            return
        except OSError as exc:
            self.show_toast(str(exc), ok=False)
            return
        clave = target.relative_to(DESKTOP_SKILLS_DIR.resolve()).as_posix()
        pick = messagebox.askyesno(
            "Imagen o ícono",
            f"Se creó la vitrina '{clean}'.\n\n¿Quieres elegir ahora una imagen o ícono personalizado para su pantalla y carpeta?",
        )
        if pick:
            chosen = filedialog.askopenfilename(
                title=f"Imagen / ícono para '{clean}'",
                filetypes=[("Imágenes e íconos", "*.png *.jpg *.jpeg *.webp *.ico *.bmp"), ("Todos", "*.*")],
            )
            if chosen:
                saved = save_cover_and_optional_ico(Path(chosen), f"cat:{clave}", folder_for_ico=target)
                if saved:
                    self.vitrina_meta[f"cat:{clave}"] = str(saved)
                    save_vitrina_meta(self.vitrina_meta)
        self.vitrina_category = padre or None
        if self.sidebar_search_var.get():
            self.sidebar_search_var.set("")
        self.reload_tree(select_default=False)
        self.render_vitrina()

    def create_new_skill_in_category(self) -> None:
        if not self.vitrina_category:
            return
        raw_name = simpledialog.askstring("Nuevo Skill", f"Nombre del skill dentro de '{self.vitrina_category}':")
        if not raw_name:
            return
        slug = slugify(raw_name)
        sdir = self.vitrinas.destino(self.vitrina_category, slug)
        if sdir is None or sdir.exists():
            self.show_toast("Elegí un nombre nuevo y válido para la skill.", ok=False)
            return
        try:
            sdir.mkdir()
        except OSError as exc:
            self.show_toast(str(exc), ok=False)
            return
        md_file = sdir / "SKILL.md"
        if not md_file.exists():
            md_file.write_text(
                f"---\nname: {slug}\ndescription: >-\n  Describe brevemente qué hace {raw_name} y cuándo debe activarse.\n---\n\n"
                f"# {raw_name}\n\n## Resumen\nEscribe aquí las instrucciones paso a paso de tu skill.\n",
                encoding="utf-8",
            )
        self.reload_tree(select_default=False)
        self.render_vitrina()
        self._open_skill_from_vitrina(sdir, self.vitrina_category)
        self.toggle_md_edit_mode()

    def import_file_to_category(self) -> None:
        if not self.vitrina_category:
            return
        cat_dir = DESKTOP_SKILLS_DIR / self.vitrina_category
        chosen = filedialog.askopenfilename(
            title=f"Agregar PDF, Markdown o script a '{self.vitrina_category}'",
            filetypes=[("Skills y docs", "*.pdf *.md *.txt *.py"), ("Todos", "*.*")],
        )
        if not chosen:
            return
        src = Path(chosen)
        dst = self.vitrinas.destino(self.vitrina_category, src.name)
        if dst is None or src.name.lower() == "skill.md":
            self.show_toast("Para agregar SKILL.md usá + Nuevo Skill.", ok=False)
            return
        try:
            if dst.exists():
                self.show_toast("Ya existe un archivo con ese nombre en la carpeta.", ok=False)
                return
            shutil.copy2(src, dst)
            self.reload_tree(select_default=False)
            self.render_vitrina()
        except Exception as exc:
            messagebox.showerror("Error importando archivo", str(exc))

    def import_ai_skill_to_category(self) -> None:
        if not self.vitrina_category:
            return
        seen: dict[str, Path] = {}
        for r in AI_SKILL_ROOTS:
            if not r.is_dir():
                continue
            for sd in sorted(r.iterdir()):
                if sd.is_dir() and (sd / "SKILL.md").is_file() and sd.name not in seen:
                    seen[sd.name] = sd
        if not seen:
            messagebox.showinfo("Sin skills", "No se encontraron skills instalados en las rutas de IA.")
            return

        win = tk.Toplevel(self.root)
        win.title(f"Traer skill de agentes IA → {self.vitrina_category}")
        win.geometry("460x420")
        win.configure(bg=PANEL)
        tk.Label(
            win, text="Selecciona un skill instalado para copiarlo a esta vitrina:",
            bg=PANEL, fg=TEXT, font=("Segoe UI Semibold", 9), padx=12, pady=10
        ).pack(fill="x")
        lb = tk.Listbox(
            win, bg=CODE_BG, fg=TEXT, selectbackground=ACCENT_SOFT, selectforeground=ACCENT,
            font=("Segoe UI", 9), relief="flat", highlightthickness=1, highlightbackground=BORDER
        )
        lb.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        names = sorted(seen)
        for nm in names:
            lb.insert("end", nm)

        def do_copy() -> None:
            sel = lb.curselection()
            if not sel:
                return
            nm = names[sel[0]]
            src = seen[nm]
            dst = self.vitrinas.destino(self.vitrina_category, nm)
            try:
                if dst is None or dst.exists():
                    self.show_toast("Elegí otra carpeta. Ya hay un elemento con ese nombre o el destino cambió.", ok=False)
                    return
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "desktop.ini", ".git"))
                win.destroy()
                self.reload_tree(select_default=False)
                self.render_vitrina()
                messagebox.showinfo("Skill agregado", f"'{nm}' se agregó a '{self.vitrina_category}'.")
            except Exception as exc:
                messagebox.showerror("Error copiando skill", str(exc))

        self._mk_btn(win, "Agregar a esta vitrina", do_copy, bg=GREEN_SOFT, fg=GREEN, padx=14, pady=6).pack(
            pady=(0, 12)
        )

    def open_desktop_skills_root(self) -> None:
        DESKTOP_SKILLS_DIR.mkdir(parents=True, exist_ok=True)
        os.startfile(str(DESKTOP_SKILLS_DIR))

    # ------------------------------------------------------------------
    # Tab 1: Lector Especializado de SKILL.md + Editor
    # ------------------------------------------------------------------

    def _build_skill_reader_tab(self) -> None:
        # Barra propia DEL SKILL ABIERTO (solo visible dentro de Lector de Skill)
        shdr = tk.Frame(self.tab_reader, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        shdr.pack(fill="x", pady=(6, 4))

        sh_left = tk.Frame(shdr, bg=CARD)
        sh_left.pack(fill="x", padx=12, pady=(7, 2))
        trow = tk.Frame(sh_left, bg=CARD)
        trow.pack(fill="x")
        self.skill_title_lbl = tk.Label(trow, text="Selecciona un skill", bg=CARD, fg=TEXT, font=("Segoe UI Bold", 11), anchor="w")
        self.skill_title_lbl.pack(side="left")
        self.sync_pill = tk.Label(trow, text="", bg=ACCENT_SOFT, fg=ACCENT, font=("Segoe UI Semibold", 8), padx=7, pady=1)
        self.sync_pill.pack(side="left", padx=(8, 0))
        self.ejecutar_qwen_lector = self._mk_btn(trow, "Usar Qwen", self._abrir_qwen, bg="#15493c", fg="#98f4d8", font_size=9)
        self.skill_desc_lbl = tk.Label(
            sh_left, text="Abre un skill desde la Vitrina o el panel izquierdo.",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8), anchor="w", justify="left", wraplength=500
        )
        self.skill_desc_lbl.pack(fill="x", pady=(2, 0))

        sh_act = tk.Frame(shdr, bg=CARD)
        self.acciones_lector = sh_act
        sh_act.pack(fill="x", padx=10, pady=(3, 7))
        def ajustar_descripcion(event):
            ancho = max(250, event.width - 10)
            if int(self.skill_desc_lbl.cget("wraplength")) != ancho:
                self.skill_desc_lbl.configure(wraplength=ancho)
        sh_left.bind("<Configure>", ajustar_descripcion)
        self.volver_a_skill = self._mk_btn(
            sh_act, "‹ Volver a la guía", self._volver_a_guia,
            bg=ACCENT_SOFT, fg=ACCENT, padx=8, pady=3, font_size=8
        )
        self._mk_btn(
            sh_act, "📋 Copiar Skill (Ctrl+V)", self.copy_active_files_ctrl_v,
            bg=GREEN_SOFT, fg=GREEN, active_bg="#18402e", padx=9, pady=3, font_size=8
        ).pack(side="left", padx=2)
        self._mk_btn(
            sh_act, "📦 .ZIP", self.copy_active_zip_ctrl_v,
            bg=PANEL, fg=TEXT, padx=7, pady=3, font_size=8
        ).pack(side="left", padx=2)
        self._mk_btn(
            sh_act, "🔗 Referencia", self.copy_skill_prompt,
            bg=PANEL, fg=TEXT, padx=7, pady=3, font_size=8
        ).pack(side="left", padx=2)
        self._mk_btn(
            sh_act, "📂 Carpeta", self.open_current_folder,
            bg=PANEL, fg=TEXT, padx=7, pady=3, font_size=8
        ).pack(side="left", padx=2)
        self._mk_btn(
            sh_act, "🔄 Sync 5 IA", self.sync_current_skill_to_all_roots,
            bg=ACCENT_SOFT, fg=ACCENT, padx=8, pady=3, font_size=8
        ).pack(side="left", padx=(2, 0))

        tb = tk.Frame(self.tab_reader, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        tb.pack(fill="x", pady=(0, 6))

        self._mk_btn(tb, "A-", lambda: self._zoom_md(-1), padx=8, pady=3).pack(side="left", padx=(8, 3), pady=6)
        self._mk_btn(tb, "A+", lambda: self._zoom_md(1), padx=8, pady=3).pack(side="left", padx=3, pady=6)

        tk.Label(tb, text="Buscar:", bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(14, 4))
        self.md_search_var = tk.StringVar()
        me = tk.Entry(
            tb, textvariable=self.md_search_var, bg=CODE_BG, fg=TEXT,
            insertbackground=ACCENT, relief="flat", width=22, font=("Segoe UI", 9)
        )
        me.pack(side="left", ipady=3)
        me.bind("<Return>", lambda _e: self.search_in_md())
        self._mk_btn(tb, "Buscar", self.search_in_md, padx=8, pady=3).pack(side="left", padx=4)
        self.md_match_lbl = tk.Label(tb, text="", bg=PANEL, fg=AMBER, font=("Segoe UI", 8))
        self.md_match_lbl.pack(side="left", padx=6)

        self.md_save_btn = self._mk_btn(tb, "💾 Guardar cambios", self.save_md_edits, bg=GREEN_SOFT, fg=GREEN, padx=10, pady=3)
        self.md_edit_btn = self._mk_btn(tb, "✏️ Editar", self.toggle_md_edit_mode, bg=CARD, fg=TEXT, padx=10, pady=3)
        self.md_edit_btn.pack(side="right", padx=8, pady=6)

        pw = tk.PanedWindow(self.tab_reader, orient="horizontal", bg=BORDER, sashwidth=2, bd=0)
        pw.pack(fill="both", expand=True)

        toc_frame = tk.Frame(pw, bg=PANEL, width=230)
        pw.add(toc_frame, minsize=170, width=230)
        tk.Label(toc_frame, text="ÍNDICE / SECCIONES", bg=PANEL, fg=MUTED, font=("Segoe UI Semibold", 8), anchor="w").pack(
            fill="x", padx=10, pady=(10, 4)
        )
        self.toc_list = tk.Listbox(
            toc_frame, bg=PANEL, fg=TEXT, selectbackground=ACCENT_SOFT, selectforeground=ACCENT,
            activestyle="none", borderwidth=0, highlightthickness=0, font=("Segoe UI", 9)
        )
        self.toc_list.pack(fill="both", expand=True, padx=6, pady=(0, 8))
        self.toc_list.bind("<<ListboxSelect>>", self._on_toc_click)

        text_wrap = tk.Frame(pw, bg=BG)
        pw.add(text_wrap, minsize=400)
        self.md_text = tk.Text(
            text_wrap, wrap="word", bg=BG, fg=TEXT, insertbackground=ACCENT,
            relief="flat", padx=24, pady=16, spacing1=3, spacing2=2, spacing3=4,
            font=("Segoe UI", self.md_font_size),
        )
        md_scroll = ttk.Scrollbar(text_wrap, orient="vertical", command=self.md_text.yview)
        self.md_text.configure(yscrollcommand=md_scroll.set)
        self.md_text.pack(side="left", fill="both", expand=True)
        md_scroll.pack(side="right", fill="y")
        self._configure_md_tags()

    def _configure_md_tags(self) -> None:
        sz = self.md_font_size
        self.md_text.tag_configure(
            "yaml_box", background=CARD, foreground=INDIGO, font=("Consolas", max(9, sz - 1)),
            lmargin1=10, lmargin2=10, rmargin=10
        )
        self.md_text.tag_configure("h1", foreground=ACCENT, font=("Segoe UI Bold", sz + 7), spacing1=10, spacing3=4)
        self.md_text.tag_configure("h2", foreground="#7dd3fc", font=("Segoe UI Bold", sz + 3), spacing1=14, spacing3=3)
        self.md_text.tag_configure("h3", foreground=INDIGO, font=("Segoe UI Bold", sz + 1), spacing1=10, spacing3=2)
        self.md_text.tag_configure("hr", foreground=BORDER, font=("Segoe UI", max(7, sz - 3)))
        self.md_text.tag_configure("bold", foreground="#f8fafc", font=("Segoe UI Bold", sz))
        self.md_text.tag_configure("inline_code", background=CARD, foreground="#7dd3fc", font=("Consolas", max(9, sz - 1)))
        self.md_text.tag_configure(
            "code_block", background=CODE_BG, foreground="#cbd5e1", font=("Consolas", max(9, sz - 1)),
            lmargin1=16, lmargin2=16, rmargin=12
        )
        self.md_text.tag_configure(
            "callout", background=ACCENT_SOFT, foreground="#dbeafe", font=("Segoe UI", sz),
            lmargin1=16, lmargin2=16, rmargin=12
        )
        self.md_text.tag_configure(
            "table_hdr", background=CARD, foreground=ACCENT, font=("Consolas", max(8, sz - 2), "bold"),
            lmargin1=8, lmargin2=8
        )
        self.md_text.tag_configure(
            "table_row", background="#121826", foreground=TEXT, font=("Consolas", max(8, sz - 2)),
            lmargin1=8, lmargin2=8
        )
        self.md_text.tag_configure("bullet", lmargin1=18, lmargin2=32)
        self.md_text.tag_configure("md_link", foreground=ACCENT, underline=True)
        self.md_text.tag_configure("search_hit", background=HIGHLIGHT_BG, foreground=HIGHLIGHT_FG)

    def _destino_de_lectura(self, destino):
        from urllib.parse import unquote, urlparse
        try:
            url = urlparse(destino.strip("<>"))
            if url.netloc or url.query or url.params:
                return None
            if url.scheme == "file":
                video = Path(unquote(url.path).lstrip("/"))
                raiz = Path.home() / "Videos"
                if video.is_relative_to(raiz):
                    rel = video.relative_to(raiz).as_posix()
                    if video_local(rel):
                        return lambda: self._abrir_video_local(rel)
                return None
            if url.scheme or not self.current_skill or not self.current_skill.get("skill_dir"):
                return None
            relarchivo = Path(unquote(url.path))
            if relarchivo.anchor or ".." in relarchivo.parts or ":" in str(relarchivo):
                return None
            raiz = Path(self.current_skill["skill_dir"]).resolve(strict=True)
            ruta = (raiz / relarchivo).resolve(strict=True)
            if ruta.is_relative_to(raiz) and ruta.is_file():
                if ruta.suffix.lower() in {".py", ".md", ".txt"} and ruta.stat().st_size <= 5*1024**2:
                    return lambda: self._open_doc_file(ruta)
                if ruta.suffix.lower()==".pdf":
                    return lambda: self.load_pdf(ruta, switch_tab=True)
        except (ValueError, OSError, RuntimeError):
            return None
        return None

    def _pulsar_enlace(self, evento):
        if self.edit_mode:
            return
        for tag in self.md_text.tag_names(f"@{evento.x},{evento.y}"):
            funcion = self._enlaces_locales.get(tag)
            if funcion:
                funcion()
                return "break"

    def _insert_inline_md(self, line: str, base_tags: tuple[str, ...] = ()) -> None:
        pos = 0
        for m in INLINE_MD_RE.finditer(line):
            if m.start() > pos:
                self.md_text.insert("end", line[pos : m.start()], base_tags)
            tok = m.group(0)
            if tok.startswith("[") and "](" in tok and tok.endswith(")"):
                label = tok[1 : tok.index("](")].replace("`", "")
                destino = tok[tok.index("](")+2:-1]
                ejecutar = self._destino_de_lectura(destino)
                if ejecutar:
                    id_local = "interno_" + str(len(self._enlaces_locales))
                    self._enlaces_locales[id_local] = ejecutar
                    self.md_text.insert("end", label, base_tags + ("md_link", id_local))
                else:
                    self.md_text.insert("end", label, base_tags + ("md_link",))
            elif tok.startswith("**") and tok.endswith("**"):
                inner = tok[2:-2].replace("`", "")
                self.md_text.insert("end", inner, base_tags + ("bold",))
            elif tok.startswith("`") and tok.endswith("`"):
                self.md_text.insert("end", f" {tok[1:-1]} ", base_tags + ("inline_code",))
            pos = m.end()
        if pos < len(line):
            self.md_text.insert("end", line[pos:], base_tags)

    def render_markdown(self, raw_text: str) -> None:
        self.current_raw_md = raw_text
        self.edit_mode = False
        self.md_save_btn.pack_forget()
        self.md_edit_btn.configure(text="✏️ Editar")
        self.md_match_lbl.configure(text="")

        self.md_text.configure(state="normal")
        self.md_text.delete("1.0", "end")
        self.toc_list.delete(0, "end")
        self.toc_entries.clear()
        for nombre in getattr(self, "_enlaces_locales", {}):
            self.md_text.tag_delete(nombre)
        self._enlaces_locales = {}
        self.md_text.configure(cursor="xterm")
        self._configure_md_tags()

        meta, body = parse_frontmatter(raw_text)
        if meta:
            self.md_text.insert("end", f"  SKILL: {meta.get('name', '—')}\n  {meta.get('description', '')}\n", ("yaml_box",))
            self.md_text.insert("end", "\n")

        lines = body.splitlines()
        i = 0
        in_code = False
        toc_idx = 0
        while i < len(lines):
            ln = lines[i]
            if ln.strip().startswith("```"):
                in_code = not in_code
                i += 1
                continue
            if in_code:
                self.md_text.insert("end", ln + "\n", ("code_block",))
                i += 1
                continue
            stripped = ln.strip()
            if not stripped:
                self.md_text.insert("end", "\n")
                i += 1
                continue
            if re.fullmatch(r"[-*_]{3,}", stripped):
                self.md_text.insert("end", "─" * 78 + "\n", ("hr",))
                i += 1
                continue
            if stripped.startswith("|") and stripped.endswith("|") and "|" in stripped[1:-1]:
                tbl_lines = []
                while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                    tbl_lines.append(lines[i])
                    i += 1
                for row_txt, is_hdr in format_table_block(tbl_lines):
                    self.md_text.insert("end", " " + row_txt + " \n", ("table_hdr" if is_hdr else "table_row",))
                self.md_text.insert("end", "\n")
                continue
            if stripped.startswith("# "):
                title = stripped[2:].strip().replace("`", "")
                mark = f"toc_{toc_idx}"; toc_idx += 1
                self.md_text.mark_set(mark, "end-1c"); self.md_text.mark_gravity(mark, "left")
                self.md_text.insert("end", title + "\n", ("h1",))
                self.md_text.insert("end", "━" * 58 + "\n", ("hr",))
                self.toc_entries.append((title, mark)); self.toc_list.insert("end", title)
                i += 1; continue
            if stripped.startswith("## "):
                title = stripped[3:].strip().replace("`", "")
                mark = f"toc_{toc_idx}"; toc_idx += 1
                self.md_text.mark_set(mark, "end-1c"); self.md_text.mark_gravity(mark, "left")
                self.md_text.insert("end", title + "\n", ("h2",))
                self.toc_entries.append(("  • " + title, mark)); self.toc_list.insert("end", "  • " + title)
                i += 1; continue
            if stripped.startswith("### "):
                title = stripped[4:].strip().replace("`", "")
                mark = f"toc_{toc_idx}"; toc_idx += 1
                self.md_text.mark_set(mark, "end-1c"); self.md_text.mark_gravity(mark, "left")
                self.md_text.insert("end", title + "\n", ("h3",))
                self.toc_entries.append(("    ◦ " + title, mark)); self.toc_list.insert("end", "    ◦ " + title)
                i += 1; continue
            if stripped.startswith("> "):
                self._insert_inline_md("▎ " + stripped[2:] + "\n", ("callout",))
                i += 1; continue
            if re.match(r"^[-*]\s+", stripped):
                self._insert_inline_md("• " + re.sub(r"^[-*]\s+", "", stripped) + "\n", ("bullet",))
                i += 1; continue
            m_num = re.match(r"^(\d+\.)\s+(.*)$", stripped)
            if m_num:
                self._insert_inline_md(f"{m_num.group(1)} {m_num.group(2)}\n", ("bullet",))
                i += 1; continue
            self._insert_inline_md(ln + "\n")
            i += 1

        self.md_text.configure(state="disabled")
        self.md_text.yview_moveto(0.0)

    def _zoom_md(self, delta: int) -> None:
        self.md_font_size = max(8, min(20, self.md_font_size + delta))
        if self.edit_mode:
            self.md_text.configure(font=("Consolas", self.md_font_size))
        else:
            self.render_markdown(self.current_raw_md)

    def _on_toc_click(self, _event: Any = None) -> None:
        sel = self.toc_list.curselection()
        if sel and 0 <= sel[0] < len(self.toc_entries):
            mark = self.toc_entries[sel[0]][1]
            try:
                self.md_text.see(mark)
                self.md_text.yview(self.md_text.index(f"{mark} linestart"))
            except Exception:
                pass

    def search_in_md(self) -> None:
        q = self.md_search_var.get().strip()
        self.md_text.tag_remove("search_hit", "1.0", "end")
        if not q:
            self.md_match_lbl.configure(text="")
            return
        start = "1.0"; count = 0; first_pos = None
        while True:
            pos = self.md_text.search(q, start, stopindex="end", nocase=True)
            if not pos:
                break
            end = f"{pos}+{len(q)}c"
            self.md_text.tag_add("search_hit", pos, end)
            if first_pos is None:
                first_pos = pos
            count += 1; start = end
        self.md_match_lbl.configure(text=f"{count} coincidencias")
        if first_pos:
            self.md_text.see(first_pos)

    def toggle_md_edit_mode(self) -> None:
        if not self.current_skill or not self.current_skill.get("skill_md"):
            return
        if not self.edit_mode:
            self.edit_mode = True
            self.md_text.configure(state="normal", font=("Consolas", max(9, self.md_font_size - 1)))
            self.md_text.delete("1.0", "end")
            self.md_text.insert("1.0", self.current_raw_md)
            self.md_edit_btn.configure(text="✖ Cancelar")
            self.md_save_btn.pack(side="right", padx=(0, 6), pady=6)
        else:
            self.render_markdown(self.current_raw_md)

    def save_md_edits(self) -> None:
        if not self.current_skill or not self.current_skill.get("skill_md"):
            return
        md_path: Path = self.current_skill["skill_md"]
        new_content = self.md_text.get("1.0", "end-1c")
        try:
            md_path.write_text(new_content, encoding="utf-8")
            self.render_markdown(new_content)
            self._update_header_from_md(new_content)
            messagebox.showinfo("Guardado", f"Cambios guardados en:\n{md_path}")
        except Exception as exc:
            messagebox.showerror("Error al guardar", str(exc))

    # ------------------------------------------------------------------
    # Tab 2: Lector PDF Especializado (pypdf)
    # ------------------------------------------------------------------

    def _build_pdf_reader_tab(self) -> None:
        tb = tk.Frame(self.tab_pdf, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        tb.pack(fill="x", pady=(6, 4))

        self._mk_btn(tb, "📂 Abrir PDF...", self.open_pdf_dialog, bg=ACCENT_SOFT, fg=ACCENT, padx=10, pady=3).pack(
            side="left", padx=(8, 8), pady=6
        )
        self._mk_btn(tb, "◀ Anterior", lambda: self._pdf_goto_delta(-1), padx=8, pady=3).pack(side="left", padx=2)
        self.pdf_page_var = tk.StringVar(value="0")
        pe = tk.Entry(
            tb, textvariable=self.pdf_page_var, bg=CODE_BG, fg=TEXT, insertbackground=ACCENT,
            relief="flat", width=4, justify="center", font=("Segoe UI", 9)
        )
        pe.pack(side="left", padx=4, ipady=3)
        pe.bind("<Return>", self._pdf_jump_entry)
        self.pdf_total_lbl = tk.Label(tb, text="/ 0", bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
        self.pdf_total_lbl.pack(side="left", padx=(0, 4))
        self._mk_btn(tb, "Siguiente ▶", lambda: self._pdf_goto_delta(1), padx=8, pady=3).pack(side="left", padx=2)

        self._mk_btn(tb, "A-", lambda: self._pdf_zoom(-1), padx=7, pady=3).pack(side="left", padx=(10, 2))
        self._mk_btn(tb, "A+", lambda: self._pdf_zoom(1), padx=7, pady=3).pack(side="left", padx=2)

        tk.Label(tb, text="Buscar:", bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(12, 4))
        self.pdf_search_var = tk.StringVar()
        pse = tk.Entry(
            tb, textvariable=self.pdf_search_var, bg=CODE_BG, fg=TEXT, insertbackground=ACCENT,
            relief="flat", width=20, font=("Segoe UI", 9)
        )
        pse.pack(side="left", ipady=3)
        pse.bind("<Return>", lambda _e: self.search_in_pdf())
        self._mk_btn(tb, "Buscar", self.search_in_pdf, padx=8, pady=3).pack(side="left", padx=4)
        self.pdf_match_lbl = tk.Label(tb, text="", bg=PANEL, fg=AMBER, font=("Segoe UI", 8))
        self.pdf_match_lbl.pack(side="left", padx=4)

        self._mk_btn(tb, "Abrir externo", self.open_pdf_external, padx=9, pady=3).pack(side="right", padx=8, pady=6)
        self._mk_btn(
            tb, "📋 Copiar PDF (Ctrl+V)", self.copy_active_pdf_ctrl_v,
            bg=GREEN_SOFT, fg=GREEN, active_bg="#18402e", padx=10, pady=3
        ).pack(side="right", padx=(0, 4), pady=6)

        self.pdf_chips_bar = tk.Frame(self.tab_pdf, bg=BG)
        self.pdf_chips_bar.pack(fill="x", pady=(2, 4))

        self.pdf_meta_lbl = tk.Label(
            self.tab_pdf,
            text="Lector PDF listo (pypdf)" if HAS_PYPDF else "Aviso: pypdf no disponible.",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8), anchor="w", padx=12, pady=5,
            highlightthickness=1, highlightbackground=BORDER,
        )
        self.pdf_meta_lbl.pack(fill="x", pady=(0, 4))

        pdf_wrap = tk.Frame(self.tab_pdf, bg=BG)
        pdf_wrap.pack(fill="both", expand=True)
        self.pdf_text = tk.Text(
            pdf_wrap, wrap="word", bg="#0c1018", fg=TEXT, relief="flat",
            padx=26, pady=18, spacing1=3, spacing2=2, font=("Georgia", self.pdf_font_size),
        )
        p_scroll = ttk.Scrollbar(pdf_wrap, orient="vertical", command=self.pdf_text.yview)
        self.pdf_text.configure(yscrollcommand=p_scroll.set)
        self.pdf_text.pack(side="left", fill="both", expand=True)
        p_scroll.pack(side="right", fill="y")
        self.pdf_text.tag_configure("search_hit", background=HIGHLIGHT_BG, foreground=HIGHLIGHT_FG)
        self.pdf_text.tag_configure("hdr", foreground=ACCENT, font=("Segoe UI Bold", 10))
        self.pdf_text.insert(
            "end",
            "Abre cualquier documento PDF con el botón 'Abrir PDF...' o haz doble clic en un PDF dentro de la Vitrina.\n\n"
            "Soporta navegación por página, zoom A-/A+ y búsqueda completa de texto en todas las páginas.",
        )
        self.pdf_text.configure(state="disabled")

    def _refresh_pdf_chips(self, skill_dir: Path | None) -> None:
        for w in self.pdf_chips_bar.winfo_children():
            w.destroy()
        pdfs = find_skill_pdfs(skill_dir) if skill_dir else []
        if not pdfs:
            tk.Label(
                self.pdf_chips_bar,
                text="  No hay PDFs en este skill — usa 'Abrir PDF...' para inspeccionar cualquier manual o paper.",
                bg=BG, fg=MUTED, font=("Segoe UI", 8),
            ).pack(side="left", pady=2)
            return
        tk.Label(self.pdf_chips_bar, text="  PDFs del skill:", bg=BG, fg=MUTED, font=("Segoe UI Semibold", 8)).pack(
            side="left", padx=(0, 6)
        )
        for p in pdfs[:8]:
            self._mk_btn(
                self.pdf_chips_bar, f"📄 {p.name}", lambda path=p: self.load_pdf(path, switch_tab=True),
                bg=CARD, fg=TEXT, padx=8, pady=2, font_size=8
            ).pack(side="left", padx=3)

    def open_pdf_dialog(self) -> None:
        chosen = filedialog.askopenfilename(
            title="Abrir documento PDF en Skills Hub",
            filetypes=[("Documentos PDF", "*.pdf"), ("Todos los archivos", "*.*")],
        )
        if chosen:
            self.load_pdf(Path(chosen), switch_tab=True)

    def load_pdf(self, path: Path, switch_tab: bool = True) -> None:
        if not HAS_PYPDF:
            messagebox.showerror("pypdf faltante", "No se encontró pypdf en este entorno Python.")
            return
        try:
            reader = PdfReader(str(path))
            self.pdf_path = path
            self.pdf_reader = reader
            self.pdf_pages_count = len(reader.pages)
            self.pdf_page_index = 0
            self.pdf_search_matches = []
            meta = reader.metadata or {}
            title = getattr(meta, "title", None) or path.name
            author = getattr(meta, "author", None) or "—"
            sz_txt = human_size(path.stat().st_size) if path.exists() else "—"
            self.pdf_meta_lbl.configure(
                text=f"📄 {title}  |  Autor: {author}  |  Páginas: {self.pdf_pages_count}  |  Tamaño: {sz_txt}  |  {path}",
                fg=TEXT,
            )
            self.pdf_total_lbl.configure(text=f"/ {self.pdf_pages_count}")
            self.pdf_match_lbl.configure(text="")
            self._render_pdf_page()
            if switch_tab:
                self.notebook.select(self.tab_pdf)
        except Exception as exc:
            messagebox.showerror("Error al abrir PDF", f"No se pudo leer {path.name}:\n{exc}")

    def _render_pdf_page(self, highlight_query: str = "") -> None:
        self.pdf_text.configure(state="normal")
        self.pdf_text.delete("1.0", "end")
        if not self.pdf_reader or self.pdf_pages_count == 0:
            self.pdf_text.insert("end", "Sin páginas cargadas.")
            self.pdf_text.configure(state="disabled")
            return
        idx = max(0, min(self.pdf_pages_count - 1, self.pdf_page_index))
        self.pdf_page_index = idx
        self.pdf_page_var.set(str(idx + 1))
        self.pdf_text.insert("end", f"── Página {idx + 1} de {self.pdf_pages_count} ──\n\n", ("hdr",))
        try:
            content = self.pdf_reader.pages[idx].extract_text() or "(Esta página no contiene texto extraíble o es solo imagen.)"
        except Exception as exc:
            content = f"(Error extrayendo texto de la página: {exc})"
        self.pdf_text.insert("end", content)
        if highlight_query:
            start = "1.0"
            while True:
                pos = self.pdf_text.search(highlight_query, start, stopindex="end", nocase=True)
                if not pos:
                    break
                end = f"{pos}+{len(highlight_query)}c"
                self.pdf_text.tag_add("search_hit", pos, end)
                start = end
        self.pdf_text.configure(state="disabled")
        self.pdf_text.yview_moveto(0.0)

    def _pdf_goto_delta(self, delta: int) -> None:
        if not self.pdf_reader:
            return
        self.pdf_page_index = max(0, min(self.pdf_pages_count - 1, self.pdf_page_index + delta))
        self._render_pdf_page(self.pdf_search_var.get().strip())

    def _pdf_jump_entry(self, _event: Any = None) -> None:
        if not self.pdf_reader:
            return
        try:
            target = int(self.pdf_page_var.get().strip()) - 1
        except ValueError:
            return
        self.pdf_page_index = max(0, min(self.pdf_pages_count - 1, target))
        self._render_pdf_page(self.pdf_search_var.get().strip())

    def _pdf_zoom(self, delta: int) -> None:
        self.pdf_font_size = max(8, min(22, self.pdf_font_size + delta))
        self.pdf_text.configure(font=("Georgia", self.pdf_font_size))

    def search_in_pdf(self) -> None:
        q = self.pdf_search_var.get().strip()
        if not self.pdf_reader or not q:
            self.pdf_match_lbl.configure(text="")
            return
        ql = q.lower()
        hits: list[int] = []
        total_occ = 0
        for i in range(self.pdf_pages_count):
            try:
                txt = (self.pdf_reader.pages[i].extract_text() or "").lower()
            except Exception:
                txt = ""
            occ = txt.count(ql)
            if occ > 0:
                hits.append(i); total_occ += occ
        self.pdf_search_matches = hits
        if not hits:
            self.pdf_match_lbl.configure(text="0 coincidencias")
            return
        next_page = hits[0]
        for h in hits:
            if h > self.pdf_page_index:
                next_page = h; break
        self.pdf_page_index = next_page
        self.pdf_match_lbl.configure(text=f"{total_occ} hits en {len(hits)} págs (p.{next_page + 1})")
        self._render_pdf_page(q)

    def open_pdf_external(self) -> None:
        if self.pdf_path and self.pdf_path.exists():
            os.startfile(str(self.pdf_path))

    # ------------------------------------------------------------------
    # Tab 3: Acciones en Vivo (limpieza_memoria.py)
    # ------------------------------------------------------------------

    def _build_runner_tab(self) -> None:
        info = tk.Frame(self.tab_runner, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        info.pack(fill="x", pady=(6, 6))
        self.runner_info_lbl = tk.Label(
            info,
            text="Ejecuta auditoría, simulación y limpieza segura sin cerrar chats ni tocar entregables.",
            bg=CARD, fg=TEXT, font=("Segoe UI", 9), anchor="w", padx=12, pady=8,
        )
        self.runner_info_lbl.pack(fill="x")

        btn_grid = tk.Frame(self.tab_runner, bg=BG)
        btn_grid.pack(fill="x", pady=(0, 8))
        actions = [
            ("🔍 Auditar 24h (¿Quién gastó memoria?)", lambda: self.run_limpieza_action("audit"), ACCENT_SOFT, ACCENT),
            ("🧪 Simular Limpieza Segura (Dry-Run)", lambda: self.run_limpieza_action("dryrun"), CARD, TEXT),
            ("🧹 Ejecutar Limpieza Segura (--apply)", lambda: self.run_limpieza_action("apply"), GREEN_SOFT, GREEN),
            ("🎮 Limpiar Cachés Unreal (Anatomy Astra)", lambda: self.run_limpieza_action("unreal"), AMBER_SOFT, AMBER),
            ("✅ Verificar Íconos Escritorio", lambda: self.run_limpieza_action("shortcuts"), CARD, ACCENT),
        ]
        for idx, (label, fn, bcol, fcol) in enumerate(actions):
            r, c = divmod(idx, 3)
            self._mk_btn(btn_grid, label, fn, bg=bcol, fg=fcol, padx=12, pady=8).grid(
                row=r, column=c, sticky="ew", padx=4, pady=4
            )
            btn_grid.columnconfigure(c, weight=1)

        ctrl = tk.Frame(self.tab_runner, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        ctrl.pack(fill="x", pady=(0, 4))
        self.runner_status_lbl = tk.Label(ctrl, text="Estado: listo", bg=PANEL, fg=MUTED, font=("Segoe UI Semibold", 8))
        self.runner_status_lbl.pack(side="left", padx=10, pady=5)
        self._mk_btn(ctrl, "Limpiar consola", self._clear_console, padx=8, pady=2, font_size=8).pack(
            side="right", padx=6, pady=3
        )
        self._mk_btn(ctrl, "Detener proceso", self._stop_runner, bg="#3b1818", fg=RED, padx=8, pady=2, font_size=8).pack(
            side="right", padx=2, pady=3
        )

        con_wrap = tk.Frame(self.tab_runner, bg=CODE_BG, highlightthickness=1, highlightbackground=BORDER)
        con_wrap.pack(fill="both", expand=True)
        self.console = tk.Text(
            con_wrap, wrap="word", bg=CODE_BG, fg="#d1d5db", font=("Consolas", 9), relief="flat", padx=12, pady=10
        )
        c_scroll = ttk.Scrollbar(con_wrap, orient="vertical", command=self.console.yview)
        self.console.configure(yscrollcommand=c_scroll.set)
        self.console.pack(side="left", fill="both", expand=True)
        c_scroll.pack(side="right", fill="y")
        self.console.insert("end", "Consola lista. Pulsa cualquier botón de acción arriba para iniciar.\n")
        self.console.configure(state="disabled")

    def _clear_console(self) -> None:
        self.console.configure(state="normal"); self.console.delete("1.0", "end"); self.console.configure(state="disabled")

    def _append_console(self, text: str) -> None:
        self.console.configure(state="normal"); self.console.insert("end", text); self.console.see("end"); self.console.configure(state="disabled")

    def _stop_runner(self) -> None:
        if self.runner_proc and self.runner_proc.poll() is None:
            try:
                self.runner_proc.terminate()
                self._append_console("\n[Proceso detenido por el usuario]\n")
            except Exception:
                pass

    def run_limpieza_action(self, action: str) -> None:
        if self.runner_running:
            messagebox.showinfo("Proceso en curso", "Espera a que termine la operación actual o pulsa Detener.")
            return
        sel_dir = self.current_skill.get("skill_dir") if self.current_skill else None
        script = find_limpieza_script(sel_dir)
        if not script:
            messagebox.showerror("Script no encontrado", "No se localizó scripts/limpieza_memoria.py.")
            return

        out_json = Path(tempfile.gettempdir()) / f"skillshub_{action}.json"
        if action == "audit":
            cmd = [sys.executable, str(script), "audit", "--hours", "24", "--output", str(out_json)]
            label = "Auditoría 24h"
        elif action == "dryrun":
            cmd = [sys.executable, str(script), "full-safe", "--min-age-min", "30", "--include-recycle-bin", "--output", str(out_json)]
            label = "Simulación Limpieza Segura (Dry-Run)"
        elif action == "apply":
            if not messagebox.askyesno(
                "Confirmar Limpieza Segura",
                "Se eliminarán solo binarios temporales en work/scratch inactivos, cachés regenerables, Papelera "
                "y duplicados exactos SHA-256.\n\nChats, scripts/contexto <= 5 MB, outputs\\ y portafolio humano "
                "quedan 100% intactos.\n\n¿Continuar?",
            ):
                return
            cmd = [sys.executable, str(script), "full-safe", "--min-age-min", "30", "--include-recycle-bin", "--apply", "--output", str(out_json)]
            label = "Limpieza Segura (--apply)"
        elif action == "unreal":
            if not messagebox.askyesno(
                "Confirmar Limpieza Unreal",
                f"Se limpiarán cachés regenerables y builds Salida* antiguos no enlazados en:\n{DEFAULT_UNREAL_PROJECT}\n\n"
                "Content, Source, Binaries y el build apuntado por tu acceso directo quedan intactos.\n\n¿Continuar?",
            ):
                return
            cmd = [sys.executable, str(script), "clean-unreal", "--project", DEFAULT_UNREAL_PROJECT, "--apply", "--output", str(out_json)]
            label = "Limpieza Unreal (Anatomy Astra)"
        elif action == "shortcuts":
            cmd = [sys.executable, str(script), "verify-shortcuts", "--fix-icons", "--output", str(out_json)]
            label = "Verificación de Íconos del Escritorio"
        else:
            return

        self.notebook.select(self.tab_runner)
        self._append_console(f"\n=== {label} ===\n$ {' '.join(cmd)}\n")
        self.runner_running = True
        self.runner_status_lbl.configure(text=f"Ejecutando: {label}...", fg=AMBER)

        def worker() -> None:
            try:
                flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                proc = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding="utf-8", errors="replace", creationflags=flags,
                )
                self.runner_proc = proc
                assert proc.stdout is not None
                for ln in proc.stdout:
                    self.runner_queue.put(("line", ln))
                rc = proc.wait()
                self.runner_queue.put(("done", (rc, str(out_json))))
            except Exception as exc:
                self.runner_queue.put(("line", f"ERROR: {exc}\n"))
                self.runner_queue.put(("done", (1, "")))

        threading.Thread(target=worker, daemon=True).start()

    def _poll_runner_queue(self) -> None:
        try:
            while True:
                kind, payload = self.runner_queue.get_nowait()
                if kind == "line":
                    self._append_console(str(payload))
                elif kind == "done":
                    rc, out_json = payload
                    self.runner_running = False
                    self.runner_proc = None
                    self.runner_status_lbl.configure(
                        text="Estado: completado OK (código 0)" if rc == 0 else f"Estado: código {rc}",
                        fg=GREEN if rc == 0 else RED,
                    )
                    if out_json:
                        self._append_console(f"[Reporte JSON: {out_json}]\n")
                    self.refresh_disk_badge()
        except queue.Empty:
            pass
        self.root.after(100, self._poll_runner_queue)

    # ------------------------------------------------------------------
    # Sidebar y cabecera
    # ------------------------------------------------------------------

    def _on_search_changed(self) -> None:
        self.reload_tree(select_default=False)
        self.render_vitrina()

    def refresh_all(self) -> None:
        self.refresh_disk_badge()
        self.vitrina_meta = load_vitrina_meta()
        self.reload_tree(select_default=False)
        self.render_vitrina()

    def refresh_disk_badge(self) -> None:
        try:
            free_g, total_g = disk_c_status()
            color = GREEN if free_g >= 200 else (AMBER if free_g >= 100 else RED)
            self.disk_badge.configure(text=f"C: {free_g:.1f} / {total_g:.1f} GB libres", fg=color)
        except Exception:
            self.disk_badge.configure(text="C: N/D")

    def reload_tree(self, select_default: bool = False) -> None:
        q = self.sidebar_search_var.get().strip().lower()
        self.tree.delete(*self.tree.get_children())
        self.skill_nodes.clear()
        self.categories_count = 0

        root_desk = self.tree.insert("", "end", text="📺 Mis Vitrinas (Escritorio)", open=True)
        self.skill_nodes[root_desk] = {"type": "vitrina_root"}
        default_item_id: str | None = None

        self.vitrinas = Vitrinas(DESKTOP_SKILLS_DIR, IGNORED_DESKTOP_DIRS, IGNORED_DESKTOP_FILES)
        self.categories_count = sum(h.clase == "category" for h in self.vitrinas.principal.hijos)
        if self.vitrina_category and self.vitrina_category not in self.vitrinas.por_clave:
            self.vitrina_category = None
        self.rutas_arbol = {"": root_desk}

        def insertar(parent, clave, consulta):
            nonlocal default_item_id
            padre = self.vitrinas.carpeta(clave)
            if clave and normalizar(consulta) in padre.texto:
                consulta = ""
            for nodo in self.vitrinas.visibles(clave, consulta):
                p = nodo.path
                if nodo.clase == "category":
                    actual = (self.vitrina_category or "") + "/"
                    abrir = bool(q) or nodo.clave == DEFAULT_CATEGORY or actual.startswith(nodo.clave + "/")
                    cid = self.tree.insert(parent, "end", text=f"📺 {p.name}", open=abrir)
                    self.rutas_arbol[nodo.clave] = cid
                    self.skill_nodes[cid] = {"type": "category", "name": nodo.clave, "path": p}
                    insertar(cid, nodo.clave, consulta)
                elif nodo.clase == "skill":
                    sid = self.tree.insert(parent, "end", text=f"⚡ {nodo.titulo.split(' · ')[-1]}", open=False)
                    self.skill_nodes[sid] = {"type":"skill", "name":p.name, "skill_dir":p, "skill_md":p/"SKILL.md", "category":clave}
                    if p.name == DEFAULT_SKILL and clave == DEFAULT_CATEGORY:
                        default_item_id = sid
                    for pdf_p in find_skill_pdfs(p):
                        pid = self.tree.insert(sid, "end", text=f"  📄 {pdf_p.name}")
                        self.skill_nodes[pid] = {"type":"pdf","path":pdf_p,"skill_dir":p}
                    for sub, patron, icono in (("references","*.md","📄"),("scripts","*.py","🐍")):
                        for archivo in sorted((p / sub).glob(patron)):
                            if archivo.is_file() and not archivo.is_symlink():
                                fid = self.tree.insert(sid,"end",text=f"  {icono} {archivo.name}")
                                self.skill_nodes[fid] = {"type":"file","path":archivo,"skill_dir":p}
                else:
                    fid = self.tree.insert(parent,"end",text=f"📄 {p.name}")
                    self.skill_nodes[fid] = {"type":"pdf" if nodo.clase=="pdf" else "file","path":p}
        insertar(root_desk, "", q)

        root_ai = self.tree.insert("", "end", text="🤖 Skills de Agentes IA", open=False)
        seen_ai: dict[str, Path] = {}
        for ai_root in AI_SKILL_ROOTS:
            if not ai_root.is_dir():
                continue
            for sd in sorted(ai_root.iterdir()):
                if sd.is_dir() and (sd / "SKILL.md").is_file() and sd.name not in seen_ai:
                    seen_ai[sd.name] = sd
        for name in sorted(seen_ai):
            if q and q not in name.lower():
                continue
            sdir = seen_ai[name]
            sid = self.tree.insert(root_ai, "end", text=f"✦ {name}")
            self.skill_nodes[sid] = {
                "type": "skill", "name": name, "skill_dir": sdir,
                "skill_md": sdir / "SKILL.md", "category": "Agentes IA",
            }
            if default_item_id is None and name == DEFAULT_SKILL:
                default_item_id = sid

        from tkinter import font as tkfont
        referencia = tkfont.Font(family="Segoe UI", size=9)
        largo = 190
        for item in self.skill_nodes:
            profundidad, nodo = 1, item
            while self.tree.parent(nodo):
                profundidad += 1
                nodo = self.tree.parent(nodo)
            largo = max(largo, referencia.measure(self.tree.item(item, "text")) + profundidad * 20 + 22)
        self.tree.column("#0", width=min(1600,largo), stretch=False)
        if select_default and default_item_id:
            self._load_skill_node(self.skill_nodes[default_item_id])
            self.notebook.select(self.tab_vitrina)

    def _on_tree_select(self, _event: Any = None) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        info = self.skill_nodes.get(sel[0])
        if not info:
            return
        t = info.get("type")
        if t == "vitrina_root":
            self.vitrina_category = None
            self.render_vitrina()
            self.notebook.select(self.tab_vitrina)
        elif t == "category":
            self.enter_vitrina_category(info["name"])
        elif t == "skill":
            self._load_skill_node(info)
            self.notebook.select(self.tab_reader)
        elif t == "pdf":
            self.load_pdf(info["path"], switch_tab=True)
        elif t == "file":
            self._open_doc_file(Path(info["path"]))

    def _update_header_from_md(self, raw_text: str) -> None:
        meta, _ = parse_frontmatter(raw_text)
        name = (self.current_skill or {}).get("name") or meta.get("name") or "Skill"
        desc = meta.get("description") or "Sin descripción YAML."
        self.skill_title_lbl.configure(text=name)
        self.skill_desc_lbl.configure(text=desc)
        found, total = count_synced_ai_roots(name)
        desk_ok = any(h.clase == "skill" and h.path.name == name
                      for folder in self.vitrinas.por_clave.values() for h in folder.hijos)
        total_lbl = f"{found + (1 if desk_ok else 0)}/{total + 1} rutas" if desk_ok else f"{found}/{total} rutas IA"
        self.sync_pill.configure(
            text=f"Sincronizado {total_lbl}",
            bg=GREEN_SOFT if found == total else AMBER_SOFT,
            fg=GREEN if found == total else AMBER,
        )

    def _load_skill_node(self, info: dict[str, Any]) -> None:
        self._guia_previa = None
        self.volver_a_skill.pack_forget()
        self.current_skill = info
        md_path: Path = info["skill_md"]
        sdir: Path = info["skill_dir"]
        try:
            raw = md_path.read_text(encoding="utf-8", errors="replace")
        except Exception as exc:
            raw = f"# Error leyendo {md_path}\n\n{exc}"
        self._update_header_from_md(raw)
        self.render_markdown(raw)
        self._refresh_pdf_chips(sdir)
        self.ejecutar_qwen_lector.pack_forget()
        if sdir == DESKTOP_SKILLS_DIR / "Agentes/Descomposición de tareas con restricciones/dividir-y-verificar-tareas":
            self.ejecutar_qwen_lector.pack(side="right", padx=(5, 0))
        has_local_script = (sdir / "scripts" / "limpieza_memoria.py").is_file()
        self.runner_info_lbl.configure(
            text=f"Runner activo desde: {sdir / 'scripts' / 'limpieza_memoria.py'}"
            if has_local_script
            else "Este skill no trae limpieza_memoria.py; los botones usan la copia instalada del skill de limpieza."
        )

    def open_current_folder(self) -> None:
        target = self.current_skill["skill_dir"] if self.current_skill else (
            DESKTOP_SKILLS_DIR / self.vitrina_category if self.vitrina_category else DESKTOP_SKILLS_DIR
        )
        if Path(target).exists():
            os.startfile(str(target))

    def show_toast(self, msg: str, ok: bool = True) -> None:
        if self._toast_after_id:
            try:
                self.root.after_cancel(self._toast_after_id)
            except Exception:
                pass
        self.toast_bar.configure(
            text=msg,
            bg=GREEN_SOFT if ok else AMBER_SOFT,
            fg=GREEN if ok else AMBER,
            highlightbackground="#1e4d36" if ok else "#5e4312",
        )
        self.toast_bar.pack(fill="x", padx=12, pady=(0, 4), before=self.notebook)
        self._toast_after_id = self.root.after(4000, lambda: self.toast_bar.pack_forget())

    def _make_context_menu(self) -> tk.Menu:
        return tk.Menu(
            self.root,
            tearoff=0,
            bg=CARD,
            fg=TEXT,
            activebackground=ACCENT_SOFT,
            activeforeground=ACCENT,
            bd=1,
            relief="flat",
            font=("Segoe UI", 9),
        )

    def _show_card_context_menu(self, event: Any, spec: dict[str, Any]) -> None:
        menu = self._make_context_menu()
        kind = spec.get("kind")
        p = Path(spec["path"])
        if kind == "skill":
            menu.add_command(label=f"📖 Abrir '{p.name}'", command=spec["open_fn"])
            menu.add_separator()
            menu.add_command(
                label=f"📋 Copiar archivos de '{p.name}' (Ctrl+V)",
                command=lambda sd=p: self._copy_specific_skill_files(sd),
            )
            menu.add_command(
                label=f"📦 Copiar '{p.name}.zip' (Ctrl+V)",
                command=lambda sd=p: self._copy_specific_skill_zip(sd),
            )
            menu.add_command(
                label=f"🔗 Copiar referencia de '{p.name}'",
                command=lambda sd=p: self._copy_specific_skill_ref(sd),
            )
            menu.add_separator()
            menu.add_command(
                label=f"📂 Abrir carpeta de '{p.name}'",
                command=lambda sd=p: self._open_specific_folder(sd),
            )
            menu.add_command(
                label=f"🔄 Sincronizar '{p.name}' en 5 rutas IA",
                command=lambda sd=p: self._sync_specific_skill(sd),
            )
            menu.add_command(label="🖼️ Cambiar imagen / ícono", command=lambda s=spec: self.choose_cover_for_card(s))
        else:
            menu.add_command(label=f"{spec['action_label']} '{spec['title']}'", command=spec["open_fn"])
            menu.add_command(label="📋 Copiar (Ctrl+V)", command=lambda s=spec: self.copy_card_ctrl_v(s))
            if kind == "category":
                menu.add_command(label="📦 Copiar vitrina .zip (Ctrl+V)", command=lambda d=p: self._copy_specific_skill_zip(d))
            menu.add_command(label="📂 Abrir en Explorador", command=lambda d=(p if p.is_dir() else p.parent): self._open_specific_folder(d))
            menu.add_command(label="🖼️ Cambiar imagen / ícono", command=lambda s=spec: self.choose_cover_for_card(s))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _on_tree_right_click(self, event: Any) -> None:
        item_id = self.tree.identify_row(event.y)
        if not item_id:
            return
        self.tree.selection_set(item_id)
        info = self.skill_nodes.get(item_id)
        if not info:
            return
        t = info.get("type")
        menu = self._make_context_menu()
        if t == "skill":
            sd = Path(info["skill_dir"])
            menu.add_command(label=f"📖 Abrir '{sd.name}'", command=lambda i=info: (self._load_skill_node(i), self.notebook.select(self.tab_reader)))
            menu.add_separator()
            menu.add_command(label=f"📋 Copiar archivos de '{sd.name}' (Ctrl+V)", command=lambda d=sd: self._copy_specific_skill_files(d))
            menu.add_command(label=f"📦 Copiar '{sd.name}.zip' (Ctrl+V)", command=lambda d=sd: self._copy_specific_skill_zip(d))
            menu.add_command(label=f"🔗 Copiar referencia de '{sd.name}'", command=lambda d=sd: self._copy_specific_skill_ref(d))
            menu.add_separator()
            menu.add_command(label="📂 Abrir carpeta", command=lambda d=sd: self._open_specific_folder(d))
            menu.add_command(label="🔄 Sincronizar en 5 rutas IA", command=lambda d=sd: self._sync_specific_skill(d))
        elif t == "category":
            cp = Path(info["path"])
            menu.add_command(label=f"📺 Entrar a '{info['name']}'", command=lambda cn=info["name"]: self.enter_vitrina_category(cn))
            menu.add_command(label=f"📦 Copiar '{info['name']}.zip' (Ctrl+V)", command=lambda d=cp: self._copy_specific_skill_zip(d))
            menu.add_command(label="📂 Abrir carpeta", command=lambda d=cp: self._open_specific_folder(d))
        elif t in ("pdf", "file"):
            fp = Path(info["path"])
            menu.add_command(label=f"📋 Copiar '{fp.name}' (Ctrl+V)", command=lambda p=fp: (copy_files_to_clipboard([p]) and self.show_toast(f"✅ Copiado '{p.name}' — pega con Ctrl+V")))
            menu.add_command(label="📂 Abrir carpeta", command=lambda d=fp.parent: self._open_specific_folder(d))
        else:
            return
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _copy_specific_skill_files(self, skill_dir: Path) -> None:
        files = collect_skill_files(skill_dir)
        ok, n = copy_files_to_clipboard(files)
        if ok:
            names = ", ".join(p.name for p in files[:4]) + ("..." if len(files) > 4 else "")
            self.show_toast(f"✅ Copiados {n} archivo(s) de '{skill_dir.name}' ({names}) — pega con Ctrl+V")
        else:
            self.show_toast(f"⚠ No se pudieron copiar los archivos de '{skill_dir.name}'.", ok=False)

    def _copy_specific_skill_zip(self, target_dir: Path) -> None:
        if not target_dir.is_dir():
            self.show_toast("⚠ Carpeta no válida para empaquetar.", ok=False)
            return
        try:
            zp = zip_skill_folder(target_dir)
            ok, _ = copy_files_to_clipboard([zp])
            if ok:
                self.show_toast(f"✅ Copiado {zp.name} ({human_size(zp.stat().st_size)}) — pega con Ctrl+V para enviarlo")
            else:
                self.show_toast("⚠ No se pudo copiar el .zip al portapapeles.", ok=False)
        except Exception as exc:
            self.show_toast(f"⚠ Error creando .zip: {exc}", ok=False)

    def _copy_specific_skill_ref(self, skill_dir: Path) -> None:
        md_path = skill_dir / "SKILL.md"
        prompt = f"Usa el skill `{skill_dir.name}` ({md_path}) siguiendo todas sus reglas y verificaciones."
        self.root.clipboard_clear()
        self.root.clipboard_append(prompt)
        self.show_toast(f"✅ Referencia copiada para '{skill_dir.name}' — pega con Ctrl+V en cualquier chat")

    def _open_specific_folder(self, folder: Path) -> None:
        if folder.exists():
            os.startfile(str(folder))

    def _sync_specific_skill(self, src_dir: Path) -> None:
        src_md = src_dir / "SKILL.md"
        if not src_md.is_file():
            self.show_toast(f"⚠ No se encontró SKILL.md en {src_dir.name}.", ok=False)
            return
        name = src_dir.name
        dests = [r / name for r in AI_SKILL_ROOTS]
        locales = [h.path for folder in self.vitrinas.por_clave.values()
                   for h in folder.hijos if h.clase=="skill" and h.path.name==name]
        if src_dir not in locales and len(locales)==1:
            dests.append(locales[0])
        elif not locales and name==DEFAULT_SKILL:
            dests.append(DESKTOP_SKILLS_DIR / DEFAULT_CATEGORY / name)
        synced = 0
        for dst in dests:
            try:
                if dst.resolve() == src_dir.resolve():
                    synced += 1
                    continue
                dst.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_md, dst / "SKILL.md")
                for sub in ("scripts", "references", "examples", "assets", "agents"):
                    recurso = src_dir / sub
                    if recurso.is_dir() and not recurso.is_symlink():
                        shutil.copytree(recurso, dst / sub, dirs_exist_ok=True,
                                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "desktop.ini", ".git"))
                synced += 1
            except Exception as exc:
                messagebox.showerror("Error de sincronización", f"{dst}:\n{exc}")
                return
        if self.current_skill and self.current_skill.get("name") == name:
            self._update_header_from_md(self.current_raw_md)
        self.show_toast(f"✅ Skill '{name}' sincronizado en {synced}/{len(dests)} rutas.")

    def copy_active_files_ctrl_v(self) -> None:
        try:
            cur_tab = self.notebook.select()
        except Exception:
            cur_tab = ""
        if cur_tab == str(self.tab_pdf) and self.pdf_path and self.pdf_path.exists():
            self.copy_active_pdf_ctrl_v()
            return
        if self.current_skill and self.current_skill.get("skill_dir"):
            self._copy_specific_skill_files(Path(self.current_skill["skill_dir"]))
            return
        self.show_toast("⚠ Selecciona primero un skill o PDF para copiar.", ok=False)

    def copy_active_zip_ctrl_v(self) -> None:
        if self.current_skill and self.current_skill.get("skill_dir"):
            self._copy_specific_skill_zip(Path(self.current_skill["skill_dir"]))
            return
        if self.vitrina_category:
            self._copy_specific_skill_zip(DESKTOP_SKILLS_DIR / self.vitrina_category)
            return
        self.show_toast("⚠ Selecciona primero un skill o vitrina.", ok=False)

    def copy_active_pdf_ctrl_v(self) -> None:
        if not self.pdf_path or not self.pdf_path.exists():
            self.show_toast("⚠ Abre primero un PDF para copiarlo.", ok=False)
            return
        ok, _ = copy_files_to_clipboard([self.pdf_path])
        if ok:
            self.show_toast(f"✅ Copiado {self.pdf_path.name} — pega con Ctrl+V donde quieras")
        else:
            self.show_toast("⚠ No se pudo copiar el PDF al portapapeles.", ok=False)

    def copy_card_ctrl_v(self, spec: dict[str, Any]) -> None:
        kind = spec.get("kind")
        p = Path(spec["path"])
        if kind == "skill":
            self._copy_specific_skill_files(p)
        elif kind in ("pdf", "doc"):
            ok, _ = copy_files_to_clipboard([p])
            if ok:
                self.show_toast(f"✅ Copiado '{p.name}' — pega con Ctrl+V donde quieras")
            else:
                self.show_toast("⚠ No se pudo copiar el archivo.", ok=False)
        elif kind == "category":
            nodo = self.vitrinas.carpeta(p.relative_to(DESKTOP_SKILLS_DIR.resolve()).as_posix())
            if any(h.clase == "category" for h in nodo.hijos):
                self._copy_specific_skill_zip(p)
                return
            all_files: list[Path] = []
            for item in sorted(p.iterdir()):
                if item.is_dir() and (item / "SKILL.md").is_file():
                    all_files.extend(collect_skill_files(item))
                elif item.is_file() and item.suffix.lower() in (".pdf", ".md", ".txt", ".py"):
                    all_files.append(item)
            if 0 < len(all_files) <= 10:
                ok, n = copy_files_to_clipboard(all_files)
                if ok:
                    self.show_toast(f"✅ Copiados {n} archivo(s) de '{p.name}' — pega con Ctrl+V")
                    return
            self._copy_specific_skill_zip(p)

    def copy_skill_prompt(self) -> None:
        if not self.current_skill or not self.current_skill.get("skill_dir"):
            return
        self._copy_specific_skill_ref(Path(self.current_skill["skill_dir"]))

    def sync_current_skill_to_all_roots(self) -> None:
        if not self.current_skill or not self.current_skill.get("skill_dir"):
            messagebox.showinfo("Selecciona un skill", "Selecciona primero un skill.")
            return
        self._sync_specific_skill(Path(self.current_skill["skill_dir"]))


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    smoke = "--smoke-test" in sys.argv
    root = tk.Tk()
    if smoke:
        root.withdraw()
    app = SkillsHubApp(root)
    if smoke:
        root.update()
        root_cards = app.vitrina_cards_count
        app.enter_vitrina_category(DEFAULT_CATEGORY)
        root.update()
        inner_cards = app.vitrina_cards_count
        sel_name = (app.current_skill or {}).get("name", "")
        free_g, _ = disk_c_status()
        clip_ok = False
        clip_files: list[str] = []
        if app.current_skill and app.current_skill.get("skill_dir"):
            test_files = collect_skill_files(Path(app.current_skill["skill_dir"]))
            if "--sin-portapapeles" in sys.argv:
                clip_ok, _ = copy_files_to_clipboard(test_files, verificar_en_memoria=clip_files)
            else:
                clip_ok, _ = copy_files_to_clipboard(test_files)
                clip_files = read_clipboard_drop_files()
            clip_ok = clip_ok and clip_files == [os.path.abspath(str(p)) for p in test_files]
        ok = (
            app.categories_count >= 1
            and root_cards >= 1
            and inner_cards >= 1
            and sel_name == DEFAULT_SKILL
            and len(app.toc_entries) >= 3
            and HAS_PYPDF
            and HAS_PIL
            and clip_ok
            and len(clip_files) >= 2
        )
        print(
            f"{'SMOKE_OK' if ok else 'SMOKE_FAIL'} | categories={app.categories_count} | "
            f"vitrina_root_cards={root_cards} | vitrina_inner_cards={inner_cards} | "
            f"selected={sel_name} | toc_items={len(app.toc_entries)} | "
            f"clip_files={len(clip_files)} | pdf_ready={HAS_PYPDF} | pil_ready={HAS_PIL} | free_gb={free_g:.2f}"
        )
        root.destroy()
        sys.exit(0 if ok else 1)
    root.mainloop()


if __name__ == "__main__":
    main()
