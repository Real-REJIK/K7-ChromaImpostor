# Publikace na GitHubu / GitHub publishing

Maintainer handoff. This file is a publishing checklist, not proof that any release or tag has already been created. / Návod správce; žádný tag ani release tímto souborem automaticky nevzniká.

## 1. Preserve 0.28.1 beta / Zachovat starou verzi

- Repository: https://github.com/Real-REJIK/K7-ChromaImpostor
- Original supplied ZIP commit: `638a022c57f5345f5bc0987e2da42faefca8c22b`.
- If a release for 0.28.1 already exists, preserve it. Otherwise create a tag `v0.28.1-beta` at that original commit (or the matching existing tag), then create a GitHub Release from that tag. Do this before replacing main. Attach the unchanged `K7-ChromaImpostor-0.28.1-beta.zip` as a release asset. Do not tag the new commit as 0.28.1.
- Pokud stará release existuje, ponechte ji. Jinak vytvořte tag `v0.28.1-beta` na původní revizi uvedené výše a přidejte původní ZIP jako asset. Pokud webové rozhraní neumožňuje zvolit přesný commit, vytvořte tag pomocí Gitu nebo GitHub API; neoznačujte omylem aktuální main po aktualizaci.

## 2. Update main / Aktualizovat hlavní větev

1. Extract the new ZIP locally. Copy the contents of its top-level project folder, including `.github`, into the repository root. Do not upload `.venv`, personal settings, local certificates, signed catalogs, private keys or build cache. / Rozbalte a přeneste obsah složky včetně `.github` do kořene repozitáře. Nenahrávejte vlastní certifikáty, podepsané místní katalogy, soukromé klíče, `.venv` ani nastavení.
2. Replace old README, BAT, tests and notice files. Remove the four `0.28.1_beta*.py[w]` entry points from **main** after preserving their old tag. New files are `0.30.0_beta*.py[w]`, shared input modules and `VirtualK7/`. / Po zachování starého tagu odeberte z main čtyři staré vstupní soubory. Starší verze zůstane v tagu, nikoli duplicitně v main.
3. Commit e.g. `Release 0.30.0 beta: Studio bridge, adaptive RGB and auto preview`. Check GitHub Actions. The included workflow covers offline tests on Windows, not elevated driver installation.
4. Before public promotion, perform a Windows regression test of both editions, Auto priority, preview switching, startup, and the optional driver install/uninstall on a clean test system. Existing unmanaged VirtualK7 is intentionally not touched by the new installer. Driver signing policy differs across machines. Do not weaken security to pass the test.

## 3. New release / Nové vydání

After checks, create tag `v0.30.0-beta` targeting the new commit. Open [new release](https://github.com/Real-REJIK/K7-ChromaImpostor/releases/new), select that tag, title `K7+ ChromaImpostor 0.30.0 beta`, and mark it as a **pre-release**. Attach `K7-ChromaImpostor-0.30.0-beta.zip`. Use `CHANGELOG.md` as the bilingual release description. Keep the 0.28.1 release public; no fork required.

Po kontrole vytvořte tag nové revize, založte release, označte ji **pre-release**, přiložte nový ZIP a použijte české i anglické změny z CHANGELOG. Starou release nemažte. Nový balík obsahuje nepodepsaný ovladač a lokální postup podpisu; nepublikujte certifikát vytvořený na svém počítači.

## Test status of supplied package / Stav testů

- All four application entry points: offline self-tests.
- Both GUI editions: simulated Auto preview, switching, drag lock and live demo worker, under Linux/Xvfb.
- Source switching, Studio Direct, installer/uninstaller scope and demo worker: Python unit tests.
- Original VirtualK7 driver: previous successful x64 cloud build and maintainer-reported manual operation; supplied package hash checked.
- Not tested: new elevated setup/uninstall in Windows, final release end-to-end on physical hardware, actual CPU consumption. This is a beta candidate, not an independently audited or Microsoft-certified driver package.
