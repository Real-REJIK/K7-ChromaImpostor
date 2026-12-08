# K7+ ChromaImpostor — 0.30.1 beta

[Česky](README_CZ.md) · [Downloads and previous versions](https://github.com/Real-REJIK/K7-ChromaImpostor/releases) · [Changelog](CHANGELOG.md) · [Legal](LEGAL.md) · [Privacy](PRIVACY.md) · [Security](SECURITY.md)

**Six-zone RGB synchronization for the Genius™ Scorpion K7 Plus: Razer® Chroma Studio, Chroma SDK / Audio Visualizer, and optional ambient screen colors.**

K7+ ChromaImpostor is a free, unofficial Windows application. It bridges the six lighting zones of a Genius Scorpion K7 Plus to Razer's live RGB data or, in the Ambient edition, to locally sampled screen colors. Studio support uses our separate experimental VirtualK7 UMDF LampArray device and Windows 11 Dynamic Lighting. The ordinary SDK and Ambient modes do not require a new driver.

Your Genius keyboard is having a Razer identity crisis. Don't worry, it's perfectly normal.

## Quick installation

1. Download the latest ZIP from [Releases](https://github.com/Real-REJIK/K7-ChromaImpostor/releases) (or **Code → Download ZIP**) and extract all files to a writable local folder. Keep the helper modules together with the application.
2. Install 64-bit Python 3.14, 3.13 or 3.11 with Tkinter and pip from [python.org](https://www.python.org/downloads/windows/) if needed.
3. Run **`install.bat`**. It creates a local `.venv` and installs HIDAPI. Internet access is needed for dependencies, not administrator access. It does **not** install VirtualK7 or change certificate trust.
4. Close Genius software and any older ChromaImpostor instances (including the tray). Connect the keyboard.
5. Run **`Start_Ambient.bat`** or **`Start_NoAmbient.bat`**. The second edition has no screen-capture implementation. Both offer Czech and English in Settings.
6. For Studio, follow the separate optional driver instructions below. If a working VirtualK7 is already installed, keep it; no reinstallation is required.

When moving the project, recreate `.venv` and review autostart. The 0.30 release uses separate settings files and imports compatible older settings on first launch without overwriting the 0.28.1 files. Run one instance at a time.

## RGB sources and performance

| Mode | Behavior |
|---|---|
| **Auto** | Chroma SDK / Visualizer has priority; Studio is fallback. The SDK priority probe is configurable (default 5 seconds). Detection can take more than one probe. |
| **Studio Only** | Reads VirtualK7 only; no SDK polling. Recommended when Visualizer is not used. |
| **Visualizer Only** | Reads the chosen SDK source only; no VirtualK7 polling. No driver needed. |
| Ambient (full edition) | Separate screen-color source; no Studio or SDK input. |

Select a Keypad, Mousepad or ChromaLink layout for SDK input. Auto preview follows the engine's active source without changing the configured SDK profile; the current profile remains selected during a zone drag. Studio has six independently editable points. **Direct Studio Output** (default on) maps each point to the keyboard's supported color and hardware brightness without Stable filtering or software brightness. The keyboard cannot display arbitrary 24-bit RGB; it supports seven base hues and seven brightness levels plus off.

The single worker adapts sampling to activity. Active animation is limited by the FPS setting (20 FPS by default). Static input can use slower intervals; set **Static Studio RGB interval** to 50 ms for faster reaction, or raise it for fewer idle reads. SDK and Studio static intervals, source-search interval, priority-probe interval and switching delay are configurable. Turning sync and preview off stops RGB input reads; existing device checks and keyboard keepalive are separate. A static color is not automatically an inactive source. CPU savings depend on settings and hardware; no CPU benchmark is claimed.

### Maximum brightness (all RGB sources)

In **Lighting → Output → Maximum brightness (%)**, select 0–100% (default 100%, preserving the previous behavior). The setting is saved immediately and applies to Studio Direct, SDK / Visualizer, Ambient and zone tests. It scales the final native brightness levels while preserving the original color selection and animation timing. At 60%, the maximum native level is 4/7; intermediate values are quantized to the supported hardware levels. In Software Brightness mode, the existing pulse density is retained but ON pulses are capped as well. The output preview reflects the limit; the input preview remains unchanged. At 0%, the synchronized output is dark.

This limits the encoded LED drive level, not measured optical output, electrical power or temperature. Lower brightness may reduce heating, but no specific lifetime improvement is guaranteed. The limit applies only while ChromaImpostor controls the keyboard; firmware lighting after synchronization stops is not controlled by this setting. No new polling, dependencies or VirtualK7 driver changes are needed.

**LED longevity:** Consider a 60% limit for everyday use (maximum hardware level 4/7). Lower drive levels may reduce power consumption, heat and component stress, potentially slowing LED degradation. Actual lifespan depends on hardware design, temperature and usage. 60% is an indicative recommendation, not a manufacturer-certified safety threshold. This software feature is not hardware protection and cannot guarantee longer life or prevent failure. Use the **LED longevity…** button next to the brightness selector for this explanation.

**Upgrading from 0.30.0:** Existing 0.30 settings are retained. If you enabled autostart, enable it again in the new version to update the path to the renamed script. VirtualK7 is unchanged; do not reinstall it merely for this update.

## Optional VirtualK7 driver (Studio only)

**Test systems only.** For new installs, prefer the separate experimental VirtualK7 add-on if available in Releases; extract its contents into the application root. Existing working drivers need no reinstallation. Do not use on production or security-sensitive systems.

**Experimental, Windows 11 x64.** Not a Microsoft release-signed driver. The supplied UMDF package was built from Microsoft's vhidmini2 sample and was manually tested on the maintainer's PC. The new installer/uninstaller have not yet been executed on Windows. Do not treat this beta as production-ready on every machine.

- Run **`Install_VirtualK7.bat`** after `install.bat`, with ChromaImpostor closed. Confirm UAC and read the prompt. Type `YES` only if you accept local test signing and the certificate-trust changes. The installer verifies the bundled unsigned package, creates a unique non-exportable code-signing key and certificate on that computer, signs the catalog locally, deletes the private key, and trusts the public certificate in the local machine Root and TrustedPublisher stores. It stages the package and registers the `ROOT\VirtualK7` device. It records the exact certificate thumbprint and package/device identities for cleanup. No private key or personal author certificate is distributed.
- Open **Settings → Personalization → Dynamic Lighting** in Windows. Turn Dynamic Lighting on, put Razer Chroma first under background lighting control (if available) and disable foreground-app priority if it causes conflicts. In Chroma Studio look for the six-point **Virtual K7+ RGB Strip** and apply/save a Studio effect. Select Studio Only or Auto in ChromaImpostor. Test the six points, then animation. The virtual device is not the physical Genius keyboard.
- If signing, staging or registration fails, stop and run the matching uninstaller to clean up recorded changes. Do not disable Secure Boot, memory integrity, signature enforcement, or antivirus. Organizational policy may reject the local test certificate; use SDK or Ambient instead. A restart may be needed after removal.
- **`Uninstall_VirtualK7.bat`** removes the installer-owned root device and recorded driver package and removes trust for only the exact installer-created certificate, after package removal succeeds. It also deletes any remaining installer-created private key and the receipt. This is local removal of trust, not global certificate revocation. Keep the extracted folder and Python environment until uninstall completes. No other certificates or Windows security policies are changed. An existing manually installed driver is deliberately not overwritten or removed by these scripts; see [driver notes](VirtualK7/README.md).

The driver package, source/patch recipe, license and pinned upstream revision are in `VirtualK7/`. No WDK, Visual Studio, Battletron, third-party virtual driver or Razer App ID is required for normal use. Windows 10 users can use SDK or Ambient; Studio through Dynamic Lighting requires Windows 11 with the feature available.

## Manual use / troubleshooting

```cmd
py -3.14 -m pip install -r requirements.txt
py -3.14 K7_ChromaImpostor_0.30.1_beta.py
py -3.14 K7_ChromaImpostor_0.30.1_beta_NoAmbient.py --self-test
py -3.14 K7_ChromaImpostor_0.30.1_beta.py --demo
```

If you ran `install.bat`, replace `py -3.14` with `.venv\Scripts\python.exe`. `.pyw` is the console-free equivalent of each `.py` file. Use `.py` to diagnose errors. Both editions use HIDAPI and Tkinter; the application supports the original device selection (VID 0458, PID 6014). Settings are in `%LOCALAPPDATA%\K7RGBBridge` (`settings_030_beta.json` and `settings_030_noambient_beta.json`). Do not share personal paths or logs unnecessarily.

For developers (complete source snapshot, or application with optional add-on): `python tests.py`, `python -m unittest -v test_priority test_direct test_driver_setup test_release`, and each `.py --demo --smoke-test` (requires a graphical desktop). These simulate data and do not test physical hardware. Earlier 0.28 releases were reported working with 64-bit Python 3.11/3.13/3.14. For 0.30, the maintainer confirmed the dev4 Studio Direct pipeline on real hardware. The final package, NoAmbient port, auto-preview and the new setup scripts still need a Windows regression test. Python 3.10/3.12 and other Windows builds remain unverified for real hardware.

## Previous version

Version **0.28.1 beta** is the last pre-VirtualK7 release. It remains a useful driver-free alternative for SDK and Ambient. Download the tagged version from [Releases](https://github.com/Real-REJIK/K7-ChromaImpostor/releases) or the [original source snapshot](https://github.com/Real-REJIK/K7-ChromaImpostor/tree/638a022c57f5345f5bc0987e2da42faefca8c22b). Do not run both versions at once. The older version does not support Chroma Studio.

## HID protocol origins, license and author

The Genius Scorpion K7 Plus communication protocol was independently analyzed by the project creator using Python to capture USB/HID traffic from their own keyboard and experimentally map commands, zones, colors and brightness. Public technical references were used separately for reading Razer Chroma.

The application is released under [GNU GPL v3 or later](LICENSE). The separately distributed Microsoft-derived VirtualK7 driver and its modifications are under the [Microsoft Public License](VirtualK7/unsigned/Microsoft-LICENSE.txt). See [third-party notices](THIRD_PARTY_NOTICES.md) and [driver build sources](VirtualK7/source/README-build.md).

Unofficial community beta; not affiliated with, sponsored, approved, certified or endorsed by Razer, Genius, KYE Systems or Microsoft. Names identify compatibility. No proprietary Razer software is redistributed; no process injection or Razer service modifications. No warranty to the extent permitted by law; mandatory liability and rights remain unaffected. See [legal notices](LEGAL.md), [privacy](PRIVACY.md) and [security](SECURITY.md). The VirtualK7 driver is experimental and its new setup scripts still need Windows validation.

**Trademark notice:** RAZER is the trademark or registered trademark of Razer Inc. Genius is a trademark of KYE Systems Corp. Razer Chroma and Synapse are marks of Razer or its affiliates. All other marks and product names belong to their respective owners. Third-party names are used solely to identify products and compatibility; no affiliation or endorsement is implied.

Thanks to RazerSdkReader, Neuron, and the Microsoft Windows driver sample authors for their publicly available work. Neuron was consulted only as a technical reference for comparison and verification during AI-assisted development, not as a code source or dependency, according to the creator. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

**Project creator & maintainer:** <!-- K7-AUTHOR:START -->Jiří Kubík &#91;Rejik&#93;<!-- K7-AUTHOR:END -->

Created and tested with a little help from AI and a lot of patience.

*No keyboards were harmed during development. Only their identity.*
