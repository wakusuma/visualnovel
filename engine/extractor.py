import os
import sys
import shutil
import zipfile
import subprocess
import tempfile
from typing import Dict, List, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNRPYC_PATH = os.path.join(BASE_DIR, "tools", "unrpyc", "unrpyc.py")

class ExtractionError(Exception):
    pass

class RenPyExtractor:
    """
    Handles extraction and decompilation of Ren'Py game archives and files:
    - .rpy  : Raw script files (UTF-8)
    - .rpyc : Compiled bytecode -> decompiled via unrpyc
    - .rpa  : Ren'Py archives -> unpacked via unrpa, then any .rpyc decompiled
    - .zip  : Zip packages -> extracted, then processed recursively
    """

    # Internal Ren'Py engine libraries and UI files to exclude from story parsing
    ENGINE_EXCLUDES = (
        '00', '01', '02', 'compat', 'gallery', 'updater',
        'voice', 'build', 'style', 'gui', 'options', 'screens'
    )

    def __init__(self, work_dir: str = None):
        self.work_dir = work_dir or tempfile.mkdtemp(prefix="renpy_extract_")
        os.makedirs(self.work_dir, exist_ok=True)

    def cleanup(self):
        if os.path.exists(self.work_dir):
            try:
                shutil.rmtree(self.work_dir)
            except Exception:
                pass

    def process_file(self, file_path: str, original_filename: str) -> Dict[str, str]:
        ext = os.path.splitext(original_filename.lower())[1]

        # Ignore internal Ren'Py library files
        if not self._is_story_script(original_filename) and ext in [".rpy", ".rpyc"]:
            return {}

        if ext == ".rpy":
            return self._read_single_rpy(file_path, original_filename)
        elif ext == ".rpyc":
            return self._decompile_single_rpyc(file_path, original_filename)
        elif ext == ".rpa":
            return self._unpack_and_process_rpa(file_path)
        elif ext in [".zip", ".gz", ".tar"]:
            return self._unpack_and_process_zip(file_path)
        else:
            # Silently ignore non-script files (images, audio, txt, etc.)
            return {}

    def _read_single_rpy(self, file_path: str, filename: str) -> Dict[str, str]:
        content = self._safe_read_text(file_path)
        return {os.path.basename(filename): content}

    def _decompile_single_rpyc(self, file_path: str, filename: str) -> Dict[str, str]:
        dest_rpyc = os.path.join(self.work_dir, os.path.basename(filename))
        if os.path.abspath(file_path) != os.path.abspath(dest_rpyc):
            shutil.copy2(file_path, dest_rpyc)
        self._run_unrpyc([dest_rpyc])

        base_name = os.path.splitext(dest_rpyc)[0]
        rpy_file = base_name + ".rpy"

        if os.path.exists(rpy_file):
            content = self._safe_read_text(rpy_file)
            return {os.path.basename(rpy_file): content}
        else:
            raise ExtractionError(f"Gagal mendekompilasi file .rpyc: {filename}")

    def _unpack_and_process_rpa(self, rpa_path: str) -> Dict[str, str]:
        extract_dir = os.path.join(self.work_dir, "rpa_extracted")
        os.makedirs(extract_dir, exist_ok=True)

        cmd = [sys.executable, "-m", "unrpa", "-m", "-p", extract_dir, rpa_path]
        try:
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=180)
            if result.returncode != 0 and not any(os.walk(extract_dir)):
                raise ExtractionError(f"Gagal mengekstrak arsip RPA: {result.stderr or result.stdout}")
        except subprocess.TimeoutExpired:
            raise ExtractionError("Waktu ekstraksi RPA melebihi batas waktu (timeout).")
        except Exception as e:
            raise ExtractionError(f"Kesalahan ekstraksi RPA: {str(e)}")

        return self._collect_and_decompile_dir(extract_dir)

    def _unpack_and_process_zip(self, zip_path: str) -> Dict[str, str]:
        extract_dir = os.path.join(self.work_dir, "zip_extracted")
        os.makedirs(extract_dir, exist_ok=True)

        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
        except Exception as e:
            raise ExtractionError(f"Gagal mengekstrak file ZIP: {str(e)}")

        # Check if there are nested RPA files
        for root, _, files in os.walk(extract_dir):
            for f in files:
                if f.lower().endswith('.rpa'):
                    rpa_file = os.path.join(root, f)
                    try:
                        cmd = [sys.executable, "-m", "unrpa", "-m", "-p", root, rpa_file]
                        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=90)
                    except Exception:
                        pass

        return self._collect_and_decompile_dir(extract_dir)

    def _is_story_script(self, filename: str) -> bool:
        base = os.path.basename(filename).lower()
        # Exclude engine internals
        if any(base.startswith(p) for p in self.ENGINE_EXCLUDES):
            return False
        # Exclude directories
        parts = filename.lower().split(os.sep)
        if any(p in ['renpy', 'common', 'lib', 'tl'] for p in parts):
            return False
        return True

    def _collect_and_decompile_dir(self, directory: str) -> Dict[str, str]:
        all_rpyc = []
        story_rpyc = []

        for root, _, files in os.walk(directory):
            for f in files:
                if f.lower().endswith('.rpyc'):
                    p = os.path.join(root, f)
                    all_rpyc.append(p)
                    if self._is_story_script(p):
                        story_rpyc.append(p)

        # Decompile story rpyc files first (or fallback to all if none matched)
        targets_to_decompile = story_rpyc if story_rpyc else all_rpyc
        if targets_to_decompile:
            self._run_unrpyc(targets_to_decompile)

        # Collect decompiled and raw .rpy files
        results: Dict[str, str] = {}
        fallback_results: Dict[str, str] = {}

        for root, _, files in os.walk(directory):
            for f in files:
                if f.lower().endswith('.rpy'):
                    full_p = os.path.join(root, f)
                    rel_p = os.path.relpath(full_p, directory)
                    content = self._safe_read_text(full_p)
                    
                    if self._is_story_script(full_p):
                        results[rel_p] = content
                    else:
                        fallback_results[rel_p] = content

        # If story-specific filter returned scripts, use them; otherwise fallback
        return results if results else fallback_results

    def _run_unrpyc(self, files: List[str]):
        if not os.path.exists(UNRPYC_PATH):
            raise ExtractionError(f"Perkakas decompiler unrpyc tidak ditemukan di {UNRPYC_PATH}")

        # Run in batches
        batch_size = 40
        for i in range(0, len(files), batch_size):
            batch = files[i:i + batch_size]
            cmd = [sys.executable, UNRPYC_PATH, "-c"] + batch
            try:
                subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=180)
            except Exception:
                pass

    def _safe_read_text(self, path: str) -> str:
        encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']
        for enc in encodings:
            try:
                with open(path, 'r', encoding=enc) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()
