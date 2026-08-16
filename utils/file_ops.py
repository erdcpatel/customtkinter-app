import os
import hashlib
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable


def format_bytes(size: int) -> str:
    """Format byte integer to human-readable string (KB, MB, GB)."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"


def calculate_hash(file_path: Path, algorithm: str = "sha256", chunk_size: int = 65536) -> str:
    """Compute cryptographic hash of a file efficiently."""
    hasher = getattr(hashlib, algorithm.lower())()
    with open(file_path, "rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()


def scan_directory(directory: Path,
                   pattern: str = "*",
                   recursive: bool = False) -> List[Dict[str, Any]]:
    """Scan directory and return list of file metadata objects."""
    results = []
    if not directory.exists() or not directory.is_dir():
        return results

    iterator = directory.rglob(pattern) if recursive else directory.glob(pattern)
    for p in iterator:
        if p.is_file() and not p.name.startswith("."):
            try:
                stat = p.stat()
                results.append({
                    "name": p.name,
                    "path": str(p.resolve()),
                    "size_bytes": stat.st_size,
                    "size_formatted": format_bytes(stat.st_size),
                    "modified": stat.st_mtime,
                    "extension": p.suffix.lower()
                })
            except Exception:
                pass
    return results


def batch_organize_by_extension(source_dir: Path,
                                target_dir: Path,
                                dry_run: bool = True,
                                log_fn: Optional[Callable[[str], None]] = None) -> Dict[str, int]:
    """Organize files in source directory into subfolders grouped by file extension."""
    stats = {"processed": 0, "moved": 0, "errors": 0}

    if not source_dir.exists():
        if log_fn:
            log_fn(f"Source directory does not exist: {source_dir}")
        return stats

    for item in source_dir.iterdir():
        if item.is_file() and not item.name.startswith("."):
            stats["processed"] += 1
            ext = item.suffix.lstrip(".").lower() or "no_extension"
            dest_folder = target_dir / ext
            dest_path = dest_folder / item.name

            try:
                if dry_run:
                    if log_fn:
                        log_fn(f"[DRY RUN] Would move: {item.name} -> {dest_folder.name}/{item.name}")
                else:
                    dest_folder.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(item), str(dest_path))
                    if log_fn:
                        log_fn(f"[MOVED] {item.name} -> {dest_folder.name}/{item.name}")
                stats["moved"] += 1
            except Exception as e:
                stats["errors"] += 1
                if log_fn:
                    log_fn(f"[ERROR] Failed moving {item.name}: {e}")

    return stats
