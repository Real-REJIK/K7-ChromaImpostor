# VirtualK7 — optional experimental driver / volitelný experimentální ovladač

[Main README (EN)](../README.md#optional-virtualk7-driver-studio-only) · [Hlavní návod (CZ)](../README_CZ.md#volitelný-ovladač-virtualk7-jen-pro-studio)

The unsigned x64 package is the successful maintainer-provided build, not a production Microsoft signature. The installer creates a separate local test signature for each PC. The catalog signature authenticates the package against the *locally created* certificate; it is not independent proof of the publisher's identity. Check source and SHA-256 hashes before elevating. `manage_driver.py` does not download executable code or change boot/security policy. The machine-local receipt is in `HKLM\SOFTWARE\K7RGBBridge\VirtualK7Installer` and stores the exact certificate thumbprint, published INF and root instance. Do not edit the receipt manually. Keep the folder and `.venv` until uninstallation is complete. A failed or interrupted installation may require manual recovery; report the error rather than disabling security. Do not delete the trust certificate until the associated package is removed.

Balíček x64 je dodaný úspěšný build správce, nikoli produkční podpis Microsoftu. Instalátor vytváří samostatný místní testovací podpis pro každý PC. Podpis katalogu prokazuje vztah balíčku k místnímu certifikátu, ne nezávislé ověření identity vydavatele. Před spuštěním se zvýšenými právy si zkontrolujte zdroje a SHA-256. `manage_driver.py` nestahuje spustitelný kód a nemění bezpečnostní zásady. Záznam instalace v `HKLM\SOFTWARE\K7RGBBridge\VirtualK7Installer` uchovává přesný otisk, INF a instanci zařízení. Neměňte jej ručně. Zachovejte složku a `.venv` do dokončení odinstalace. Přerušená instalace může vyžadovat ruční úklid; nahlaste chybu a nevypínejte zabezpečení. Důvěru v certifikát neodstraňujte před odebráním příslušného balíčku.

**Test systems only / Pouze testovací systémy:** Do not install on production or security-sensitive systems. The new installer and uninstaller have not been validated on Windows. The driver is optional; existing working installations need no update. See [legal notices](../LEGAL.md) and [security](../SECURITY.md). / Neinstalujte na produkční ani bezpečnostně citlivé systémy. Nový instalátor a odinstalátor nebyly prakticky ověřeny ve Windows. Ovladač je volitelný; funkční instalace není třeba aktualizovat.

## Previous manual installation / Dřívější ruční instalace

The new scripts intentionally refuse to adopt or delete an unmanaged VirtualK7. If the previous device works, just use it with 0.30; installation is unnecessary. To remove an earlier manually installed driver, first close ChromaImpostor and inspect its identity in an elevated PowerShell:

Nové skripty záměrně nepřebírají ani nemažou ruční instalaci. Pokud starší zařízení funguje, používejte jej s 0.30 bez další instalace. Při ručním odebrání staršího ovladače nejprve ukončete aplikaci a v PowerShellu správce ověřte identitu:

```powershell
pnputil /enum-devices /deviceid 'ROOT\VirtualK7' /drivers
pnputil /enum-drivers
```

Confirm the specific root instance and published `oemNN.inf` are the VirtualK7 package. Do not reuse someone else's `oem` number. Remove the verified instance and then package (substitute the actual IDs):

Ověřte konkrétní instanci a číslo publikovaného `oemNN.inf`. Nepřebírejte číslo z jiného počítače. Odeberte ověřenou instanci a pak balíček (doplňte skutečné identifikátory):

```powershell
pnputil /remove-device '<actual ROOT instance ID>'
pnputil /delete-driver '<actual oemNN.inf>' /uninstall
```

Only after successful removal, inspect the **original manually exported** `VirtualK7.cer` file and compare the thumbprint with the manually signed original catalog. The older setup used subject `CN=VirtualK7 Test`. Remove only this exact test certificate if you created it solely for VirtualK7 and it is not used for anything else. The following commands show how to read the fingerprint, not how to delete certificates by name.

Teprve po úspěšném odebrání zkontrolujte **původní ručně exportovaný** soubor `VirtualK7.cer` a porovnejte otisk s ručně podepsaným původním katalogem. Starší instalace měla předmět `CN=VirtualK7 Test`. Odstraňte pouze tento konkrétní certifikát, pokud byl vytvořen výhradně pro VirtualK7 a není používán jinde. Následující příkazy zjišťují otisk, nikoli mazání podle názvu.

```powershell
$c = [System.Security.Cryptography.X509Certificates.X509Certificate2]::new((Resolve-Path '.\VirtualK7.cer').Path)
$s = Get-AuthenticodeSignature '.\wudf.cat'
$c.Subject
$c.Thumbprint
$c.Thumbprint -eq $s.SignerCertificate.Thumbprint
```

If the subject and thumbprint match the old VirtualK7 certificate, the following removes only those trust entries. For the private key, use the same Windows account that originally created the certificate; inspect its CurrentUser My store first. / Jestliže předmět a otisk odpovídají výhradně původnímu certifikátu VirtualK7, následující příkazy odstraní jen tyto položky důvěry. Pro soukromý klíč použijte stejný účet, který certifikát vytvořil; nejprve zkontrolujte CurrentUser My.

```powershell
# Only after the checks above / Jen po výše uvedeném ověření
if ($c.Subject -eq 'CN=VirtualK7 Test' -and $c.Thumbprint -eq $s.SignerCertificate.Thumbprint) {
  foreach ($store in 'Root','TrustedPublisher') {
    $p = "Cert:\LocalMachine\$store\$($c.Thumbprint)"
    if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Confirm }
  }
  $p = "Cert:\CurrentUser\My\$($c.Thumbprint)"
  if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -DeleteKey -Confirm }
}
```

This removes local trust and the old key, not the cryptographic signature bytes from copies of the old catalog. / Tím se odebere místní důvěra a starý klíč, nikoli samotné bajty podpisu z kopií původního katalogu.

## Source and build / Zdroj a sestavení

See [source/README-build.md](source/README-build.md), [Microsoft license](unsigned/Microsoft-LICENSE.txt) and [upstream pinned sample](https://github.com/microsoft/Windows-driver-samples/tree/bc620750290b6bd463a8168ade5e54255ab9cac7/hid/vhidmini2). The experimental diagnostic VID/PID are not an allocated commercial USB identity. The driver is separate from the GPL application; the driver modifications are distributed under MS-PL. The bundled hashes verify package consistency, not third-party endorsement.

Official Windows references: [test signing](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/test-signing), [test certificates](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/installing-test-certificates), [PnPUtil](https://learn.microsoft.com/en-us/windows-hardware/drivers/devtest/pnputil-command-syntax), [certificate provider](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/about/about_certificate_provider?view=powershell-5.1).

## Trademark notice / Ochranné známky

RAZER is the trademark or registered trademark of Razer Inc. Genius is a trademark of KYE Systems Corp. / Genius je ochranná známka společnosti KYE Systems Corp. VirtualK7 is an independent experimental component. / VirtualK7 je nezávislá experimentální součást. See / Viz [LEGAL.md](../LEGAL.md).
