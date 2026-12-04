# Staff website deployment - 2026-11-25

Status: staff hosting requested; infrastructure choice proposed; not deployed.

## Confirmed direction and current evidence

- The user wants an always-on website for staff, rather than an app that depends
  on an interactive RDP session.
- The destination is Windows Server 2025 Standard in a VM. The user reports WSL
  is not installed. The user now permits a planned Windows reboot, superseding
  the earlier request to defer it. Finish SQL Setup before any planned restart.
- The hypervisor, nested-virtualization availability, server resources, staff
  URL, access method and effective RDP copy have not been verified.
- The separately guided SQLEXPRESS upgrade has not yet been verified from a
  post-upgrade query or Setup completion report.

## What the inspected source needs

The Python app and OR-Tools run on Windows. Docker is currently used for OSRM,
not the Python web app. Partitioning does not require OSRM; road routing does.
`routing_app/osrm.py` expects OSRM at `http://127.0.0.1:5001` and uses a SQLite
cache. The project does not currently require Microsoft SQL Server.

`partition_app/server.py` binds to `127.0.0.1:8765`, checks localhost Host and
Origin values, and has no staff authentication. It uses one active calculation
and shared current results/settings, rather than independent staff workspaces.
The existing launcher is an interactive local launcher, not an installed,
automatically recovered service. Installing Docker alone does not publish it.

## Infrastructure options

Recommended for the requested staff website: provision a separate Ubuntu LTS VM
on the existing hypervisor and install Docker Engine there for OSRM. This is a
sibling of the Windows VM, not a VM inside Windows, and avoids nested
virtualization. The Python app can stay on Windows behind an authenticated
HTTPS reverse proxy. Moving OSRM away from Windows requires making its endpoint
configurable and restricting access to the app host; it is currently hardcoded
to localhost. This is a recommendation, not an approved infrastructure change.

Alternative when only the existing Windows VM is available: have the VM host
administrator verify and expose nested virtualization, then install WSL2 Ubuntu
and Docker Engine inside Ubuntu. Windows guest administrator membership does
not establish control over the hypervisor. Server 2025 supports WSL installation,
with a restart. WSL/Docker/app boot and recovery must work without an RDP login
before calling this an always-on deployment.

Docker Desktop is not supported on Windows Server. A native Windows-container
runtime is not a substitute for the existing Linux OSRM container. Do not choose
an OSRM image version or preprocessing command until the existing Manitoba graph
and its compatible image/version are identified.

## Next checks on the RDP server

Reconnect SSMS to `CWS-YYC-WEB01\SQLEXPRESS` and run:

```sql
SELECT SERVERPROPERTY('ServerName') AS ServerName,
       SERVERPROPERTY('ProductVersion') AS ProductVersion,
       SERVERPROPERTY('Edition') AS Edition,
       @@VERSION AS VersionDetails;
```

SQL Server 2025 reports major version 17; 14 is SQL Server 2017. Confirm Setup
reports success and complete any required restart as well. Updating SSMS or
seeing a running service does not establish the upgraded engine version.

Identify the guest hardware model in RDP PowerShell:

```powershell
Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer, Model
```

This can help identify the virtualization platform; it does not prove nested
virtualization is enabled. Obtain the actual hypervisor/VM configuration before
choosing the WSL2 installation path.

## Deployment work still pending

- Choose the Linux host/VM or confirm nested virtualization for WSL2.
- Inventory server CPU/RAM/disk and identify the existing compatible OSRM image,
  graph files and 800-location table setting. Preserve the graph and caches.
- Transfer code plus required ignored private geography, inputs and saved
  outputs. Git alone omits these. Recreate the Python environment from pinned
  requirements rather than copying a workstation virtual environment.
- Configure the OSRM endpoint for the chosen host; keep the road service private.
- Install the Python process and OSRM as persistent services with recovery,
  resource limits and logs. Start one app process with the current shared state.
- Add the staff URL, HTTPS and authentication/restricted access. Update the
  localhost-only request policy deliberately for the chosen reverse proxy.
- Confirm whether a shared workspace and one active calculation meet staff needs.
- Configure backups of private inputs, settings, caches and accepted outputs.
- Verify staff access, uploads, saved-result restore and a bounded OSRM request.
  Check logout/disconnect recovery and an agreed reboot. Do not start a fresh
  fleet solve or replace accepted results as an installation smoke check.

## References

- [Docker Desktop Windows support](https://docs.docker.com/desktop/setup/install/windows-install/)
- [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [WSL on Windows Server](https://learn.microsoft.com/en-us/windows/wsl/install-on-server)
- [Nested virtualization and WSL2](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/nested-virtualization)

## VMware clarification - 2026-11-25

The user identifies the platform as "VMware 7.1". This is a user report, not a
verified vSphere/ESXi/Workstation product/build. Host-console access, the actual
VM CPU configuration and nested-virtualization support remain unknown. For a
vSphere/ESXi setup, the host administrator must verify the CPU option "Expose
hardware assisted virtualization to the guest OS" before the WSL2 path is
chosen; changing that option requires a guest shutdown/power-on window. Do not
infer the setting from guest Windows administrator rights. The proposed sibling
Linux VM remains an alternative avoiding nesting. No VM settings were changed.

The new SQL verification result identifies `CGYSQL01\TRUX`, SQL Server 2019
Standard on Windows Server 2016, rather than the original WEB01 SQLEXPRESS
target. It does not establish the target's upgraded version. The user reports
no reboot and no reboot prompt. The route planner's SQL dependency remains
unchanged: none in the inspected app.

Reference: [VMware guest virtualization setting](https://knowledge.broadcom.com/external/article/423240/an-event-occurs-on-the-windows-guest-os.html).

## SQL engine verification corrected - 2026-11-25

The user's follow-up query now identifies the intended
`CWS-YYC-WEB01\SQLEXPRESS`, SQL Server 2025 Express `17.0.1000.7` RTM on
Windows Server 2025. This supersedes the earlier pending engine-version
verification: the upgraded engine is installed and running. The user reports
no Windows reboot or reboot prompt; Setup completion/restart-note review and
current SQL servicing remain separate. This does not change the route planner's
current dependencies or verify WSL2, nested virtualization or Docker startup.
