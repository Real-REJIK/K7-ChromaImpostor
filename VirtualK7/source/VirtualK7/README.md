# VirtualK7 0.1 – experimentální zdrojový prototyp

Cíl: Windows 11 → virtuální HID LampArray se 6 nezávislými RGB body → Python → budoucí fyzická K7+. Tato verze **neobsahuje binární ovladač**, neinstaluje nic automaticky a není potvrzená ve Windows ani v Chroma Studio. Python má funkční samostatné demo. Ovládání fyzické K7+ není implementováno, protože její protokol neznáme.

## 1. Bezpečné vyzkoušení bez instalace

Rozbal ZIP. V PowerShellu v této složce spusť (Python 3.10+):

```powershell
py -3 capture.py --demo
py -3 -m unittest discover -s tests -v
```

Demo vypisuje osm syntetických snímků v JSON. Není to skutečný výstup ze Synapse. `rgba` je původní RGB a intenzita, `rgb` je RGB po vynásobení intenzitou (zatím lineární model), `k7` je nejbližší z podporovaných kombinací. Počet stupňů jasu 7 je pracovní předpoklad. Žádné externí balíčky Pythonu.

## 2. Příprava zdrojů ovladače

Pracuj nejprve v samostatném testovacím Windows 11 x64 VM se snapshotem, nikoli na hlavním PC. Potřebuješ Visual Studio s C++ a odpovídající Windows SDK a WDK: https://learn.microsoft.com/windows-hardware/drivers/download-the-wdk .

Z oficiálního repozitáře https://github.com/microsoft/Windows-driver-samples si stáhni zdrojový ZIP (Code → Download ZIP), rozbal a zkontroluj zdroje a licenci. Případně použij `git clone https://github.com/microsoft/Windows-driver-samples.git`. Před použitím si zaznamenej konkrétní commit. Náš balíček nekopíruje repozitář a nic sám nestahuje. Skript očekává strukturu veřejné ukázky `hid/vhidmini2` ověřenou při návrhu; novější revize může vyžadovat úpravu skriptu.

```powershell
py -3 prepare_driver.py "C:\src\Windows-driver-samples-main\hid\vhidmini2"
```

Vytvoří novou složku `build-src` (originál nezmění). Prohlédni diff proti originálu. Skript upravuje deskriptor, identitu zařízení, dvě obsluhy feature reportů, per-device kontext a sekvenční frontu. Odpojuje ukázkové vstupní/výstupní reporty, timer a načítání deskriptoru z registru. Při nečekané struktuře zdroje skončí chybou. Zachovej původní licenci Microsoftu; není-li v podadresáři, přilož LICENSE z kořene repozitáře.

V `build-src` najdi soubor projektu UMDF (např. pomocí `Get-ChildItem build-src -Recurse -Filter *.vcxproj`). Otevři pouze UMDF variantu (nikoli KMDF), zvol x64 a Debug, zkontroluj nastavení WDK a sestav. Název DLL/INF zůstává podle ukázky `VhidminiUm`, viditelný název je `Virtual K7+ RGB Strip`; root hardware ID je `ROOT\VirtualK7`. Katalog/INF musí odpovídat skutečně sestavenému balíčku. Přidání `.h` do projektu ručně není nutné pro include, ale lze jej přidat pro přehlednost. Případné chyby WDK nebo analýzy kódu je potřeba opravit před instalací. Build nebylo možné zde spustit.

## 3. Instalace pouze do testovacího VM

Windows vyžaduje podpis balíčku. Použij postup Microsoftu pro test-signing, vlastní testovací certifikát a izolovaný VM: https://learn.microsoft.com/windows-hardware/drivers/develop/test-a-driver-package-manual-deployment a https://learn.microsoft.com/windows-hardware/drivers/develop/signing-a-driver-during-development-and-testing . Nevypínej Secure Boot ani integritu paměti na hlavním počítači; nepřidávej testovací certifikát do jeho důvěryhodných úložišť. Žádný instalační ani podpisový skript není přibalen. Pokud nepůjde bezpečně nainstalovat, zastav se.

Po sestavení a řádném testovacím podpisu lze v testovacím VM použít DevCon z WDK, v administrátorském terminálu v adresáři s INF (nahraď názvem skutečného INF):

```powershell
devcon install VhidminiUm.inf ROOT\VirtualK7
```

