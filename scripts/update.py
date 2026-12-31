"""Update the formula only when GitHub and the release checksum agree."""

import hashlib
import json
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen

REPO = "like-a-freedom/rusty_apple_mail_mcp"
BINARY = "rusty_apple_mail_mcp_macos_aarch64"
LATEST = f"https://api.github.com/repos/{REPO}/releases/latest"
FORMULA = Path(__file__).resolve().parents[1] / "Formula/rusty-apple-mail-mcp.rb"


def fetch(url):
    request = Request(url)
    if url == LATEST and (token := os.getenv("GH_TOKEN")):
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=60) as response:
        return response.read()


def update(expected_tag=None):
    release = json.loads(fetch(LATEST))
    tag = release["tag_name"]
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError(f"Unexpected release tag {tag!r}")
    if expected_tag and tag != expected_tag:
        raise ValueError(f"Expected {expected_tag}, latest stable release is {tag}")
    assets = {asset["name"]: asset for asset in release["assets"]}
    if not {BINARY, BINARY + ".sha256"} <= assets.keys():
        raise ValueError(f"Missing binary or checksum for {tag}")
    formula = FORMULA.read_text()
    old = re.search(r'^  version "([0-9.]+)"$', formula, re.M)[1]
    version = tag[1:]
    if tuple(map(int, version.split("."))) < tuple(map(int, old.split("."))):
        raise ValueError("Refusing to downgrade the formula")
    url = f"https://github.com/{REPO}/releases/download/{tag}/{BINARY}"
    digest = assets[BINARY]["digest"]
    if version == old and f'sha256 "{digest.removeprefix("sha256:")}"' in formula:
        print(f"Already at {tag}")
        return
    if version == old:
        raise ValueError("Published asset changed without a new version")
    checksum = fetch(url + ".sha256").decode("ascii").strip()
    if digest != f"sha256:{checksum}" or hashlib.sha256(fetch(url)).hexdigest() != checksum:
        raise ValueError("Release asset checksum mismatch")
    result = formula.replace(f"/download/v{old}/", f"/download/{tag}/")
    result = result.replace(f'version "{old}"', f'version "{version}"')
    result, count = re.subn(r'^  sha256 "[0-9a-f]{64}"$', f'  sha256 "{checksum}"', result, flags=re.M)
    if count != 1 or url not in result:
        raise ValueError("Unexpected formula layout")
    FORMULA.write_text(result)
    print(f"Updated to {tag}")


if __name__ == "__main__":
    update(os.getenv("RELEASE_TAG"))
