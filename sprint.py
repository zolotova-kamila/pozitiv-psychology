import base64, datetime, fcntl, hashlib, json, os, re, subprocess, sys, tempfile, urllib.request
from pathlib import Path

URL = 'https://raw.githubusercontent.com/zolotova-kamila/pozitiv-psychology/sprint-release/release.json'
def valid(name):
    return name not in ('privacy.html','soglasie.html') and re.fullmatch(r'(?:[a-z0-9_-]+\.html|css/[a-z0-9_-]+\.css|js/[a-z0-9_-]+\.js)', name)

def git(*args):
    return subprocess.check_output(['git', *args])

def digest(data):
    return hashlib.sha256(data.replace(b'\r\n', b'\n')).hexdigest()

def prepare(mode, rev):
    sha = git('rev-parse','--verify',rev+'^{commit}').decode().strip()
    if git('ls-remote','origin','refs/heads/main').split()[0].decode()!=sha:
        raise ValueError('Check Pages revision')
    files = {}
    for name in git('diff','--name-only',sha+'^',sha).decode().splitlines():
        if name=='tools/build-landings.py':
            continue
        if not valid(name):
            raise ValueError(name)
        old = git('show',sha+'^:'+name)
        new = git('show',sha+':'+name)
        files[name] = [digest(old),base64.b64encode(new).decode()]
    if mode=='publish':
        print('После согласования введите полный SHA '+sha, file=sys.stderr)
    if mode=='publish' and input()!=sha:
        sys.exit(1)
    print(json.dumps(dict(mode=mode,sha=sha,files=files)))

def replace(path, data):
    with tempfile.NamedTemporaryFile(dir=str(path.parent),delete=False) as tmp:
        tmp.write(data)
    p = Path(tmp.name)
    try:
        p.chmod(path.stat().st_mode & 0o777)
        p.replace(path)
        if path.read_bytes()!=data:
            raise IOError(path)
    finally:
        if p.exists():
            p.unlink()

def apply(domain, release):
    root = domain/'public_html'
    sha, mode = release['sha'],release['mode']
    if not re.fullmatch('[0-9a-f]{40}',sha) or mode not in ('check','publish'):
        raise ValueError('invalid release')
    done = domain/('.published-'+sha)
    if done.exists():
        return 'already published '+sha
    changes, conflicts = {}, []
    for name,(before,encoded) in release['files'].items():
        p = root/name
        if not valid(name) or p.resolve()!=p or not p.is_file():
            raise ValueError(name)
        data = base64.b64decode(encoded,validate=True)
        old = p.read_bytes()
        if digest(old)==digest(data):
            continue
        if digest(old)!=before:
            conflicts.append(name)
        changes[p] = (old,data)
    info = '%s %s total=%d changes=%d conflicts=%s' % (mode,sha,len(release['files']),len(changes),conflicts)
    if mode=='check' or conflicts:
        return info
    if changes:
        backup = Path(tempfile.mkdtemp(prefix='backup-'+datetime.date.today().isoformat()+'-'+sha[:8]+'-',dir=str(domain)))
        for path,(old,data) in changes.items():
            copy = backup/path.relative_to(root)
            copy.parent.mkdir(exist_ok=True)
            copy.write_bytes(old)
            if copy.read_bytes()!=old:
                raise IOError(copy)
        info += ' backup='+str(backup)
        written = []
        try:
            for path,(old,data) in changes.items():
                if path.resolve()!=path or path.read_bytes()!=old:
                    raise IOError(path)
                written.append(path)
                replace(path,data)
            for path,(_,data) in changes.items():
                if hashlib.md5(path.read_bytes()).digest()!=hashlib.md5(data).digest():
                    raise IOError(path)
        except Exception:
            for path in reversed(written):
                if path.read_bytes()==changes[path][1]:
                    replace(path,changes[path][0])
            raise
    done.write_text(info)
    return info

def run():
    domain = Path(__file__).resolve().parent
    with (domain/'.sprint.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with urllib.request.urlopen(URL,timeout=25) as response:
            release = json.loads(response.read(5000000).decode())
        print(datetime.datetime.now(),apply(domain,release))

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1] in ('check','publish'):
        prepare(*sys.argv[1:])
    elif len(sys.argv)==1:
        run()
