# Reproduce the ShellSmith demo

The [short demo](../example.gif) and [longer walkthrough](session.gif) use conversational rewrites of the original prompts and replay saved replies from a Codex CLI 0.180.0 session. The local [Codex stand-in](codex) returns the [saved replies](replies.json) and [generated function](dev.fish). ShellSmith runs its normal creation, syntax check, Bubblewrap tests and installation in a temporary home. Each tape explicitly loads the installed file in its already-running Fish session. Both recordings skip the full draft, plan review and installation prompts. Review those files before replaying because each tape enters approvals automatically.

The plan checks missing, empty and extra arguments. In a separate Fish session we checked a unique match, both numbered choices, an out-of-range choice, an empty choice, an unknown term and an empty term. Only a valid match or selection changed the working directory.

## Record locally

Use Bash from the repository root on Linux with Python 3.9+, Fish under `/usr`, Bubblewrap with user namespaces available, GNU coreutils and findutils, VHS 2.0.0, FFmpeg and DejaVu Sans Mono. No Codex login is needed. Keep the demo directory off your normal `PATH`.

```bash
(
  set -eu
  tape=docs/example.tape  # or docs/demo/session.tape
  stage=$(mktemp -d)
  mkdir -p "$stage/home/Projects"/{atlas-api,atlas-web}
  cp -r shellsmith shellsmith_core docs "$stage/"
  vhs=$(command -v vhs)
  cd "$stage"
  export PATH="$PWD/docs/demo:/usr/bin:/bin"
  env -i PATH="$PATH" HOME="$PWD/home" LC_ALL=C.UTF-8 "$vhs" validate "$tape"
  env -i PATH="$PATH" HOME="$PWD/home" LC_ALL=C.UTF-8 timeout 90 "$vhs" "$tape"
  echo "Review $stage/$(basename "$tape" .tape).gif"
)
```

Both recordings should end in `~/Projects/atlas-web` after selecting option 2. The [longer tape](session.tape) also shows the clarification and three passing tests. The [short tape](../example.tape) skips those steps on screen.

## Feature recordings

These five clips use the same Linux and VHS setup as the main demo. They run the checkout's CLI and Fish in separate temporary homes. The [feature stand-in](features/codex) supplies **scripted examples**, not responses captured from live Codex sessions. It supplies drafts, an explanation and test plans. ShellSmith produces the prompts, diffs, checks and file changes. The stand-in does not generate transcripts or test results.

Review the [recording script](features/record), [shared terminal setup](features/setup.tape), relevant tape and fixtures first. The tapes enter approvals automatically. Run any one of these from the repository root with Bash.

| Command | Recording and expected result |
| --- | --- |
| `bash docs/demo/features/record edit` | [Edit](features/edit.tape) changes [mkcd](../mkcd.fish). Two words trigger usage, one quoted name works. |
| `bash docs/demo/features/record explain` | [Explain](features/explain.tape) reads the original [mkcd](../mkcd.fish) and describes the first argument. |
| `bash docs/demo/features/record manage` | [Manage](features/manage.tape) renames [projects](features/projects.fish) to `pj` without invoking Codex. |
| `bash docs/demo/features/record test` | [Test](features/test.tape) reruns three approved checks on [scale](features/scale.fish). Only the sandbox mock receives display commands. |
| `bash docs/demo/features/record repair` | [Repair](features/repair.tape) reproduces the [font-size](features/font-size.fish) decimal failure. Both checks pass after the change. |

The script prints the stage directory and leaves the GIF there for review. Run it again for a clean copy. Temporary paths and timing vary. To inspect the resulting files, look under `home/.config/fish/functions` in that stage.

The test recording approves the plan during setup. Repair skips the plan prompts on screen. Edit and Repair load the updated file in the recording shell before showing the result. The real Codex CLI can suggest different changes and tests.
