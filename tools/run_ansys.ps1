param(
    [Parameter(Mandatory=$true)][string]$Template,
    [string]$Mapdl = "D:\software\installed_files\ANSYS 18.0\ANSYS Inc\v180\ANSYS\bin\winx64\MAPDL.exe",
    [int]$TimeoutSeconds = 180
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$name = [IO.Path]::GetFileNameWithoutExtension($Template)
$runDir = Join-Path $root "tools\_ansys_probe\$name"
if (Test-Path -LiteralPath $runDir) { Remove-Item -LiteralPath $runDir -Recurse -Force }
New-Item -ItemType Directory -Path $runDir -Force | Out-Null
Copy-Item -LiteralPath $Template -Destination $runDir
$inputName = [IO.Path]::GetFileName($Template)
$outName = "$name.out"
$p = Start-Process -FilePath $Mapdl -ArgumentList @("-b","-i",$inputName,"-o",$outName,"-j",$name) -WorkingDirectory $runDir -PassThru -WindowStyle Hidden
$finished = $p.WaitForExit($TimeoutSeconds * 1000)
if (-not $finished) { try { $p.Kill() } catch {}; Write-Output "TIMEOUT after $TimeoutSeconds s"; exit 2 }
Start-Sleep -Milliseconds 300
$outPath = Join-Path $runDir $outName
if (-not (Test-Path -LiteralPath $outPath)) { Write-Output "NO OUTPUT FILE"; exit 3 }
$text = Get-Content -LiteralPath $outPath -Raw
$warn = if ($text -match 'NUMBER OF WARNING MESSAGES ENCOUNTERED=\s+(\d+)') { [int]$Matches[1] } else { -1 }
$err  = if ($text -match 'NUMBER OF ERROR\s+MESSAGES ENCOUNTERED=\s+(\d+)') { [int]$Matches[1] } else { -1 }
$completed = $text -match 'ANSYS RUN COMPLETED'
$params = @{}
foreach ($m in [regex]::Matches($text, '(?ms)PARAMETER STATUS-\s+(\w+).*?\r?\n\r?\n\s*NAME\s+VALUE.*?\r?\n\s*\w+\s+([-+0-9.E]+)')) {
    $params[$m.Groups[1].Value] = $m.Groups[2].Value.Trim()
}
$errors = @()
foreach ($m in [regex]::Matches($text, '\*\*\* ERROR \*\*\*[^\r\n]*\r?\n(.{0,240})')) {
    $errors += ($m.Groups[1].Value -replace '\s+', ' ').Trim()
}
[pscustomobject]@{
    template = $name
    exit_code = $p.ExitCode
    completed = $completed
    warnings = $warn
    errors = $err
    parameters = $params
    error_samples = $errors | Select-Object -First 5
} | ConvertTo-Json -Depth 5
