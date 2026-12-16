"""Reproduce the 64b inputs. No scoring. Never execute archive contents.

From research/ use python -m scripts.panel_fetch --archive PATH where PATH
is the original ForecastBench forecast_sets.tar.gz. Without --archive,
download the file (about 1.3 GB) if any required member is missing.
The download is streamed and only six exact filenames are kept. The survey
inputs come from a pinned revision. Reject any changed file. No overwrite.
"""
import argparse
import hashlib
import os
from pathlib import Path
import tarfile
import requests

from scripts.panel_intake import PINS, PREFIX, DUE, ROOT
from scripts.panel_original import NEWS, OFFICIAL

REV = "86f66685ab3174a3eb085ed79b57452a2b5e7f10"
URL = "https://www.forecastbench.org/assets/data/forecast-sets/forecast_sets.tar.gz"


def save(path, content, digest):
    if hashlib.sha256(content).hexdigest()!=digest:
        raise ValueError(f"Unexpected release for {path.name}")
    with path.open("xb") as f:
        f.write(content)


def exists(path, digest):
    if not path.exists():
        return False
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(f"Existing snapshot differs for {path.name}")
    return True


def surveys():
    for name,pin in PINS.items():
        if not name.endswith('.json') or exists(ROOT/name,pin):
            continue
        group = ('question_sets' if name.endswith('-human.json') else
                 'resolution_sets' if '_resolution_set' in name else 'forecast_sets/'+DUE)
        path = f"forecastingresearch/forecastbench-datasets/{REV}/datasets/{group}/{name}"
        host = 'media.githubusercontent.com/media' if 'human_public' in name else 'raw.githubusercontent.com'
        with requests.get(f"https://{host}/{path}", timeout=60) as response:
            response.raise_for_status()
            save(ROOT/name,response.content,pin)


def members(stream,needed):
    with tarfile.open(fileobj=stream,mode='r|gz',bufsize=2**18) as archive:
        for member in archive:
            name=member.name.rsplit('/',1)[-1]
            if name not in needed or not member.name.endswith('/'+DUE+'/'+name):
                continue
            if not member.isfile() or member.size > 36_000_000:
                raise ValueError("Unexpected archive member")
            with archive.extractfile(member) as f:
                save(ROOT/'raw'/name,f.read(),needed.pop(name))
            if not needed:
                return
    raise ValueError(f"Unavailable archive members: {sorted(needed)}")


def run(path):
    os.umask(0o077)
    (ROOT/'raw').mkdir(parents=True,exist_ok=True)
    surveys()
    pins={PREFIX+k+'.json':v for k,v in OFFICIAL.items()}
    pins.update({DUE+'.'+k+'_superforecaster_with_news_2.json':v for k,v in NEWS.items()})
    needed={name:d for name,d in pins.items() if not exists(ROOT/'raw'/name,d)}
    if not needed:
        return
    if path:
        with path.open('rb') as stream:
            members(stream,needed)
    else:
        with requests.get(URL,stream=True,timeout=120) as response:
            response.raise_for_status()
            members(response.raw,needed)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path)
    run(parser.parse_args().archive)
