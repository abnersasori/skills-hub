#!/usr/bin/env python3
"""CLI seguro de auditoria, limpieza temporal, deduplicacion SHA-256,
compresion NTFS y verificacion de accesos directos del Escritorio en Windows.

Solo utiliza biblioteca estandar de Python 3.
Todos los subcomandos mutadores funcionan en modo dry-run salvo que se pase --apply.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

# Asegurar salida UTF-8 limpia en Windows PowerShell / terminales CP1252.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Constantes sagradas y listas de proteccion
# ---------------------------------------------------------------------------

USER_HOME = Path(r"~")
DESKTOP_DIR = USER_HOME / "OneDrive" / "Desktop"
CODEX_DOCS_DIR = USER_HOME / "Documents" / "Codex"
DOT_CODEX_DIR = USER_HOME / ".codex"
BRAIN_DIR = USER_HOME / ".gemini" / "antigravity" / "brain"

KEEP_CONTEXT_EXTS = {
    ".py", ".pyw", ".ps1", ".cmd", ".bat", ".sh",
    ".cpp", ".c", ".cc", ".cxx", ".h", ".hpp", ".inl", ".cs",
    ".hlsl", ".ush", ".usf", ".glsl", ".vert", ".frag",
    ".uproject", ".uplugin", ".ini",
    ".md", ".txt", ".json", ".jsonl", ".yaml", ".yml", ".toml", ".xml",
    ".csv", ".tsv", ".srt", ".vtt", ".ass",
    ".html", ".htm", ".css", ".js", ".mjs", ".ts", ".tsx",
    ".sql", ".tex", ".bib",
}

MAX_KEEP_CONTEXT_BYTES = 5 * 1024 * 1024  # 5 MB

PROTECTED_DIR_NAMES = {"outputs", "no_borrar", "final", "entregables", "imagenes_clave"}
LOCK_MARKER_FILES = {".no_borrar", "no_borrar.txt", "manifest_vivo.json"}
PROTECTED_3D_MODEL_EXTS = {
    ".glb", ".gltf", ".fbx", ".blend", ".3dm", ".gh", ".ghx",
    ".sldprt", ".sldasm", ".f3d", ".step", ".stp", ".stl",
}
IMAGE_CURATED_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
FRAME_DUMP_THRESHOLD = 40  # <40 imagenes en una carpeta = curadas/referencia (NO borrar)

IMMUTABLE_DEDUP_EXTS = {
    ".glb", ".bc7", ".mp4", ".mov", ".zip", ".pak", ".ucas", ".utoc",
    ".onnx", ".onnx_data", ".pdf", ".tif", ".lut", ".a", ".dll", ".pyd",
}

PROTECTED_PREFIXES = [
    r"~/Documents\proyectos",
    r"~/AppData/Local\Autodesk\Autodesk Fusion 360",
    r"~/.codex\sessions",
    r"~/.codex\thread_history_1.sqlite",
    r"~/.codex\state_5.sqlite",
    r"~/.codex\memories_1.sqlite",
    r"~/.codex\generated_images",
    r"~/.codex\.chatgpt-projects",
    r"~/.claude\projects",
    r"~/.gemini\antigravity\conversations",
    r"~/Desktop\pelicula jason",
    r"C:\pagefile.sys",
]

AUDIT_ROOTS = [
    str(CODEX_DOCS_DIR),
    str(DOT_CODEX_DIR),
    str(BRAIN_DIR),
    str(USER_HOME / ".claude"),
    str(USER_HOME / "Documents" / "Anatomy Astra"),
    str(USER_HOME / "Documents" / "Anatomy Astra - Versiones"),
    str(USER_HOME / "Documents" / "Proyecto claude ingenieria civil"),
    str(DESKTOP_DIR),
    str(USER_HOME / "Downloads"),
    str(USER_HOME / "AppData" / "Local" / "Temp"),
    str(USER_HOME / "AppData" / "Local" / "UnrealEngine"),
    str(USER_HOME / "AppData" / "Local" / "Claude"),
    str(USER_HOME / "AppData" / "Roaming" / "Codex"),
    str(USER_HOME / "AppData" / "Local" / "Packages" / "OpenAI.Codex_2p2nqsd0c76g0" / "LocalCache"),
    r"C:\$Recycle.Bin",
    r"C:\ProgramData\NVIDIA Corporation\Downloader",
]

CACHE_FULL_DIRS = [
    str(USER_HOME / "AppData" / "Local" / "uv" / "cache"),
    str(USER_HOME / "AppData" / "Local" / "pip" / "cache"),
    str(USER_HOME / "AppData" / "Local" / "npm-cache" / "_cacache"),
    str(USER_HOME / "AppData" / "Local" / "CrashDumps"),
    r"C:\ProgramData\NVIDIA Corporation\Downloader",
]

TEMP_STALE_DIR = str(USER_HOME / "AppData" / "Local" / "Temp")
TEMP_STALE_SECONDS = 3 * 3600

DEDUP_LOCAL_ROOTS = [
    str(CODEX_DOCS_DIR),
    str(DOT_CODEX_DIR / ".chatgpt-projects"),
    str(USER_HOME / "Documents" / "Proyecto claude ingenieria civil"),
    str(USER_HOME / "Documents" / "Anatomy Astra"),
    str(USER_HOME / "Documents" / "Anatomy Astra - Versiones"),
    str(USER_HOME / "Documents" / "Claude Hipersimulator"),
    str(USER_HOME / "Documents" / "Trabajo bueno - Claude Hipersimulator"),
]

DEDUP_ONEDRIVE_ROOTS = [
    str(DESKTOP_DIR),
]

UNREAL_SAVED_SUBDIRS = [
    "ShaderDebugInfo",
    "Cooked",
    "StagedBuilds",
    "Shaders",
    "Logs",
    "Crashes",
    "Temp",
    "Autosaves",
]

FILE_ATTRIBUTE_READONLY = 0x1
FILE_ATTRIBUTE_REPARSE_POINT = 0x400
FILE_ATTRIBUTE_OFFLINE = 0x1000
FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS = 0x400000
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000

# ---------------------------------------------------------------------------
# Win32 API helpers
# ---------------------------------------------------------------------------

_GetCompressedFileSizeW = ctypes.windll.kernel32.GetCompressedFileSizeW
_GetCompressedFileSizeW.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_ulong)]
_GetCompressedFileSizeW.restype = ctypes.c_ulong

_CreateFileW = ctypes.windll.kernel32.CreateFileW
_CreateFileW.argtypes = [
    ctypes.c_wchar_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p,
    ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p,
]
_CreateFileW.restype = ctypes.c_void_p

_GetFileInformationByHandle = ctypes.windll.kernel32.GetFileInformationByHandle
_CloseHandle = ctypes.windll.kernel32.CloseHandle

_CreateHardLinkW = ctypes.windll.kernel32.CreateHardLinkW
_CreateHardLinkW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_void_p]
_CreateHardLinkW.restype = ctypes.c_int


class BY_HANDLE_FILE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("dwFileAttributes", ctypes.c_ulong),
        ("ftCreationTime", ctypes.c_ulonglong),
        ("ftLastAccessTime", ctypes.c_ulonglong),
        ("ftLastWriteTime", ctypes.c_ulonglong),
        ("dwVolumeSerialNumber", ctypes.c_ulong),
        ("nFileSizeHigh", ctypes.c_ulong),
        ("nFileSizeLow", ctypes.c_ulong),
        ("nNumberOfLinks", ctypes.c_ulong),
        ("nFileIndexHigh", ctypes.c_ulong),
        ("nFileIndexLow", ctypes.c_ulong),
    ]


def strip_lp(path: str) -> str:
    if path.startswith("\\\\?\\UNC\\"):
        return "\\\\" + path[8:]
    if path.startswith("\\\\?\\"):
        return path[4:]
    return path


def lp(path: str) -> str:
    if path.startswith("\\\\?\\"):
        return path
    ap = os.path.abspath(path)
    if ap.startswith("\\\\"):
        return "\\\\?\\UNC\\" + ap[2:]
    return "\\\\?\\" + ap


def norm_win(path: str) -> str:
    return os.path.normcase(os.path.normpath(strip_lp(path))).rstrip("\\")


def phys_size(path: str) -> int:
    """Devuelve bytes fisicos reales ocupados en disco (GetCompressedFileSizeW)."""
    p = lp(path)
    hi = ctypes.c_ulong(0)
    ctypes.set_last_error(0)
    lo = _GetCompressedFileSizeW(p, ctypes.byref(hi))
    if lo == 0xFFFFFFFF and ctypes.get_last_error() != 0:
        try:
            return os.path.getsize(p)
        except OSError:
            return 0
    return (hi.value << 32) | lo


def is_dir_reparse(path: str) -> bool:
    """Solo aplicar a directorios: WoF (/exe:xpress8k) marca archivos con 0x400."""
    try:
        st = os.lstat(lp(path))
        return bool(st.st_file_attributes & FILE_ATTRIBUTE_REPARSE_POINT)
    except OSError:
        return True


def is_cloud_only(st: os.stat_result) -> bool:
    attrs = getattr(st, "st_file_attributes", 0)
    return bool(attrs & (FILE_ATTRIBUTE_OFFLINE | FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS))


def file_index(path: str) -> tuple[int, int] | None:
    """Devuelve (nFileIndexHigh<<32 | nFileIndexLow, nNumberOfLinks)."""
    h = _CreateFileW(lp(path), 0, 7, None, 3, FILE_FLAG_BACKUP_SEMANTICS, None)
    if not h or h in (-1, 0xFFFFFFFFFFFFFFFF):
        return None
    try:
        info = BY_HANDLE_FILE_INFORMATION()
        ok = _GetFileInformationByHandle(h, ctypes.byref(info))
        if not ok:
            return None
        fid = (info.nFileIndexHigh << 32) | info.nFileIndexLow
        return fid, info.nNumberOfLinks
    finally:
        _CloseHandle(h)


def gb(n_bytes: int) -> float:
    return round(n_bytes / (1024 ** 3), 3)


def mb(n_bytes: int) -> float:
    return round(n_bytes / (1024 ** 2), 2)


def is_under_or_equal(path: str, prefix: str) -> bool:
    p = norm_win(path)
    pre = norm_win(prefix)
    return p == pre or p.startswith(pre + "\\")


def overlaps_path(a: str, b: str) -> bool:
    na = norm_win(a)
    nb = norm_win(b)
    return na == nb or na.startswith(nb + "\\") or nb.startswith(na + "\\")


def is_outputs_path(path: str) -> bool:
    np = norm_win(path)
    parts = [seg for seg in np.split("\\") if seg]
    return any(seg in PROTECTED_DIR_NAMES for seg in parts)


def has_lock_marker(path: str) -> str | None:
    """Detecta carpeta protegida por nombre o archivo candado .NO_BORRAR / NO_BORRAR.txt en path o ancestros."""
    cur = strip_lp(os.path.abspath(strip_lp(path)))
    stop = norm_win(str(USER_HOME))
    # Primero comprobar segmentos de nombre sagrados
    parts = [seg for seg in norm_win(cur).split("\\") if seg]
    for seg in parts:
        if seg in PROTECTED_DIR_NAMES:
            return f"protected_dir_name:{seg}"
    # Subir hasta USER_HOME (o raiz de unidad) buscando archivo candado
    seen: set[str] = set()
    while True:
        nc = norm_win(cur)
        if not nc or nc in seen:
            break
        seen.add(nc)
        try:
            if os.path.isdir(lp(cur)):
                for name in os.listdir(lp(cur)):
                    if name.lower() in LOCK_MARKER_FILES:
                        return f"lock_file:{os.path.join(cur, name)}"
        except OSError:
            pass
        if nc == stop:
            break
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return None


def is_protected_path(path: str, lnk_paths: list[str] | None = None) -> tuple[bool, str]:
    np = norm_win(path)
    for pre in PROTECTED_PREFIXES:
        if is_under_or_equal(np, pre):
            return True, f"protected_prefix:{pre}"
    lock_reason = has_lock_marker(np)
    if lock_reason:
        return True, lock_reason
    if lnk_paths:
        for lp_item in lnk_paths:
            if lp_item and overlaps_path(np, lp_item):
                return True, f"desktop_lnk:{lp_item}"
    return False, ""


def write_json(path: str, data: Any) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# PowerShell bridges (shortcuts y procesos activos)
# ---------------------------------------------------------------------------

def _run_ps_json(ps_script: str) -> Any:
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    raw = (proc.stdout or "").strip()
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return []
    if isinstance(parsed, dict):
        return [parsed]
    return parsed if isinstance(parsed, list) else []


def _direct_python_script(target: str, arguments: str, wd: str) -> str:
    """Identifica solamente el programa .py/.pyw de una ejecución directa de Python."""
    import re
    if not arguments or not re.fullmatch(r"(?:py|python)w?(?:\d+(?:\.\d+)*)?(?:\.exe)?",
                                      os.path.basename(target),re.I):
        return ""
    import shlex
    try:
        parts=iter(shlex.split(arguments, posix=False))
        for item in parts:
            part=item.strip('"')
            if part in ("-m", "-c", "-") or part.startswith(("-c","-m")):
                return ""
            if part in ("-W", "-X", "--check-hash-based-pycs"):
                next(parts,None)
                continue
            if part.startswith("-"):
                continue
            if not part.lower().endswith((".py", ".pyw")):
                return ""
            script=os.path.expandvars(part)
            if os.path.isabs(script):
                return os.path.normpath(script)
            # No resolver un nombre relativo respecto del directorio donde corre la auditoría.
            if not wd or not os.path.isabs(os.path.expandvars(wd)):
                return script
            return os.path.normpath(os.path.join(os.path.expandvars(wd),script))
    except ValueError:
        return ""
    return ""


def get_desktop_shortcuts() -> list[dict[str, Any]]:
    ps = r"""
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$ErrorActionPreference = 'Stop'
$sh = New-Object -ComObject WScript.Shell
$items = @(Get-ChildItem -Path '~/Desktop' -Filter '*.lnk' | ForEach-Object {
    $s = $sh.CreateShortcut($_.FullName)
    [PSCustomObject]@{
        name        = $_.Name
        full_path   = $_.FullName
        target      = [string]$s.TargetPath
        arguments   = [string]$s.Arguments
        working_dir = [string]$s.WorkingDirectory
        icon_raw    = [string]$s.IconLocation
    }
})
$items | ConvertTo-Json -Depth 3 -Compress
"""
    raw_items = _run_ps_json(ps)
    result = []
    for item in raw_items:
        target = (item.get("target") or "").strip()
        wd = (item.get("working_dir") or "").strip()
        icon_raw = (item.get("icon_raw") or "").strip()
        icon_path = icon_raw.split(",", 1)[0].strip().strip('"') if icon_raw else ""
        icon_exp = os.path.expandvars(icon_path) if icon_path else ""
        target_exp = os.path.expandvars(target) if target else ""
        script = _direct_python_script(target_exp,item.get("arguments") or "",wd)
        script_exists = bool(os.path.isabs(script) and os.path.isfile(lp(script))) if script else None
        # No guardar la línea de argumentos. Puede contener datos privados.
        target_exists = (True if not target_exp else os.path.exists(target_exp)) and script_exists is not False
        icon_exists = True if not icon_exp else os.path.exists(icon_exp)
        result.append({
            "name": item.get("name", ""),
            "full_path": item.get("full_path", ""),
            "target": target,
            "working_dir": wd,
            "python_script": script,
            "python_script_exists": script_exists,
            "icon_raw": icon_raw,
            "icon_path": icon_exp,
            "target_exists": target_exists,
            "icon_exists": icon_exists,
        })
    return result


def get_shortcut_protected_paths(shortcuts: list[dict[str, Any]]) -> list[str]:
    paths: list[str] = []
    for s in shortcuts:
        for key in ("target", "working_dir", "python_script", "icon_path", "full_path"):
            if s.get(key):
                paths.append(os.path.expandvars(s[key]))
    return paths


def get_active_codex_processes() -> list[dict[str, Any]]:
    ps = r"""
