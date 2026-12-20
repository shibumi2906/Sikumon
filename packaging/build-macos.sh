#!/usr/bin/env bash
set -euo pipefail

if [[ "$(uname -s)" != Darwin ]]; then
    echo "Sikumon.app must be built on macOS." >&2
    exit 1
fi

cd "$(dirname "${BASH_SOURCE[0]}")/.."
python_bin="${1:-.build-venv/bin/python}"
arch="$("$python_bin" -c 'import platform; print(platform.machine())')"
app="dist/macos-$arch/Sikumon.app"
installer="dist/SikumonSetup-mac-$arch.dmg"

"$python_bin" -m PyInstaller --clean --noconfirm \
    --workpath "build/pyinstaller-macos-$arch" \
    --distpath "dist/macos-$arch" packaging/Sikumon.spec

codesign --verify --deep --strict "$app"

probe_dir="$(mktemp -d "${TMPDIR:-/tmp}/sikumon-probe.XXXXXXXX")"
trap 'rm -r -- "$probe_dir"' EXIT
env PATH=/usr/bin:/bin "$app/Contents/MacOS/Sikumon" \
    --packaging-probe "$probe_dir/report.json" --data-root "$probe_dir/data" \
    --credential-action skip --import-media || {
        [[ ! -f "$probe_dir/report.json" ]] || cat "$probe_dir/report.json" >&2
        exit 1
    }
"$python_bin" - "$probe_dir/report.json" "$app" <<'PY'
import json
import sys
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
app = Path(sys.argv[2]).resolve()
checks = (
    report["success"],
    report["frozen"],
    report["database_exists"],
    report["qt_cocoa_plugin"],
    report["transcription_runtime_loaded"],
    report["keyring_backend"] == "keyring.backends.macOS",
    Path(report["ffprobe_path"]).resolve().is_relative_to(app),
    report["media_import"]["local_copy_exists"],
    report["media_import"]["duration_seconds"] > 0,
    report["transcription_input_decoded"],
    report["controlled_error_hebrew"],
)
if not all(checks):
    raise SystemExit(json.dumps(report, indent=2))
PY

mkdir "$probe_dir/installer"
ditto "$app" "$probe_dir/installer/Sikumon.app"
ln -s /Applications "$probe_dir/installer/Applications"
hdiutil create -ov -format UDZO -fs HFS+ -volname Sikumon \
    -srcfolder "$probe_dir/installer" "$installer"
hdiutil verify "$installer"
printf 'Built %s\nInstaller %s\n' "$app" "$installer"
