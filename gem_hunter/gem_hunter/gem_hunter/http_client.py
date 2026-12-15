import time
import requests


class GeoBlocked(Exception):
    """HTTP 451"""


class ApiError(Exception):
    pass


class HttpClient:
    def __init__(self, hosts, session=None, max_retries=3, sleep=time.sleep, timeout=15):
        self.hosts = list(hosts)
        self.session = session or requests.Session()
        self.max_retries = max_retries
        self.sleep = sleep
        self.timeout = timeout

    def get(self, path, params=None):
        if isinstance(path, str) and path.startswith(("http://", "https://")):
            return self._get_url(path, params)
        last_exc = None
        for host in self.hosts:
            try:
                url = host.rstrip("/") + path
                return self._get_url(url, params)
            except (GeoBlocked, ApiError) as e:
                last_exc = e
        raise last_exc or ApiError("no hosts configured")

    def _get_url(self, url, params):
        for attempt in range(self.max_retries):
            try:
                r = self.session.get(url, params=params, timeout=self.timeout)
            except (requests.ConnectionError, requests.Timeout):
                self.sleep(2 ** attempt)
                continue
            if r.status_code == 451:
                raise GeoBlocked(f"451 from {url}")
            if r.status_code in (429, 418):
                wait = int(r.headers.get("Retry-After", 2 ** (attempt + 1)))
                self.sleep(min(wait, 60))
                continue
            if r.status_code >= 500:
                self.sleep(2 ** attempt)
                continue
            if r.status_code != 200:
                raise ApiError(f"{r.status_code} {url}")
            return r.json()
        raise ApiError(f"failed after {self.max_retries} retries: {url}")
