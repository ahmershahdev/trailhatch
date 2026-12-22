"""One-time Wikimedia asset import with license and author attribution."""
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import json
import sys
import time
from urllib.parse import urlparse
from PIL import Image
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from journeys.catalog import DESTINATIONS

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "static" / "trailhatch" / "images"
CREDITS = ROOT / "journeys" / "photo_credits.json"
HEADERS = {"User-Agent": "Trailhatch educational travel catalogue; contact trailhatch.ahmershah.dev"}
WIKI = "https://en.wikipedia.org/w/api.php"
COMMONS = WIKI


class Text(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.parts = []
        self.feed(html)

    def handle_data(self, value):
        self.parts.append(value)


def plain(value):
    return " ".join(unescape(" ".join(Text(value).parts)).split())


def api(url, params):
    for attempt in range(3):
        try:
            response = requests.get(url, params={"action": "query", "format": "json", "formatversion": 2, **params}, headers=HEADERS, timeout=40)
            response.raise_for_status()
            return response.json()["query"]
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


def fetch_one(item):
    destination, page, info = item
    metadata = info["extmetadata"]
    license_name = plain(metadata.get("LicenseShortName", {}).get("value", ""))
    author = plain(metadata.get("Artist", {}).get("value", ""))
    license_url = metadata.get("LicenseUrl", {}).get("value", "")
    parsed_license = urlparse(license_url)
    if parsed_license.scheme in {'http', 'https'} and parsed_license.hostname == 'creativecommons.org':
        license_url = parsed_license._replace(scheme='https').geturl()
    elif parsed_license.scheme != 'https' or parsed_license.hostname not in {'commons.wikimedia.org', 'en.wikipedia.org'}:
        license_url = ''
    if not (license_name.replace('-', ' ').startswith(("CC BY", "CC0", "Public domain")) or license_name == "PD"):
        raise ValueError("Unsupported license: " + license_name)
    if not author:
        author = "See original file history"
    url = page["thumbnail"]["source"].split("?")[0]
    if urlparse(url).scheme != 'https' or urlparse(url).hostname not in {'thumb.wikimedia.org', 'upload.wikimedia.org'}:
        raise ValueError('Unexpected thumbnail origin')
    for attempt in range(3):
        try:
            result = requests.get(url, headers=HEADERS, timeout=40)
            result.raise_for_status()
            with Image.open(BytesIO(result.content)) as image:
                image.thumbnail((1250, 1250))
                image.convert("RGB").save(TARGET / (destination.slug + ".webp"), quality=85)
            return destination.slug, {"author": author, "license": license_name, "license_url": license_url, "source": info["descriptionurl"], "title": page["pageimage"]}
        except (requests.RequestException, OSError):
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("Download failed")


def main():
    destinations = [d for d in DESTINATIONS if d.wiki_title]
    query = api(WIKI, {"prop": "pageimages", "pithumbsize": 1000, "piprop": "thumbnail|name", "pilicense": "free", "titles": "|".join(d.wiki_title for d in destinations), "redirects": 1})
    redirects = {v["from"]: v["to"] for v in (*query.get("normalized", []), *query.get("redirects", []))}
    pages = {page["title"]: page for page in query["pages"] if "thumbnail" in page}
    mapping = {}
    for d in destinations:
        name = d.wiki_title
        while name in redirects and name != redirects[name]:
            name = redirects[name]
        if name in pages:
            mapping[d.slug] = pages[name]
    files = ["File:" + page["pageimage"] for page in mapping.values()]
    licenses = {}
    for i in range(0, len(files), 15):
        result = api(COMMONS, {"prop": "imageinfo", "iiprop": "url|extmetadata", "titles": "|".join(files[i:i+15])})
        for page in result["pages"]:
            if page.get("imageinfo"):
                licenses[page["title"].replace('_', ' ')] = page["imageinfo"][0]
    credits = json.loads(CREDITS.read_text(encoding="utf-8")) if CREDITS.exists() else {}
    tasks = []
    for destination in destinations:
        page = mapping.get(destination.slug)
        info = licenses.get(("File:" + page["pageimage"]).replace('_', ' ')) if page else None
        if not page or not info:
            print("MISSING METADATA", destination.slug, flush=True)
            continue
        if credits.get(destination.slug, {}).get('title') != page['pageimage'] or not (TARGET / (destination.slug + '.webp')).exists():
            tasks.append((destination, page, info))
    from concurrent.futures import as_completed
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(fetch_one, item): item[0].slug for item in tasks}
        for future in as_completed(futures):
            slug = futures[future]
            try:
                name, metadata = future.result()
                credits[name] = metadata
                CREDITS.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
                print("OK", slug, flush=True)
            except Exception as error:
                print("FAILED", slug, str(error), flush=True)
    missing = [d.slug for d in destinations if d.slug not in credits]
    print("Attribution records:", len(credits), "Missing:", missing, flush=True)


if __name__ == "__main__":
    main()
