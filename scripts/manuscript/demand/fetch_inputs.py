"""Download the published trace files and Linux source. Check every digest."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

def main():
    links={'raw/cloudPhysicsIO.vscsi':'https://raw.githubusercontent.com/1a1a11a/libCacheSim/develop/data/cloudPhysicsIO.vscsi',
           'raw/dm-bufio.c':'https://raw.githubusercontent.com/torvalds/linux/v6.18/drivers/md/dm-bufio.c'}
    files={name:digest for digest,name in (row.split() for row in Path('SHA256SUMS').read_text().splitlines())}
    files['raw/dm-bufio.c']='d634e164ef1e7402c652ac3d67c5699318441ad61e3dd25933f156048f09fc29'
    Path('raw').mkdir(exist_ok=True)
    for name,digest in files.items():
        path=Path(name)
        url=links.get(name,'https://raw.githubusercontent.com/moka-rs/cache-trace/main/arc/'+path.name)
        if path.exists():
            data=path.read_bytes()
        else:
            print('Retrieving',path.name)
            with urlopen(url,timeout=180) as stream:data=stream.read()
        if sha256(data).hexdigest()!=digest:raise SystemExit('Unexpected SHA-256 for '+name)
        if not path.exists():path.write_bytes(data)
        print('Verified',path.name)
if __name__=='__main__':main()
