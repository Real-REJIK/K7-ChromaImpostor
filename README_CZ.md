# K7+ ChromaImpostor — 0.30.1 beta

[English](README.md) · [Stažení a starší verze](https://github.com/Real-REJIK/K7-ChromaImpostor/releases) · [Přehled změn](CHANGELOG.md) · [Právní informace](LEGAL.md) · [Soukromí](PRIVACY.md) · [Bezpečnost](SECURITY.md)

**Synchronizace šesti RGB zón Genius™ Scorpion K7 Plus: Razer® Chroma Studio, Chroma SDK / Audio Visualizer a volitelně barvy obrazovky.**

K7+ ChromaImpostor je bezplatná neoficiální aplikace pro Windows. Propojuje šest světelných zón klávesnice Genius Scorpion K7 Plus s živými RGB daty Razeru nebo v edici Ambient s lokálně snímanými barvami obrazovky. Studio využívá náš samostatný experimentální UMDF ovladač VirtualK7 (LampArray) a Dynamické osvětlení Windows 11. Běžné SDK a Ambient nový ovladač nepotřebují.

Vaše Genius klávesnice prochází krizí identity. Myslí si, že je Razer.

## Rychlá instalace

1. Stáhněte aktuální ZIP z [Releases](https://github.com/Real-REJIK/K7-ChromaImpostor/releases) (nebo **Code → Download ZIP**) a celý jej rozbalte do místní složky s právem zápisu. Pomocné moduly ponechte u aplikace.
2. Pokud Python nemáte, nainstalujte 64bitový Python 3.14, 3.13 nebo 3.11 s Tkinterem a pipem z [python.org](https://www.python.org/downloads/windows/).
3. Spusťte **`install.bat`**. Vytvoří místní prostředí `.venv` a nainstaluje HIDAPI. Internet je potřeba pro stažení závislostí, práva správce nikoli. Tento krok **neinstaluje VirtualK7 ani nemění důvěru certifikátů**.
4. Ukončete Genius software a starší ChromaImpostor (včetně systémové lišty). Připojte klávesnici.
5. Spusťte **`Start_Ambient.bat`** nebo **`Start_NoAmbient.bat`**. Druhá edice neobsahuje implementaci snímání obrazovky. Obě umožňují češtinu i angličtinu v nastavení.
6. Pro Studio postupujte podle samostatného návodu k volitelnému ovladači níže. Pokud již máte funkční VirtualK7, není potřeba přeinstalace.

Při přesunu složky vytvořte `.venv` znovu a zkontrolujte autostart. Verze 0.30 používá oddělené soubory nastavení a při prvním spuštění převezme kompatibilní starší nastavení, aniž přepíše soubory 0.28.1. Spouštějte pouze jednu instanci současně.

## Zdroje RGB a výkon

| Režim | Chování |
|---|---|
| **Auto** | Prioritu má Chroma SDK / Visualizer, Studio je záloha. Interval kontroly priority SDK je nastavitelný (výchozí 5 s). Zachycení aktivity může vyžadovat více kontrol. |
| **Studio Only** | Čte pouze VirtualK7, bez kontrol SDK. Doporučené, pokud Visualizer nepoužíváte. |
| **Visualizer Only** | Čte pouze zvolený SDK zdroj, bez kontrol VirtualK7. Nepotřebuje ovladač. |
| Ambient (plná edice) | Samostatný zdroj barev obrazovky; bez čtení Studia či SDK. |

Pro SDK vyberte rozložení Keypad, Mousepad nebo ChromaLink. Automatický náhled sleduje aktivní zdroj enginu, nemění nastavený SDK profil a při přetahování zón nepřepíná profil. Studio nabízí šest samostatně mapovatelných bodů. **Direct Studio Output** (standardně zapnuto) převádí každý bod na podporovanou barvu a hardwarový jas bez režimu Stable a softwarového jasu. K7+ neumí libovolné 24bitové RGB; podporuje sedm základních barev a sedm úrovní jasu plus vypnuto.

Jediné pracovní vlákno upravuje interval čtení podle aktivity. Aktivní animace je omezena nastavením FPS (výchozí 20). Statické barvy lze kontrolovat pomaleji; pro rychlou reakci nastavte **interval statického RGB Studia** na 50 ms, případně ho prodlužte. Nastavit lze také statické SDK RGB, hledání zdroje, kontrolu priority a prodlevu přepnutí. Při vypnuté synchronizaci i náhledu se RGB vstupy nečtou; kontroly zařízení a keepalive klávesnice mají vlastní časování. Statická barva sama o sobě neznamená neaktivní zdroj. Skutečná úspora CPU závisí na nastavení a hardwaru; měření CPU zatím není k dispozici.

### Maximální jas (všechny zdroje RGB)

V **Osvětlení → Výstup → Maximální jas (%)** zvolte 0–100 % (výchozí hodnota 100 % zachovává původní chování). Nastavení se ihned uloží a platí pro přímý výstup Studia, SDK / Visualizer, Ambient i test zón. Omezení přepočítá výsledné hardwarové úrovně jasu se zachováním původního výběru barev a časování animací. Při 60 % je nejvyšší hardwarová úroveň 4/7; mezihodnoty se zaokrouhlují na podporované úrovně. V režimu softwarového jasu zůstává zachována četnost světelných pulzů, ale omezen je i jejich maximální jas. Výstupní náhled zobrazuje omezený jas, vstupní náhled zůstává beze změny. Při 0 % je synchronizovaný výstup zhasnutý.

Jde o omezení kódované intenzity LED, nikoliv naměřeného světelného výkonu, příkonu nebo teploty. Nižší jas může snížit zahřívání, konkrétní prodloužení životnosti ale není zaručeno. Omezení platí pouze při řízení klávesnice ChromaImpostorem; po ukončení synchronizace neomezuje vlastní efekty firmwaru. Není potřeba nový polling, závislosti ani změna ovladače VirtualK7.

**Životnost LED:** Pro každodenní provoz zvažte 60 % (maximálně hardwarová úroveň 4/7). Nižší intenzita může omezit spotřebu, zahřívání a namáhání součástek, a tím potenciálně zpomalit degradaci LED. Skutečná životnost závisí na konstrukci, teplotě a používání. Hodnota 60 % je orientační doporučení, nikoli výrobcem stanovený bezpečnostní limit. Tato softwarová funkce není hardwarovou ochranou a nezaručuje delší životnost ani ochranu před poruchou. Vysvětlení je dostupné také tlačítkem **Životnost LED…** vedle volby jasu.

**Aktualizace z 0.30.0:** Stávající nastavení řady 0.30 zůstává zachováno. Pokud používáte automatické spouštění, zapněte jej v nové verzi znovu, aby se aktualizovala cesta k přejmenovanému skriptu. VirtualK7 se nemění a není nutné ho přeinstalovat.

## Volitelný ovladač VirtualK7 (jen pro Studio)

**Pouze na testovacím systému.** Pro nové instalace doporučujeme samostatný experimentální doplněk VirtualK7, pokud je v Releases dostupný; rozbalte jeho obsah do kořene složky aplikace. Existující funkční ovladač není třeba přeinstalovat. Nepoužívejte na produkčním ani bezpečnostně citlivém systému.

**Experimentální, Windows 11 x64.** Nejde o produkční ovladač podepsaný Microsoftem. Dodaný balíček UMDF vznikl ze vzorku vhidmini2 od Microsoftu a byl ručně vyzkoušen na PC správce projektu. Nový automatický instalátor a odinstalátor zatím nebyly spuštěny ve Windows. Jde o beta verzi, nikoliv záruku funkčnosti na všech sestavách.

- Po `install.bat` a ukončení ChromaImpostoru spusťte **`Install_VirtualK7.bat`**. Potvrďte UAC, přečtěte si upozornění a zadejte `YES`, pouze pokud souhlasíte s lokálním testovacím podpisem a změnou důvěry certifikátů. Instalátor zkontroluje SHA-256 dodaného balíčku, vytvoří na daném PC jedinečný certifikát a neexportovatelný klíč, lokálně podepíše katalog, soukromý klíč odstraní a veřejný certifikát přidá do úložišť Root a TrustedPublisher místního počítače. Přidá balíček ovladače a zaregistruje `ROOT\VirtualK7`. Uloží přesný otisk certifikátu a identitu balíčku a zařízení pro pozdější úklid. Nedodává se soukromý klíč ani osobní podpis autora.
- Otevřete **Nastavení → Přizpůsobení → Dynamické osvětlení**. Zapněte dynamické osvětlení, přesuňte Razer Chroma v ovládání osvětlení na pozadí na první místo, pokud je dostupný, a při konfliktech vypněte přednost aplikací v popředí. V Chroma Studio najděte šestibodový **Virtual K7+ RGB Strip**, nastavte a uložte efekt. V ChromaImpostoru vyberte Studio Only nebo Auto. Otestujte šest bodů a animaci. Virtuální zařízení není fyzická klávesnice Genius.
- Při selhání podepsání, přidání balíčku nebo registrace nepokračujte naslepo; spusťte odpovídající odinstalátor pro úklid zaznamenaných změn. Nevypínejte Secure Boot, integritu paměti, vynucení podpisu ani antivir. Firemní politika může lokální testovací certifikát odmítnout; v takovém případě použijte SDK nebo Ambient. Po odinstalaci může být nutný restart.
- **`Uninstall_VirtualK7.bat`** odstraní zařízení vytvořené instalátorem a zaznamenaný balíček. Až po úspěšném odebrání balíčku odstraní místní důvěru výhradně v konkrétní certifikát instalátoru, případný zbylý soukromý klíč a záznam o instalaci. Nejde o globální revokaci certifikátu. Složku projektu a Python prostředí ponechte do dokončení odinstalace. Ostatních certifikátů ani bezpečnostních zásad se nedotýká. Dříve ručně nainstalovaný VirtualK7 skripty záměrně nepřepíšou ani neodstraní; viz [poznámky k ovladači](VirtualK7/README.md).

Balíček ovladače, zdrojový patch, licence a připnutá revize Microsoftu jsou ve složce `VirtualK7/`. Pro běžný provoz není potřeba WDK, Visual Studio, Battletron, cizí virtuální ovladač ani Razer App ID. Ve Windows 10 lze použít SDK nebo Ambient; Studio přes dynamické osvětlení vyžaduje Windows 11 s touto funkcí.

## Ruční spuštění a diagnostika

```cmd
py -3.14 -m pip install -r requirements.txt
py -3.14 K7_ChromaImpostor_0.30.1_beta.py
py -3.14 K7_ChromaImpostor_0.30.1_beta_NoAmbient.py --self-test
py -3.14 K7_ChromaImpostor_0.30.1_beta.py --demo
```

Po `install.bat` nahraďte `py -3.14` za `.venv\Scripts\python.exe`. Každý `.pyw` má stejný kód jako odpovídající `.py`, ale běží bez konzole. Pro diagnostiku používejte `.py`. Obě edice používají HIDAPI a Tkinter a zachovávají původní výběr zařízení (VID 0458, PID 6014). Nastavení: `%LOCALAPPDATA%\K7RGBBridge` (`settings_030_beta.json` a `settings_030_noambient_beta.json`). Nesdílejte zbytečně osobní cesty ani logy.

Pro vývojáře (úplný zdrojový balík nebo aplikace s volitelným doplňkem): `python tests.py`, `python -m unittest -v test_priority test_direct test_driver_setup test_release` a v obou edicích `.py --demo --smoke-test` (vyžaduje grafické prostředí). Testy simulují data, nikoli fyzický hardware. Dřívější 0.28 verze podle správce fungovaly s 64bitovým Pythonem 3.11/3.13/3.14. Správce potvrdil provoz dev4 Studio Direct na skutečném zařízení. Finální balík, port NoAmbient, automatický náhled a nové instalační skripty ještě čekají na regresní test ve Windows. Python 3.10/3.12 a jiné sestavy Windows nejsou prakticky ověřené.

## Starší verze

**0.28.1 beta** je poslední vydání před VirtualK7. Zůstává jako alternativa pro SDK a Ambient bez nového ovladače. Stáhněte ji ze sekce [Releases](https://github.com/Real-REJIK/K7-ChromaImpostor/releases) nebo z [původní revize zdrojů](https://github.com/Real-REJIK/K7-ChromaImpostor/tree/638a022c57f5345f5bc0987e2da42faefca8c22b). Nespouštějte obě verze současně. Starší verze neumí Chroma Studio.

## Původ HID protokolu, licence a autor

Komunikační protokol Genius Scorpion K7 Plus nezávisle analyzoval tvůrce projektu pomocí Pythonu zachytáváním USB/HID komunikace vlastní klávesnice a experimentálním mapováním příkazů, zón, barev a jasu. Veřejné technické reference byly samostatně využity pro čtení Razer Chroma.

Aplikace je pod licencí [GNU GPL v3 nebo novější](LICENSE). Samostatný ovladač VirtualK7 odvozený ze vzorku Microsoftu a jeho úpravy jsou pod [Microsoft Public License](VirtualK7/unsigned/Microsoft-LICENSE.txt). Viz [oznámení třetích stran](THIRD_PARTY_NOTICES.md) a [zdroje pro sestavení ovladače](VirtualK7/source/README-build.md).

Neoficiální komunitní beta, bez spojení, sponzorství, schválení, certifikace nebo doporučení ze strany Razer, Genius, KYE Systems nebo Microsoft. Názvy slouží k identifikaci kompatibility. Originální software Razer se nedistribuuje; bez vkládání kódu do procesů a změn služeb Razeru. Bez záruk v rozsahu dovoleném zákonem; zákonem nevylučitelná odpovědnost a práva zůstávají zachována. Viz [právní upozornění](LEGAL.md), [soukromí](PRIVACY.md) a [bezpečnost](SECURITY.md). Ovladač VirtualK7 je experimentální a jeho nové instalační skripty ještě nebyly ověřeny ve Windows.

**Ochranné známky:** RAZER is the trademark or registered trademark of Razer Inc. Genius je ochranná známka společnosti KYE Systems Corp. Razer Chroma a Synapse jsou označení společnosti Razer nebo jejích přidružených společností. Ostatní ochranné známky a názvy výrobků náleží příslušným vlastníkům. Cizí názvy slouží pouze k identifikaci výrobků a kompatibility; nevyjadřují spojení s výrobci ani jejich doporučení.

Díky autorům RazerSdkReader, Neuron a vzorků ovladačů Windows za veřejně dostupnou práci. Podle tvůrce sloužil Neuron při vývoji s pomocí AI pouze jako technická reference k porovnání a ověření poznatků, nikoli jako zdroj kódu či závislost. Viz [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

**Tvůrce a správce projektu:** <!-- K7-AUTHOR:START -->Jiří Kubík &#91;Rejik&#93;<!-- K7-AUTHOR:END -->

Vytvořeno a otestováno s malou pomocí AI a velkou dávkou trpělivosti.

*Při vývoji nebyla poškozena žádná klávesnice. Pouze její identita.*
