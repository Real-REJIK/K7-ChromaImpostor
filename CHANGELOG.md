# Changelog / Změny

## 0.30.1 beta — brightness limit update (2026-12-08)

- EN: Persistent maximum brightness (0–100%, default 100%) for every RGB source and zone tests, using native K7 levels. Software brightness pulses are also limited; output preview follows the cap. No additional polling or driver changes.
- CZ: Ukládané omezení maximálního jasu (0–100 %, výchozí 100 %) pro všechny RGB zdroje a test zón s využitím nativních úrovní K7. Omezeny jsou i pulzy softwarového jasu; náhled výstupu odpovídá limitu. Bez dalšího pollingu či změny ovladače.

- EN: LED longevity guidance and limitations in the UI and documentation; suggested 60% for everyday use, default remains 100%. Existing settings retained. VirtualK7 unchanged.
- CZ: Vysvětlení životnosti LED a omezení funkce v rozhraní i dokumentaci; doporučených 60 % pro běžný provoz, výchozích 100 % beze změny. Nastavení zachováno. VirtualK7 beze změny.

- EN/CZ: Clarified trademark attribution in documentation and About; no change to project name or runtime behavior. / Upřesněno označení vlastníků ochranných známek v dokumentaci a dialogu O aplikaci; název projektu ani jeho funkce se nemění.
- EN/CZ: Legal, privacy, security and provenance documentation; clarified About notices and experimental driver warning. Neuron clarified as a comparison-only technical reference. No changes to RGB engine or driver payload. / Právní informace, soukromí, bezpečnost a původ součástí; upřesnění v dialogu O aplikaci a varování ovladače. Neuron upřesněn jako technická reference pouze pro porovnání. Bez změny RGB enginu nebo binárního ovladače.

## 0.30.0 beta — 2026-12-06

**EN**
- Optional VirtualK7 six-point Chroma Studio input through Windows 11 Dynamic Lighting.
- Auto (SDK priority, Studio fallback), Studio Only and Visualizer Only; unselected source is not opened in exclusive modes.
- Adaptive read intervals, separate SDK and Studio static intervals, source search/switch settings and configurable SDK priority probe.
- Direct Studio output with independent six-zone mapping, hardware brightness and no extra temporal filter by default.
- Preview automatically follows active source without changing the configured SDK source; preserves mapping profile during drag.
- Full and NoAmbient editions, identical `.py`/`.pyw` pairs and Czech/English UI and documentation.
- Optional local signing, install and uninstall scripts for VirtualK7, including removal of recorded local certificate trust. New scripts require Windows validation. No WDK or security-policy changes for ordinary use.
- Separate settings files; original 0.28.1 remains a driver-free legacy release.

**CZ**
- Volitelný šestibodový vstup Chroma Studio přes VirtualK7 a dynamické osvětlení Windows 11.
- Auto (priorita SDK, Studio jako záloha), Studio Only a Visualizer Only; ve výhradním režimu se druhý vstup vůbec neotevírá.
- Adaptivní intervaly čtení, samostatné intervaly statických dat SDK/Studia, nastavení hledání, přepnutí a kontroly priority SDK.
- Přímý výstup Studia se samostatným mapováním šesti zón, hardwarovým jasem a bez přídavného časového filtru ve výchozím nastavení.
- Automatický náhled aktivního zdroje bez změny nastaveného SDK a s ochranou profilu při přetahování zón.
- Edice Ambient i NoAmbient, stejné dvojice `.py`/`.pyw`, české a anglické rozhraní i dokumentace.
- Volitelná místní instalace, podepsání a odinstalace VirtualK7 včetně odebrání zaznamenané důvěry certifikátu. Nové instalační skripty čekají na ověření ve Windows. Bez WDK a změn bezpečnostních zásad pro běžný provoz.
- Oddělené nastavení, původní 0.28.1 zůstává jako starší verze bez nového ovladače.

## 0.28.1 beta

Original installer/documentation update; SDK and Ambient, without Chroma Studio. / Původní aktualizace instalace a dokumentace; SDK a Ambient, bez Chroma Studio.
