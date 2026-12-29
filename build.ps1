# Builds SimpleFasting.apk. Needs a JDK 17 and an Android SDK with platform 35 and build-tools 35.0.0.
param([string]$Jdk = $env:JAVA_HOME, [string]$Sdk = $env:ANDROID_HOME)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:JAVA_HOME = $Jdk
$bt = "$Sdk\build-tools\35.0.0"; $jar = "$Sdk\platforms\android-35\android.jar"; $bin = "$Jdk\bin"
function Invoke-Tool { param($Exe, [string[]]$Arguments) & $Exe @Arguments; if ($LASTEXITCODE) { throw "$Exe failed" } }

Invoke-Tool python @('prepare.py')
New-Item -Force -ItemType Directory build\classes, build\gen, build\dex | Out-Null

Invoke-Tool "$bt\aapt2.exe" @('compile', '--dir', 'res', '-o', 'build\res.zip')
Invoke-Tool "$bt\aapt2.exe" @('link', '-o', 'build\raw.apk', '-I', $jar, '--manifest', 'AndroidManifest.xml', '-A','assets','--java', 'build\gen', 'build\res.zip')
$src = (Get-ChildItem MainActivity.java, build\gen -Recurse -Filter *.java | Resolve-Path -Relative)
Invoke-Tool "$bin\javac.exe" (@('--release', '11', '-encoding', 'UTF-8', '-nowarn', '-XDstringConcat=inline', '-classpath', $jar, '-d', 'build\classes') + $src)
Invoke-Tool "$bin\jar.exe" @('cf', 'build\classes.jar', '-C', 'build\classes', '.')
Invoke-Tool "$bt\d8.bat" @('--release', '--min-api', '26', '--lib', $jar, '--output', 'build\dex', 'build\classes.jar')
Invoke-Tool "$bin\jar.exe" @('uf', 'build\raw.apk', '-C', 'build\dex', 'classes.dex')
Invoke-Tool "$bt\zipalign.exe" @('-f', '4', 'build\raw.apk', 'build\aligned.apk')

# Local testing only. Keep the official release key separate.
if (-not (Test-Path local-test.jks)) {
    Invoke-Tool "$bin\keytool.exe" @('-genkeypair', '-keystore', 'local-test.jks', '-storepass', 'android', '-alias', 'app', '-keyalg', 'RSA', '-keysize', '2048', '-validity', '20000', '-dname', 'CN=Simple Fasting Local Test')
}
Invoke-Tool "$bt\apksigner.bat" @('sign', '--ks', 'local-test.jks', '--ks-pass', 'pass:android', '--out', 'SimpleFasting.apk', 'build\aligned.apk')
Invoke-Tool "$bt\apksigner.bat" @('verify', 'SimpleFasting.apk')
"Built SimpleFasting.apk ($([math]::Round((Get-Item SimpleFasting.apk).Length / 1KB)) KB)"
