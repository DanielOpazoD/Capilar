#!/bin/bash
# Instalación local. No arranca la app, no captura imágenes y no elimina la instalación anterior.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
out="$PWD/build/instalacion-capilar"
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
echo "Buscando el iPhone emparejado con el Mac…"
xcrun devicectl list devices --json-output "$tmp/telefonos.json" --timeout 20 >/dev/null
python3 - "$tmp" <<'PY'
import json, pathlib, plistlib, subprocess, sys
folder = pathlib.Path(sys.argv[1])
devices = json.loads((folder/"telefonos.json").read_text())["result"]["devices"]
phones = [d for d in devices if d["hardwareProperties"].get("deviceType") == "iPhone"
          and d["connectionProperties"].get("pairingState") == "paired"]
if len(phones) != 1:
    sys.exit("Conecta un solo iPhone emparejado, desbloquéalo y vuelve a intentarlo.")
phone = phones[0]
udid = phone["hardwareProperties"]["udid"]
teams = set()
for path in (pathlib.Path.home()/"Library/Developer/Xcode/UserData/Provisioning Profiles").glob("*.mobileprovision"):
    try:
        p = plistlib.loads(subprocess.check_output(["security","cms","-D","-i",str(path)],stderr=subprocess.DEVNULL))
    except (subprocess.CalledProcessError, plistlib.InvalidFileException):
        continue
    if udid in p.get("ProvisionedDevices",[]) and p.get("Entitlements",{}).get("application-identifier","").endswith(".org.capilar.pulpejo"):
        teams.update(p.get("TeamIdentifier",[]))
if len(teams) != 1:
    sys.exit("En Xcode, selecciona el equipo de Capilar en Signing & Capabilities y ejecuta una vez con ⌘R.")
(folder/"team").write_text(teams.pop())
(folder/"id").write_text(phone["identifier"])
(folder/"device").write_text(udid)
PY
xcrun devicectl device info details --device "$(cat "$tmp/id")" --timeout 25 >/dev/null
if [[ ${1:-} == --comprobar ]]; then
  echo "Se reconocieron un teléfono y su equipo de firma para Capilar."
  exit 0
fi
echo "Compilando. Si macOS solicita permiso para codesign, autorízalo en el llavero del Mac."
if ! xcodebuild -project Capilar.xcodeproj -scheme Capilar -configuration Release \
    -destination "platform=iOS,id=$(cat "$tmp/device")" -derivedDataPath "$out/compilacion" \
    -allowProvisioningUpdates DEVELOPMENT_TEAM="$(cat "$tmp/team")" CURRENT_PROJECT_VERSION=574 \
    -quiet build >"$out/firma.log" 2>&1; then
  echo "No se pudo firmar. Revisa tu cuenta y el equipo de desarrollo en Xcode."
  echo "Detalles en $out/firma.log"
  exit 1
fi
app="$out/compilacion/Build/Products/Release-iphoneos/Capilar.app"
codesign --verify --strict --deep "$app"
python3 - "$app" "$tmp/device" <<'PY'
import datetime, pathlib, plistlib, subprocess, sys
app = pathlib.Path(sys.argv[1])
info = plistlib.loads((app/"Info.plist").read_bytes())
profile = plistlib.loads(subprocess.check_output(["security","cms","-D","-i",str(app/"embedded.mobileprovision")]))
if (info["CFBundleIdentifier"]!="org.capilar.pulpejo" or info["CFBundleVersion"]!="574"
        or pathlib.Path(sys.argv[2]).read_text() not in profile["ProvisionedDevices"]):
    sys.exit("La aplicación o el perfil de desarrollo no corresponde al iPhone seleccionado.")
until = profile["ExpirationDate"].replace(tzinfo=datetime.timezone.utc).astimezone()
if until <= datetime.datetime.now().astimezone():
    sys.exit("El perfil venció. Renuévalo en Xcode.")
print("Perfil de desarrollo válido hasta el",until.strftime("%d/%m/%Y a las %H:%M %Z"))
PY
xcrun devicectl device install app --device "$(cat "$tmp/id")" "$app" --timeout 120 >"$out/instalacion.log" 2>&1
xcrun devicectl device info apps --device "$(cat "$tmp/id")" --bundle-id org.capilar.pulpejo --timeout 30
echo "Abre Capilar y elige Prueba de cámara · Laboratorio → Directa 570 · sin video."
