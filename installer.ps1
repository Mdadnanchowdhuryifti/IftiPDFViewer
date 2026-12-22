# =============================================================================
# Ifti PDF Viewer v4.0 — Hands-Free Automatic Standard Windows Installer
# Double-click INSTALL_IFTI_PDF_VIEWER.bat — installs everything automatically
# with ZERO clicks or prompts required, then opens Ifti PDF Viewer!
# =============================================================================
$ErrorActionPreference = "Stop"

$AppName      = "Ifti PDF Viewer"
$AppVersion   = "4.0"
$Publisher    = "Ifti"
$SourceDir    = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallDir   = Join-Path $env:LOCALAPPDATA "IftiPDFViewer"
$VenvDir      = Join-Path $InstallDir "venv"
$LogFile      = Join-Path $InstallDir "install.log"
$IconPath     = Join-Path $InstallDir "app_icon.ico"
$PngPath      = Join-Path $InstallDir "app_icon.png"
$ExePath      = Join-Path $InstallDir "IftiPDFViewer.exe"
$UninstallBat = Join-Path $InstallDir "Uninstall.bat"

New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
"=== $AppName v$AppVersion Installer Log ($(Get-Date)) ===" | Out-File -FilePath $LogFile -Encoding UTF8

function Write-Log([string]$msg) {
    $ts = (Get-Date).ToString("HH:mm:ss")
    "[$ts] $msg" | Out-File -FilePath $LogFile -Append -Encoding UTF8
}

# -----------------------------------------------------------------------------
# Build Sleek Dark-Mode Automatic Installer GUI Window (No Clicks Required!)
# -----------------------------------------------------------------------------
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

[System.Windows.Forms.Application]::EnableVisualStyles()

$form = New-Object System.Windows.Forms.Form
$form.Text = "$AppName — Installing..."
$form.Size = New-Object System.Drawing.Size(520, 240)
$form.StartPosition = "CenterScreen"
$form.FormBorderStyle = "FixedDialog"
$form.MaximizeBox = $false
$form.MinimizeBox = $false
$form.ControlBox = $false
$form.BackColor = [System.Drawing.Color]::FromArgb(28, 28, 30)
$form.ForeColor = [System.Drawing.Color]::FromArgb(236, 236, 240)
$form.Font = New-Object System.Drawing.Font("Segoe UI", 9.5)

$srcIco = Join-Path $SourceDir "app_icon.ico"
if (Test-Path $srcIco) {
    try { $form.Icon = New-Object System.Drawing.Icon($srcIco) } catch {}
}

$picLogo = New-Object System.Windows.Forms.PictureBox
$picLogo.Location = New-Object System.Drawing.Point(24, 24)
$picLogo.Size = New-Object System.Drawing.Size(56, 56)
$picLogo.SizeMode = "StretchImage"
$srcPng = Join-Path $SourceDir "app_icon.png"
if (Test-Path $srcPng) {
    try { $picLogo.Image = [System.Drawing.Image]::FromFile($srcPng) } catch {}
}
$form.Controls.Add($picLogo)

$lblTitle = New-Object System.Windows.Forms.Label
$lblTitle.Text = "Installing $AppName"
$lblTitle.Location = New-Object System.Drawing.Point(94, 24)
$lblTitle.Size = New-Object System.Drawing.Size(390, 30)
$lblTitle.Font = New-Object System.Drawing.Font("Segoe UI", 15, [System.Drawing.FontStyle]::Bold)
$lblTitle.ForeColor = [System.Drawing.Color]::White
$form.Controls.Add($lblTitle)

$lblSub = New-Object System.Windows.Forms.Label
$lblSub.Text = "Automatic hands-free setup — please wait, no clicks needed."
$lblSub.Location = New-Object System.Drawing.Point(96, 56)
$lblSub.Size = New-Object System.Drawing.Size(390, 22)
$lblSub.ForeColor = [System.Drawing.Color]::FromArgb(170, 170, 180)
$form.Controls.Add($lblSub)

$lblStep = New-Object System.Windows.Forms.Label
$lblStep.Text = "Preparing installation..."
$lblStep.Location = New-Object System.Drawing.Point(24, 104)
$lblStep.Size = New-Object System.Drawing.Size(460, 22)
$lblStep.ForeColor = [System.Drawing.Color]::FromArgb(230, 230, 235)
$form.Controls.Add($lblStep)

