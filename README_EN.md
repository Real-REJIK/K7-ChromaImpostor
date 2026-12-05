# K7+ ChromaImpostor — 0.28.1 beta

[Česká verze](README.md)

**RGB lighting synchronization for the Genius Scorpion K7 Plus with Razer Chroma or on-screen colors. Not a new driver.**

K7+ ChromaImpostor is a free, unofficial Windows 10 and 11 application that connects the six RGB lighting zones of a Genius Scorpion K7 Plus keyboard to Razer Chroma effects (such as a music visualizer) or to colors displayed on your monitor, allowing the keyboard to react to music or screen content even without official Razer Chroma support. Ambient mode also works without Razer software installed.

Your Genius keyboard is having a Razer identity crisis. Don't worry, it's perfectly normal.

## Quick installation – double-click to get started

1. Download the project ZIP (on GitHub, **Code → Download ZIP**) and extract all files into a local folder you can write to.
2. If you do not have Python yet, install 64-bit Python 3.14, 3.13 or 3.11 with Tkinter and pip from [python.org](https://www.python.org/downloads/windows/). Keep the Python launcher available or add Python to PATH if the installer offers that option.
3. Double-click **`install.bat`**. It finds a suitable Python, creates a local `.venv` environment and installs the required HIDAPI dependency. Internet access is needed to download the library; administrator rights are not required.
4. Connect your keyboard and close Genius software and any older bridge instances, including tray instances.
5. Double-click **`Start_Ambient.bat`** (Chroma and screen colors) or **`Start_NoAmbient.bat`** (Chroma only, no screen capture).

You do not need to repeat setup for everyday use. If you move the project folder, recreate `.venv` (remove `.venv` and run `install.bat` again) and reconfigure automatic startup in the app if needed. Run only one instance at a time.

## Features and editions
- Keypad, Mousepad and ChromaLink sources; editable six-zone mapping, Tartarus Hybrid, brightness 0–7 and temporal filtering.
- Ambient: additional local screen color capture, without requiring Razer software. Frames are neither saved nor transmitted.
- NoAmbient: no screen capture.
- Czech and English GUI, preview, local settings, strict supported HID interface selection (VID 0458, PID 6014).
- No process injection, Razer service changes or App ID registration. Chroma Studio is not implemented yet.

## HID protocol origins

The Genius Scorpion K7 Plus communication protocol was independently analyzed by the project creator using Python to capture USB/HID traffic from their own keyboard and experimentally map commands, LED zones, colors and brightness levels. These findings were used to implement keyboard control. Separate public technical references were used for reading Razer Chroma (see third-party notices).

## How to use the app

- **Razer Chroma:** Start Razer Synapse / Chroma RGB (SDK) with an active effect such as Audio Visualizer. In the app, select a source and enable sync.
- **Ambient:** Select a screen layout and enable sync. This mode is only available in the full edition.

### Manual installation for advanced users

The batch files are optional. If you prefer the command line, open CMD in the project folder and use, for example, Python 3.14:

```cmd
py -3.14 -m pip install -r requirements.txt
py -3.14 K7_ChromaImpostor_0.28.1_beta.py
```

For NoAmbient run `py -3.14 K7_ChromaImpostor_0.28.1_beta_NoAmbient.py`. The `.pyw` files contain identical code for console-free execution via pythonw; `.py` files are useful for troubleshooting. If you used `install.bat`, use `.venv\Scripts\python.exe` instead of `py -3.14` for manual commands.

## Compatibility
| Python (64-bit) | Ambient | NoAmbient | HIDAPI + Tkinter |
|---|---|---|---|
| 3.10 | unverified | unverified | unverified |
| 3.11 | OK | OK | OK |
| 3.12 | unverified | unverified | unverified |
| 3.13 | OK | OK | OK |
| 3.14 | OK | OK | OK |

Creator-reported local results for 0.26.7 beta (unchanged RGB logic in 0.28.0): self-tests, imports and practical operation of both editions on 3.11, 3.13 and 3.14. Windows 10/11. HIDAPI 0.15.0 verified on 3.11 and 3.13. No snakes were harmed during testing. The 0.28.0 update was checked with self-tests and a simulated GUI on Linux; Windows hardware retesting is pending.

Version 0.28.1 changes setup, documentation and the version number, not RGB logic. The new batch files still need a practical Windows test. Automatic setup selects only 3.11, 3.13 and 3.14.

## Troubleshooting
```cmd
py -3.14 K7_ChromaImpostor_0.28.1_beta.py --self-test
py -3.14 K7_ChromaImpostor_0.28.1_beta_NoAmbient.py --self-test
py -3.14 K7_ChromaImpostor_0.28.1_beta.py --demo
```
After using `install.bat`, replace `py -3.14` in these commands with `.venv\Scripts\python.exe`. Self-tests simulate HID and do not verify physical hardware. Demo does not use real output. If `hid` is missing, install dependencies using the same interpreter used to launch the app. Settings: `%LOCALAPPDATA%\K7RGBBridge` (separate files for each edition). Remove personal data before sharing logs.

## License and author

The project is released under the [GNU GPL version 3 or later](LICENSE) (GPL-3.0-or-later). Original third-party notices are retained; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

An unofficial community interoperability project in beta. Not affiliated with, endorsed or supported by Razer or Genius. Razer, Chroma, Synapse and Genius are marks of their respective owners. No proprietary Razer software is redistributed. The application is free of charge, without ads or subscriptions. Provided without warranty to the extent permitted by law.

Thanks to the authors of RazerSdkReader and Neuron for their publicly available work and technical references.

---

**Project creator & maintainer:** <!-- K7-AUTHOR:START -->Jiří Kubík &#91;Rejik&#93;<!-- K7-AUTHOR:END -->

Created and tested with a little help from AI and a lot of patience.

*No keyboards were harmed during development. Only their identity.*
