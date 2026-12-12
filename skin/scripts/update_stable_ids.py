#!/usr/bin/env python3
"""Regenera stable-ids.txt a partir del APK compilado.

Poweramp guarda las preferencias de la skin usando los IDs de recursos. Si una
compilación cambia esos IDs, el usuario pierde sus opciones. `stable-ids.txt`
los fija; este script lo actualiza conservando los IDs ya publicados.

Se ejecuta después de compilar:

    ./gradlew :app:assembleDebug
    python3 scripts/update-stable-ids.py

El script no inventa IDs: lee los del APK y reescribe el archivo. Los recursos
nuevos mantienen el ID que les asignó aapt2.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APK = ROOT / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk"
STABLE = ROOT / "app" / "stable-ids.txt"
PACKAGE = "com.poweramp.v3.skins.liquidglass"


def sdk_dir() -> Path:
    local = ROOT / "local.properties"
    if local.exists():
        for line in local.read_text().splitlines():
            if line.startswith("sdk.dir="):
                return Path(line.split("=", 1)[1].strip())
    env = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if env:
        return Path(env)
    sys.exit("No encuentro el SDK Android. Define sdk.dir en local.properties.")


def aapt2() -> Path:
    build_tools = sdk_dir() / "build-tools"
    versions = sorted(build_tools.iterdir(), reverse=True)
    for version in versions:
        candidate = version / "aapt2"
        if candidate.exists():
            return candidate
    sys.exit(f"No encuentro aapt2 en {build_tools}.")


def main() -> None:
    if not APK.exists():
        sys.exit(f"Falta {APK}. Compila antes con ./gradlew :app:assembleDebug")

    dump = subprocess.check_output([aapt2(), "dump", "resources", APK], text=True)
    ids = {}
    for match in re.finditer(r"^\s*resource (0x[0-9a-f]{8}) ([^\s]+)", dump, re.M):
        resource_id, name = match.group(1), match.group(2)
        if resource_id.startswith("0x80"):
            ids.setdefault(resource_id, name)

    lines = [
        f"{PACKAGE}:{name} = {resource_id}"
        for resource_id, name in sorted(ids.items(), key=lambda item: int(item[0], 16))
    ]
    STABLE.write_text("\n".join(lines) + "\n")
    print(f"{len(lines)} IDs escritos en {STABLE}")


if __name__ == "__main__":
    main()