Nespouštěj opakovaně: DevCon vytváří novou instanci zařízení. Ověř v Device Manageru stav bez chyb. Odinstalování: `devcon remove ROOT\VirtualK7` a případně odeber konkrétní nově přidaný `oemXX.inf` přes `pnputil /delete-driver oemXX.inf` po ověření jeho identity. Nejjednodušší návrat je snapshot VM. Produkční instalace není součástí tohoto prototypu.

## 4. První živý test

1. V nastavení Windows 11 → Přizpůsobení → Dynamické osvětlení ověř, zda systém rozpozná virtuální zařízení. Pokud ano, vyzkoušej statickou barvu. Spusť `py -3 capture.py` v běžném (ne admin) terminálu. Pokud není nalezeno přesně jedno zařízení, přijímač skončí chybou. Pokud selže čtení, zaznamenej text chyby; může jít i o oprávnění k HID kolekci.
2. Nainstaluj oficiální Razer Chroma/Synapse 4 v testovacím prostředí, ověř v Chroma Studio, zda je zařízení vidět. Může být třeba nastavit prioritu řízení Dynamic Lighting. Vyzkoušej statickou červenou, poté jinou barvu každé LED a následně Wave. Sleduj rostoucí `sequence` a měnící se `rgba`.
3. Pokud funguje Windows Dynamic Lighting, ale Studio virtuální zařízení nenabízí, je protokol funkční alespoň vůči Windows, nikoli ověřená integrace Razer. Razer může filtrovat virtuální zařízení podle enumerátoru/VID/PID nebo dalších podmínek; není důvod automaticky měnit identitu na cizí VID. U virtuálního stroje může být omezen také samotný Chroma software.
4. Fyzickou K7+ připoj až po ověření a znalosti jejího protokolu. Tento program do ní nic nezapisuje.

## Technické detaily

- Geometrie: 6 LED v řadě s roztečí 10 mm, typ Peripheral, 255 pro RGB/intenzitu, minimální deklarovaný interval 16667 µs. Rozměry jsou zvolené pro prototyp, nikoliv naměřené na K7+.
- Standardní feature reporty 1–6, vlastní read-only feature 16 v oddělené vendor kolekci 0xFF31:0x01. Report 16 má 30 B (ID + LE uint32 sekvence + autonomní režim + 6 × RGBA). Sekvenční fronta, pevná pole a validace délek, ID a indexů. Publikace při UpdateComplete. V autonomním režimu je výstup nulový. Python pouze čte poslední snímek; při rychlejší produkci může některé snímky vynechat.
- VID 0xFFFF/PID 0x4B37 jsou lokální diagnostické hodnoty; VID 0xFFFF je rezervované a není určené pro distribuci. Windows nebo Razer jej může odmítnout; případná finální identita musí používat oprávněně přidělené ID.
- Žádná síť, hooky, čtení paměti nebo klávesnic. Python otevírá pouze odpovídající VID/PID a ověřuje konkrétní kolekci, používá systémové DLL přes ctypes. Driver neimplementuje autorizaci jednotlivých klientů nad rámec Windows HID přístupových práv. Není auditovaný pro produkci.

## Testy provedené při přípravě

- Python: 5 testů (deskriptor, dekódování, paleta, neplatná data, pomocná funkce patcheru).
- C: testování protokolu v Linuxu pomocí gcc s AddressSanitizer a UndefinedBehaviorSanitizer; kontrola hranic, autonomie, více reportů a atomického publikování. Lze zopakovat `cc -std=c99 -Wall -Wextra -Werror -fsanitize=address,undefined tests/test_protocol.c -o k7test && ./k7test`.
- Demo: 8 syntetických snímků.
- Neprovedeno: aplikace patcheru na kompletní skutečný repozitář (síť z prostředí pro tvorbu souborů nedostupná), kompilace WDK, Windows HID enumerace, podpis, instalace, Razer Studio a fyzická K7+. Jde o první zdrojový návrh, ne hotový funkční Windows ovladač.

## Referenční dokumentace

- https://learn.microsoft.com/windows-hardware/drivers/wdf/creating-umdf-hid-minidrivers
- https://github.com/microsoft/Windows-driver-samples/tree/main/hid/vhidmini2
- https://github.com/microsoft/ArduinoHidForWindows/blob/main/src/LampArrayReportDescriptor.h
- https://github.com/microsoft/ArduinoHidForWindows/blob/main/src/LampArrayReports.h
- https://learn.microsoft.com/windows-hardware/design/component-guidelines/dynamic-lighting-devices
- https://developer.razer.com/chroma./
