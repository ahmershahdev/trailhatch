"""Exercise a running local development server with independent synthetic clients."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import errno
from datetime import date, timedelta
from html.parser import HTMLParser
from http.cookiejar import CookieJar
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor, Request
import json
import os
import secrets
import time
import re
from pathlib import Path

BASE = os.environ.get('TRAILHATCH_TEST_ORIGIN', 'http://127.0.0.1:8000').rstrip('/')
if not BASE.startswith('http://127.0.0.1:'):
    raise ValueError('The smoke load script requires an isolated loopback development server.')
RUN = secrets.token_hex(4)


class Inputs(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.fields = {}
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "input" and data.get("name") and "value" in data:
            self.fields[data["name"]] = data["value"]


class Session:
    def __init__(self):
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))

    def request(self, path, options=None):
        body = urlencode(options).encode() if options is not None else None
        request = Request(BASE + path, data=body, headers={"Referer": BASE + path})
        for attempt in range(4):
            try:
                with self.opener.open(request, timeout=180) as response:
                    return response.status, response.url.removeprefix(BASE), response.read().decode()
            except HTTPError as error:
                return error.code, path, error.read().decode(errors="replace")
            except URLError as error:
                reason = error.reason
                refused = getattr(reason, 'winerror', None) == 10061 or getattr(reason, 'errno', None) == errno.ECONNREFUSED
                if not refused or attempt == 3:
                    raise
                # A refused TCP connection has not delivered an HTTP request.
                time.sleep(0.25 * (attempt + 1))

    def form(self, path):
        code, _, content = self.request(path)
        assert code == 200, (path, code)
        fields = Inputs(content).fields
        if 'local_captcha_token' in fields:
            question = re.search(r'What is (\d+) \+ (\d+)\?', content)
            assert question, 'Local CAPTCHA challenge is missing'
            fields['local_captcha_answer'] = str(int(question.group(1)) + int(question.group(2)))
        return fields


def verification_code(email):
    deadline = time.monotonic() + 30
    mailbox = Path('.local/mail')
    while time.monotonic() < deadline:
        for path in mailbox.glob('*.log'):
            message = path.read_text(encoding='utf-8', errors='replace')
            if f'To: {email}' in message:
                match = re.search(r'code is (\d{6})', message)
                if match:
                    return match.group(1)
        time.sleep(.25)
    raise RuntimeError('The local verification email was not delivered.')


def run_user(number):
    session = Session()
    username = f"load-{RUN}-{number}"
    email = f'{username}@example.test'
    password = "Local-" + secrets.token_urlsafe(18)
    registration = session.form('/register/')
    assert 'local_captcha_token' in registration, 'The smoke test requires the local CAPTCHA adapter.'
    code, url, _ = session.request("/register/", {
        **registration, 'username': username, 'email': email, 'password1': password, 'password2': password,
    })
    assert (code, url) == (200, '/verify/'), (code, url)
    verify = session.form('/verify/')
    code, url, _ = session.request('/verify/', {**verify, 'action': 'verify', 'code': verification_code(email)})
    assert (code, url) == (200, "/trips/"), (code, url)
    fields = session.form("/trips/new/")
    start = date.today() + timedelta(days=7)
    code, url, _ = session.request("/trips/new/", {
        "request_id": fields["request_id"], "csrfmiddlewaretoken": fields["csrfmiddlewaretoken"],
        "title": "Synthetic load journey", "destination": "hunza", "start": start,
        "end": start + timedelta(days=2), "travelers": 2, "budget": 900,
        "interests": "nature", "pace": "regular",
    })
    assert code == 200 and url.startswith("/trips/") and url != "/trips/", (code, url)
    form = session.form(url)
    payload = {"csrfmiddlewaretoken": form["csrfmiddlewaretoken"], "action": "note", "version": 1, "day": 0, "note": "Load verification"}
    with ThreadPoolExecutor(max_workers=2) as editors:
        requests = [editors.submit(session.request, url + 'edit/', dict(payload, note=f'Load verification {i}')) for i in range(2)]
        statuses = sorted(request.result()[0] for request in requests)
    assert statuses == [200, 409], statuses
    return username


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--groups', nargs='+', type=int, default=[5, 10])
    args = parser.parse_args()
    if any(size < 1 or size > 20 for size in args.groups):
        parser.error('Group sizes must be between 1 and 20.')
    users = []
    statuses = []
    started = time.monotonic()
    offset = 0
    for size in args.groups:
        with ThreadPoolExecutor(max_workers=size) as pool:
            futures = [pool.submit(run_user, offset + n) for n in range(size)]
            failures = []
            for n, future in enumerate(futures):
                try:
                    users.append(future.result())
                except Exception as error:
                    failures.append({"user": offset + n, "error": str(error)})
            statuses.append({"concurrent_clients": size, "passed": size - len(failures), "failed": failures})
        offset += size
    result = {"run_prefix": "load-" + RUN + "-", "groups": statuses, "seconds": round(time.monotonic() - started, 2)}
    print(json.dumps(result, indent=2))
    with open(".local/load-result.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2)
    raise SystemExit(any(group["failed"] for group in statuses))
