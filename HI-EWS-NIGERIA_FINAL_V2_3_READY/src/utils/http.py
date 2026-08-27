import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def get_session(pool_size=10):
    s = requests.Session()
    retry = Retry(total=4, connect=4, read=4, status=4, backoff_factor=1.5,
                  status_forcelist=[429,500,502,503,504],
                  allowed_methods=frozenset(['GET','POST']))
    adapter = HTTPAdapter(max_retries=retry, pool_connections=pool_size, pool_maxsize=pool_size)
    s.mount('https://', adapter); s.mount('http://', adapter)
    s.headers.update({'User-Agent':'HI-EWS-Nigeria/2.2'})
    return s


def download(url, path, timeout=120):
    path.parent.mkdir(parents=True, exist_ok=True)
    s = get_session()
    with s.get(url, stream=True, timeout=timeout) as r:
        r.raise_for_status()
        with open(path, 'wb') as f:
            for chunk in r.iter_content(1024*1024):
                if chunk: f.write(chunk)
    return path
