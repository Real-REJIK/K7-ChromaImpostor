# Third-party provenance / Původ součástí třetích stran

Documentation review: 2026-12-08. This records the supplied archive and upstream references, not a reconstruction of historical development.

| Material | Reference | Status |
|---|---|---|
| Genius USB/HID | Maintainer's own keyboard traffic and experimental mapping | Independent analysis reported by creator; capture records not supplied. |
| RazerSdkReader | [ChromaEncryption.cs](https://github.com/diogotr7/RazerSdkReader/blob/master/src/RazerSdkReader/Extensions/ChromaEncryption.cs), [repository](https://github.com/diogotr7/RazerSdkReader) | Included color table and decoding reference; MIT notice retained. Exact historical commit/date not supplied. |
| Neuron | [chroma_shm.rs](https://github.com/worflor/neuron/blob/main/crates/neuron-host/src/adapters/chroma_shm.rs) | Technical reference only: comparison and verification during AI-assisted development. No source code copied, translated, ported or incorporated, according to the creator. Not a dependency. |
| VirtualK7 | [Microsoft vhidmini2](https://github.com/microsoft/Windows-driver-samples/tree/bc620750290b6bd463a8168ade5e54255ab9cac7/hid/vhidmini2) | Pinned upstream commit stated in supplied build recipe. MS-PL notices retained. Binary not independently rebuilt. |

The creator reports that the Python implementation is primarily based on Razer SDK protocol analysis and RazerSdkReader; Neuron was used only for comparison and verification. The original AI development conversations and exact reference revisions were not supplied for independent verification. This record distinguishes the creator's account from independently documented materials; it does not claim a reconstructed development history.

For incorporated materials, retain applicable notices and record exact historical revisions when available, particularly for RazerSdkReader. Do not assign a present-day commit as historical provenance without evidence. Retain the original USB/HID traces privately where available and lawful. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Česky: Podle tvůrce vznikla implementace v Pythonu především na základě analýzy protokolu Razer SDK a projektu RazerSdkReader. Neuron sloužil při vývoji s pomocí AI pouze k porovnání a ověření technických poznatků; jeho zdrojový kód nebyl kopírován, překládán, portován ani začleněn. Není závislostí projektu. Původní konverzace s AI ani přesné historické revize nebyly poskytnuty k nezávislému ověření. U skutečně převzatých materiálů zachovejte příslušná licenční oznámení a zaznamenejte historické revize, pokud jsou dostupné, zejména u RazerSdkReader. Revize Microsoftu pochází z dodaného sestavovacího postupu; binární balíček nebyl nezávisle znovu sestaven.
