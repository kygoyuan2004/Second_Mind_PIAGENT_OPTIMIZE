# Exercise the last public Pi installer and the candidate on a fresh hosted Windows runner.
$ErrorActionPreference = 'Stop'
if ($env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or !$env:RUNNER_TEMP -or !$env:CI_ACCEPTANCE_ROOT -or !$IsWindows) {
    throw 'Use the disposable Windows release job for the installer upgrade check.'
}

function Invoke-PiInstaller([string]$SetupPath, [string[]]$Options) {
    $elapsed = [Diagnostics.Stopwatch]::StartNew()
    $process = Start-Process -FilePath $SetupPath -ArgumentList $Options -PassThru
    if (!$process.WaitForExit(540000)) { throw 'Installer exceeded nine minutes' }
    if ($process.ExitCode -ne 0) { throw "Installer exited with code $($process.ExitCode)" }
    return [Math]::Round($elapsed.Elapsed.TotalSeconds, 1)
}

$phase = 'Download and validate the v0.3.0 installer'
try {
    $oldName = 'SecondMindPi-0.3.0-windows-x64-setup.exe'
    $baseline = Join-Path $env:RUNNER_TEMP $oldName
    $url = "https://github.com/kygoyuan2004/Second_Mind_PIAGENT_OPTIMIZE/releases/download/v0.3.0/$oldName"
    curl.exe --proto '=https' --fail --silent --show-error --location --retry 3 --max-time 240 --output $baseline $url
    if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath $baseline -Algorithm SHA256).Hash -ne '1b09d5ac88f93d79926fff4d08e0689e41311d34b94704e62ae1a0271d288f30') {
        throw 'Cannot verify the previous installer'
    }

    $phase = 'Install v0.3.0 in a custom directory with spaces'
    $root = [IO.Path]::GetFullPath((Join-Path $env:RUNNER_TEMP 'Legacy Pi/Second Mind Pi'))
    $oldExe = Join-Path $root 'Second Mind Pi.exe'
    $newExe = Join-Path $root 'Second Mind.exe'
    $oldSeconds = Invoke-PiInstaller $baseline @('/S', "/D=$root")
    if (!(Test-Path -LiteralPath $oldExe) -or (Test-Path -LiteralPath $newExe)) { throw 'Missing original executable' }
    $state = Join-Path $env:LOCALAPPDATA 'SecondMindPi'
    $vault = Join-Path $env:CI_ACCEPTANCE_ROOT 'Upgrade Vault'
    New-Item -ItemType Directory -Force -Path $state, $vault | Out-Null
    $token = [Guid]::NewGuid().ToString('N')
    $markers = @((Join-Path $state "prior-$token.txt"), (Join-Path $vault "note-$token.md"))
    foreach ($file in $markers) { Set-Content -LiteralPath $file -Value $token -Encoding utf8 }

    $phase = 'Upgrade v0.3.0 using the previous installation location'
    $candidate = @(Get-ChildItem dist/windows/*-setup.exe)
    if ($candidate.Count -ne 1) { throw 'Expected one candidate' }
    # Omit /D on purpose. An upgrade should discover the custom path in the registry.
    $newSeconds = Invoke-PiInstaller $candidate[0].FullName @('/S')
    if (!(Test-Path -LiteralPath $newExe) -or (Test-Path -LiteralPath $oldExe)) { throw 'Unexpected executable after upgrade' }
    $phase = 'Check installed workspace assets and user data'
    foreach ($file in $markers) {
        if ((Get-Content -LiteralPath $file -Raw).Trim() -ne $token) { throw 'Upgrade changed a test file' }
    }
    foreach ($name in @('index.html', 'knowledge.html', 'workspace.css', 'workspace.js', 'workspace-favicon.svg', 'workspace-mark.svg')) {
        $copied = Join-Path $root "resources/backend/public/$name"
        if ((Get-FileHash -LiteralPath $copied).Hash -ne (Get-FileHash -LiteralPath "public/$name").Hash) { throw "Outdated asset $name" }
    }

    $shell = New-Object -ComObject WScript.Shell
    $programs = [Environment]::GetFolderPath('Programs')
    $desktop = [Environment]::GetFolderPath('DesktopDirectory')
    foreach ($folder in @($desktop, $programs)) {
        $kind = if ($folder -eq $desktop) { 'desktop' } else { 'Start menu' }
        $phase = "Check the upgraded $kind link"
        $parent = if ($folder -eq $desktop) { $folder } else { Join-Path $folder 'Second Mind' }
        $link = Join-Path $parent 'Second Mind (Pi Agent).lnk'
        if (!(Test-Path -LiteralPath $link)) { throw 'Missing new shortcut' }
        if ($shell.CreateShortcut($link).TargetPath -ne $newExe) { throw 'Shortcut targets the wrong application' }
        if (Test-Path -LiteralPath (Join-Path $folder 'Second Mind Pi.lnk')) { throw 'Obsolete shortcut after upgrade' }
    }
    Write-Host "::notice title=Windows upgrade::Verified v0.3.0 upgrade, workspace, links and user files. Baseline install ${oldSeconds}s, upgrade ${newSeconds}s on CI."
} catch {
    Write-Host "::error title=Windows upgrade::$phase"
    throw
}
