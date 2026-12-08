# Third-party notices / Oznámení třetích stran

Project license: GPL-3.0-or-later; see LICENSE. Original third-party materials retain their applicable notices. / Licence projektu: GPL-3.0-or-later, viz LICENSE. Původní součásti třetích stran si zachovávají příslušná oznámení.

- [RazerSdkReader](https://github.com/diogotr7/RazerSdkReader): color table and decoding reference, MIT notice reproduced below.
- Embedded icon: AI-generated artwork for this project, according to the maintainer.
- Python, Tkinter, hidapi are separate dependencies, not bundled.

## Technical reference only / Pouze technická reference

[Neuron](https://github.com/worflor/neuron) ([Chroma adapter](https://github.com/worflor/neuron/blob/main/crates/neuron-host/src/adapters/chroma_shm.rs)) was consulted during AI-assisted development solely to compare and verify Razer Chroma shared-memory protocol characteristics. According to the project creator, no Neuron source code was copied, translated, ported or incorporated. The Python implementation is primarily based on Razer SDK protocol analysis and the separately acknowledged RazerSdkReader project. Neuron is not a bundled component or dependency. See [PROVENANCE.md](PROVENANCE.md).

Projekt Neuron byl při vývoji s pomocí AI použit pouze k porovnání a ověření vlastností protokolu sdílené paměti Razer Chroma. Podle tvůrce nebyl žádný zdrojový kód Neuronu kopírován, překládán, portován ani začleněn. Implementace v Pythonu vychází především z analýzy protokolu Razer SDK a samostatně uvedeného projektu RazerSdkReader. Neuron není přibalenou součástí ani závislostí.

## Genius USB/HID protocol / Protokol Genius USB/HID

According to the project creator, the keyboard protocol was independently analyzed using Python to capture USB/HID traffic from their own keyboard and experimentally map commands, LED zones, colors and brightness levels. This is separate from the Razer Chroma references above.

Podle tvůrce projektu byl protokol klávesnice nezávisle analyzován zachytáváním USB/HID komunikace vlastní klávesnice pomocí Pythonu a experimentálním mapováním příkazů, LED zón, barev a jasu. Tato analýza je nezávislá na výše uvedených referencích pro Razer Chroma.

## RazerSdkReader — MIT

Copyright (c) 2023 Diogo Trindade
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## VirtualK7 (optional separate driver)

The UMDF driver is derived from Microsoft's `Windows-driver-samples/hid/vhidmini2`, pinned to commit `bc620750290b6bd463a8168ade5e54255ab9cac7`, with VirtualK7 modifications. The separate driver package and corresponding patch/build materials are distributed under the Microsoft Public License (MS-PL), not the application GPL. See `VirtualK7/unsigned/Microsoft-LICENSE.txt` and `VirtualK7/source/README-build.md`. The local installation scripts and Python receiver are application-side GPL code. Microsoft is not an endorser or signer of this experimental package.

Samostatný volitelný ovladač UMDF vychází ze vzorku Microsoftu `Windows-driver-samples/hid/vhidmini2` s výše uvedenou revizí a úpravami VirtualK7. Ovladač a patch pro sestavení jsou šířeny pod MS-PL, nikoli GPL aplikace. Místní instalační skripty a Python přijímač jsou součástí GPL aplikace. Microsoft tento experimentální balíček neschvaluje ani nepodepisuje.

## Trademarks / Ochranné známky

RAZER is the trademark or registered trademark of Razer Inc. Genius is a trademark of KYE Systems Corp. Razer Chroma and Synapse are marks of Razer or its affiliates. All other marks and product names belong to their respective owners. Third-party names are used solely to identify products and compatibility; no affiliation or endorsement is implied.

RAZER is the trademark or registered trademark of Razer Inc. Genius je ochranná známka společnosti KYE Systems Corp. Razer Chroma a Synapse jsou označení společnosti Razer nebo jejích přidružených společností. Ostatní ochranné známky a názvy výrobků náleží příslušným vlastníkům. Cizí názvy slouží pouze k identifikaci výrobků a kompatibility; nevyjadřují spojení s výrobci ani jejich doporučení.

See / Viz [LEGAL.md](LEGAL.md).
