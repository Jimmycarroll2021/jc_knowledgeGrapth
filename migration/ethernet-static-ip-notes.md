# Direct Ethernet Static IP Notes

This source machine currently has:

```text
Interface: Ethernet 3
IP:        192.168.100.2
Speed:     1 Gbps
```

If the GPU machine does not get an IP on the direct cable, set it manually.

Run PowerShell as Administrator on the GPU machine:

```powershell
Get-NetAdapter
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.100.3 -PrefixLength 24
```

If the interface already has a wrong static IP, remove or replace it:

```powershell
Get-NetIPAddress -InterfaceAlias "Ethernet" -AddressFamily IPv4
Remove-NetIPAddress -InterfaceAlias "Ethernet" -AddressFamily IPv4 -Confirm:$false
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.100.3 -PrefixLength 24
```

Test from GPU machine:

```powershell
ping 192.168.100.2
Test-NetConnection 192.168.100.2 -Port 445
```

Then pull:

```powershell
\\192.168.100.2\KnowledgeGraphMig
```

or:

```powershell
.\migration\ethernet-target-pull.ps1 -SourceIp 192.168.100.2 -DestinationRoot C:\KnowledgeGraph
```
