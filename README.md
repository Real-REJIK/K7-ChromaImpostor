<img width="1254" height="1254" alt="image" src="https://github.com/user-attachments/assets/81526c1f-53e3-41c2-8327-843f34e4743e" />
# K7+ ChromaImpostor — 0.28.1 beta

[English version](README_EN.md)

**Synchronizace RGB podsvícení klávesnice Genius Scorpion K7 Plus s Razer Chroma nebo barvami obrazovky. Bez nového ovladače.**

K7+ ChromaImpostor je bezplatná neoficiální aplikace pro Windows 10 a 11, která umožňuje propojit šest světelných zón klávesnice Genius Scorpion K7 Plus s RGB efekty Razer Chroma (například s hudebním vizualizérem) nebo s barvami právě zobrazenými na monitoru, takže klávesnice může měnit barvy společně s hudbou či obrazem i bez oficiální podpory Razer Chroma. Ambient režim funguje i bez nainstalovaného softwaru Razer.

Vaše Genius klávesnice prochází krizí identity. Myslí si, že je Razer.

## Rychlá instalace – na dvojklik

1. Stáhněte ZIP projektu (na GitHubu **Code → Download ZIP**) a celý jej rozbalte do vlastní místní složky, ve které máte právo zapisovat.
2. Pokud Python ještě nemáte, nainstalujte 64bitový Python 3.14, 3.13 nebo 3.11 s Tkinterem a pipem z [python.org](https://www.python.org/downloads/windows/). Při instalaci ponechte dostupný Python launcher nebo přidejte Python do PATH, pokud je tato volba nabízena.
3. Dvakrát klikněte na **`install.bat`**. Automaticky vybere vhodný Python, vytvoří místní prostředí `.venv` a nainstaluje potřebnou knihovnu HIDAPI. Pro stažení knihovny je nutné internetové připojení; práva správce nejsou potřeba.
4. Po dokončení připojte klávesnici a ukončete Genius software i starší instance bridge (včetně ikon v oznamovací oblasti).
5. Dvakrát klikněte na **`Start_Ambient.bat`** (Chroma i barvy obrazovky) nebo **`Start_NoAmbient.bat`** (pouze Chroma, bez snímání obrazovky).

Pro běžné spuštění už instalaci neopakujte. Pokud přesunete složku projektu, vytvořte `.venv` znovu (`.venv` odstraňte a spusťte `install.bat`) a případně znovu nastavte automatické spouštění v aplikaci. Používejte pouze jednu instanci současně.

## Funkce a edice
- Zdroje Keypad, Mousepad a ChromaLink; upravitelné mapování šesti zón, Tartarus Hybrid, jas 0–7 a časové filtrování.
- Ambient: navíc lokální snímání barev obrazovky, bez nutnosti Razer softwaru. Snímky se neukládají ani neodesílají.
- NoAmbient: bez snímání obrazovky.
- České a anglické GUI, náhled, lokální nastavení, přísný výběr podporovaného HID rozhraní (VID 0458, PID 6014).
- Žádné vkládání kódu do procesů, změny služeb Razer ani registrace App ID. Chroma Studio zatím není implementováno.

## Původ HID protokolu

Komunikační protokol Genius Scorpion K7 Plus byl nezávisle analyzován tvůrcem projektu pomocí Pythonu: zachytáváním USB/HID komunikace vlastní klávesnice a experimentálním mapováním příkazů, LED zón, barev a úrovní jasu. Na základě těchto poznatků vznikla vlastní implementace ovládání klávesnice. Pro čtení Razer Chroma byly využity samostatné veřejné technické reference (viz licenční oznámení).

## Jak aplikaci používat

- **Razer Chroma:** Spusťte Razer Synapse / Chroma RGB (SDK) s aktivním efektem, například Audio Visualizer. V aplikaci vyberte zdroj a zapněte synchronizaci.
- **Ambient:** Vyberte rozložení obrazovky a zapněte synchronizaci. Tento režim je dostupný jen v plné edici.

### Ruční instalace pro pokročilé

Dávkové soubory nejsou povinné. Pokud dáváte přednost příkazovému řádku, otevřete CMD ve složce projektu a použijte například Python 3.14:

```cmd
py -3.14 -m pip install -r requirements.txt
py -3.14 K7_ChromaImpostor_0.28.1_beta.py
```

Pro NoAmbient spusťte `py -3.14 K7_ChromaImpostor_0.28.1_beta_NoAmbient.py`. Soubory `.pyw` mají stejný kód pro spuštění bez konzole přes pythonw; `.py` jsou vhodné pro diagnostiku. Pokud jste použili `install.bat`, použijte pro ruční příkazy `.venv\Scripts\python.exe` namísto `py -3.14`.

## Kompatibilita
| Python (64 bit) | Ambient | NoAmbient | HIDAPI + Tkinter |
|---|---|---|---|
| 3.10 | neověřeno | neověřeno | neověřeno |
| 3.11 | OK | OK | OK |
| 3.12 | neověřeno | neověřeno | neověřeno |
| 3.13 | OK | OK | OK |
| 3.14 | OK | OK | OK |

Výsledky místních testů správce pro 0.26.7 beta (RGB logika v 0.28.0 nezměněna): interní testy, importy a praktický provoz obou edic na 3.11, 3.13 a 3.14. Windows 10/11. HIDAPI 0.15.0 ověřeno na 3.11 a 3.13. Žádný had nebyl při testování zraněn. Aktualizace 0.28.0 byla ověřena interními testy a simulovaným GUI pod Linuxem; opakovaný test hardwaru ve Windows zatím neproběhl.

Verze 0.28.1 mění instalaci, dokumentaci a číslo verze, nikoli RGB logiku. Nové dávkové soubory zatím čekají na praktický test ve Windows. Automatická instalace vybírá pouze 3.11, 3.13 a 3.14.

## Diagnostika
```cmd
py -3.14 K7_ChromaImpostor_0.28.1_beta.py --self-test
py -3.14 K7_ChromaImpostor_0.28.1_beta_NoAmbient.py --self-test
py -3.14 K7_ChromaImpostor_0.28.1_beta.py --demo
```
Po instalaci přes `install.bat` nahraďte v příkazech `py -3.14` za `.venv\Scripts\python.exe`. Self-test simuluje HID; neověřuje fyzický hardware. Demo je bez skutečného výstupu. Pokud chybí `hid`, instalujte závislosti stejnou verzí Pythonu, kterou spouštíte aplikaci. Nastavení: `%LOCALAPPDATA%\K7RGBBridge` (oddělené soubory obou edic). Před sdílením logů odstraňte osobní údaje.

## Licence a autor

Projekt je vydáván pod licencí [GNU GPL v3 nebo novější](LICENSE) (GPL-3.0-or-later). Původní oznámení třetích stran zůstávají zachována; viz [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Neoficiální komunitní beta pro interoperabilitu zařízení. Projekt není spojen se společnostmi Razer ani Genius, není jimi schválen ani podporován. Razer, Chroma, Synapse a Genius jsou označení příslušných vlastníků. Originální software Razer není součástí distribuce. Aplikace je zdarma, bez reklam a předplatného. Poskytuje se bez záruk v rozsahu dovoleném zákonem.

Díky autorům RazerSdkReader a Neuron za jejich veřejně dostupnou práci a technické reference.

---

**Tvůrce a správce projektu:** <!-- K7-AUTHOR:START -->Jiří Kubík &#91;Rejik&#93;<!-- K7-AUTHOR:END -->

Vytvořeno a otestováno s malou pomocí AI a velkou dávkou trpělivosti.

*Při vývoji nebyla poškozena žádná klávesnice. Pouze její identita.*
