"""Save every Confluence Cloud page you can view as an HTML file, one folder per space."""
import base64
import getpass
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def clean(name):
    return re.sub(r"[^\w\- ]", "_", name).strip()[:80] or "untitled"


class KeepSignIn(urllib.request.HTTPRedirectHandler):
    """Stay signed in on redirects within your own site, and nowhere else."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        old_url = urllib.parse.urlsplit(req.full_url)
        new_url = urllib.parse.urlsplit(newurl)
        sign_in = req.unredirected_hdrs.get("Authorization")
        if new and sign_in and (old_url.scheme, old_url.netloc) == (new_url.scheme, new_url.netloc):
            new.add_unredirected_header("Authorization", sign_in)
        return new


OPENER = urllib.request.build_opener(KeepSignIn)


def fetch(url, auth):
    for attempt in range(5):
        request = urllib.request.Request(url, headers={"Accept": "*/*"})
        # Never copied to another server on a redirect.
        request.add_unredirected_header("Authorization", "Basic " + auth)
        try:
            with OPENER.open(request, timeout=180) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 4:  # 429 = too many requests
                raise
        except OSError:  # timeouts and dropped connections
            if attempt == 4:
                raise
        time.sleep(10 * (attempt + 1))


def get(site, path, auth):
    return json.loads(fetch(site + path, auth))


def save_attachments(site, page_id, folder, auth, errors):
    """Download a page's attachments and return {file name: local link}."""
    links = {}
    path = f"/wiki/api/v2/pages/{page_id}/attachments?limit=100"
    for item in get_all(site, path, auth):
        name = item["title"]
        safe = re.sub(r"[^\w\-. ]", "_", name)[-100:]
        local = f"{item['id']}_{safe}"
        urls = [f"{site}/wiki/rest/api/content/{page_id}/child/attachment/{item['id']}/download"]
        if item.get("downloadLink"):  # second route if the first one fails
            link = item["downloadLink"]
            urls.append(site + (link if link.startswith("/wiki/") else "/wiki" + link))
        try:
            target = folder / "attachments"
            target.mkdir(exist_ok=True)
            if not (target / local).exists():  # already saved by an earlier run
                for number, url in enumerate(urls, 1):
                    try:
                        data = fetch(url, auth)
                        break
                    except OSError:
                        if number == len(urls):
                            raise
                # write to a temporary name so a stopped run leaves no half file
                part = target / (local + ".part")
                part.write_bytes(data)
                part.replace(target / local)
            links[name] = "attachments/" + urllib.parse.quote(local)
        except OSError as error:
            errors.append(f"Attachment '{name}' on page {page_id}: {error}")
    return links


def use_local_files(body, page_id, links):
    """Point images and file links at the downloaded copies."""
    def swap(match):
        name = urllib.parse.unquote(html.unescape(match.group(3)))
        if name not in links:
            return match.group(0)
        return f'{match.group(1)}="{links[name]}"'

    pattern = rf'(src|href)="([^"]*?/download/(?:attachments|thumbnails)/{page_id}/([^"?]+)[^"]*)"'
    return re.sub(pattern, swap, body)


def get_all(site, path, auth):
    while path:
        data = get(site, path, auth)
        yield from data["results"]
        path = data.get("_links", {}).get("next")


def main():
    site = input("Site (example: https://yourcompany.atlassian.net): ").strip()
    site = site.split("/wiki")[0].rstrip("/")
    if not site.startswith("https://"):
        raise SystemExit("The site address must start with https://")
    email = input("Your Atlassian email: ").strip()
    token = getpass.getpass("API token (hidden while you paste): ").strip()
    auth = base64.b64encode(f"{email}:{token}".encode()).decode()

    spaces = {
        s["id"]: s["key"]
        for s in get_all(site, "/wiki/api/v2/spaces?limit=100", auth)
    }
    if not spaces:
        raise SystemExit("No spaces found. Check your email and API token.")

    wanted = input("Space keys, separated by commas (Enter = all): ").upper()
    wanted = {key.strip() for key in wanted.split(",") if key.strip()}
    if wanted:
        spaces = {i: key for i, key in spaces.items() if key.upper() in wanted}
        missing = wanted - {key.upper() for key in spaces.values()}
        if missing:
            print("Not found:", ", ".join(sorted(missing)))
        if not spaces:
            raise SystemExit("None of those spaces were found.")

    output = Path("confluence_backup")
    errors = []
    count = 0
    for page in get_all(site, "/wiki/api/v2/pages?limit=100", auth):
        if wanted and page["spaceId"] not in spaces:
            continue
        folder = output / clean(spaces.get(page["spaceId"], "other"))
        folder.mkdir(parents=True, exist_ok=True)
        page_id, title = page["id"], page["title"]
        try:
            # export_view is the rendered page, with macros turned into HTML
            full = get(site, f"/wiki/api/v2/pages/{page_id}?body-format=export_view", auth)
            body = full["body"]["export_view"]["value"]
        except (OSError, KeyError) as error:
            errors.append(f"Page '{title}': {error}")
            continue
        try:
            links = save_attachments(site, page_id, folder, auth, errors)
        except OSError as error:
            errors.append(f"Attachment list for '{title}': {error}")
            links = {}
        body = use_local_files(body, page_id, links)
        listing = "".join(
            f'<li><a href="{link}">{html.escape(name)}</a></li>'
            for name, link in links.items()
        )
        if listing:
            body += f"<h2>Attachments</h2><ul>{listing}</ul>"
        (folder / f"{clean(title)}_{page_id}.html").write_text(
            f'<meta charset="utf-8"><h1>{html.escape(title)}</h1>\n{body}',
            encoding="utf-8",
        )
        count += 1
        print(count, title.encode("ascii", "replace").decode())

    print(f"Done. {count} pages saved in {output.resolve()}")
    if errors:
        output.mkdir(exist_ok=True)
        (output / "errors.txt").write_text("\n".join(errors), encoding="utf-8")
        print(f"{len(errors)} items failed. See errors.txt in that folder.")


if __name__ == "__main__":
    main()