$progress = New-Object System.Windows.Forms.ProgressBar
$progress.Location = New-Object System.Drawing.Point(24, 134)
$progress.Size = New-Object System.Drawing.Size(458, 22)
$progress.Minimum = 0
$progress.Maximum = 100
$progress.Value = 5
$progress.Style = "Continuous"
$form.Controls.Add($progress)

$lblDetail = New-Object System.Windows.Forms.Label
$lblDetail.Text = "Destination: $InstallDir"
$lblDetail.Location = New-Object System.Drawing.Point(24, 168)
$lblDetail.Size = New-Object System.Drawing.Size(460, 20)
$lblDetail.Font = New-Object System.Drawing.Font("Segoe UI", 8.5)
$lblDetail.ForeColor = [System.Drawing.Color]::FromArgb(140, 140, 150)
$form.Controls.Add($lblDetail)

$form.Show()
[System.Windows.Forms.Application]::DoEvents()

function Set-Progress([int]$pct, [string]$stepText, [string]$detailText = "") {
    if ($pct -lt 0) { $pct = 0 }
    if ($pct -gt 100) { $pct = 100 }
    $progress.Value = $pct
    $lblStep.Text = $stepText
    if ($detailText -ne "") { $lblDetail.Text = $detailText }
    Write-Log "$pct% — $stepText ($detailText)"
    [System.Windows.Forms.Application]::DoEvents()
}

