"""Remove orphaned uploads older than seven days; stop uploads while applying."""
import argparse
import time
from pathlib import Path
from backend.config import settings
from backend.database import SessionLocal
from backend.models import Notice, CampusFile
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--apply",action="store_true")
    args=parser.parse_args()
    with SessionLocal() as db:
        used={url.rsplit("/",1)[-1] for (url,) in db.query(Notice.attachment_url).all() if url and url.startswith("/static/uploads/")}
        used.update(name for (name,) in db.query(CampusFile.name).all())
    for p in Path(settings.UPLOAD_DIR).iterdir():
        if p.is_file() and not p.is_symlink() and p.name not in used and p.name!=".gitkeep" and time.time()-p.stat().st_mtime>604800:
            print(p.name)
            if args.apply: p.unlink()
if __name__=="__main__": main()
