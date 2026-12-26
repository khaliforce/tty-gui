# tty-gui — Linux 텍스트 콘솔에서 파일과 웹사이트 열기

[English](README.md) · [사용법](#사용법)

Debian 로컬 콘솔에서 `tty-open`을 실행해 파일을 고르거나 경로와 URL을 바로 입력하세요. 앱을 사용하는 동안만 Xorg, Openbox와 한글 입력기 IBus를 실행합니다. 앱을 닫으면 같은 셸로 돌아오고 기본 부팅 모드는 그대로 유지됩니다.

## 주요 기능과 개선 사항

- **명령 하나로 최대 7개 앱 실행** — 웹은 Firefox, PDF는 Evince, 사진은 Loupe, 동영상은 Totem으로 엽니다. 파일 선택 창은 현재 디렉터리에서 시작합니다.
- **Edge 별도 실행** — Microsoft Edge Stable이 설치되어 있으면 `edge`로 Google을, `edge example.org`로 원하는 사이트를 엽니다. `web`과 `tty-open`은 계속 Firefox를 사용합니다.
- **문서와 스프레드시트 편집** — LibreOffice에서 OpenDocument 문서를 만들고 CSV와 TSV는 Calc로 엽니다. HWP와 HWPX는 알한글로 편집합니다.
- **소스 코드와 설정 파일 편집** — JSON, 설정 파일, 소스 코드를 GNOME 텍스트 편집기로 엽니다. 설치된 GtkSourceView 언어 정의를 활용해 파일 형식을 판별합니다.
- **한글과 한자 입력** — 104키 키보드에서는 오른쪽 Alt로 한영을 전환하고 오른쪽 Ctrl이나 F9로 한자 변환을 요청합니다. 다른 콘솔에서 [tty-ko](https://github.com/khaliforce/tty-ko/blob/main/README.ko.md)를 계속 사용할 수 있습니다.
- **설치할 때 의존성 확인** — 설치 스크립트가 지원하는 앱을 확인하고 누락된 패키지를 설치합니다. 평소에는 sudo나 APT 없이 실행하며 `tty-open --check`로 상태를 점검할 수 있습니다.

```sh
tty-open example.org
tty-open "회의 자료.pdf"
tty-open settings.json
```

## 설치

**RISC-V(riscv64)** — `tty-open`, `web`, `pdf`, `image`, `office`, `text`, `video`를 설치합니다. Edge와 알한글은 실행 파일이 이미 있을 때만 단축 명령을 추가합니다. 두 앱을 나중에 설치했다면 설치 스크립트를 다시 실행하세요.

MangoPi MQ Pro에서 가상 화면(Xvfb)으로 앱 6개의 창을 확인했습니다. C906에서 LibreOffice 26.8.3.1은 잘못된 명령어로 종료되어 UNO 라이브러리 사본을 별도로 수정했습니다. 실행기는 `~/.local/opt/tty-gui/lo-riscv64`의 `hashes` 검증을 통과할 때만 해당 사본을 사용합니다. 설치 프로그램에는 이 사본이 포함되지 않습니다. LibreOffice 업데이트 후에는 다시 확인하세요.

```sh
git clone https://github.com/khaliforce/tty-gui.git
cd tty-gui
./install.sh
tty-open --check
```

- Debian 13에서 일반 사용자로 설치하세요. `./install.sh`가 지원하는 프로그램의 필수 패키지를 확인합니다.
- 누락된 패키지가 있으면 `sudo apt-get update` 후 APT로 해당 패키지를 설치합니다. sudo 암호가 필요할 수 있습니다. 설치에 실패하면 실행을 중단합니다.
- 일반 실행 중에는 패키지 조회나 설치를 하지 않습니다. 프로그램이 누락되면 저장소에서 `./install.sh`를 다시 실행하세요.
- `tty-open --check`는 설치 없이 상태만 확인합니다. 패키지만 설치하려면 `./dependencies.sh`를 실행하세요.
- 기존 `web` 스크립트가 있으면 `./install.sh --replace-web`으로 백업 후 교체합니다.
- 명령을 찾지 못하면 `export PATH="$HOME/.local/bin:$PATH"`를 실행하세요.

**알한글은 외부 배포 패키지입니다.** 설치 시 `Alhangeul` 실행 파일이 없으면
[개발자의 GitHub 릴리스](https://github.com/postmelee/alhangeul-tauri/releases/tag/v0.1.5)에서
amd64 또는 arm64용 0.1.5 버전을 내려받습니다. SHA-256을 확인한 뒤 APT로 설치합니다.
riscv64를 제외한 다른 아키텍처는 호환되는 실행 파일을 별도로 준비해야 합니다. Debian 저장소를 통한 자동 업데이트 대상은 아닙니다.

Edge는 별도 설치한 Microsoft Edge Stable의 기존 프로필을 사용합니다.

## 사용법

**Ctrl+Alt+F3** 등으로 빈 가상 콘솔에 로그인한 뒤 바로 실행하세요.
다른 콘솔에서 실행 중인 작업은 그대로 둬도 됩니다.
한 사용자당 한 번에 한 그래픽 세션을 지원합니다.

### 한글 텍스트 콘솔과 함께 쓰기

| 콘솔 | 실행 방법 |
| --- | --- |
| tty1 | 로그인 후 필요할 때 `tty-ko`를 입력해 한글 콘솔을 시작합니다. |
| tty3 | Ctrl+Alt+F3으로 이동해 로그인하고 기본 셸에서 `tty-open`을 실행합니다. |

`tty-gui`에는 별도의 한글 입력기인 IBus가 포함되므로 `tty-ko` 설치는 선택 사항입니다.
같은 콘솔에서 전환할 때는 FbTerm 안의 셸에서 `exit`로 나온 뒤 `tty-open`을 실행하세요.
그래픽 앱을 닫으면 해당 콘솔의 기본 셸로 돌아옵니다.

### 파일과 웹 주소 열기

`tty-open`을 실행하면 현재 폴더에서 파일을 고를 수 있습니다.
파일을 지정하면 내용과 확장자로 프로그램을 선택하고, 인터넷 주소는 Firefox로 엽니다.
파일과 도메인 이름이 같으면 기존 파일을 우선합니다. 웹 주소를 명확히 지정하려면
`https://`를 붙이세요.

```sh
tty-open
tty-open "여행 사진.jpg"
tty-open "회의 자료.odp"
tty-open "안내문.hwpx"
tty-open example.org
tty-open --help
```

이전 `tty-gui` 명령은 업데이트하면 `tty-open`으로 교체됩니다.
시스템 `open` 명령과 아래 지원되는 단축 명령은 그대로 쓸 수 있습니다.

```sh
web
web example.org
edge example.org
pdf
pdf "한글 문서.pdf"
image
image "겨울 사진.jpg"
office --open
office "업무 일지.odt"
text
text "설정 파일.json"
text --new
hwp
hwp "한글 문서.hwp"
hwp --new
video
video "예제 영상.webm"
```

`web`은 주소를 생략하면 Google을 엽니다. `pdf`, `image`, `text`, `office --open`, `video`는
현재 폴더에서 파일을 선택할 수 있어 콘솔에 한글 파일명을 입력할 필요가 없습니다.
`image`는 Loupe로 사진을 열고, `video`는 Totem으로 동영상을 재생합니다.

### 한글 문서

`tty-open`은 HWP와 HWPX를 알한글로 엽니다. `hwp`만 입력하면 현재 폴더에서 파일을 고를 수 있습니다.
`hwp --new`로 편집기를 연 다음 **Alt+N**으로 새 문서를 만듭니다.
첫 실행 시 로컬 글꼴 사용 여부를 선택하세요. 복잡한 서식이 있는 문서는 복사본으로 저장한 뒤 결과를 확인하세요.

### 텍스트와 표

`tty-open`은 일반 텍스트, JSON, 설정 파일과 소스 코드를 GNOME 텍스트 편집기로 엽니다.
설치된 GtkSourceView 5의 언어 정의를 사용해 파일 종류를 판별합니다.
기존 Debian `edit` 명령은 그대로 사용할 수 있습니다.

| 명령 | 실행 결과 |
| --- | --- |
| `tty-open main.rs` | Rust 소스 편집 |
| `tty-open settings.json` | JSON 편집 |
| `tty-open report.csv` | LibreOffice Calc로 표 열기 |
| `text report.csv` | 구분자를 포함한 원문 편집 |

CSV와 TSV는 `tty-open`에서 항상 LibreOffice Calc로 엽니다. Calc가 없으면 저장소에서 `./install.sh`를 다시 실행하세요.

### OpenDocument

| 새 문서 명령 | 기본 저장 형식 |
| --- | --- |
| `office` 또는 `office --writer` | 텍스트 문서 (.odt) |
| `office --calc` | 스프레드시트 (.ods) |
| `office --impress` | 프레젠테이션 (.odp) |
| `office --draw` | 그리기 (.odg) |
| `office --math` | 수식 (.odf) |

전용 LibreOffice 프로필을 처음 만들 때 OpenDocument 기본값을 적용합니다.
기존 DOCX, XLSX, PPTX 문서는 자동 변환되지 않습니다.
원본을 보존하려면 **다른 이름으로 저장**에서 OpenDocument 형식을 선택하세요.

## 단축키

- 오른쪽 Alt로 한영 전환, 오른쪽 Ctrl 또는 F9로 한자 변환을 요청합니다.
- Alt+Tab으로 창을 전환하고 Alt+F10으로 최대화와 복원을 전환합니다.
- Alt+F4로 창을 닫습니다. Firefox와 LibreOffice는 Ctrl+Q로 종료할 수 있습니다.

## 관리

저장소에서 `git pull --ff-only` 후 `./install.sh`를 실행하면 업데이트됩니다.
`./uninstall.sh`는 기존 web 스크립트를 복원하고 실행기를 제거합니다.
사용자 문서, 프로필, 로그와 시스템 패키지는 유지됩니다.

기본 로그 위치는 `$HOME/.local/state/tty-gui/`입니다.
오류를 보고할 때 파일 이름이나 URL 등 개인 정보가 있는지 먼저 확인하세요.
