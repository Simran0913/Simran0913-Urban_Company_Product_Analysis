"""Convert prepared review rows to a disk-backed read-only query store."""
import gzip,json,sqlite3
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'data'; source=base/'uc_bulk_raw.json.gz';target=base/'uc_raw.sqlite'
fields=['id','source','date','rating','text','status','analysis_id','source_url','app_version','helpful_count']
if target.exists():target.unlink()
with gzip.open(source,'rt',encoding='utf-8') as f:rows=json.load(f)
with sqlite3.connect(target) as c:
    c.execute('CREATE TABLE reviews (id TEXT UNIQUE,source TEXT,date TEXT,rating INTEGER,text TEXT,status TEXT,analysis_id TEXT,source_url TEXT,app_version TEXT,helpful_count TEXT)')
    c.executemany('INSERT INTO reviews VALUES (?,?,?,?,?,?,?,?,?,?)',([r[k] for k in fields] for r in rows));c.execute('CREATE INDEX idx_rating ON reviews(rating)');c.execute('CREATE INDEX idx_status ON reviews(status)');print(c.execute('SELECT count(*) FROM reviews').fetchone())
source.unlink()