$ErrorActionPreference = 'SilentlyContinue'
$procs = @(Get-CimInstance Win32_Process | Where-Object {
    $_.Name -match 'codex|chatgpt|unreal|editor|ffmpeg|blender|python' -or
    ($_.ExecutablePath -match 'Codex|Documents\\Codex|Anatomy') -or
    ($_.CommandLine -match 'Documents\\Codex|Anatomy Astra|brain\\')
} | ForEach-Object {
    [PSCustomObject]@{
        pid  = [int]$_.ProcessId
        name = [string]$_.Name
        exe  = [string]$_.ExecutablePath
        cmd  = [string]$_.CommandLine
    }
})
$procs | ConvertTo-Json -Depth 3 -Compress
"""
    return _run_ps_json(ps)


def process_references_dir(procs: list[dict[str, Any]], directory: str) -> list[dict[str, Any]]:
    needle = norm_win(directory)
    needle_fwd = needle.replace("\\", "/")
    hits = []
    for p in procs:
        blob = ((p.get("exe") or "") + " " + (p.get("cmd") or "")).lower()
        if needle in blob or needle_fwd in blob:
            hits.append({"pid": p.get("pid"), "name": p.get("name")})
    return hits


# ---------------------------------------------------------------------------
# Utilidades de escaneo y hashing
# ---------------------------------------------------------------------------

def dir_stats(root: str) -> dict[str, Any]:
    total_phys = 0
    total_files = 0
    newest_mtime = 0.0
    if not os.path.exists(lp(root)):
        return {"phys_bytes": 0, "files": 0, "newest_mtime": 0.0}
    for dp, dns, fns in os.walk(lp(root)):
        dns[:] = [d for d in dns if not is_dir_reparse(os.path.join(dp, d))]
        for f in fns:
            fp = os.path.join(dp, f)
            try:
                st = os.lstat(fp)
                if is_cloud_only(st):
                    continue
                total_phys += phys_size(fp)
                total_files += 1
                if st.st_mtime > newest_mtime:
                    newest_mtime = st.st_mtime
            except OSError:
                continue
    return {"phys_bytes": total_phys, "files": total_files, "newest_mtime": newest_mtime}


def classify_reclaimable_file(fp: str, st: os.stat_result) -> bool:
    ext = os.path.splitext(fp)[1].lower()
    if ext in PROTECTED_3D_MODEL_EXTS:
        return False
    if ext in KEEP_CONTEXT_EXTS and st.st_size <= MAX_KEEP_CONTEXT_BYTES:
        return False
    return True


def safe_unlink(path: str, st: os.stat_result | None = None) -> None:
    p = lp(path)
    if st is None:
        st = os.lstat(p)
    if st.st_file_attributes & FILE_ATTRIBUTE_READONLY:
        os.chmod(p, 0o666)
    os.unlink(p)


def partial_md5(path: str, size: int) -> bytes:
    h = hashlib.md5()
    with open(lp(path), "rb") as fh:
        h.update(fh.read(65536))
        if size > 131072:
            fh.seek(-65536, 2)
            h.update(fh.read(65536))
    return h.digest()


def sha256_full(path: str) -> bytes:
    h = hashlib.sha256()
    with open(lp(path), "rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.digest()


# ---------------------------------------------------------------------------
# Subcomando: audit
# ---------------------------------------------------------------------------

def cmd_audit(args: argparse.Namespace) -> dict[str, Any]:
    now = time.time()
    cutoff = now - args.hours * 3600.0
    du = shutil.disk_usage("C:\\")
    pagefile_b = os.path.getsize(r"C:\pagefile.sys") if os.path.exists(r"C:\pagefile.sys") else 0
    hiberfil_b = os.path.getsize(r"C:\hiberfil.sys") if os.path.exists(r"C:\hiberfil.sys") else 0

    buckets: dict[str, dict[str, Any]] = {}
    for root in AUDIT_ROOTS:
        if not os.path.exists(lp(root)):
            continue
        is_codex_docs = norm_win(root) == norm_win(str(CODEX_DOCS_DIR))
        is_chatgpt_proj_parent = norm_win(root) == norm_win(str(DOT_CODEX_DIR))
        is_brain = norm_win(root) == norm_win(str(BRAIN_DIR))

        for dp, dns, fns in os.walk(lp(root)):
            dns[:] = [d for d in dns if not is_dir_reparse(os.path.join(dp, d))]
            for f in fns:
                fp = os.path.join(dp, f)
                try:
                    st = os.lstat(fp)
                    if st.st_mtime < cutoff:
                        continue
                    if is_cloud_only(st):
                        continue
                    psz = phys_size(fp)
                    if psz <= 0:
                        continue
                    rel = os.path.relpath(strip_lp(fp), root)
                    parts = rel.split(os.sep)
                    if is_codex_docs and len(parts) >= 3:
                        key = os.path.join(root, parts[0], parts[1])
                    elif is_chatgpt_proj_parent and parts[0] == ".chatgpt-projects" and len(parts) >= 4:
                        key = os.path.join(root, parts[0], parts[1], parts[2])
                    elif is_brain and len(parts) >= 2:
                        key = os.path.join(root, parts[0])
                    elif len(parts) >= 2:
                        key = os.path.join(root, parts[0])
                    else:
                        key = root
                    entry = buckets.setdefault(
                        key,
                        {"phys_bytes": 0, "files": 0, "newest_mtime": 0.0, "max_file": "", "max_bytes": 0},
                    )
                    entry["phys_bytes"] += psz
                    entry["files"] += 1
                    if st.st_mtime > entry["newest_mtime"]:
                        entry["newest_mtime"] = st.st_mtime
                    if psz > entry["max_bytes"]:
                        entry["max_bytes"] = psz
                        entry["max_file"] = strip_lp(fp)
                except OSError:
                    continue

    bucket_list = []
    for key, info in sorted(buckets.items(), key=lambda kv: -kv[1]["phys_bytes"]):
        if info["phys_bytes"] >= 10 * 1024 * 1024:
            bucket_list.append({
                "path": key,
                "phys_gb": gb(info["phys_bytes"]),
                "phys_mb": mb(info["phys_bytes"]),
                "files": info["files"],
                "age_min": round((now - info["newest_mtime"]) / 60.0, 1),
                "largest_file": os.path.basename(info["max_file"]),
                "largest_mb": mb(info["max_bytes"]),
            })

    total_new_bytes = sum(v["phys_bytes"] for v in buckets.values())

    # Escanear work/ y scratch/ reclamables (solo lectura)
    reclaimable = []
    if CODEX_DOCS_DIR.exists():
        for day in sorted(os.listdir(lp(str(CODEX_DOCS_DIR)))):
            day_p = os.path.join(str(CODEX_DOCS_DIR), day)
            if not os.path.isdir(lp(day_p)) or is_dir_reparse(day_p):
                continue
            for chat in sorted(os.listdir(lp(day_p))):
                chat_p = os.path.join(day_p, chat)
                if not os.path.isdir(lp(chat_p)) or is_dir_reparse(chat_p):
                    continue
                for sub in ("work", "tmp", "browser_sandbox"):
                    sub_p = os.path.join(chat_p, sub)
                    if os.path.isdir(lp(sub_p)) and not is_dir_reparse(sub_p):
                        st_info = dir_stats(sub_p)
                        if st_info["phys_bytes"] >= 20 * 1024 * 1024:
                            reclaimable.append({
                                "kind": f"codex_{sub}",
                                "path": sub_p,
                                "phys_gb": gb(st_info["phys_bytes"]),
                                "files": st_info["files"],
                                "age_min": round((now - st_info["newest_mtime"]) / 60.0, 1) if st_info["newest_mtime"] else -1,
                            })

    if BRAIN_DIR.exists():
        for bid in sorted(os.listdir(lp(str(BRAIN_DIR)))):
            bp = os.path.join(str(BRAIN_DIR), bid)
            if not os.path.isdir(lp(bp)) or is_dir_reparse(bp):
                continue
            for sub in ("scratch", "browser_sandbox"):
                sub_p = os.path.join(bp, sub)
                if os.path.isdir(lp(sub_p)) and not is_dir_reparse(sub_p):
                    st_info = dir_stats(sub_p)
                    if st_info["phys_bytes"] >= 20 * 1024 * 1024:
                        reclaimable.append({
                            "kind": f"gemini_{sub}",
                            "path": sub_p,
                            "phys_gb": gb(st_info["phys_bytes"]),
                            "files": st_info["files"],
                            "age_min": round((now - st_info["newest_mtime"]) / 60.0, 1) if st_info["newest_mtime"] else -1,
                        })

    reclaimable.sort(key=lambda x: -x["phys_gb"])

    data = {
        "command": "audit",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "hours": args.hours,
        "disk_c": {
            "total_gb": gb(du.total),
            "used_gb": gb(du.used),
            "free_gb": gb(du.free),
            "pagefile_gb": gb(pagefile_b),
            "hiberfil_gb": gb(hiberfil_b),
        },
        "total_detected_new_gb": gb(total_new_bytes),
        "growth_buckets": bucket_list[:40],
        "reclaimable_work_scratch": reclaimable[:30],
    }
    write_json(args.output, data)

    print(
        f"[audit] C: libre={data['disk_c']['free_gb']:.2f} GB | usado={data['disk_c']['used_gb']:.2f} GB | "
        f"pagefile={data['disk_c']['pagefile_gb']:.2f} GB | nuevo({args.hours}h)={data['total_detected_new_gb']:.2f} GB"
    )
    for b in bucket_list[:12]:
        print(f"  {b['phys_gb']:6.2f} GB ({b['files']:5d} files, {b['age_min']:6.1f}m) | {b['path']}")
    print(f"[audit] JSON escrito en: {args.output}")
    return data


# ---------------------------------------------------------------------------
# Subcomando: clean-ai
# ---------------------------------------------------------------------------

def cmd_clean_ai(args: argparse.Namespace) -> dict[str, Any]:
    apply_mode = bool(args.apply)
    min_age_codex = max(0, int(args.min_age_min))
    min_age_brain = max(180, min_age_codex)
    exclude_brains = {x.lower() for x in (args.exclude_brain or [])}
    now = time.time()

    free_before = shutil.disk_usage("C:\\").free
    shortcuts = get_desktop_shortcuts()
    lnk_paths = get_shortcut_protected_paths(shortcuts)
    procs = get_active_codex_processes()

    targets_report = []
    skipped = []
    total_target_bytes = 0
    total_target_files = 0
    total_kept_files = 0
    total_kept_bytes = 0
    total_failed = 0

    def process_temp_dir(target_dir: str, kind: str, min_age_m: int, chat_guard_dir: str | None = None) -> None:
        nonlocal total_target_bytes, total_target_files, total_kept_files, total_kept_bytes, total_failed
        if not os.path.isdir(lp(target_dir)) or is_dir_reparse(target_dir):
            return
        guard_dir = chat_guard_dir or target_dir
        prot, reason = is_protected_path(guard_dir, lnk_paths)
        if prot:
            skipped.append({"path": target_dir, "reason": reason})
            return
        prot_t, reason_t = is_protected_path(target_dir, lnk_paths)
        if prot_t:
            skipped.append({"path": target_dir, "reason": reason_t})
            return
        proc_hits = process_references_dir(procs, guard_dir)
        if proc_hits:
            skipped.append({"path": target_dir, "reason": f"active_process:{proc_hits[:3]}"})
            return

        st_info = dir_stats(target_dir)
        if st_info["files"] == 0:
            return
        age_m = (now - st_info["newest_mtime"]) / 60.0 if st_info["newest_mtime"] else 999999.0
        if age_m < min_age_m:
            skipped.append({"path": target_dir, "reason": f"recent_activity:{age_m:.1f}m<{min_age_m}m"})
            return

        d_del_bytes = 0
        d_del_files = 0
        d_kept_files = 0
        d_kept_bytes = 0
        d_failed = 0

        for dp, dns, fns in os.walk(lp(target_dir), topdown=False):
            if is_dir_reparse(dp):
                continue
            # Proteger cualquier subcarpeta sagrada o con archivo candado .NO_BORRAR / NO_BORRAR.txt
            if has_lock_marker(dp):
                for f in fns:
                    fp = os.path.join(dp, f)
                    try:
                        st = os.lstat(fp)
                        if not is_cloud_only(st):
                            d_kept_files += 1
                            d_kept_bytes += phys_size(fp)
                    except OSError:
                        pass
                continue
            # Proteger imagenes curadas / de referencia (< FRAME_DUMP_THRESHOLD en una carpeta)
            img_count_in_dir = sum(
                1 for fn in fns if os.path.splitext(fn)[1].lower() in IMAGE_CURATED_EXTS
            )
            protect_curated_imgs = 0 < img_count_in_dir < FRAME_DUMP_THRESHOLD
            for f in fns:
                fp = os.path.join(dp, f)
                try:
                    st = os.lstat(fp)
                    if is_cloud_only(st):
                        continue
                    psz = phys_size(fp)
                    ext = os.path.splitext(f)[1].lower()
                    if protect_curated_imgs and ext in IMAGE_CURATED_EXTS:
                        d_kept_files += 1
                        d_kept_bytes += psz
                        continue
                    if not classify_reclaimable_file(fp, st):
                        d_kept_files += 1
                        d_kept_bytes += psz
                        continue
                    if apply_mode:
                        safe_unlink(fp, st)
                    d_del_bytes += psz
                    d_del_files += 1
                except OSError:
                    d_failed += 1
            if apply_mode and norm_win(dp) != norm_win(target_dir):
                try:
                    if not os.listdir(dp):
                        os.rmdir(dp)
                except OSError:
                    pass

        total_target_bytes += d_del_bytes
        total_target_files += d_del_files
        total_kept_files += d_kept_files
        total_kept_bytes += d_kept_bytes
        total_failed += d_failed
        if d_del_files > 0 or d_kept_files > 0:
            targets_report.append({
                "kind": kind,
                "path": target_dir,
                "age_min": round(age_m, 1),
                "reclaim_gb": gb(d_del_bytes),
                "reclaim_files": d_del_files,
                "kept_context_files": d_kept_files,
                "kept_context_mb": mb(d_kept_bytes),
                "failed": d_failed,
            })

    # 1. Codex Documents\<date>\<chat>\{work,tmp,browser_sandbox} + raw sueltos >=50 MB
    if CODEX_DOCS_DIR.exists():
        for day in sorted(os.listdir(lp(str(CODEX_DOCS_DIR)))):
            day_p = os.path.join(str(CODEX_DOCS_DIR), day)
            if not os.path.isdir(lp(day_p)) or is_dir_reparse(day_p):
                continue
            for chat in sorted(os.listdir(lp(day_p))):
                chat_p = os.path.join(day_p, chat)
                if not os.path.isdir(lp(chat_p)) or is_dir_reparse(chat_p):
                    continue
                for sub in ("work", "tmp", "browser_sandbox"):
                    sub_p = os.path.join(chat_p, sub)
                    if not os.path.isdir(lp(sub_p)):
                        continue
                    if sub == "work":
                        st_w = dir_stats(sub_p)
                        age_w = (now - st_w["newest_mtime"]) / 60.0 if st_w["newest_mtime"] else 999999.0
                        if age_w >= min_age_codex:
                            process_temp_dir(sub_p, "codex_work", min_age_codex, chat_guard_dir=chat_p)
                        else:
                            prot_chat, reason_chat = is_protected_path(chat_p, lnk_paths)
                            if prot_chat:
                                skipped.append({"path": sub_p, "reason": reason_chat})
                            elif process_references_dir(procs, chat_p):
                                skipped.append({"path": sub_p, "reason": "active_process:chat"})
                            else:
                                for child in sorted(os.listdir(lp(sub_p))):
                                    child_p = os.path.join(sub_p, child)
                                    if os.path.isdir(lp(child_p)) and not is_dir_reparse(child_p):
                                        process_temp_dir(child_p, "codex_work_sub", min_age_codex, chat_guard_dir=child_p)
                    else:
                        process_temp_dir(sub_p, f"codex_{sub}", min_age_codex, chat_guard_dir=chat_p)

                # Archivos sueltos .raw / .pcm >= 50 MB en raiz de chat inactivo (nunca en outputs)
                prot_c, _ = is_protected_path(chat_p, lnk_paths)
                if not prot_c and not process_references_dir(procs, chat_p):
                    for name in os.listdir(lp(chat_p)):
                        fp = os.path.join(chat_p, name)
                        if not os.path.isfile(lp(fp)):
                            continue
                        ext = os.path.splitext(name)[1].lower()
                        if ext not in (".raw", ".pcm"):
                            continue
                        try:
                            st = os.lstat(fp)
                            age_m = (now - st.st_mtime) / 60.0
                            if st.st_size >= 50 * 1024 * 1024 and age_m >= min_age_codex:
                                psz = phys_size(fp)
                                if apply_mode:
                                    safe_unlink(fp, st)
                                total_target_bytes += psz
                                total_target_files += 1
                                targets_report.append({
                                    "kind": "codex_stray_raw",
                                    "path": fp,
                                    "age_min": round(age_m, 1),
                                    "reclaim_gb": gb(psz),
                                    "reclaim_files": 1,
                                    "kept_context_files": 0,
                                    "kept_context_mb": 0.0,
                                    "failed": 0,
                                })
                        except OSError:
                            total_failed += 1

    # 2. Gemini/Antigravity brain\<id>\{scratch,browser_sandbox}
    if BRAIN_DIR.exists():
        for bid in sorted(os.listdir(lp(str(BRAIN_DIR)))):
            if bid.lower() in exclude_brains:
                skipped.append({"path": os.path.join(str(BRAIN_DIR), bid), "reason": "excluded_brain"})
                continue
            bp = os.path.join(str(BRAIN_DIR), bid)
            if not os.path.isdir(lp(bp)) or is_dir_reparse(bp):
                continue
            for sub in ("scratch", "browser_sandbox"):
                sub_p = os.path.join(bp, sub)
                if os.path.isdir(lp(sub_p)):
                    process_temp_dir(sub_p, f"gemini_{sub}", min_age_brain, chat_guard_dir=bp)

    free_after = shutil.disk_usage("C:\\").free
    targets_report.sort(key=lambda x: -x["reclaim_gb"])

    data = {
        "command": "clean-ai",
        "mode": "APPLY" if apply_mode else "DRY_RUN",
        "min_age_codex_min": min_age_codex,
        "min_age_brain_min": min_age_brain,
        "exclude_brain": sorted(exclude_brains),
        "reclaimed_or_eligible_gb": gb(total_target_bytes),
        "reclaimed_or_eligible_files": total_target_files,
        "kept_context_files": total_kept_files,
        "kept_context_mb": mb(total_kept_bytes),
        "failed_files": total_failed,
        "free_before_gb": gb(free_before),
        "free_after_gb": gb(free_after),
        "actual_gain_gb": gb(free_after - free_before),
        "targets": targets_report,
        "skipped": skipped,
    }
    write_json(args.output, data)

    print(
        f"[clean-ai] mode={data['mode']} | {'eliminado' if apply_mode else 'reclamable'}="
        f"{data['reclaimed_or_eligible_gb']:.2f} GB ({total_target_files} archivos) | "
        f"contexto_conservado={total_kept_files} archivos ({mb(total_kept_bytes):.1f} MB) | "
        f"fallidos={total_failed} | omitidos={len(skipped)}"
    )
    if apply_mode:
        print(f"  C: libre {gb(free_before):.2f} -> {gb(free_after):.2f} GB (+{gb(free_after-free_before):.2f} GB)")
    for t in targets_report[:10]:
        if t["reclaim_files"] > 0:
            print(f"  {t['reclaim_gb']:6.2f} GB ({t['reclaim_files']:5d} del, {t['kept_context_files']:5d} kept) | {t['path']}")
    print(f"[clean-ai] JSON escrito en: {args.output}")
    return data


# ---------------------------------------------------------------------------
# Subcomando: clean-unreal
# ---------------------------------------------------------------------------

def cmd_clean_unreal(args: argparse.Namespace) -> dict[str, Any]:
    project = os.path.abspath(args.project)
    apply_mode = bool(args.apply)
    now = time.time()
    free_before = shutil.disk_usage("C:\\").free

    if not os.path.isdir(lp(project)):
        err = {"command": "clean-unreal", "error": f"No existe proyecto: {project}"}
        write_json(args.output, err)
        print(f"[clean-unreal] ERROR: no existe {project}", file=sys.stderr)
        sys.exit(1)

    shortcuts = get_desktop_shortcuts()
    lnk_paths = get_shortcut_protected_paths(shortcuts)

    candidates: list[tuple[str, str]] = []
    skipped = []

    # 1. Caches regenerables UE5
    for cache_name in ("Intermediate", "DerivedDataCache"):
        cp = os.path.join(project, cache_name)
        if os.path.isdir(lp(cp)):
            candidates.append(("ue_cache", cp))

    saved_p = os.path.join(project, "Saved")
    if os.path.isdir(lp(saved_p)):
        for sub in UNREAL_SAVED_SUBDIRS:
            sp = os.path.join(saved_p, sub)
            if os.path.isdir(lp(sp)):
                candidates.append(("ue_saved_cache", sp))

    # 2. Builds Salida* antiguos (>12h, nunca el mas reciente ni apuntado por .lnk)
    salidas = []
    for name in os.listdir(lp(project)):
        if name.lower().startswith("salida"):
            sp = os.path.join(project, name)
            if os.path.isdir(lp(sp)) and not is_dir_reparse(sp):
                st_info = dir_stats(sp)
                salidas.append((st_info["newest_mtime"], sp, st_info))
    salidas.sort(key=lambda x: x[0], reverse=True)
    for idx, (mtime, sp, st_info) in enumerate(salidas):
        if idx == 0:
            skipped.append({"path": sp, "reason": "newest_salida_build"})
            continue
        if any(overlaps_path(sp, lp_item) for lp_item in lnk_paths):
            skipped.append({"path": sp, "reason": "desktop_lnk_target"})
            continue
        age_h = (now - mtime) / 3600.0 if mtime else 999.0
        if age_h <= 12.0:
            skipped.append({"path": sp, "reason": f"recent_build:{age_h:.1f}h<=12h"})
            continue
        candidates.append(("superseded_salida", sp))

    report_items = []
    total_bytes = 0
    total_files = 0
    total_failed = 0

    for kind, cp in candidates:
        if any(overlaps_path(cp, lp_item) for lp_item in lnk_paths):
            skipped.append({"path": cp, "reason": "desktop_lnk_target"})
            continue
        lock_r = has_lock_marker(cp)
        if lock_r:
            skipped.append({"path": cp, "reason": lock_r})
            continue
        b = 0
        n = 0
        fail = 0
        for dp, dns, fns in os.walk(lp(cp), topdown=False):
            if is_dir_reparse(dp) or has_lock_marker(dp):
                continue
            for f in fns:
                fp = os.path.join(dp, f)
                try:
                    st = os.lstat(fp)
                    psz = phys_size(fp)
                    if apply_mode:
                        safe_unlink(fp, st)
                    b += psz
                    n += 1
                except OSError:
                    fail += 1
            if apply_mode:
                try:
                    if not os.listdir(dp):
                        os.rmdir(dp)
                except OSError:
                    pass
        total_bytes += b
        total_files += n
        total_failed += fail
        report_items.append({"kind": kind, "path": cp, "reclaim_gb": gb(b), "files": n, "failed": fail})

    free_after = shutil.disk_usage("C:\\").free
    data = {
        "command": "clean-unreal",
        "mode": "APPLY" if apply_mode else "DRY_RUN",
        "project": project,
        "reclaimed_or_eligible_gb": gb(total_bytes),
        "files": total_files,
        "failed": total_failed,
        "free_before_gb": gb(free_before),
        "free_after_gb": gb(free_after),
        "actual_gain_gb": gb(free_after - free_before),
        "items": report_items,
        "skipped": skipped,
    }
    write_json(args.output, data)
    print(
        f"[clean-unreal] mode={data['mode']} | proyecto={project} | "
        f"{'eliminado' if apply_mode else 'reclamable'}={gb(total_bytes):.2f} GB ({total_files} archivos) | "
        f"omitidos={len(skipped)}"
    )
    print(f"[clean-unreal] JSON escrito en: {args.output}")
    return data


# ---------------------------------------------------------------------------
# Subcomando: clean-caches
# ---------------------------------------------------------------------------

def cmd_clean_caches(args: argparse.Namespace) -> dict[str, Any]:
    apply_mode = bool(args.apply)
    now = time.time()
    free_before = shutil.disk_usage("C:\\").free

    items = []
    total_bytes = 0
    total_files = 0
    total_failed = 0

    for cd in CACHE_FULL_DIRS:
        if not os.path.isdir(lp(cd)):
            continue
        b, n, fail = 0, 0, 0
        for dp, dns, fns in os.walk(lp(cd), topdown=False):
            if is_dir_reparse(dp):
                continue
            for f in fns:
                fp = os.path.join(dp, f)
                try:
                    st = os.lstat(fp)
                    psz = phys_size(fp)
                    if apply_mode:
                        safe_unlink(fp, st)
                    b += psz
                    n += 1
                except OSError:
                    fail += 1
            if apply_mode and norm_win(dp) != norm_win(cd):
                try:
                    if not os.listdir(dp):
                        os.rmdir(dp)
                except OSError:
                    pass
        total_bytes += b
        total_files += n
        total_failed += fail
        items.append({"kind": "cache", "path": cd, "reclaim_gb": gb(b), "files": n, "failed": fail})

    # Stale >3h in AppData\Local\Temp
    if os.path.isdir(lp(TEMP_STALE_DIR)):
        b, n, fail = 0, 0, 0
        for dp, dns, fns in os.walk(lp(TEMP_STALE_DIR), topdown=False):
            if is_dir_reparse(dp):
                continue
            for f in fns:
                fp = os.path.join(dp, f)
                try:
                    st = os.lstat(fp)
                    if (now - st.st_mtime) <= TEMP_STALE_SECONDS:
                        continue
                    psz = phys_size(fp)
                    if apply_mode:
                        safe_unlink(fp, st)
                    b += psz
                    n += 1
                except OSError:
                    fail += 1
            if apply_mode and norm_win(dp) != norm_win(TEMP_STALE_DIR):
                try:
                    if not os.listdir(dp):
                        os.rmdir(dp)
                except OSError:
                    pass
        total_bytes += b
        total_files += n
        total_failed += fail
        items.append({"kind": "temp_stale_3h", "path": TEMP_STALE_DIR, "reclaim_gb": gb(b), "files": n, "failed": fail})

    recycle_info = {"included": bool(args.include_recycle_bin), "cleared": False, "phys_gb_before": 0.0}
    if os.path.exists(lp(r"C:\$Recycle.Bin")):
        rb_stats = dir_stats(r"C:\$Recycle.Bin")
        recycle_info["phys_gb_before"] = gb(rb_stats["phys_bytes"])
        if args.include_recycle_bin and apply_mode:
            subprocess.run(
                [
                    "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
                    "Clear-RecycleBin -DriveLetter C -Force -ErrorAction SilentlyContinue",
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            recycle_info["cleared"] = True

    free_after = shutil.disk_usage("C:\\").free
    data = {
        "command": "clean-caches",
        "mode": "APPLY" if apply_mode else "DRY_RUN",
        "reclaimed_or_eligible_gb": gb(total_bytes),
        "files": total_files,
        "failed": total_failed,
        "recycle_bin": recycle_info,
        "free_before_gb": gb(free_before),
        "free_after_gb": gb(free_after),
        "actual_gain_gb": gb(free_after - free_before),
        "items": items,
    }
    write_json(args.output, data)
    print(
        f"[clean-caches] mode={data['mode']} | caches={gb(total_bytes):.2f} GB ({total_files} archivos) | "
        f"papelera={recycle_info['phys_gb_before']:.2f} GB (cleared={recycle_info['cleared']})"
    )
    if apply_mode:
        print(f"  C: libre {gb(free_before):.2f} -> {gb(free_after):.2f} GB (+{gb(free_after-free_before):.2f} GB)")
    print(f"[clean-caches] JSON escrito en: {args.output}")
    return data


# ---------------------------------------------------------------------------
# Subcomando: dedup (hardlinks SHA-256 separados local vs OneDrive)
# ---------------------------------------------------------------------------

def _dedup_domain(roots: list[str], label: str, min_bytes: int, apply_mode: bool) -> dict[str, Any]:
    # Las mismas exclusiones se aplican al archivo maestro y a sus posibles copias.
    shortcuts = get_desktop_shortcuts()
    if not shortcuts and any(DESKTOP_DIR.glob("*.lnk")):
        raise RuntimeError("Faltan los destinos de los accesos. No se puede comparar el dominio.")
    lnk_paths = get_shortcut_protected_paths(shortcuts)
    candidates = []
    prior = {}
    def no_tocar(p):
        return is_protected_path(strip_lp(p), lnk_paths)[0]
    def intacto(p):
        try:
            st = os.lstat(lp(p))
            return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns) == prior[p] and not no_tocar(p)
        except OSError:
            return False
    by_sz: dict[tuple[str, int], list[str]] = {}
    for r in roots:
        if not os.path.isdir(lp(r)):
            continue
        if is_dir_reparse(r) or is_protected_path(r)[0]:
            continue
        for dp, dns, fns in os.walk(lp(r)):
            # No tratar como protegido todo el Escritorio solo porque contiene un acceso.
            current = norm_win(dp)
            if (any(name.lower() in LOCK_MARKER_FILES for name in fns)
                    or is_outputs_path(current)
                    or any(is_under_or_equal(current, pre) for pre in PROTECTED_PREFIXES)
                    or any(is_under_or_equal(current, pre) for pre in lnk_paths if pre)):
                dns[:] = []
                continue
            dns[:] = [d for d in dns if d.lower() != ".git" and not is_dir_reparse(os.path.join(dp, d))]
            for f in fns:
                ext = os.path.splitext(f)[1].lower()
                if ext not in IMMUTABLE_DEDUP_EXTS:
                    continue
                fp = os.path.join(dp, f)
                try:
                    st = os.lstat(fp)
                    if is_cloud_only(st):
                        continue
                    if (st.st_size >= min_bytes and st.st_nlink == 1 and not os.path.islink(fp)
                            and not no_tocar(fp)):
                        prior[fp] = (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns)
                        by_sz.setdefault((ext, st.st_size), []).append(fp)
                except OSError:
                    continue

    linked = 0
    saved_bytes = 0
    failed = 0
    groups_matched = 0

    for (ext, sz), paths in by_sz.items():
        if len(paths) < 2:
            continue
        by_part: dict[bytes, list[str]] = {}
        for p in paths:
            try:
                by_part.setdefault(partial_md5(p, sz), []).append(p)
            except OSError:
                continue
        for _, ppaths in by_part.items():
            if len(ppaths) < 2:
                continue
            by_full: dict[bytes, list[str]] = {}
            for p in ppaths:
                try:
                    by_full.setdefault(sha256_full(p), []).append(p)
                except OSError:
                    continue
            for _, fpaths in by_full.items():
                if len(fpaths) < 2:
                    continue
                master = fpaths[0]
                m_idx = file_index(master)
                if m_idx is None:
                    continue
                mfid = m_idx[0]
                unique_dups = []
                for dup in fpaths[1:]:
                    d_idx = file_index(dup)
                    if d_idx is None or d_idx[0] == mfid:
                        continue
                    unique_dups.append((dup, phys_size(dup)))
                if not unique_dups:
                    continue
                groups_matched += 1
                seen_fids = {mfid}
                for dup, psz in unique_dups:
                    d_idx = file_index(dup)
                    if d_idx is None or d_idx[0] in seen_fids:
                        continue
                    if not intacto(master) or not intacto(dup):
                        continue
                    seen_fids.add(d_idx[0])
                    candidates.append({"master":strip_lp(master),"duplicate":strip_lp(dup),"bytes":sz})
                    if not apply_mode:
                        linked += 1
                        saved_bytes += psz
                        continue
                    bak = dup + ".dedup_tmp"
                    if os.path.lexists(lp(bak)) or no_tocar(bak):
                        failed += 1
                        continue
                    try:
                        os.rename(lp(dup), lp(bak))
                        if _CreateHardLinkW(lp(dup), lp(master), None):
                            try:
                                os.chmod(lp(bak), 0o666)
                            except OSError:
                                pass
                            os.unlink(lp(bak))
                            linked += 1
                            saved_bytes += psz
                        else:
                            os.rename(lp(bak), lp(dup))
                            failed += 1
                    except OSError:
                        failed += 1
                        if os.path.exists(lp(bak)) and not os.path.exists(lp(dup)):
                            try:
                                os.rename(lp(bak), lp(dup))
                            except OSError:
                                pass

    return {
        "domain": label,
        "groups_matched": groups_matched,
        "candidate_pairs": candidates,
        "linked_or_eligible_files": linked,
        "saved_or_eligible_gb": gb(saved_bytes),
        "failed": failed,
    }


def cmd_dedup(args: argparse.Namespace) -> dict[str, Any]:
    apply_mode = bool(args.apply)
    min_bytes = max(1, int(args.min_mb)) * 1024 * 1024
    free_before = shutil.disk_usage("C:\\").free
    domains = []
    if args.domain in ("local", "both"):
        domains.append(_dedup_domain(DEDUP_LOCAL_ROOTS, "LOCAL", min_bytes, apply_mode))
    if args.domain in ("onedrive", "both"):
        domains.append(_dedup_domain(DEDUP_ONEDRIVE_ROOTS, "ONEDRIVE_DESKTOP", min_bytes, apply_mode))
    free_after = shutil.disk_usage("C:\\").free

    data = {
        "command": "dedup",
        "mode": "APPLY" if apply_mode else "DRY_RUN",
        "domain": args.domain,
        "min_mb": int(args.min_mb),
        "total_linked_or_eligible": sum(d["linked_or_eligible_files"] for d in domains),
        "total_saved_or_eligible_gb": round(sum(d["saved_or_eligible_gb"] for d in domains), 3),
        "free_before_gb": gb(free_before),
        "free_after_gb": gb(free_after),
        "actual_gain_gb": gb(free_after - free_before),
        "domains": domains,
    }
    write_json(args.output, data)
    print(
        f"[dedup] mode={data['mode']} | domain={args.domain} | "
        f"archivos={data['total_linked_or_eligible']} | ahorro={data['total_saved_or_eligible_gb']:.2f} GB"
    )
    for d in domains:
        print(f"  [{d['domain']}] {d['linked_or_eligible_files']} files, {d['saved_or_eligible_gb']:.2f} GB, failed={d['failed']}")
    print(f"[dedup] JSON escrito en: {args.output}")
    return data


# ---------------------------------------------------------------------------
# Subcomando: compress (compact.exe NTFS transparente)
# ---------------------------------------------------------------------------

def cmd_compress(args: argparse.Namespace) -> dict[str, Any]:
    apply_mode = bool(args.apply)
    free_before = shutil.disk_usage("C:\\").free
    results = []
    for raw_t in args.targets:
        t = os.path.abspath(raw_t)
        if not os.path.exists(lp(t)):
            results.append({"target": t, "exists": False, "gain_gb": 0.0, "uncompressed_gb": 0.0})
            continue
        uncomp_b = 0
        tot_b = 0
        if os.path.isdir(lp(t)):
            for dp, dns, fns in os.walk(lp(t)):
                dns[:] = [d for d in dns if not is_dir_reparse(os.path.join(dp, d))]
                for f in fns:
                    fp = os.path.join(dp, f)
                    try:
                        st = os.lstat(fp)
                        if is_cloud_only(st):
                            continue
                        p = phys_size(fp)
                        tot_b += p
                        is_comp = bool(st.st_file_attributes & (0x800 | 0x400)) or (st.st_size > 0 and p < st.st_size * 0.95)
                        if not is_comp:
                            uncomp_b += p
                    except OSError:
                        continue
        else:
            st = os.lstat(lp(t))
            p = phys_size(t)
            tot_b = p
            is_comp = bool(st.st_file_attributes & (0x800 | 0x400)) or (st.st_size > 0 and p < st.st_size * 0.95)
            uncomp_b = 0 if is_comp else p

        gain_b = 0
        if apply_mode and uncomp_b > 0:
            b0 = shutil.disk_usage("C:\\").free
            if os.path.isdir(lp(t)):
                subprocess.run(["compact.exe", "/c", f"/s:{t}", "/i", "/q"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                subprocess.run(["compact.exe", "/c", t, "/i", "/q"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            b1 = shutil.disk_usage("C:\\").free
            gain_b = max(0, b1 - b0)

        results.append({
            "target": t,
            "exists": True,
            "phys_before_gb": gb(tot_b),
            "uncompressed_gb": gb(uncomp_b),
            "gain_gb": gb(gain_b),
        })

    free_after = shutil.disk_usage("C:\\").free
    data = {
        "command": "compress",
        "mode": "APPLY" if apply_mode else "DRY_RUN",
        "free_before_gb": gb(free_before),
        "free_after_gb": gb(free_after),
        "actual_gain_gb": gb(free_after - free_before),
        "targets": results,
    }
    write_json(args.output, data)
    print(f"[compress] mode={data['mode']} | ganancia={gb(free_after - free_before):.2f} GB")
    for r in results:
        print(f"  uncomp={r['uncompressed_gb']:6.2f} GB | gain={r['gain_gb']:5.2f} GB | {r['target']}")
    print(f"[compress] JSON escrito en: {args.output}")
    return data


# ---------------------------------------------------------------------------
# Subcomando: verify-shortcuts
# ---------------------------------------------------------------------------

def cmd_verify_shortcuts(args: argparse.Namespace) -> dict[str, Any]:
    shortcuts = get_desktop_shortcuts()
    fixed = []

    if args.fix_icons:
        to_fix = [s for s in shortcuts if (not s["icon_exists"]) and s["target_exists"] and s["target"]]
        if to_fix:
            fix_lines = ["$sh = New-Object -ComObject WScript.Shell"]
            for s in to_fix:
                fp_esc = s["full_path"].replace("'", "''")
                tg_esc = (s["target"] + ",0").replace("'", "''")
                fix_lines.append(f"$sc = $sh.CreateShortcut('{fp_esc}'); $sc.IconLocation = '{tg_esc}'; $sc.Save()")
                fixed.append({"name": s["name"], "new_icon": s["target"] + ",0"})
            subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", "; ".join(fix_lines)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            subprocess.run(["ie4uinit.exe", "-show"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            shortcuts = get_desktop_shortcuts()

    if not shortcuts and any(DESKTOP_DIR.glob("*.lnk")):
        raise RuntimeError("No fue posible leer los accesos directos existentes")
    scripts = [s for s in shortcuts if s.get("python_script")]
    bad_scripts = [s for s in scripts if not s["python_script_exists"]]
    bad_targets = [s for s in shortcuts if not s["target_exists"]]
    bad_icons = [s for s in shortcuts if not s["icon_exists"]]

    data = {
        "command": "verify-shortcuts",
        "total": len(shortcuts),
        "bad_target_count": len(bad_targets),
        "python_script_count": len(scripts),
        "bad_python_script_count": len(bad_scripts),
        "python_scripts": [{"name":s["name"],"script":s["python_script"],"exists":s["python_script_exists"]} for s in scripts],
        "bad_icon_count": len(bad_icons),
        "fixed_icons": fixed,
        "bad_targets": bad_targets,
        "bad_icons": bad_icons,
    }
    write_json(args.output, data)
    print(f"SHORTCUTS={len(shortcuts)} | BAD_TARGET={len(bad_targets)} | BAD_ICON={len(bad_icons)} | FIXED={len(fixed)} | PY={len(scripts)} BAD_PY={len(bad_scripts)}")
    for s in bad_targets:
        print(f"  BAD_TARGET: {s['name']} -> {s.get('python_script') or s['target']}")
    for s in bad_icons:
        print(f"  BAD_ICON: {s['name']} -> {s['icon_raw']}")
    print(f"[verify-shortcuts] JSON escrito en: {args.output}")
    return data


# ---------------------------------------------------------------------------
# Subcomando: full-safe
# ---------------------------------------------------------------------------

def cmd_full_safe(args: argparse.Namespace) -> dict[str, Any]:
    out_path = Path(args.output)
    out_dir = out_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    free_start = shutil.disk_usage("C:\\").free

    def sub_out(tag: str) -> str:
        return str(out_dir / f"{out_path.stem}_{tag}.json")

    audit_res = cmd_audit(argparse.Namespace(hours=24.0, output=sub_out("audit")))
    ai_res = cmd_clean_ai(argparse.Namespace(
        min_age_min=args.min_age_min,
        exclude_brain=args.exclude_brain,
        apply=args.apply,
        output=sub_out("clean_ai"),
    ))
    cache_res = cmd_clean_caches(argparse.Namespace(
        include_recycle_bin=args.include_recycle_bin,
        apply=args.apply,
        output=sub_out("clean_caches"),
    ))
    dedup_res = cmd_dedup(argparse.Namespace(
        domain="both",
        min_mb=2,
        apply=args.apply,
        output=sub_out("dedup"),
    ))
    sc_res = cmd_verify_shortcuts(argparse.Namespace(
        fix_icons=bool(args.apply),
        output=sub_out("shortcuts"),
    ))

    # limpiar sub-JSONs temporales para dejar solo el reporte unificado
    for tag in ("audit", "clean_ai", "clean_caches", "dedup", "shortcuts"):
        try:
            os.unlink(sub_out(tag))
        except OSError:
            pass

    free_end = shutil.disk_usage("C:\\").free
    data = {
        "command": "full-safe",
        "mode": "APPLY" if args.apply else "DRY_RUN",
        "free_before_gb": gb(free_start),
        "free_after_gb": gb(free_end),
        "total_gain_gb": gb(free_end - free_start),
        "audit_summary": {
            "total_detected_new_24h_gb": audit_res["total_detected_new_gb"],
            "top_growth_buckets": audit_res["growth_buckets"][:10],
        },
        "clean_ai": {
            "gb": ai_res["reclaimed_or_eligible_gb"],
            "files": ai_res["reclaimed_or_eligible_files"],
            "kept_context_files": ai_res["kept_context_files"],
            "skipped_count": len(ai_res["skipped"]),
        },
        "clean_caches": {
            "gb": cache_res["reclaimed_or_eligible_gb"],
            "files": cache_res["files"],
            "recycle_bin": cache_res["recycle_bin"],
        },
        "dedup": {
            "gb": dedup_res["total_saved_or_eligible_gb"],
            "files": dedup_res["total_linked_or_eligible"],
        },
        "shortcuts": {
            "total": sc_res["total"],
            "bad_target_count": sc_res["bad_target_count"],
            "bad_icon_count": sc_res["bad_icon_count"],
            "fixed_count": len(sc_res["fixed_icons"]),
        },
    }
    write_json(args.output, data)
    print(
        f"[full-safe] mode={data['mode']} | C: {gb(free_start):.2f} -> {gb(free_end):.2f} GB "
        f"(+{gb(free_end - free_start):.2f} GB) | SHORTCUTS={sc_res['total']} "
        f"BAD_T={sc_res['bad_target_count']} BAD_I={sc_res['bad_icon_count']}"
    )
    print(f"[full-safe] JSON escrito en: {args.output}")
    return data


# ---------------------------------------------------------------------------
# Parser CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Auditoria y limpieza segura de almacenamiento Windows para flujos con agentes IA."
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("audit", help="Audita crecimiento reciente en C: usando bytes fisicos reales.")
    pa.add_argument("--hours", type=float, default=24.0, help="Ventana de horas recientes a auditar.")
    pa.add_argument("--output", required=True, help="Ruta de salida JSON.")

    pai = sub.add_parser("clean-ai", help="Limpia binarios pesados en work/scratch preservando contexto y codigo.")
    pai.add_argument("--min-age-min", type=int, default=30, help="Antiguedad minima en minutos para Codex work/.")
    pai.add_argument("--exclude-brain", action="append", default=[], help="ID de conversacion Gemini a excluir.")
    pai.add_argument("--apply", action="store_true", help="Ejecuta borrados (por defecto dry-run).")
    pai.add_argument("--output", required=True, help="Ruta de salida JSON.")

    pu = sub.add_parser("clean-unreal", help="Limpia caches UE5 y builds Salida* antiguos no enlazados.")
    pu.add_argument("--project", required=True, help="Ruta raiz del proyecto Unreal.")
    pu.add_argument("--apply", action="store_true", help="Ejecuta borrados (por defecto dry-run).")
    pu.add_argument("--output", required=True, help="Ruta de salida JSON.")

    pc = sub.add_parser("clean-caches", help="Limpia caches regenerables de paquetes, volcados y Temp >3h.")
    pc.add_argument("--include-recycle-bin", action="store_true", help="Vacia tambien la Papelera de C:.")
    pc.add_argument("--apply", action="store_true", help="Ejecuta borrados (por defecto dry-run).")
    pc.add_argument("--output", required=True, help="Ruta de salida JSON.")

    pd = sub.add_parser("dedup", help="Deduplica archivos inmutables identicos (SHA-256) via hardlinks NTFS.")
    pd.add_argument("--domain", choices=["local", "onedrive", "both"], default="both")
    pd.add_argument("--min-mb", type=int, default=2, help="Tamano minimo en MB para evaluar duplicados.")
    pd.add_argument("--apply", action="store_true", help="Aplica hardlinks (por defecto dry-run).")
    pd.add_argument("--output", required=True, help="Ruta de salida JSON.")

    pco = sub.add_parser("compress", help="Aplica compresion NTFS transparente (compact.exe) sin borrar archivos.")
    pco.add_argument("--targets", nargs="+", required=True, help="Carpetas o archivos a comprimir.")
    pco.add_argument("--apply", action="store_true", help="Ejecuta compact.exe (por defecto dry-run).")
    pco.add_argument("--output", required=True, help="Ruta de salida JSON.")

    ps = sub.add_parser("verify-shortcuts", help="Verifica todos los .lnk e iconos del Escritorio.")
    ps.add_argument("--fix-icons", action="store_true", help="Reapunta iconos rotos al ejecutable destino.")
    ps.add_argument("--output", required=True, help="Ruta de salida JSON.")

    pf = sub.add_parser("full-safe", help="Ejecuta audit + clean-ai + clean-caches + dedup + verify-shortcuts.")
    pf.add_argument("--min-age-min", type=int, default=30)
    pf.add_argument("--exclude-brain", action="append", default=[])
    pf.add_argument("--include-recycle-bin", action="store_true")
    pf.add_argument("--apply", action="store_true", help="Aplica limpieza real (por defecto dry-run).")
    pf.add_argument("--output", required=True, help="Ruta de salida JSON.")

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    dispatch = {
        "audit": cmd_audit,
        "clean-ai": cmd_clean_ai,
        "clean-unreal": cmd_clean_unreal,
        "clean-caches": cmd_clean_caches,
        "dedup": cmd_dedup,
        "compress": cmd_compress,
        "verify-shortcuts": cmd_verify_shortcuts,
        "full-safe": cmd_full_safe,
    }
    res = dispatch[args.cmd](args)

    if args.cmd == "verify-shortcuts":
        if res["bad_target_count"] > 0 or res["bad_icon_count"] > 0:
            sys.exit(1)
    elif args.cmd == "full-safe":
        sc = res.get("shortcuts", {})
        if sc.get("bad_target_count", 0) > 0 or sc.get("bad_icon_count", 0) > 0:
            sys.exit(1)


if __name__ == "__main__":
    main()
