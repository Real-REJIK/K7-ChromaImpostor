# GitHub publishing / Publikace na GitHubu — 0.30.1 beta

1. Preserve existing releases and tags (`v0.30.0-beta`, `v0.28.1-beta` if present). / Zachovejte existující vydání a tagy.
2. Copy the contents of the new project folder to the repository root, including updated launchers and tests. Remove the four `K7_ChromaImpostor_0.30.0_beta*.py[w]` entry points from main after preserving the old tag; older release files remain downloadable from their release. / Přeneste obsah složky do kořene repozitáře, včetně spouštěčů a testů. Po zachování starého tagu odeberte z main čtyři staré vstupní soubory 0.30.0; starý release zůstane dostupný. Never upload local certificates, settings, keys or `.venv`.
3. Commit: `Release 0.30.1 beta: maximum brightness and LED longevity guidance`. Check GitHub Actions and test on Windows hardware. / Ověřte Actions a funkčnost na fyzické klávesnici.
4. Create `v0.30.1-beta` at that new commit; title `K7+ ChromaImpostor 0.30.1 Beta – Maximum Brightness & LED Longevity`. Attach `K7-ChromaImpostor-0.30.1-beta.zip` and paste `RELEASE_NOTES.md` into the release description. / Přiložte ZIP a vložte popis z RELEASE_NOTES.md. Use pre-release for beta testing, or regular release and Set as latest if explicitly promoting as the main download. Keep the beta warning.
5. The VirtualK7 payload and installer are unchanged. Existing users keep their current driver. / Ovladač zůstává beze změny. Při aktualizaci ho nepřeinstalovávejte.

Offline tests do not establish Windows driver compatibility or actual LED lifetime. / Offline testy nedokládají kompatibilitu ovladače na všech Windows ani skutečnou životnost LED.
