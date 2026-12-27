---
name: hcloud-deploy
description: Guided interactive server deployment on Hetzner Cloud
---

Guide the user through deploying a new server on Hetzner Cloud.

## Plan

1. Run `hcloud context active`. Confirm the intended project. Check whether `HCLOUD_TOKEN` is set without printing it. Resolve missing or ambiguous scope before continuing. Pass `--context` with the confirmed context to subsequent resource commands.
2. Ask for the server name, purpose, OS, size and performance needs. Check `hcloud server list` for a name conflict.
3. Use `hcloud server-type list`, `hcloud location list` and `hcloud image list --type system` (or `--type app`) to recommend compatible options. Confirm the type, location and image.
4. Run `hcloud ssh-key list` and confirm the key with the user. If needed, obtain approval before uploading a public key with `hcloud ssh-key create --name <name> --public-key-from-file <public-key-file>`. Never request a private key.
5. Confirm public IPs, private networks and firewalls. Use `hcloud network list` and `hcloud firewall list` to verify chosen resources.

## Confirm and deploy

1. Show the project, server name, type, location, image, SSH key, networking and selected extras. Use `hcloud server-type describe <type> -o json` for location-specific pricing if available. Show hourly and monthly costs with currency, including known extra charges such as IPv4 and backups. Flag any unavailable prices and ask the user to verify them before proceeding.
2. Present the exact command. Include `hcloud server create --name <name> --type <type> --image <image> --location <location> --ssh-key <key>`, the confirmed context and all selected options. Quote arguments safely.
3. Wait for explicit approval of this billable deployment. Recheck scope before running the approved command once. If anything changes, request fresh approval. If creation fails or times out, check for an existing server before considering a retry.
4. Verify with `hcloud server describe <id>`. Report the server ID, assigned IPs and SSH connection instructions. Offer backups, protection, labels or an SSH session as separate follow-up actions. Confirm additional charges before enabling paid features.
