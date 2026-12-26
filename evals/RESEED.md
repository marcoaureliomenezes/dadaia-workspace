# Re-seed the Claude Code OAuth token

Audience: the operator. Every step that touches the token is yours, from a real terminal. Agents never create, copy, print or persist it.

## When it is due

The `eval` leg went red at the secret preflight, or printed an authentication error. The leg logs in with the long-lived token in the GitHub Environment secret `CLAUDE_CODE_OAUTH_TOKEN` (Environment `evals`).

## Steps

1. Create the token in your own terminal: `claude setup-token` (it needs a Claude subscription). It prints the token once; keep it in the terminal, never in a file.
2. Set the secret. `gh secret set` reads the value at its prompt, so the value never shows on a command line:

   `gh secret set CLAUDE_CODE_OAUTH_TOKEN --env evals -R marcoaureliomenezes/dadaia-workspace`

3. Verify (names and dates only): `gh secret list --env evals -R marcoaureliomenezes/dadaia-workspace`. The `CLAUDE_CODE_OAUTH_TOKEN` date must be new.
4. Re-run the eval by dispatch only: `gh workflow run eval.yml --ref <work-branch> -R marcoaureliomenezes/dadaia-workspace`, or re-run the failed legs: `gh run rerun <run-id> --failed -R marcoaureliomenezes/dadaia-workspace`.

## Never

Print the token, paste it in an issue or a commit, upload it, or write it to a file in the workspace.
