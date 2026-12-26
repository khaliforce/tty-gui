#!/usr/bin/python3
"""Return one launcher name for a local file or a web address."""
import ipaddress
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

import gi

gi.require_version("GtkSource", "5")
from gi.repository import Gio, GtkSource

TABLES = {"csv", "tsv"}
EXTENSIONS = {
    "pdf": {"pdf"},
    "hwp": {"hwp", "hwpx"},
    "image": set("jpg jpeg png webp gif bmp svg tif tiff avif heic heif jxl ico".split()),
    "video": set("mp4 m4v webm mkv avi mov mpg mpeg ogv wmv flv".split()),
    "office": set("odt ods odp odg odf ott ots otp doc docx xls xlsx ppt pptx rtf".split()),
    "text": set("txt log ini conf cfg env json jsonc jsonl yaml yml toml xml md".split()),
}


def file_app(path):
    if not path.is_file() or not os.access(path, os.R_OK):
        sys.exit("A readable file is required.")
    mime = subprocess.check_output(
        ["file", "-b", "--mime-type", "--", str(path)], text=True
    ).strip()
    if mime == "application/pdf":
        return "pdf"
    if mime in {"application/x-hwp", "application/x-hwpx", "application/x-hwp+zip",
                "application/hwp", "application/vnd.hancom.hwp", "application/vnd.hancom.hwpx"}:
        return "hwp"
    if mime.startswith("image/"):
        return "image"
    if mime.startswith("video/"):
        return "video"
    if mime.startswith(("application/vnd.oasis.opendocument.",
                        "application/vnd.openxmlformats-officedocument.",
                        "application/vnd.ms-excel", "application/vnd.ms-powerpoint")) \
            or mime in {"application/msword", "application/rtf", "text/rtf"}:
        return "office"
    ext = path.suffix[1:].lower()
    if ext in TABLES or mime in {"text/csv", "text/tab-separated-values"}:
        return "office"
    for app, types in EXTENSIONS.items():
        if ext in types:
            return app
    # Strong media types above take precedence over source suffixes such as .ts.
    if mime.startswith("text/") or Gio.content_type_is_a(mime, "text/plain"):
        return "text"
    if GtkSource.LanguageManager.get_default().guess_language(path.name, None):
        return "text"
    if mime in {"application/x-empty", "inode/x-empty"}:
        return "text"
    sys.exit("Unsupported file type.")


def is_web_address(value):
    if re.search(r"[\s\\\x00-\x1f]", value):
        return False
    explicit = value.lower().startswith(("http://", "https://"))
    try:
        url = urlsplit(value if explicit else "https://" + value)
        host = url.hostname
        if not host or url.username is not None or url.port == 0:
            return False
        suffix = host.rsplit(".", 1)[-1]
        if not explicit and (suffix in TABLES or any(suffix in group for group in EXTENSIONS.values())):
            return False
        try:
            ipaddress.ip_address(host)
            return True
        except ValueError:
            labels = host.encode("idna").decode().rstrip(".").split(".")
            if not explicit and host != "localhost" and len(labels) < 2:
                return False
            return all(re.fullmatch(r"(?!-)[a-z0-9-]{1,63}(?<!-)", s) for s in labels)
    except ValueError:
        return False


def route(value):
    path = Path(value)
    if os.path.lexists(path):
        app = file_app(path)
        if app == "hwp" and not shutil.which("Alhangeul"):
            sys.exit("HWP/HWPX requires Alhangeul, which is not installed.")
        return app
    if is_web_address(value):
        return "web"
    sys.exit("File not found or invalid web address.")


if __name__ == "__main__":
    print(route(sys.argv[1]))
