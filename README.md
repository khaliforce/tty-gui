# tty-gui — Open files and websites from a Linux text console

[한국어](README.ko.md) · [Commands](#commands) · [Verification](#verification)

Run `tty-open` on a local Debian console to choose a file, or pass a path or URL directly. The launcher starts Xorg, Openbox and IBus Hangul for the application. Quit the app to return to the same shell. Your boot target stays unchanged.

## What you can do

- **Use one command for up to seven applications.** Open a web page in Firefox, a PDF in Evince, a photo in Loupe or a video in Totem. The file chooser starts in your current directory.
- **Use Edge separately.** With Microsoft Edge Stable installed, run `edge` for Google or `edge example.org` for a website. Both `web` and `tty-open` keep using Firefox.
- **Work with documents.** Create OpenDocument files in LibreOffice, open CSV and TSV in Calc, and edit HWP and HWPX in Alhangeul.
- **Edit source code and settings.** JSON, configuration files and source files open in GNOME Text Editor. The launcher checks installed GtkSourceView language definitions.
- **Type Korean without a desktop login.** Right Alt toggles Hangul on a 104-key keyboard. Right Ctrl or F9 requests Hanja conversion. You can keep [tty-ko](https://github.com/khaliforce/tty-ko) running on another console.
- **Install dependencies once.** The installer checks the supported apps. Normal launches run without sudo or APT. Use `tty-open --check` to diagnose missing packages.

```sh
tty-open example.org
tty-open "field notes.pdf"
tty-open settings.json
```

## Install

**RISC-V (riscv64)** — The installer provides `tty-open`, `web`, `pdf`, `image`, `office`, `text` and `video`. It skips Edge and Alhangeul unless their executables are already installed. Reinstall to add their shortcuts after installing either app.

On the MangoPi MQ Pro, all six applications opened under Xvfb. LibreOffice 26.8.3.1 on the C906 required a local UNO bridge fix for an illegal instruction. The launcher uses a separately prepared copy in `~/.local/opt/tty-gui/lo-riscv64` only when its `hashes` manifest verifies. The installer does not ship those libraries. Retest after LibreOffice upgrades.

Tested on Debian 13 with a UTF-8 locale and an Xorg-capable local display.

```sh
git clone https://github.com/khaliforce/tty-gui.git
cd tty-gui
./install.sh
tty-open --check
```

Run the installer as your login user and include `$HOME/.local/bin` in your PATH.
The installer checks the supported applications. If packages are missing, it runs
`sudo apt-get update` and installs the missing packages with `-y --no-remove`.
APT may request your password. Use `./dependencies.sh` to install dependencies alone.

**Alhangeul is a third-party package.** If `Alhangeul` is missing, the installer
downloads the [v0.1.5 Debian package](https://github.com/postmelee/alhangeul-tauri/releases/tag/v0.1.5)
from its publisher on GitHub for amd64 or arm64. It verifies the pinned SHA-256
digest before invoking APT. Other architectures except riscv64 require a compatible
`Alhangeul` executable on PATH. This package is separate from Debian's updates.

Normal launches do not run APT, sudo or dpkg-query. If a program is missing,
run `tty-open --check` for a read-only diagnosis, then rerun `./install.sh`
from the repository to restore missing packages.

If you already have a standalone `web` script, use `./install.sh --replace-web`.
The installer backs up that script outside the checkout and refuses to overwrite
other unrelated commands.

## Commands

Press **Ctrl+Alt+F3** to switch to a free virtual console and log in.
Run the commands directly from the login shell, before starting a framebuffer
terminal or multiplexer. The launcher rejects SSH and desktop terminal sessions.

| Command | Action |
| --- | --- |
| **`tty-open`** | Choose a file in the current directory and open its matching application |
| `tty-open "field notes.pdf"` | Detect a local file by content and extension |
| `tty-open example.org` | Open a URL in Firefox |
| `web` | Open Google in Firefox ESR |
| `edge` or `edge example.org` | Open Google or a URL in the existing Edge profile (optional, installed separately) |
| `web example.org` | Open a domain or an HTTP(S) URL |
| `pdf` or `pdf "field notes.pdf"` | Choose a PDF or read it in Evince |
| `image` or `image "winter photo.jpg"` | Choose an image or view it in Loupe |
| `office` or `office --writer` | New Writer document (.odt) |
| `office --calc` | New spreadsheet (.ods) |
| `office --impress` | New presentation (.odp) |
| `office --draw` or `office --math` | New drawing (.odg) or formula (.odf) |
| `office --open` or `office "notes.odt"` | Choose a document or open it directly |
| `hwp` or `hwp "notes.hwpx"` | Choose or open an HWP/HWPX file in Alhangeul |
| `hwp --new` | Start Alhangeul without a file. Press Alt+N to create a document |
| `text` or `text "settings.json"` | Choose a file or open it in GNOME Text Editor |
| `text --new` | Start a blank document |
| `video` or `video "demo.webm"` | Choose or play a video in Totem |

File choosers start in the current directory. Quote paths with spaces and URLs
with shell characters. Bare domains use HTTPS. Only one session can run per user at a time.

`tty-open` checks local files first. A recognized PDF, image, video or office
MIME type takes priority over the extension. HTTP(S) links open in Firefox even
when they end in a file extension. Use an explicit URL for ambiguous domains
such as `https://example.mov`. Unsupported files are never executed.

`tty-open` sends plain text, JSON, configuration files and source code to
GNOME Text Editor. It checks the installed GtkSourceView 5 language definitions.
CSV and TSV files always open in LibreOffice Calc through `tty-open`.
Use `text report.csv` to edit the raw file explicitly. Debian's `edit` command stays unchanged.

`tty-open` opens .hwp and .hwpx files in Alhangeul. At first launch, choose
whether to use local fonts. Keep a copy of documents with complex formatting
until you have checked the saved file.

On upgrade, `tty-open` replaces the old `tty-gui` command. Use `tty-open --help`
for usage. The system `open` command and the supported shortcuts stay available.

| Key | Action |
| --- | --- |
| Right Alt | Toggle Korean and Latin input on a 104-key keyboard |
| Right Ctrl or F9 | Request Hanja conversion |
| Alt+Tab | Switch windows |
| Alt+F10 | Toggle maximization |
| Alt+F4 | Close a window |
| Ctrl+Q | Quit Firefox or LibreOffice |

Save work before quitting. Switching virtual consoles leaves the application running.

## Layout and local data

- `bin/tty-open` validates the command and starts Xorg. The short commands are symlinks.
- `libexec/packages.sh` lists the Debian packages required for each application.
- `libexec/route.py` selects an application for both the command line and the file chooser.
- `libexec/session.sh` manages the private D-Bus session, window manager, input method and application.
- `config/openbox.xml` controls window placement and keyboard shortcuts for this session.
- `config/odf.xcu` sets OpenDocument defaults on first use of the dedicated LibreOffice profile.
  Existing documents keep their format. Use **Save As** to convert a copy.
- Firefox uses `web/firefox` and LibreOffice uses `tty-gui/libreoffice` under
  `$XDG_DATA_HOME` (default `$HOME/.local/share`).
- Per-command logs are under `$XDG_STATE_HOME/tty-gui` (default `$HOME/.local/state/tty-gui`).
  Check for private paths or URLs before sharing logs.

## Update or remove

Run `git pull --ff-only` and `./install.sh` to update the installed copy under
`$HOME/.local/lib/tty-gui`. Close all sessions before running `./uninstall.sh`.
It restores the previous web script and keeps profiles, documents, logs and system packages.

## Verification

Run `python3 tests/check.py` after installing dependencies. The checks use a temporary
home directory and a simulated X launcher. For a real display check, open a
document from a free TTY, type Hangul, save, reopen the document and close the
last window. Verify that the shell returns. Video codec support depends on the
installed GStreamer plugins.
