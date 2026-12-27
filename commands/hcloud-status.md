---
name: hcloud-status
description: Show overview of all Hetzner Cloud resources in the current context
---

Show a comprehensive overview of the current Hetzner Cloud infrastructure.

## Steps

1. Show the active context:
   ```
   hcloud context active
   ```

   Check whether `HCLOUD_TOKEN` is set without displaying it. If set, resolve the override with the user before attributing any results to a project. Confirm the intended project and stop if the scope remains unclear.

2. Run each query with `--context <confirmed-context> -o json`:
   - `hcloud server list`
   - `hcloud image list --type snapshot`
   - `hcloud image list --type backup`
   - `hcloud iso list --type private`
   - `hcloud network list`
   - `hcloud firewall list`
   - `hcloud volume list`
   - `hcloud floating-ip list`
   - `hcloud primary-ip list`
   - `hcloud load-balancer list`
   - `hcloud ssh-key list`
   - `hcloud certificate list`
   - `hcloud placement-group list`
   - `hcloud zone list`
   - `hcloud storage-box list`

3. Present a concise summary highlighting:
   - Total resource counts per type (skip types with zero resources)
   - Servers that are powered off or in error state
   - Unattached volumes
   - Unassigned floating IPs or primary IPs
   - Any resources with protection enabled
   - Any notable states or warnings

Skip only successful queries that returned an empty list. Report failed or incomplete queries separately with the affected resource type and a redacted reason. Mark the summary as partial if any query failed or returned invalid output. Never count unknown results as zero.
