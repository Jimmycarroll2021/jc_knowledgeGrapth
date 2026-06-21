# Remote Desktop Portal

This stack turns the local Windows desktop into a browser-accessible session by combining:

- UltraVNC in application mode on the host, sharing the live console desktop
- Apache Guacamole in Docker
- Caddy in Docker, terminating local HTTPS on `https://localhost:8080`
- Cloudflare Tunnel in front of Guacamole for Internet access
- Cloudflare Access as the identity gate for the public hostname

## Files

- `system/remote-desktop/docker-compose.yml`
- `system/remote-desktop/guacamole/guacamole.properties`
- `system/remote-desktop/ultravnc-portable/`
- `scripts/install-remote-desktop.ps1`
- `scripts/start-ultravnc-portable.ps1`
- `scripts/install-cloudflare-tunnel.ps1`

## Local install

Run the host-side installer from an elevated PowerShell session:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-remote-desktop.ps1
```

The installer will:

- keep the machine awake on AC power
- generate a Guacamole portal username/password
- start the local Docker-based Guacamole gateway
- start the local UltraVNC server that shares the already-logged-in desktop

Credentials are written to `system/remote-desktop/secrets/portal-credentials.txt`.

Use that portal login to enter Guacamole. The desktop should open directly and mirror the current console session; there is no second Windows password prompt.

## Cloudflare publication

Once the local portal is healthy, bind it to Cloudflare:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-cloudflare-tunnel.ps1 -Hostname desktop.example.com -RunLogin
```

That script creates a named tunnel, routes the DNS record, writes the service config under `C:\ProgramData\cloudflared`, and installs `cloudflared` as a Windows service.

If your domain is not using Cloudflare nameservers, use partial-zone mode instead:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-cloudflare-tunnel.ps1 -Hostname desktop.example.com -RunLogin -PartialZone
```

In partial-zone mode the script prints the CNAME target you must add at your current DNS provider.

Cloudflare Access policy creation still needs to be completed in the Cloudflare dashboard unless you already manage Access applications through API or Terraform. Create a self-hosted application for the same hostname and require your identity provider plus MFA.

## Validation

- Local portal: `https://localhost:8080/`
- Console-sharing backend: `scripts/start-ultravnc-portable.ps1`
- Tunnel service: `cloudflared`

Recommended external checks after publication:

- confirm the hostname requires Cloudflare Access login
- confirm Guacamole loads only after Access authentication
- confirm the live Windows desktop is visible while the local session remains logged in
