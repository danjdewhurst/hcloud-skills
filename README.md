# <img src="assets/hcloud.svg" alt="hcloud agent skills" width="100%">

**Seven agent skills for Hetzner Cloud.** Give your coding agent the commands, flags and examples it needs to work with the [`hcloud` CLI](https://github.com/hetznercloud/cli). The repository includes 284 manual pages for `hcloud` v1.72.1.

[Quick start](#quick-start) · [Install for Codex](#install-for-codex) · [Example prompts](#example-prompts) · [Skills](#skills) · [Workflows](#workflows) · [CLI manual](docs/reference/manual/hcloud.md)

## Quick start

**1. Open the skills in your agent’s workspace.**

```sh
git clone https://github.com/danjdewhurst/hcloud-skills.git
cd hcloud-skills
```

For Codex, [link the skills](#install-for-codex) after cloning. For other agents with skill discovery, follow their setup instructions for [`skills/`](skills/). You can also ask any agent with file access to read a specific `SKILL.md`. Keep [`docs/`](docs/) alongside [`skills/`](skills/) so the reference links work.

**2. Try a lookup without cloud credentials.**

> Read `skills/hcloud-servers/SKILL.md` and `docs/reference/manual/hcloud_server_create.md`. Draft a command to create an Ubuntu server in Nuremberg. Explain each flag and leave the command unexecuted.

**3. Connect to a project when you’re ready.**

[Set up the CLI](docs/tutorials/setup-hcloud-cli.md), then check the active context in the same terminal your agent uses.

```sh
hcloud context active
```

If you set `HCLOUD_TOKEN`, it [takes precedence](docs/reference/configuration.md) over the saved context. Verify which project issued the token before making changes.

## Install for Codex

On macOS or Linux, [clone the repository](#quick-start) and run this from its root. This installs all seven skills for your user across projects.

```sh
mkdir -p "$HOME/.agents/skills"
target="$HOME/.agents/skills/hcloud"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then
  ln -s "$PWD/skills" "$target"
else
  echo "Already exists: $target"
fi
```

Keep the checkout in place. The link lets [Codex](https://developers.openai.com/codex/skills/) read the skills and their bundled documentation. Run `git pull --ff-only` in the checkout to update them.

Start a new Codex CLI session and type `$hcloud` to see the available skills. Select the server skill and ask it to list the flags for creating a server without running any commands.

## Example prompts

**Trace a failed health check**

> Compare the load balancer’s health check port with the firewall rules on servers labelled `role=web`. Show me any mismatch. Leave the rules unchanged.

**Plan a DNS cutover**

> List the A and AAAA records for `app.example.com` and their TTLs. Draft the commands to point them at `web-02` and the commands to roll back. Don’t run them.

**Review storage before cleanup**

> Which volumes are detached? Group them by location and show the ID, size and labels for each. Flag anything labelled `env=prod` for separate review.

## Skills

| Skill | Coverage |
| --- | --- |
| [Setup](skills/hcloud-setup/SKILL.md) | Installation, contexts, tokens, shell completion and output formats |
| [Servers](skills/hcloud-servers/SKILL.md) | Server lifecycle, images, backups, rescue mode and placement groups |
| [Networking](skills/hcloud-networking/SKILL.md) | Private networks, routes, firewalls, IPs and load balancers |
| [Storage](skills/hcloud-storage/SKILL.md) | Volumes, Storage Boxes, subaccounts and snapshots |
| [DNS](skills/hcloud-dns/SKILL.md) | Zones, record sets, TTLs and zone file imports and exports |
| [Security](skills/hcloud-security/SKILL.md) | SSH keys, TLS certificates, resource protection and reverse DNS |
| [Reference](skills/hcloud-reference/SKILL.md) | Index to 284 bundled [CLI manual pages](docs/reference/manual/) for local lookups |

## Workflows

Ask your agent to read a workflow file and follow its steps. Review the project and resource IDs before approving changes.

- [Project inventory](commands/hcloud-status.md) lists resources and flags unused IPs, detached volumes and protected resources.
- [Server deployment](commands/hcloud-deploy.md) shows the configuration and costs, then asks for approval before creating a billable server.
- [Resource cleanup](commands/hcloud-cleanup.md) skips protected resources and requests approval for specific IDs before deletion.

<details>
<summary><strong>Optional Claude Code plugin</strong> · Installation, slash commands and approval hook</summary>

On Claude Code 2.1.275 or later, run this in Claude Code.

```text
/plugin install hcloud --marketplace danjdewhurst/hcloud-skills
```

On earlier versions, run these commands in your terminal.

```sh
claude plugin marketplace add danjdewhurst/hcloud-skills
claude plugin install hcloud@hcloud-skills
```

Start a new session to use the plugin commands.

- `/hcloud:hcloud-status` for project inventory
- `/hcloud:hcloud-deploy` for server deployment
- `/hcloud:hcloud-cleanup` for resource cleanup

Make sure Bash and [`jq`](https://jqlang.org/download/) are on Claude Code’s `PATH`. The [approval hook](hooks/scripts/hcloud-safety.sh) requests confirmation for recognised destructive Bash commands, including server deletion, rebuilds and DNS replacement. Missing `jq` or invalid input triggers a manual review request.

The hook checks literal command text. Aliases, scripts, complex quoting and generated commands can cause missed or extra prompts. Keep permission rules and cloud resource protection enabled.

</details>

## Contributing

Edit a [skill](skills/) or [workflow](commands/) in Markdown. No build step is required. Include a sample prompt and the expected result in your pull request.

Run the offline checks with Python 3, Bash, jq and ShellCheck installed.

```bash
shellcheck hooks/scripts/*.sh
python3 -B -m unittest discover -s tests
```

CI checks the manual against a checksum-pinned hcloud v1.72.1 binary. To repeat this locally, install that version and run `CHECK_HCLOUD_HELP=1 python3 -B -m unittest discover -s tests` to compare commands, flags and output columns with local CLI help. The tests use dummy inputs and make no cloud requests.

---

[MIT](LICENSE) © [Daniel Dewhurst](https://github.com/danjdewhurst) · The [bundled documentation](docs/) comes from [Hetzner Cloud’s CLI](https://github.com/hetznercloud/cli) under its [MIT licence](docs/LICENSE).
