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


def release_identity(expected_tag):
    release = json.loads(fetch(LATEST))
    tag = release["tag_name"]
    if not re.fullmatch(r"v[0-9]+[.][0-9]+[.][0-9]+", tag):
        raise ValueError(f"Unexpected release tag {tag!r}")
    if expected_tag and tag != expected_tag:
        raise ValueError(f"Expected {expected_tag}, latest stable release is {tag}")
    assets = {asset["name"]: asset for asset in release["assets"]}
    if not {BINARY, BINARY + ".sha256"} <= assets.keys():
        raise ValueError(f"Missing binary or checksum for {tag}")
    return tag, assets[BINARY].get("digest"), assets[BINARY + ".sha256"].get("id")


def update(expected_tag=None):
    identity = release_identity(expected_tag)
    tag, digest, _ = identity
    formula = FORMULA.read_text()
    pattern = (
        r'^  url "https://github.com/' + re.escape(REPO) + r'/releases/download/v'
        r'(?P<version>[0-9]+[.][0-9]+[.][0-9]+)/' + re.escape(BINARY) + r'", using: :nounzip\n'
        r'  version "(?P=version)"\n'
        r'  sha256 "(?P<digest>[0-9a-f]{64})"$'
    )
    block = re.search(pattern, formula, re.M)
    if not block or len(re.findall(r"^  (?:url|version|sha256)\s", formula, re.M)) != 3:
        raise ValueError("Unexpected formula layout")
    old = block["version"]
    version = tag[1:]
    if tuple(map(int, version.split("."))) < tuple(map(int, old.split("."))):
        raise ValueError("Refusing to downgrade the formula")
    url = f"https://github.com/{REPO}/releases/download/{tag}/{BINARY}"
    checksum = fetch(url + ".sha256").decode("ascii").strip()
    if (digest != f"sha256:{checksum}"
            or hashlib.sha256(fetch(url)).hexdigest() != checksum):
        raise ValueError("Release asset checksum mismatch")
    if release_identity(None) != identity:
        raise ValueError("Latest release changed during verification")
    if version == old:
        if checksum != block["digest"]:
            raise ValueError("Published asset changed without a new version")
        print(f"Already at {tag}")
        return
    replacement = (
        f'  url "{url}", using: :nounzip\n'
        f'  version "{version}"\n'
        f'  sha256 "{checksum}"'
    )
    result = formula[:block.start()] + replacement + formula[block.end():]
    FORMULA.write_text(result)
    print(f"Updated to {tag}")


if __name__ == "__main__":
    update(os.getenv("RELEASE_TAG"))
