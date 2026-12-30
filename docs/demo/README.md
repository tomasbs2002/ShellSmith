# Reproduce the ShellSmith demo

The [recording](../example.gif) replays a session with Codex CLI 0.180.0. The local [Codex stand-in](codex) returns the [saved replies](replies.json) and [generated function](dev.fish). ShellSmith runs its normal creation, syntax check, Bubblewrap tests and installation in a temporary home. The tape explicitly loads the installed file in its already-running Fish session. The recording skips the full draft, plan review and installation prompts. Review those files before replaying because the tape enters approvals automatically.

The plan checks missing, empty and extra arguments. In a separate Fish session we checked a unique match, both numbered choices, an out-of-range choice, an empty choice, an unknown term and an empty term. Only a valid match or selection changed the working directory.

## Record locally

Use Bash from the repository root on Linux with Python 3.9+, Fish under `/usr`, Bubblewrap with user namespaces available, GNU coreutils and findutils, VHS 2.0.0, FFmpeg and DejaVu Sans Mono. No Codex login is needed. Keep the demo directory off your normal `PATH`.

```bash
(
  set -eu
  stage=$(mktemp -d)
  mkdir -p "$stage/home/Projects"/{atlas-api,atlas-web}
  cp -r shellsmith shellsmith_core docs "$stage/"
  vhs=$(command -v vhs)
  cd "$stage"
  export PATH="$PWD/docs/demo:/usr/bin:/bin"
  env -i PATH="$PATH" HOME="$PWD/home" LC_ALL=C.UTF-8 "$vhs" validate docs/example.tape
  env -i PATH="$PATH" HOME="$PWD/home" LC_ALL=C.UTF-8 timeout 90 "$vhs" docs/example.tape
  echo "Review $stage/example.gif before copying it to docs/example.gif"
)
```

Expect three passing tests and a Fish prompt showing `~/Projects/atlas-web` after selecting option 2. Check the [tape](../example.tape) and recording before replacing the asset.
