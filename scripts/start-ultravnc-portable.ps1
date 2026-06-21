[CmdletBinding()]
param(
    [string]$PortableRoot
)

$ErrorActionPreference = 'Stop'

if (-not $PortableRoot) {
    $scriptPath = $MyInvocation.MyCommand.Path
    if (-not $scriptPath) {
        throw 'Could not determine the script path.'
    }
    $PortableRoot = Join-Path (Split-Path -Parent $scriptPath) '..\system\remote-desktop\ultravnc-portable'
    $PortableRoot = [IO.Path]::GetFullPath($PortableRoot)
}

$serverPath = Join-Path $PortableRoot 'winvnc.exe'
$configPath = Join-Path $PortableRoot 'ultravnc.ini'

if (-not (Test-Path -LiteralPath $serverPath)) {
    throw "UltraVNC server binary not found at $serverPath."
}

if (-not (Test-Path -LiteralPath $configPath)) {
    throw "UltraVNC config not found at $configPath."
}

if (-not ('DesktopLauncher' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

public static class DesktopLauncher {
    public const uint CREATE_BREAKAWAY_FROM_JOB = 0x01000000;

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct STARTUPINFO {
        public uint cb;
        public string lpReserved;
        public string lpDesktop;
        public string lpTitle;
        public uint dwX;
        public uint dwY;
        public uint dwXSize;
        public uint dwYSize;
        public uint dwXCountChars;
        public uint dwYCountChars;
        public uint dwFillAttribute;
        public uint dwFlags;
        public short wShowWindow;
        public short cbReserved2;
        public IntPtr lpReserved2;
        public IntPtr hStdInput;
        public IntPtr hStdOutput;
        public IntPtr hStdError;
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct PROCESS_INFORMATION {
        public IntPtr hProcess;
        public IntPtr hThread;
        public uint dwProcessId;
        public uint dwThreadId;
    }

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    public static extern bool CreateProcess(
        string lpApplicationName,
        string lpCommandLine,
        IntPtr lpProcessAttributes,
        IntPtr lpThreadAttributes,
        bool bInheritHandles,
        uint dwCreationFlags,
        IntPtr lpEnvironment,
        string lpCurrentDirectory,
        ref STARTUPINFO lpStartupInfo,
        out PROCESS_INFORMATION lpProcessInformation);

    [DllImport("kernel32.dll", SetLastError = true)]
    public static extern bool CloseHandle(IntPtr hObject);
}
'@
}

Get-Process -Name winvnc -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 1

$startupInfo = New-Object 'DesktopLauncher+STARTUPINFO'
$startupInfo.cb = [Runtime.InteropServices.Marshal]::SizeOf([type]'DesktopLauncher+STARTUPINFO')
$startupInfo.lpDesktop = 'WinSta0\Default'
$processInfo = New-Object 'DesktopLauncher+PROCESS_INFORMATION'
$commandLine = 'winvnc.exe -run -noregistry'

$created = [DesktopLauncher]::CreateProcess(
    $serverPath,
    $commandLine,
    [IntPtr]::Zero,
    [IntPtr]::Zero,
    $false,
    [DesktopLauncher]::CREATE_BREAKAWAY_FROM_JOB,
    [IntPtr]::Zero,
    $PortableRoot,
    [ref]$startupInfo,
    [ref]$processInfo
)

if (-not $created -and [Runtime.InteropServices.Marshal]::GetLastWin32Error() -eq 5) {
    $created = [DesktopLauncher]::CreateProcess(
        $serverPath,
        $commandLine,
        [IntPtr]::Zero,
        [IntPtr]::Zero,
        $false,
        0,
        [IntPtr]::Zero,
        $PortableRoot,
        [ref]$startupInfo,
        [ref]$processInfo
    )
}

if (-not $created) {
    $lastError = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
    throw "Could not launch UltraVNC on the interactive desktop. Win32 error: $lastError."
}

[DesktopLauncher]::CloseHandle($processInfo.hThread) | Out-Null
[DesktopLauncher]::CloseHandle($processInfo.hProcess) | Out-Null

Start-Sleep -Seconds 2

$ready = $false
for ($attempt = 1; $attempt -le 10; $attempt++) {
    $client = $null
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $client.Connect('127.0.0.1', 5900)
        $ready = $true
        break
    }
    catch {
        Start-Sleep -Seconds 1
    }
    finally {
        if ($client) {
            $client.Dispose()
        }
    }
}

if (-not $ready) {
    throw 'UltraVNC did not start listening on TCP 5900.'
}

Write-Host 'UltraVNC application-mode server is listening on TCP 5900.'
