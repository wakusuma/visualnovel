import os
import json
import time
import shutil
import zipfile
import io
from typing import Dict, List, Any, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE_DIR = os.path.join(BASE_DIR, "saved_projects")
os.makedirs(STORAGE_DIR, exist_ok=True)

class ProjectStorage:
    """
    Manages persistent storage for analyzed visual novel projects.
    Saves metadata, analysis reports, and script files on disk.
    """

    def __init__(self, storage_dir: str = STORAGE_DIR):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)

    def save_project(self, name: str, report: Dict[str, Any], script_files: Dict[str, str], project_id: Optional[str] = None) -> str:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name.lower())
        
        if not project_id:
            project_id = f"proj_{safe_name}_{timestamp}"

        proj_dir = os.path.join(self.storage_dir, project_id)
        scripts_dir = os.path.join(proj_dir, "scripts")
        os.makedirs(scripts_dir, exist_ok=True)

        # 1. Save extracted/provided script files
        total_size = 0
        for fname, content in script_files.items():
            fpath = os.path.join(scripts_dir, fname)
            os.makedirs(os.path.dirname(fpath), exist_ok=True)
            encoded = content.encode("utf-8")
            total_size += len(encoded)
            with open(fpath, "wb") as f:
                f.write(encoded)

        # 2. Save full analysis report
        report_path = os.path.join(proj_dir, "report.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        # 3. Save metadata summary index
        meta = {
            "id": project_id,
            "name": name,
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "timestamp": time.time(),
            "files_count": len(script_files),
            "file_names": list(script_files.keys()),
            "total_size_bytes": total_size,
            "metrics": report.get("metrics", {}),
            "status": report.get("status", "UNKNOWN"),
            "health_grade": report.get("metrics", {}).get("health_grade", "-")
        }

        meta_path = os.path.join(proj_dir, "metadata.json")
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)

        return project_id

    def list_projects(self) -> List[Dict[str, Any]]:
        projects = []
        if not os.path.exists(self.storage_dir):
            return []

        for pid in os.listdir(self.storage_dir):
            pdir = os.path.join(self.storage_dir, pid)
            if not os.path.isdir(pdir):
                continue
            meta_path = os.path.join(pdir, "metadata.json")
            if os.path.exists(meta_path):
                try:
                    with open(meta_path, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                        projects.append(meta)
                except Exception:
                    continue

        # Sort by creation time descending (newest first)
        projects.sort(key=lambda x: x.get("timestamp", 0), reverse=True)
        return projects

    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        pdir = os.path.join(self.storage_dir, project_id)
        report_path = os.path.join(pdir, "report.json")
        meta_path = os.path.join(pdir, "metadata.json")

        if not os.path.exists(report_path) or not os.path.exists(meta_path):
            return None

        with open(report_path, "r", encoding="utf-8") as f:
            report = json.load(f)

        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        report["project_id"] = project_id

        return {
            "metadata": meta,
            "report": report
        }

    def rename_project(self, project_id: str, new_name: str) -> bool:
        pdir = os.path.join(self.storage_dir, project_id)
        if not os.path.exists(pdir) or not os.path.isdir(pdir):
            return False

        meta_path = os.path.join(pdir, "metadata.json")
        report_path = os.path.join(pdir, "report.json")

        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                meta["name"] = new_name
                with open(meta_path, "w", encoding="utf-8") as f:
                    json.dump(meta, f, indent=2, ensure_ascii=False)
            except Exception:
                pass

        if os.path.exists(report_path):
            try:
                with open(report_path, "r", encoding="utf-8") as f:
                    report = json.load(f)
                report["project_name"] = new_name
                with open(report_path, "w", encoding="utf-8") as f:
                    json.dump(report, f, indent=2, ensure_ascii=False)
            except Exception:
                pass

        return True

    def delete_project(self, project_id: str) -> bool:
        pdir = os.path.join(self.storage_dir, project_id)
        if os.path.exists(pdir) and os.path.isdir(pdir):
            shutil.rmtree(pdir, ignore_errors=True)
            return True
        return False

    def create_zip_archive(self, project_id: str) -> Optional[io.BytesIO]:
        pdir = os.path.join(self.storage_dir, project_id, "scripts")
        if not os.path.exists(pdir):
            return None

        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(pdir):
                for file in files:
                    full_p = os.path.join(root, file)
                    rel_p = os.path.relpath(full_p, pdir)
                    zf.write(full_p, rel_p)

        zip_buffer.seek(0)
        return zip_buffer

    def get_project_scripts(self, project_id: str) -> Dict[str, str]:
        """
        Loads all stored script files for a given project.
        """
        pdir = os.path.join(self.storage_dir, project_id, "scripts")
        scripts = {}
        if not os.path.exists(pdir):
            return scripts

        for root, _, files in os.walk(pdir):
            for file in files:
                if file.endswith(('.rpy', '.txt', '.py')):
                    full_p = os.path.join(root, file)
                    rel_p = os.path.relpath(full_p, pdir)
                    try:
                        with open(full_p, 'r', encoding='utf-8', errors='ignore') as f:
                            scripts[rel_p] = f.read()
                    except Exception:
                        pass
        return scripts
