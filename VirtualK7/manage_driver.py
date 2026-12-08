# SPDX-License-Identifier: GPL-3.0-or-later
"""Opt-in local test signing, installation and removal of VirtualK7 only.
No boot policy changes. Registry receipt is machine-local and admin writable.
"""
import ctypes
import hashlib
import json
import os
import platform
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent
KEY = r'SOFTWARE\K7RGBBridge\VirtualK7Installer'
HARDWARE_ID = r'ROOT\VirtualK7'
HASHES = {
    'VhidminiUm.dll': '211db03aca3a738fe67e2eaf8adee9481f0712694c2d848c9064fe3c18fe5f89',
    'VhidminiUm.inf': 'bca604a1db6f48f43242a47b42d35dfce67ccbf661b5402f80584789ed067d6c',
    'wudf.cat': '072498081b446880cbf5327a4785b76c18dfe33b9e30d3fa70db7825cf04606e',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify_payload(folder):
    for name, digest in HASHES.items():
        if sha(folder / name) != digest:
            raise RuntimeError('Unexpected SHA-256: ' + name)

def valid_oem(name):
    return isinstance(name, str) and re.fullmatch(r'oem[0-9]+\.inf', name, re.I) is not None

def valid_thumb(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9A-F]{40}', value) is not None

def receipt():
    import winreg as w
    try:
        with w.OpenKey(w.HKEY_LOCAL_MACHINE, KEY, 0, w.KEY_READ | w.KEY_WOW64_64KEY) as k:
            data = json.loads(w.QueryValueEx(k, 'Receipt')[0])
    except FileNotFoundError:
        return None
    if not valid_thumb(data.get('thumb')) or not re.fullmatch(r'CN=VirtualK7 Local Test [0-9a-f]{32}', data.get('subject','')):
        raise RuntimeError('Invalid installer receipt. No automatic changes made.')
    if not all(valid_oem(x) for x in data.get('packages', [])) or not isinstance(data.get('devices', []),list):
        raise RuntimeError('Invalid package receipt.')
    return data

def save(data):
    import winreg as w
    with w.CreateKeyEx(w.HKEY_LOCAL_MACHINE, KEY, 0, w.KEY_WRITE | w.KEY_WOW64_64KEY) as k:
        w.SetValueEx(k, 'Receipt', 0, w.REG_SZ, json.dumps(data))

def forget():
    import winreg as w
    w.DeleteKeyEx(w.HKEY_LOCAL_MACHINE, KEY, w.KEY_WOW64_64KEY, 0)

def ps(code, **variables):
    # Values are passed via environment, not interpolated into executable commands.
    env = dict(os.environ, **{k: str(v) for k,v in variables.items()})
    exe = Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
    p = subprocess.run([str(exe), '-NoProfile', '-NonInteractive', '-Command', "$ErrorActionPreference='Stop'; " + code], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode:
        raise RuntimeError('PowerShell error: ' + p.stderr.decode('utf-8', 'replace').strip())
    return p.stdout.decode('ascii', 'replace').strip()

def pnp(*args):
    exe = Path(os.environ['SystemRoot']) / 'System32/pnputil.exe'
    result = subprocess.run([str(exe), *args])
    if result.returncode == 3010:
        raise RuntimeError('Restart required. Restart Windows, then retry Uninstall to finish safely.')
    if result.returncode:
        raise RuntimeError('PnPUtil failed: ' + str(result.returncode))

def stage_driver(inf, data):
    # Capture the published INF from the language-independent oemNN.inf token.
    exe=Path(os.environ['SystemRoot'])/'System32/pnputil.exe'
    result=subprocess.run([str(exe),'/add-driver',str(inf)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(result.stdout.decode('utf-8','replace'))
    names={x.decode('ascii').lower() for x in re.findall(rb'\boem[0-9]+\.inf\b',result.stdout,re.I)}
    data['packages']=sorted(names | set(matching_packages()))
    data['stage_confirmed']=result.returncode in (0,3010)
    save(data)
    if result.returncode: raise RuntimeError('PnPUtil staging returned '+str(result.returncode)+'. Run Uninstall to inspect/clean up.')
    if len(data['packages'])!=1: raise RuntimeError('Cannot uniquely identify the staged INF. Inspect manually.')

def verify_owned_package(name, data):
    # Verify a current package against BOTH the original INF and its unique signer.
    # This prevents deleting an unrelated package if an oem number was reused.
    if not valid_oem(name): raise RuntimeError('Invalid OEM name')
    with tempfile.TemporaryDirectory(prefix='VirtualK7-check-') as tmp:
        pnp('/export-driver',name,tmp)
        folder=Path(tmp)
        infs=list(folder.rglob('VhidminiUm.inf'))
        cats=list(folder.rglob('wudf.cat'))
        if len(infs)!=1 or len(cats)!=1 or sha(infs[0])!=HASHES['VhidminiUm.inf']:
            raise RuntimeError('Exported package does not match VirtualK7: '+name)
        signer=ps("(Get-AuthenticodeSignature -FilePath $env:K7_CAT).SignerCertificate.Thumbprint",K7_CAT=cats[0])
        if signer!=data['thumb']: raise RuntimeError('Package signer mismatch: '+name)

def matching_packages():
    folder = Path(os.environ['SystemRoot']) / 'INF'
    return sorted(p.name.lower() for p in folder.glob('oem*.inf') if valid_oem(p.name) and sha(p) == HASHES['VhidminiUm.inf'])

def matching_devices():
    # Read exact hardware ID from device registry. Do not select by friendly name.
    import winreg as w
    found=[]
    def names(k):
        for i in range(w.QueryInfoKey(k)[0]):
            yield w.EnumKey(k,i)
    with w.OpenKey(w.HKEY_LOCAL_MACHINE,r'SYSTEM\CurrentControlSet\Enum\ROOT') as root:
        for group in names(root):
            with w.OpenKey(root,group) as g:
                for name in names(g):
                    with w.OpenKey(g,name) as d:
                        try: ids=w.QueryValueEx(d,'HardwareID')[0]
                        except FileNotFoundError: continue
                        if isinstance(ids,list) and HARDWARE_ID.casefold() in [x.casefold() for x in ids]:
                            found.append('ROOT\\'+group+'\\'+name)
    return found

def delete_certificate(data):
    ps("$t=$env:K7_THUMB; foreach($store in @('Root','TrustedPublisher','My')) { $p='Cert:\\LocalMachine\\'+$store+'\\'+$t; if(Test-Path -LiteralPath $p) { $c=Get-Item -LiteralPath $p; if($c.Subject -cne $env:K7_SUBJECT) {throw 'Certificate subject mismatch'}; if($store -eq 'My' -and $c.HasPrivateKey) {Remove-Item -LiteralPath $p -DeleteKey -Confirm:$false} else {Remove-Item -LiteralPath $p -Confirm:$false} } }",K7_THUMB=data['thumb'],K7_SUBJECT=data['subject'])

def install():
    if receipt():
        raise RuntimeError('Existing managed installation or interrupted setup. Uninstall first.')
    if matching_packages() or matching_devices():
        raise RuntimeError('An existing VirtualK7 device/package was detected. Keep using it or remove it manually first. No certificate changes made.')
    verify_payload(ROOT/'unsigned')
    print('EXPERIMENTAL / EXPERIMENTALNI: local self-signed driver, not Microsoft release-signed.')
    print('Test systems only. Do not install on production or security-sensitive systems.')
    print('Pouze testovaci systemy. Neinstalujte na produkcni ani bezpecnostne citlive systemy.')
    print('New setup scripts still require Windows validation / Nove skripty dosud neovereny ve Windows.')
    print('Adds a unique certificate to LocalMachine Root and TrustedPublisher. No boot/security policy changes.')
    print('Prida vlastni certifikat do systemove duvery. Soukromy klic po podpisu smaze.')
    if input('Type YES to install / Pro instalaci napiste YES: ').strip() != 'YES': return
    with tempfile.TemporaryDirectory(prefix='VirtualK7-') as tmp:
        stage=Path(tmp)
        for name in HASHES: shutil.copyfile(ROOT/'unsigned'/name,stage/name)
        verify_payload(stage)
        subject='CN=VirtualK7 Local Test '+uuid.uuid4().hex
        thumb=ps("$c=New-SelfSignedCertificate -Type CodeSigningCert -Subject $env:K7_SUBJECT -CertStoreLocation 'Cert:\\LocalMachine\\My' -KeyExportPolicy NonExportable -HashAlgorithm SHA256; $c.Thumbprint",K7_SUBJECT=subject)
        if not valid_thumb(thumb): raise RuntimeError('Unexpected certificate thumbprint: '+thumb)
        data={'thumb':thumb,'subject':subject,'packages':[],'devices':[],'staging':False,'stage_confirmed':False}
        save(data)
        print('Local certificate:',thumb)
        ps("$p='Cert:\\LocalMachine\\My\\'+$env:K7_THUMB; $c=Get-Item -LiteralPath $p; Export-Certificate -Cert $c -FilePath $env:K7_CER | Out-Null; $s=Set-AuthenticodeSignature -FilePath $env:K7_CAT -Certificate $c -HashAlgorithm SHA256; if($s.SignerCertificate.Thumbprint -ne $env:K7_THUMB) {throw 'Signing failed'}; Remove-Item -LiteralPath $p -DeleteKey -Confirm:$false",K7_THUMB=thumb,K7_CAT=stage/'wudf.cat',K7_CER=stage/'VirtualK7.cer')
        ps("foreach($s in @('Root','TrustedPublisher')) {Import-Certificate -FilePath $env:K7_CER -CertStoreLocation ('Cert:\\LocalMachine\\'+$s) | Out-Null}; $sig=Get-AuthenticodeSignature -FilePath $env:K7_CAT; if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Thumbprint -ne $env:K7_THUMB) {throw ('Catalog signature: '+$sig.Status)}",K7_CER=stage/'VirtualK7.cer',K7_CAT=stage/'wudf.cat',K7_THUMB=thumb)
        data['staging']=True; save(data)
        stage_driver(stage/'VhidminiUm.inf',data)
        verify_owned_package(data['packages'][0],data)
        try:
            subprocess.run([sys.executable,'-I',str(ROOT/'register_virtualk7.py'),data['packages'][0]],check=True)
        finally:
            data['devices']=matching_devices(); save(data)
        pnp('/add-driver',str(stage/'VhidminiUm.inf'),'/install')
        if not matching_devices(): raise RuntimeError('Root device not found after registration.')
    print('Package staged and root device registered. Verify device status and enable Windows Dynamic Lighting before using Studio.')
    print('Balicek nainstalovan. Overte stav zarizeni a zapnete Dynamicke osvetleni.')

def uninstall():
    data=receipt()
    if data is None:
        print('No managed install receipt. Manual/legacy installs are left untouched.')
        return
    print('Will remove only VirtualK7 and its recorded local certificate:',data['thumb'])
    if input('Type YES to uninstall / Pro odinstalaci napiste YES: ').strip()!='YES': return
    current=matching_packages()
    # A recorded oem number can be recycled; never delete an INF with a different hash.
    owned=[name for name in data['packages'] if (Path(os.environ['SystemRoot'])/'INF'/name).is_file()]
    if set(current)-set(owned):
        raise RuntimeError('Unrecorded matching package detected. Stop: inspect manually before removing trust.')
    if data.get('staging'):
        if data.get('stage_confirmed') and not data['packages']:
            raise RuntimeError('Unidentified staged package. Inspect manually before removing trust.')
        for name in owned: verify_owned_package(name,data)
        devices=matching_devices()
        if set(devices)-set(data.get('devices',[])):
            raise RuntimeError('Unrecorded VirtualK7 device detected. Inspect manually before removing trust.')
        for instance in devices: pnp('/remove-device',instance)
        if matching_devices(): raise RuntimeError('Device still registered. Restart and retry.')
        for name in owned: pnp('/delete-driver',name,'/uninstall')
        if matching_packages() or any((Path(os.environ['SystemRoot'])/'INF'/name).is_file() for name in owned):
            raise RuntimeError('Driver package still present. Restart and retry.')
    delete_certificate(data)
    forget()
    print('VirtualK7 removed; local trust revoked. Other certificates and boot policy unchanged.')
    print('VirtualK7 odstranen, lokalni duvera v podpis odebrana.')

def main():
    if sys.platform!='win32' or sys.getwindowsversion().build<22000 or ctypes.sizeof(ctypes.c_void_p)!=8 or platform.machine().lower() not in ('amd64','x86_64'):
        raise RuntimeError('VirtualK7 installer requires Windows 11 and 64-bit Python.')
    if len(sys.argv)<2 or sys.argv[1] not in ('install','uninstall'): raise RuntimeError('Use install or uninstall.')
    if not ctypes.windll.shell32.IsUserAnAdmin():
        args=subprocess.list2cmdline(['-I',str(Path(__file__).resolve()),sys.argv[1],'--pause'])
        result=ctypes.windll.shell32.ShellExecuteW(None,'runas',sys.executable,args,str(ROOT),1)
        if result<=32: raise RuntimeError('Elevation declined or failed.')
        return
    (install if sys.argv[1]=='install' else uninstall)()

if __name__=='__main__':
    code=0
    try: main()
    except Exception as e:
        code=1; print('ERROR:',e); print('If setup was interrupted, run Uninstall_VirtualK7.bat. Do not disable Windows security.')
    finally:
        if '--pause' in sys.argv:
            try: input('Enter to close / Enter pro ukonceni...')
            except EOFError: pass
    sys.exit(code)
