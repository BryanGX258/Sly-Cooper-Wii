param(
    [Parameter(Mandatory=$true)][string]$InputFile,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='SlySD',
    [ValidateRange(2,850)][int]$Seconds=15,
    [switch]$DefaultCopies,
    [switch]$InspectCrash,
    [switch]$ExercisePad,
    [switch]$OnlyXFB,
    [switch]$TraceVI,
    [switch]$Fast,
    [switch]$AllowSave,
    [switch]$SaveFixture,
    [int]$IdleSeconds=0,
    [int]$MaxFrames=0
)
$ErrorActionPreference='Stop'
$engine=if($env:SLY_DOLPHIN){(Resolve-Path -LiteralPath $env:SLY_DOLPHIN).Path}else{(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../emulator')).Path}
$exe=Join-Path $engine 'Dolphin-x64/Dolphin.exe'
$src=(Resolve-Path -LiteralPath $InputFile).Path
$profile=Join-Path $PSScriptRoot "User-$Name"
if(Test-Path -LiteralPath $profile) { throw "Choose a new -Name. Folder already exists: $profile" }
$config=Join-Path $profile 'Config'
New-Item -Path $config -ItemType Directory -Force | Out-Null
Copy-Item -Path (Join-Path $engine 'User/Config/*.ini') -Destination $config
$ini=Join-Path $config 'Dolphin.ini'
$base=Get-Content -LiteralPath $ini -Raw
$fixture=if($SaveFixture){'card/save-test.raw'}else{'card/sd.raw'}
$sd=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot $fixture)).Path.Replace('\','/')
$write=if($AllowSave -or $SaveFixture){'True'}else{'False'}
$base=[regex]::Replace($base,'(?im)^\s*WiiSDCard\w*\s*=.*$','')
$base=$base.Replace('[Core]',"[Core]`nWiiSDCard = True`nWiiSDCardEnableFolderSync = False`nWiiSDCardAllowWrites = $write").Replace('[General]',"[General]`nWiiSDCardPath = $sd")
if($Fast){
    $base=$base.Replace('CPUThread = False','CPUThread = True').Replace('[Core]',"[Core]`nEmulationSpeed = 0.0")
}
if($ExercisePad){
    # Isolated Dolphin profile. No controller automation is included in the DOL.
    $base=$base.Replace('[Core]',"[Core]`nSIDevice0 = 6") + "`n[Input]`nBackgroundInput = True`n"
    $pad = @'
[GCPad1]
Device = DInput/0/Keyboard Mouse
Buttons/Start = timer(50) > 0.88
Buttons/A = timer(80) > 0.58 & timer(3) > 0.85
Buttons/X = timer(80) > 0.59 & timer(4) > 0.90
Main Stick/Up = timer(80) > 0.68
'@
    Set-Content -LiteralPath (Join-Path $config 'GCPadNew.ini') -Value $pad -Encoding ascii
    $remote = @'
[Wiimote1]
Source = 1
Device = DInput/0/Keyboard Mouse
Buttons/+ = timer(50) > 0.88
Buttons/A = (timer(80) > 0.58) & (timer(3) > 0.85)
Buttons/1 = (timer(80) > 0.59) & (timer(4) > 0.90)
Extension = Nunchuk
Nunchuk/Stick/Up = timer(80) > 0.68
'@
    Set-Content -LiteralPath (Join-Path $config 'WiimoteNew.ini') -Value $remote -Encoding ascii
}
if($InspectCrash){
    $base=$base.Replace('AbortOnPanicAlert = True','AbortOnPanicAlert = False')
    Add-Content -LiteralPath (Join-Path $config 'Logger.ini') -Value @('COMMON = True','MASTER = True','Memmap = True','PPC = True','Video = True','DSP = True','Host = True') -Encoding ascii
}
if($TraceVI){
    $base=$base.Replace('CPUThread = False','CPUThread = True')
    $logger=Join-Path $config 'Logger.ini'
    $logContent=(Get-Content -LiteralPath $logger -Raw).Replace('Verbosity = 3','Verbosity = 5')
    Set-Content -LiteralPath $logger -Value ($logContent+ "`nVI = True`nVideo = True`nVideoInterface = True") -Encoding ascii
}
$base=[regex]::Replace($base,'(?ms)^\[DSP\].*?(?=^\[|\z)','')
$audio=@'
[DSP]
DumpAudio = True
DumpAudioSilent = True
Backend = No audio output
Volume = 0
Muted = True
'@
Set-Content -LiteralPath $ini -Value ($base.TrimEnd()+[Environment]::NewLine+$audio) -Encoding ascii
$gfx=Join-Path $config 'GFX.ini'
if ($DefaultCopies) {
    $prefs=Get-Content -LiteralPath $gfx | Where-Object {$_ -notmatch '^(ForceProgressive|XFBToTextureEnable|EFBToTextureEnable|DeferEFBCopies)'}
    Set-Content -LiteralPath $gfx -Value $prefs -Encoding ascii
}
if ($OnlyXFB) {
    $prefs=Get-Content -LiteralPath $gfx | Where-Object {$_ -notmatch '^(EFBToTextureEnable|DeferEFBCopies)'}
    Set-Content -LiteralPath $gfx -Value $prefs -Encoding ascii
    Add-Content -LiteralPath $gfx -Value @('SkipDuplicateXFBs = False','EarlyXFBOutput = False','ImmediateXFBEnable = False') -Encoding ascii
}
$sys=Join-Path $profile 'Wii/shared2/sys'
New-Item -Path $sys -ItemType Directory -Force | Out-Null
$bytes=[IO.File]::ReadAllBytes((Join-Path $engine 'User/Wii/shared2/sys/SYSCONF'))
$key=[Text.Encoding]::ASCII.GetString($bytes).IndexOf('IPL.AR')
if ($key -lt 0) {throw 'No config key'}
$bytes[$key+6]=0
[IO.File]::WriteAllBytes((Join-Path $sys 'SYSCONF'),$bytes)
$argList=@('-b','-e',('"'+$src+'"'),'-u',('"'+$profile+'"'),'-v','D3D')
$proc=Start-Process -FilePath $exe -ArgumentList $argList -WindowStyle Hidden -PassThru
try {
    $deadline=(Get-Date).AddSeconds($Seconds)
    $countLast=-1
    $lastChange=Get-Date
    do {
        Start-Sleep -Milliseconds 250
        if($IdleSeconds -gt 0 -and (Test-Path -LiteralPath (Join-Path $profile "Dump/Frames"))){
            $countNow=[IO.Directory]::GetFiles((Join-Path $profile "Dump/Frames"),"framedump_*.png").Length
            if($countNow -ne $countLast){ $countLast=$countNow; $lastChange=Get-Date }
            if($countNow -gt 0 -and ((Get-Date)-$lastChange).TotalSeconds -gt $IdleSeconds){break}
        }
        $proc.Refresh()
        if($MaxFrames -gt 0 -and (Test-Path -LiteralPath (Join-Path $profile "Dump/Frames/framedump_$MaxFrames.png"))){break}
    } while((Get-Date) -lt $deadline -and !$proc.HasExited)
} finally {
    $proc.Refresh()
    if (!$proc.HasExited) {
        $null=$proc.CloseMainWindow()
        if (!$proc.WaitForExit(1000)) {
            Stop-Process -Id $proc.Id
            $null=$proc.WaitForExit(5000)
        }
    }
}
$pngs=@(Get-ChildItem -LiteralPath (Join-Path $profile 'Dump/Frames') -Filter '*.png' -File)
if ($pngs.Count) {
    $lastFrame=$pngs | Sort-Object { [int]($_.BaseName -replace '^framedump_','') } | Select-Object -Last 1
    $bytes=[IO.File]::ReadAllBytes($lastFrame.FullName)
    if ($bytes.Length -lt 12 -or [Text.Encoding]::ASCII.GetString($bytes,$bytes.Length-8,4) -ne 'IEND') {
        Rename-Item -LiteralPath $lastFrame.FullName -NewName ($lastFrame.Name+'.partial')
        $pngs=@($pngs | Where-Object {$_.Name -ne $lastFrame.Name})
    }
}
$wavs=@(Get-ChildItem -LiteralPath (Join-Path $profile 'Dump/Audio') -Filter '*.wav' -File)
[pscustomobject]@{App=$src;Profile=$profile;Frames=$pngs.Count;AudioFiles=$wavs.Count} | Format-List
foreach($wav in $wavs) {
    if ($wav.BaseName -notlike '*_dspdump*') { continue }
    $wb=[IO.File]::ReadAllBytes($wav.FullName)
    if ($wb.Length -lt 48 -or [Text.Encoding]::ASCII.GetString($wb,36,4) -ne 'data') { continue }
    # Dolphin writes placeholder chunk lengths until graceful GUI shutdown.
    # Keep the original dump and export a copy with the recorded lengths.
    [BitConverter]::GetBytes([int]($wb.Length-8)).CopyTo($wb,4)
    [BitConverter]::GetBytes([int]($wb.Length-44)).CopyTo($wb,40)
    $hz=[BitConverter]::ToUInt32($wb,24)
    $samples=($wb.Length-44)/4
    $frame=0
    while($frame -lt $samples -and [BitConverter]::ToInt32($wb,44+$frame*4) -eq 0) { $frame++ }
    $tag=$wav.BaseName -replace '^.*_(dspdump|dtkdump)', '$1'
    if ($tag -like 'dspdump*') {
        [IO.File]::WriteAllBytes((Join-Path $profile ($tag+'.wav')),$wb)
        Write-Output ("{0}.wav   stereo PCM16, {1} Hz, {2} samples ({3:N3} s), starts at {4} samples ({5:N3} s)" -f $tag,$hz,$samples,($samples/$hz),$frame,($frame/$hz))
    }
}
Get-Content -LiteralPath (Join-Path $profile 'Logs/dolphin.log') -Tail 5 -ErrorAction SilentlyContinue

