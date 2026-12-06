# VirtualK7 source and build

The binary package in `../unsigned` comes from the successful x64 UMDF build supplied by the maintainer, based on Microsoft Windows-driver-samples commit `bc620750290b6bd463a8168ade5e54255ab9cac7`. See `LICENSE.txt` (MS-PL) for the Microsoft-derived driver and modifications, separate from the GPL application. The original source is at https://github.com/microsoft/Windows-driver-samples/tree/bc620750290b6bd463a8168ade5e54255ab9cac7/hid/vhidmini2 .

For a rebuild, copy the contents of this source folder to a separate repository root (including `.github/workflows/virtualk7.yml`), then run the workflow. It restores the WDK/SDK and patches the pinned source. No build tools are required for normal installation. Rebuilding may change file hashes; do not substitute a different package without reviewing and updating installer checks. The diagnostic VID FFFF / PID 4B37 are not a registered USB allocation; the device is software-only and experimental.