function Run-HiddenProcess([string]$FilePath, [string]$Arguments, [string]$WorkDir = $InstallDir) {
    Write-Log "EXEC: `"$FilePath`" $Arguments"
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $FilePath
    $psi.Arguments = $Arguments
    $psi.WorkingDirectory = $WorkDir
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true

    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi
    [void]$proc.Start()

    $stdoutTask = $proc.StandardOutput.ReadToEndAsync()
    $stderrTask = $proc.StandardError.ReadToEndAsync()

    while (-not $proc.HasExited) {
        [System.Windows.Forms.Application]::DoEvents()
        Start-Sleep -Milliseconds 80
    }
    $proc.WaitForExit()
    $out = $stdoutTask.Result
    $err = $stderrTask.Result
    if ($out) { Write-Log "STDOUT: $($out.Substring(0, [Math]::Min(1200, $out.Length)))" }
    if ($err) { Write-Log "STDERR: $($err.Substring(0, [Math]::Min(1200, $err.Length)))" }
    return $proc.ExitCode
}

function Find-PythonExe {
    $candidates = @()

    foreach ($ver in @("Python312", "Python311", "Python313", "Python310", "Python39")) {
        $candidates += (Join-Path $env:LOCALAPPDATA "Programs\Python\$ver\python.exe")
        $candidates += "C:\Program Files\$ver\python.exe"
        $candidates += "C:\$ver\python.exe"
    }

    try {
        $cmd = Get-Command python -ErrorAction SilentlyContinue
        if ($cmd -and $cmd.Source -and ($cmd.Source -notlike "*WindowsApps*")) {
            $candidates += $cmd.Source
        }
    } catch {}

    foreach ($p in ($candidates | Select-Object -Unique)) {
        if ($p -and (Test-Path $p)) {
            try {
                $verOut = & $p -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
                if ($verOut -match "^3\.(9|10|11|12|13)$") {
                    Write-Log "Found compatible Python $verOut at $p"
                    return $p
                }
            } catch {}
        }
    }
    return $null
}

function Refresh-ExplorerIcons {
    try {
        $code = @"
using System;
using System.Runtime.InteropServices;
public class ShellIconRefresher {
    [DllImport("shell32.dll", CharSet = CharSet.Auto, SetLastError = true)]
    public static extern void SHChangeNotify(uint wEventId, uint uFlags, IntPtr dwItem1, IntPtr dwItem2);
}
"@
        Add-Type -TypeDefinition $code -ErrorAction SilentlyContinue
        [ShellIconRefresher]::SHChangeNotify(0x08000000, 0x0000, [IntPtr]::Zero, [IntPtr]::Zero)
        Write-Log "Refreshed Windows Shell icon cache."
    } catch {
        Write-Log "Shell icon refresh note: $_"
    }
}

try {
    # -------------------------------------------------------------------------
    # STEP 1: Copy Application Files to %LOCALAPPDATA%\IftiPDFViewer
    # -------------------------------------------------------------------------
    Set-Progress 10 "Step 1/6: Copying application files..." "Installing to $InstallDir"

    Get-Process -Name "IftiPDFViewer" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Milliseconds 300

    foreach ($f in @("ifti_pdf_viewer.py", "app_icon.ico", "app_icon.png", "requirements.txt", "Uninstall.bat", "Uninstall_IftiPDFViewer.ps1", "README.txt")) {
        $src = Join-Path $SourceDir $f
        if (Test-Path $src) {
            Copy-Item -Path $src -Destination (Join-Path $InstallDir $f) -Force
        }
    }

    # -------------------------------------------------------------------------
    # STEP 2: Locate or Automatically Install Python (Zero Clicks!)
    # -------------------------------------------------------------------------
    Set-Progress 20 "Step 2/6: Checking Python runtime..." "Looking for Python 3.9 - 3.13..."
    $PythonExe = Find-PythonExe

    if (-not $PythonExe) {
        Set-Progress 26 "Step 2/6: Downloading Python 3.12 automatically..." "Installing Python silently in the background (1-2 mins)..."
        $pySetup = Join-Path $env:TEMP "python-3.12.8-amd64.exe"
        $pyUrl = "https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe"

        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $wc = New-Object System.Net.WebClient
        $dlTask = $wc.DownloadFileTaskAsync($pyUrl, $pySetup)
        while (-not $dlTask.IsCompleted) {
            [System.Windows.Forms.Application]::DoEvents()
            Start-Sleep -Milliseconds 100
        }
        if ($dlTask.IsFaulted) {
            throw "Could not download Python automatically. Please check your internet connection."
        }

        Set-Progress 34 "Step 2/6: Installing Python 3.12 silently..." "No clicks required — configuring Python..."
        $code = Run-HiddenProcess $pySetup "/quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 Include_test=0 Shortcuts=0" $env:TEMP
        Remove-Item $pySetup -Force -ErrorAction SilentlyContinue
        if ($code -ne 0) {
            throw "Silent Python installation returned exit code $code."
        }
        $PythonExe = Find-PythonExe
        if (-not $PythonExe) {
            throw "Python installed, but python.exe could not be located."
        }
    }

    # -------------------------------------------------------------------------
    # STEP 3: Create Isolated Virtual Environment & Install Dependencies
    # -------------------------------------------------------------------------
    Set-Progress 45 "Step 3/6: Preparing local runtime environment..." "Creating isolated app environment..."
    $VenvPython = Join-Path $VenvDir "Scripts\python.exe"
    $VenvPythonW = Join-Path $VenvDir "Scripts\pythonw.exe"

    if (-not (Test-Path $VenvPython)) {
        $code = Run-HiddenProcess $PythonExe "-m venv `"$VenvDir`"" $InstallDir
        if ($code -ne 0) { throw "Failed to create virtual environment (code $code)." }
    }

    Set-Progress 55 "Step 3/6: Installing PDF rendering & UI engine..." "Installing PyQt6, PyMuPDF, and PyInstaller silently..."
    [void](Run-HiddenProcess $VenvPython "-m pip install --upgrade pip --quiet --disable-pip-version-check" $InstallDir)
    $code = Run-HiddenProcess $VenvPython "-m pip install --quiet --disable-pip-version-check PyQt6 pymupdf pyinstaller" $InstallDir
    if ($code -ne 0) {
        throw "Failed to install required packages (PyQt6/PyMuPDF). Check your internet connection."
    }

    # -------------------------------------------------------------------------
    # STEP 4: Compile Standalone IftiPDFViewer.exe with Red PDF Swoosh Icon
    # -------------------------------------------------------------------------
    Set-Progress 74 "Step 4/6: Building IftiPDFViewer.exe with custom icon..." "Packaging standalone desktop executable..."
    $PyInstaller = Join-Path $VenvDir "Scripts\pyinstaller.exe"
    $LaunchTarget = $ExePath
    $LaunchArgs = ""

    $buildArgs = "--noconfirm --onefile --windowed --name `"IftiPDFViewer`" --distpath `"$InstallDir`" --workpath `"$InstallDir\build_tmp`" --specpath `"$InstallDir\build_tmp`" --icon=`"$IconPath`" --add-data `"$IconPath;.`" --add-data `"$PngPath;.`" `"$InstallDir\ifti_pdf_viewer.py`""
    $bCode = Run-HiddenProcess $PyInstaller $buildArgs $InstallDir

    Remove-Item (Join-Path $InstallDir "build_tmp") -Recurse -Force -ErrorAction SilentlyContinue

    if (($bCode -ne 0) -or (-not (Test-Path $ExePath))) {
        Write-Log "PyInstaller build fallback activated (exit code $bCode). Using silent pythonw launcher."
        $LaunchTarget = $VenvPythonW
        $LaunchArgs = "`"$InstallDir\ifti_pdf_viewer.py`""
    }

    # -------------------------------------------------------------------------
    # STEP 5: Register Standard Windows App, File Associations & Red PDF Icon
    # -------------------------------------------------------------------------
    Set-Progress 88 "Step 5/6: Registering Ifti PDF Viewer in Windows..." "Setting up Installed Apps entry & .pdf icon association..."

    if ($LaunchTarget -eq $ExePath) {
        $OpenCommand = "`"$ExePath`" `"%1`""
    } else {
        $OpenCommand = "`"$VenvPythonW`" `"$InstallDir\ifti_pdf_viewer.py`" `"%1`""
    }

    $UninstallKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\IftiPDFViewer"
    New-Item -Path $UninstallKey -Force | Out-Null
    Set-ItemProperty -Path $UninstallKey -Name "DisplayName"      -Value $AppName
    Set-ItemProperty -Path $UninstallKey -Name "DisplayVersion"   -Value $AppVersion
    Set-ItemProperty -Path $UninstallKey -Name "Publisher"        -Value $Publisher
    Set-ItemProperty -Path $UninstallKey -Name "DisplayIcon"      -Value "$IconPath,0"
    Set-ItemProperty -Path $UninstallKey -Name "InstallLocation"  -Value $InstallDir
    Set-ItemProperty -Path $UninstallKey -Name "UninstallString"  -Value "`"$UninstallBat`""
    Set-ItemProperty -Path $UninstallKey -Name "NoModify"         -Value 1 -Type DWord
    Set-ItemProperty -Path $UninstallKey -Name "NoRepair"         -Value 1 -Type DWord

    if (Test-Path $ExePath) {
        $AppPathKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\App Paths\IftiPDFViewer.exe"
        New-Item -Path $AppPathKey -Force | Out-Null
        Set-ItemProperty -Path $AppPathKey -Name "(Default)" -Value $ExePath
        Set-ItemProperty -Path $AppPathKey -Name "Path"      -Value $InstallDir
    }

    $ProgIdKey = "HKCU:\Software\Classes\IftiPDFViewer.PDF"
    New-Item -Path "$ProgIdKey\DefaultIcon" -Force | Out-Null
    New-Item -Path "$ProgIdKey\shell\open\command" -Force | Out-Null
    Set-ItemProperty -Path $ProgIdKey -Name "(Default)" -Value "Ifti PDF Document"
    Set-ItemProperty -Path $ProgIdKey -Name "FriendlyTypeName" -Value "Ifti PDF Document"
    Set-ItemProperty -Path "$ProgIdKey\DefaultIcon" -Name "(Default)" -Value "$IconPath,0"
    Set-ItemProperty -Path "$ProgIdKey\shell\open\command" -Name "(Default)" -Value $OpenCommand

    $PdfOpenWith = "HKCU:\Software\Classes\.pdf\OpenWithProgids"
    New-Item -Path $PdfOpenWith -Force | Out-Null
    New-ItemProperty -Path $PdfOpenWith -Name "IftiPDFViewer.PDF" -Value ([byte[]]@()) -PropertyType Binary -Force | Out-Null

    $AppClassKey = "HKCU:\Software\Classes\Applications\IftiPDFViewer.exe"
    New-Item -Path "$AppClassKey\DefaultIcon" -Force | Out-Null
    New-Item -Path "$AppClassKey\SupportedTypes" -Force | Out-Null
    New-Item -Path "$AppClassKey\shell\open\command" -Force | Out-Null
    Set-ItemProperty -Path $AppClassKey -Name "FriendlyAppName" -Value $AppName
    Set-ItemProperty -Path "$AppClassKey\DefaultIcon" -Name "(Default)" -Value "$IconPath,0"
    Set-ItemProperty -Path "$AppClassKey\SupportedTypes" -Name ".pdf" -Value ""
    Set-ItemProperty -Path "$AppClassKey\shell\open\command" -Name "(Default)" -Value $OpenCommand

    $CapKey = "HKCU:\Software\IftiPDFViewer\Capabilities"
    New-Item -Path "$CapKey\FileAssociations" -Force | Out-Null
    Set-ItemProperty -Path $CapKey -Name "ApplicationName" -Value $AppName
    Set-ItemProperty -Path $CapKey -Name "ApplicationDescription" -Value "Offline Adobe-style desktop PDF reader, annotator and editor."
    Set-ItemProperty -Path "$CapKey\FileAssociations" -Name ".pdf" -Value "IftiPDFViewer.PDF"

    $RegAppsKey = "HKCU:\Software\RegisteredApplications"
    New-Item -Path $RegAppsKey -Force | Out-Null
    Set-ItemProperty -Path $RegAppsKey -Name "IftiPDFViewer" -Value "Software\IftiPDFViewer\Capabilities"

    Refresh-ExplorerIcons

    # -------------------------------------------------------------------------
    # STEP 6: Create Desktop & Start Menu Shortcuts Automatically
    # -------------------------------------------------------------------------
    Set-Progress 96 "Step 6/6: Creating Desktop & Start Menu shortcuts..." "Finishing standard installation..."

    $ws = New-Object -ComObject WScript.Shell

    $DesktopLnk = Join-Path ([Environment]::GetFolderPath("Desktop")) "$AppName.lnk"
    $sc1 = $ws.CreateShortcut($DesktopLnk)
    $sc1.TargetPath = $LaunchTarget
    if ($LaunchArgs -ne "") { $sc1.Arguments = $LaunchArgs }
    $sc1.WorkingDirectory = $InstallDir
    $sc1.IconLocation = "$IconPath,0"
    $sc1.Description = "$AppName — Offline Desktop PDF Viewer & Editor"
    $sc1.Save()

    $StartMenuDir = Join-Path ([Environment]::GetFolderPath("Programs")) $AppName
    New-Item -ItemType Directory -Force -Path $StartMenuDir | Out-Null

    $StartLnk = Join-Path $StartMenuDir "$AppName.lnk"
    $sc2 = $ws.CreateShortcut($StartLnk)
    $sc2.TargetPath = $LaunchTarget
    if ($LaunchArgs -ne "") { $sc2.Arguments = $LaunchArgs }
    $sc2.WorkingDirectory = $InstallDir
    $sc2.IconLocation = "$IconPath,0"
    $sc2.Description = "$AppName — Offline Desktop PDF Viewer & Editor"
    $sc2.Save()

    $UninstLnk = Join-Path $StartMenuDir "Uninstall $AppName.lnk"
    $sc3 = $ws.CreateShortcut($UninstLnk)
    $sc3.TargetPath = $UninstallBat
    $sc3.WorkingDirectory = $InstallDir
    $sc3.IconLocation = "$IconPath,0"
    $sc3.Description = "Uninstall $AppName"
    $sc3.Save()

    Set-Progress 100 "Installation Complete! Launching $AppName..." "Installed to $InstallDir"
    Start-Sleep -Milliseconds 900

    if ($LaunchArgs -ne "") {
        Start-Process -FilePath $LaunchTarget -ArgumentList $LaunchArgs -WorkingDirectory $InstallDir
    } else {
        Start-Process -FilePath $LaunchTarget -WorkingDirectory $InstallDir
    }

    $form.Close()
    $form.Dispose()
    exit 0
}
catch {
    Write-Log "ERROR: $_"
    $form.Close()
    $form.Dispose()
    [System.Windows.Forms.MessageBox]::Show(
        "Ifti PDF Viewer installation could not complete:`n`n$_`n`nLog file saved at:`n$LogFile",
        "Ifti PDF Viewer — Installation Error",
        [System.Windows.Forms.MessageBoxButtons]::OK,
        [System.Windows.Forms.MessageBoxIcon]::Error
    ) | Out-Null
    exit 1
}
