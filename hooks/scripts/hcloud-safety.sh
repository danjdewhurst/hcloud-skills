#!/bin/bash
# PreToolUse receives JSON on stdin. Never evaluate or echo the proposed command.
ask() {
  # The reason is a fixed string supplied by this script, never tool input.
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"%s"}}\n' "$1"
  exit 0
}

if ! command -v jq >/dev/null; then
  ask 'The hcloud safety check requires jq. Review this Bash command manually.'
fi

if ! command_text=$(jq -ers '
  select(length == 1) | .[0].tool_input.command |
  select(type == "string" and length > 0 and (index("\u0000") == null))
' 2>/dev/null); then
  ask 'The hcloud safety check could not read this Bash command. Review it manually.'
fi

# Join shell line continuations, including ones inside the executable or verb.
command_text=${command_text//$'\\\n'/}
[[ $command_text == *hcloud* ]] || exit 0

# Only exempt a single, simple protection command. A second command must
# still be checked, even when it follows an enable-protection operation.
protect='^[[:blank:]]*hcloud[[:blank:]]+[a-z-]+[[:blank:]]+enable-protection[[:blank:]]+[a-zA-Z0-9._-]+([[:blank:]]+(delete|rebuild))+[[:blank:]]*$'
[[ $command_text =~ $protect ]] && exit 0

# Match complete operation names across lines. Prefer an extra prompt when
# shell syntax makes the role of a word ambiguous.
action='delete|delete-rule|delete-service|disable-[a-z-]+|poweroff|reboot|shutdown|reset|reset-password|rebuild|remove-[a-z-]+|replace-rules|rollback-snapshot|import-zonefile|set-records|detach|detach-from-network|detach-iso|unassign'
pattern="hcloud.*[^[:alnum:]_-]($action)([^[:alnum:]_-]|$)"
if [[ $command_text =~ $pattern ]]; then
  ask 'This hcloud command may destroy data, interrupt service or change access. Verify the project and resources before approving.'
fi
exit 0
