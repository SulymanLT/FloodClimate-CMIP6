"""Fetch the pinned Geofabrik historical object via independently checked ranges."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen
import os
import sys

URL="https://download.geofabrik.de/africa/nigeria/nigeria-230101.osm.pbf"
SIZE=453129287
DIGEST="c576916e247882581f7d0020bddc6c3bc81420767bf5573495cc6bbaeab1743f"
ETAG='"1b023447-5f13d7348c040"'
CHUNK=8*1024**2
dst=Path(sys.argv[1])
tmp=dst.with_suffix(dst.suffix+".partial")

def fetch_range(start):
    end=min(start+CHUNK,SIZE)-1
    headers={"Range":f"bytes={start}-{end}","Accept-Encoding":"identity"}
    for attempt in range(3):
        try:
            with urlopen(Request(URL,headers=headers),timeout=90) as r:
                if (r.status,r.headers.get('Content-Range'),r.headers.get('ETag'))!=(206,f'bytes {start}-{end}/{SIZE}',ETAG):
                    raise ValueError(f"Unexpected upstream identity/range for byte {start}")
                data=r.read(end-start+2)
                if len(data)!=end-start+1:
                    raise ValueError(f"Truncated or malformed range beginning {start}")
                return data
        except (OSError,ValueError):
            if attempt==2: raise
            sleep(1+attempt)
    raise RuntimeError("Unreachable")

if dst.exists():
    raise FileExistsError(dst)
try:
    digest=sha256()
    with tmp.open("xb") as out, ThreadPoolExecutor(max_workers=8) as pool:
        starts=range(0,SIZE,CHUNK)
        for chunk in pool.map(fetch_range,starts):
            out.write(chunk)
            digest.update(chunk)
    if tmp.stat().st_size!=SIZE or digest.hexdigest()!=DIGEST:
        raise ValueError("Pinned size or SHA-256 not matched")
    os.replace(tmp,dst)
except BaseException:
    tmp.unlink(missing_ok=True)
    raise
print(f"{dst}: {DIGEST}, {SIZE} bytes from {URL}")
