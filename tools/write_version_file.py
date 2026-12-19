"""Writes /bot/version.json at Docker build time.

Inputs (environment variables, set from Dockerfile build args):
  VERSION        Version to report, e.g. "2.3.0" or "v2.3.0". If empty, the
                 latest published GitHub release of GITHUB_REPO is used.
  RELEASE_NOTES  Release notes text. If empty, the notes of the matching
                 GitHub release are used.
  GITHUB_REPO    "owner/name" of the repository to look releases up in.

If GitHub can't be reached, the build still succeeds: the version falls back
to whatever was passed (or 0.0.0) and the release notes are left empty.
"""
import json
import os
import sys
import urllib.error
import urllib.request

UNKNOWN_VERSION = "0.0.0"
OUTPUT_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "version.json")
API_TIMEOUT_SECONDS = 10


def fetch_release(repo, tag=None):
    """Returns the GitHub release for tag (or the latest release) as a dict, or None."""
    path = f"releases/tags/{tag}" if tag else "releases/latest"
    url = f"https://api.github.com/repos/{repo}/{path}"
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "maintenance-bot-build",
    })
    try:
        with urllib.request.urlopen(request, timeout=API_TIMEOUT_SECONDS) as response:
            return json.load(response)
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        print(f"[version] Could not fetch {url}: {e}", file=sys.stderr)
        return None


def strip_v(tag):
    tag = (tag or "").strip()
    return tag[1:] if tag[:1] in ("v", "V") else tag


def main():
    repo = os.getenv("GITHUB_REPO", "").strip()
    version = strip_v(os.getenv("VERSION", ""))
    notes = os.getenv("RELEASE_NOTES", "")

    if not version:
        release = fetch_release(repo) if repo else None
        if release and release.get("tag_name"):
            version = strip_v(release["tag_name"])
            if not notes:
                notes = release.get("body") or ""
            print(f"[version] No VERSION given; using latest GitHub release {release['tag_name']}.")
        else:
            version = UNKNOWN_VERSION
            print(f"[version] No VERSION given and no GitHub release found; using {UNKNOWN_VERSION}.")
    elif not notes and repo:
        # Version was given explicitly; try to pick up that release's notes.
        release = fetch_release(repo, f"v{version}") or fetch_release(repo, version)
        if release:
            notes = release.get("body") or ""

    notes = notes.replace("\r\n", "\n").strip()

    with open(OUTPUT_FILE, "w") as f:
        json.dump({"current_version": version, "release_notes": notes}, f, indent=4)
    print(f"[version] Wrote {OUTPUT_FILE}: version {version}, {len(notes)} characters of release notes.")


if __name__ == "__main__":
    main()
