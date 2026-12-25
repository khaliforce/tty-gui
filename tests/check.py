"""Run as an ordinary user. No X server, network, or real profile is used."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


class LauncherTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.bin = self.home / ".local/bin"
        self.bin.mkdir(parents=True)
        self.env = dict(HOME=str(self.home), PATH=f"{self.bin}:/usr/bin:/bin",
                        XDG_RUNTIME_DIR=str(self.home), LC_ALL="C.UTF-8")
        for name, body in {
            "tty": "echo /dev/tty8",
            "startx": """test -x "$1" && test -f "$XAUTHORITY" || exit 1
printf '%s\\n' "$TTY_GUI_APP" "$TTY_GUI_ARG" "$TTY_GUI_DIR" >"$HOME/result"
exit "${TEST_EXIT:-0}" """,
        }.items():
            path = self.bin / name
            path.write_text("#!/bin/bash\n" + body + "\n")
            path.chmod(0o700)

    def invoke(self, *args, ok=True):
        proc = subprocess.run(args, cwd=self.home, env=self.env, capture_output=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr.decode())

    def test_install_restore(self):
        old = self.bin / "web"
        old.write_text("previous")
        self.invoke(ROOT / "install.sh", ok=False)
        self.assertFalse((self.bin / "pdf").exists())
        self.invoke(ROOT / "install.sh", "--replace-web")
        self.invoke(ROOT / "install.sh")
        self.assertTrue(old.is_symlink())
        self.invoke(ROOT / "uninstall.sh")
        self.assertEqual(old.read_text(), "previous")
        self.assertFalse((self.bin / "office").is_symlink())
        self.assertFalse((self.bin / "image").is_symlink())

    def test_launch(self):
        self.invoke(ROOT / "install.sh")
        file = self.home / "-한글 문서 (1).odt"
        file.touch()
        photo = self.home / "겨울 사진.jpg"
        photo.touch()
        for args, app, arg in [
            (["web"], "web", "https://google.com/"),
            (["web", "example.org"], "web", "https://example.org"),
            (["web", "http://example.org/?q=a&b=1"], "web", "http://example.org/?q=a&b=1"),
            (["office", file.name], "office", str(file)),
            (["office", "--calc"], "office", "--calc"),
            (["tty-gui", "office", "--open"], "office", "--open"),
            (["pdf"], "pdf", ""),
            (["image"], "image", ""),
            (["image", photo.name], "image", str(photo)),
            (["tty-gui", "image", str(photo)], "image", str(photo)),
            (["video"], "video", ""),
        ]:
            self.invoke(*args)
            self.assertEqual((self.home / "result").read_text().splitlines(),
                             [app, arg, str(self.home)])
        self.env["TEST_EXIT"] = "1"
        self.invoke("web", ok=False)
        self.assertFalse(list(self.home.glob("xauth_*")))

    def test_reject(self):
        self.invoke(ROOT / "install.sh")
        for args in (["web", "-P"], ["web", "file:///tmp"], ["web", "a", "b"],
                     ["image", "missing.png"], ["pdf", "missing.pdf"], ["office", "missing.odt"]):
            self.invoke(*args, ok=False)
        self.env["DISPLAY"] = ":1"
        self.invoke("web", ok=False)
        self.assertFalse((self.home / "result").exists())

    def test_defaults(self):
        ElementTree.parse(ROOT / "config/openbox.xml")
        tree = ElementTree.parse(ROOT / "config/odf.xcu")
        self.assertEqual({e.text for e in tree.iter("value")},
                         {"writer8", "calc8", "impress8", "draw8", "math8"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
