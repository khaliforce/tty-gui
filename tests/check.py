"""Run as an ordinary user. No X server, network, or real profile is used."""
import os
import shutil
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
            "microsoft-edge-stable": "exit 1",
            "Alhangeul": "exit 1",
            "curl": "exit 1",
            "dpkg-query": """echo query >> "$HOME/query.log"
shift 2
for package; do
    if [[ $package != "$MISSING" || -f "$HOME/installed" ]]; then
        echo "$package installed"
    fi
done""",
            "sudo": """echo "$*" >> "$HOME/apt.log"
[[ "$1" == apt-get && -n "$MISSING" ]] || exit 1
if [[ "$2" == install ]]; then
    [[ -z "$FAIL_INSTALL" ]] || exit 1
    touch "$HOME/installed"
fi""",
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

    def test_riscv64_without_optional_apps(self):
        script = self.bin / "dpkg"
        script.write_text("#!/bin/sh\necho riscv64\n")
        script.chmod(0o700)
        for name in ("Alhangeul", "microsoft-edge-stable"):
            (self.bin / name).unlink()
        # Keep host installations of the two optional applications out of this test.
        tools = ("dirname readlink mkdir install mv ln touch sed cat flock mktemp unlink "
                 "Xorg xauth xprop setxkbmap dbus-run-session openbox ibus-daemon ibus "
                 "zenity file python3 realpath setsid setpriv firefox-esr evince loupe "
                 "libreoffice totem gnome-text-editor")
        for name in tools.split():
            (self.bin / name).symlink_to(shutil.which(name, path="/usr/bin:/bin"))
        self.env["PATH"] = str(self.bin)
        self.invoke(ROOT / "install.sh")
        self.invoke("tty-open", "--check")
        self.assertFalse((self.bin / "hwp").is_symlink())
        self.assertFalse((self.bin / "edge").is_symlink())
        (self.home / "sample.hwpx").touch()
        self.invoke("tty-open", "sample.hwpx", ok=False)
        self.invoke("tty-open", "example.org")
        self.assertEqual((self.home / "result").read_text().splitlines()[0], "web")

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
        self.assertFalse((self.bin / "edge").is_symlink())
        self.assertFalse((self.bin / "office").is_symlink())
        self.assertFalse((self.bin / "image").is_symlink())
        self.assertFalse((self.bin / "text").is_symlink())
        self.assertFalse((self.bin / "hwp").is_symlink())

    def test_launch(self):
        self.invoke(ROOT / "install.sh")
        file = self.home / "-한글 문서 (1).odt"
        file.touch()
        photo = self.home / "겨울 사진.jpg"
        photo.touch()
        source = self.home / "한글 예제.json"
        source.write_text('{"hello":"한글"}')
        document = self.home / "한글 문서.hwpx"
        document.touch()
        for args, app, arg in [
            (["hwp"], "hwp", ""),
            (["hwp", "--new"], "hwp", "--new"),
            (["hwp", document.name], "hwp", str(document)),
            (["edge"], "edge", "https://google.com/"),
            (["edge", "example.org"], "edge", "https://example.org"),
            (["edge", "https://example.org/?a=b&c=d"], "edge", "https://example.org/?a=b&c=d"),
            (["tty-open", "example.org"], "web", "https://example.org"),
            (["web"], "web", "https://google.com/"),
            (["web", "example.org"], "web", "https://example.org"),
            (["web", "http://example.org/?q=a&b=1"], "web", "http://example.org/?q=a&b=1"),
            (["office", file.name], "office", str(file)),
            (["office", "--calc"], "office", "--calc"),
            (["office", "--open"], "office", "--open"),
            (["pdf"], "pdf", ""),
            (["image"], "image", ""),
            (["image", photo.name], "image", str(photo)),
            (["tty-open", str(photo)], "image", str(photo)),
            (["video"], "video", ""),
            (["text"], "text", ""),
            (["text", source.name], "text", str(source)),
            (["text", "--new"], "text", "--new"),
        ]:
            self.invoke(*args)
            self.assertEqual((self.home / "result").read_text().splitlines(),
                             [app, arg, str(self.home)])
        self.env["TEST_EXIT"] = "1"
        self.invoke("web", ok=False)
        self.assertFalse(list(self.home.glob("xauth_*")))

    def test_upgrade(self):
        old = self.home / ".local/lib/tty-gui"
        (old / "bin").mkdir(parents=True)
        (old / ".installed").touch()
        helpers = old / "libexec"
        helpers.mkdir()
        for name in ("packages", "route", "session"):
            (helpers / name).touch()
        (old / "bin/tty-gui").touch()
        for name in ("web", "tty-gui", "pdf", "video", "office", "image"):
            (self.bin / name).symlink_to(old / "bin/tty-gui")
        (self.bin / "open").write_text("system")
        self.invoke(ROOT / "install.sh")
        self.assertEqual({p.name for p in helpers.iterdir()},
                         {"packages.sh", "route.py", "session.sh"})
        self.assertTrue(all(os.access(p, os.X_OK) for p in helpers.iterdir()))
        self.assertFalse((self.bin / "tty-gui").is_symlink())
        self.assertFalse((old / "bin/tty-gui").exists())
        for name in ("web", "pdf", "video", "office", "image"):
            self.assertTrue((self.bin / name).samefile(self.bin / "tty-open"))
        self.invoke(ROOT / "uninstall.sh")
        self.assertEqual((self.bin / "open").read_text(), "system")

    def test_auto_open(self):
        self.invoke(ROOT / "install.sh")
        for name, expected in [
            ("", ("tty-open", "")),
            ("example.org", ("web", "https://example.org")),
            ("localhost:8080/a", ("web", "https://localhost:8080/a")),
            ("https://example.org/report.pdf?a=1&b=2", ("web", "https://example.org/report.pdf?a=1&b=2")),
        ]:
            self.invoke("tty-open", *([name] if name else []))
            self.assertEqual((self.home / "result").read_text().splitlines()[:2], list(expected))
        for name, content, app in [
            ("한글 문서.HWP", b"", "hwp"),
            ("document.HwPx", b"PK\x03\x04", "hwp"),
            ("겨울 사진.JPG", b"", "image"),
            ("-sheet.ODS", b"", "office"),
            ("film.webm", b"", "video"),
            ("notes.PDF", b"", "pdf"),
            ("no-extension", b"%PDF-1.7\\n", "pdf"),
            ("misleading.png", b"%PDF-1.7\\n", "pdf"),
            ("example.org", b"local text\n", "text"),
            ("메모.txt", b"plain text", "text"),
            ("config", b'{"key": 42}', "text"),
            ("settings.JSON", b'{"ok":true}', "text"),
            ("data.csv", b"a,b,c\n1,2,3", "office"),
            ("한글 표.CSV", b"one", "office"),
            ("table.tsv", b"a\tb\n", "office"),
            ("app.ts", b"const id: number = 3;", "text"),
            ("source.rs", b"fn main() {}", "text"),
            ("README.md", b"# Help", "text"),
            ("fake.json", b"%PDF-1.7\n", "pdf"),
        ]:
            path = self.home / name
            path.write_bytes(content)
            self.invoke("tty-open", name)
            self.assertEqual((self.home / "result").read_text().splitlines()[:2], [app, str(path)])
        for invalid in ("missing.hwp", "missing.hwpx", "missing.json", "missing.pdf", "/bad/path", "ftp://example.org", "https://", "-P", "."):
            self.invoke("tty-open", invalid, ok=False)

    def test_csv_routing(self):
        self.invoke(ROOT / "install.sh")
        csv = self.home / "report.csv"
        csv.write_text("name,number\nalpha,1\n")
        self.invoke("text", csv.name)
        self.assertEqual((self.home / "result").read_text().splitlines()[0], "text")
        (self.bin / "file").symlink_to("/usr/bin/file")
        proc = subprocess.run([ROOT / "libexec/route.py", csv], text=True, check=True,
                              env=dict(self.env, PATH=str(self.bin)), capture_output=True)
        self.assertEqual(proc.stdout.strip(), "office")

    def test_install_missing(self):
        self.env["MISSING"] = "libreoffice-calc"
        self.invoke(ROOT / "install.sh")
        log = self.home / "apt.log"
        self.assertTrue(log.read_text().endswith(" libreoffice-calc\n"))
        log.unlink()
        (self.home / "installed").unlink()
        self.invoke("tty-open", "--check", ok=False)
        self.assertFalse(log.exists())
        self.invoke(ROOT / "install.sh")
        self.assertIn(" libreoffice-calc\n", log.read_text())

    def test_no_package_operations_at_launch(self):
        self.invoke(ROOT / "install.sh")
        query = self.home / "query.log"
        query.unlink()
        self.env["MISSING"] = "libreoffice-calc"
        csv = self.home / "report.csv"
        csv.write_text("name,number\nalpha,1\n")
        for command in ("web", "edge", "pdf", "image", "office", "text", "video", "hwp", "tty-open"):
            self.invoke(command)
        self.invoke("tty-open", csv.name)
        self.assertEqual((self.home / "result").read_text().splitlines()[0], "office")
        self.assertFalse(query.exists())
        self.assertFalse((self.home / "apt.log").exists())

    def test_app_packages(self):
        for package in ("firefox-esr", "evince", "loupe", "libreoffice-writer",
                        "gnome-text-editor", "totem", "zenity"):
            self.env["MISSING"] = package
            self.invoke(ROOT / "install.sh")
            self.invoke(ROOT / "install.sh")
            log = self.home / "apt.log"
            self.assertEqual(log.read_text().splitlines(), [
                "apt-get update",
                f"apt-get install -y --no-install-recommends --no-remove {package}",
            ])
            log.unlink()
            (self.home / "installed").unlink()

    def test_hwp_mime_types(self):
        self.invoke(ROOT / "install.sh")
        path = self.home / "document"
        path.touch()
        tool = self.bin / "file"
        for mime in ("application/x-hwp", "application/x-hwpx", "application/x-hwp+zip"):
            tool.write_text(f"#!/bin/sh\necho {mime}\n")
            tool.chmod(0o700)
            self.invoke("tty-open", path.name)
            self.assertEqual((self.home / "result").read_text().splitlines()[0], "hwp")

    def test_failed_install(self):
        self.env.update(MISSING="libreoffice-calc", FAIL_INSTALL="yes")
        self.invoke(ROOT / "install.sh", ok=False)
        self.assertFalse((self.bin / "tty-open").exists())

    def test_reject(self):
        self.invoke(ROOT / "install.sh")
        for args in (["edge", "--version"], ["edge", "file:///tmp"], ["web", "-P"], ["web", "file:///tmp"], ["web", "a", "b"],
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
