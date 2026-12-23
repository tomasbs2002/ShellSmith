# ShellSmith

ShellSmith helps you create and manage standalone Fish functions. The first version uses the Codex CLI for drafting, editing, and explanations.

## Run from a checkout

Have Python 3, Fish, and Codex on your PATH and sign in to Codex as usual. From the checkout, run:

```sh
./shellsmith create
```

To invoke it as `shellsmith create` from elsewhere, add the checkout directory to your PATH. Removing that entry and the checkout removes ShellSmith. Installed commands are ordinary `NAME.fish` files in the user’s Fish configuration directory. They can be edited or removed independently.

## Commands

| Command | Behavior |
| --- | --- |
| `shellsmith create` | Describe, draft, review, and install a new function. |
| `shellsmith list` | List regular `.fish` files in the user’s Fish functions directory, including manually created functions. |
| `shellsmith show NAME` | Show the source of a function. |
| `shellsmith test NAME` | Check syntax, run approved isolated functional tests, and offer a repair if a check fails. Use `--syntax-only` to skip functional tests. |
| `shellsmith repair NAME` | Describe a problem, review a diagnosis and proposed changes, and approve a replacement. |
| `shellsmith explain NAME` | Send a function’s source to Codex for an explanation. |
| `shellsmith edit NAME` | Send the source and a change request to Codex, then validate and preview the draft before asking to replace the file. |
| `shellsmith rename NAME [NEW_NAME]` | Review and approve a change to the filename and a leading, unquoted function declaration. Review references to the old name separately. |
| `shellsmith delete NAME` | Ask before removing a function file. |
| `shellsmith help` | Show usage. |

Management commands work with regular files in the user’s Fish functions directory. Codex receives source, problem reports, clarification answers and relevant test diagnostics when drafting repairs. Omit secrets. Only use model-assisted commands with material you can share with your configured model service.

## What happens during creation

ShellSmith sends your description and any clarification answers to the model through Codex. Drafting uses the existing Codex sign-in and requires model access. ShellSmith launches Codex from a temporary directory with read-only sandboxing, ephemeral sessions, and user configuration disabled.

ShellSmith checks names against a fresh Fish process and its function paths. Aliases or functions defined only in your current interactive session may escape detection. ShellSmith shows the draft, explanation and examples, checks syntax with `fish --no-execute` and offers isolated functional tests. Review the code before agreeing to install it. Installation creates a new file and refuses to replace an existing one.

## Functional tests and repairs

Functional testing requires Linux, Bubblewrap (`bwrap`), and a Fish executable under `/usr`. ShellSmith reports sandbox startup errors rather than running the function outside the sandbox.

`create` offers a functional test plan before installation. For an existing function, `shellsmith test NAME` can ask Codex to propose a plan. Review the literal arguments, expected results, and mocked tool calls before approving it. Shellsmith saves approved plans under `shellsmith/tests` inside your Fish configuration directory. Each plan is tied to the exact reviewed source. Editing a function outside the repair flow may require a new plan.

The runner starts a separate sandbox for each case. It checks exit status, exact standard output, and arguments passed to fake dependencies. For example, a monitor command can verify the request it would send to `hyprctl` without connecting to Hyprland. Live behavior still needs separate verification.

If a syntax check or functional test fails, you can authorize a repair loop. ShellSmith shows each proposed change and checks the new draft against the same approved tests. After every two unsuccessful attempts, you can give Codex more context, continue or type `/cancel`. Codex can also ask specific questions when blocked. Each attempt uses your Codex account. Ctrl-C cancels before installation.

If the runner cannot start, ShellSmith shows the error and lets you retry with the same draft after fixing the environment. It never runs the candidate outside the sandbox. If a proposed plan is unsuitable, suggest a different test before approving it. Once approved, all checks must pass before installation or replacement.

### Repair an installed command

```sh
shellsmith repair font-size
```

Describe the exact invocation, observed output and expected result. For example, “`font-size 12.5` says the size must be positive. I expected it to save 12.5.” ShellSmith sends the report to Codex even when existing tests pass. If there is no saved plan, you can request tests for the reported problem or review a syntax-only repair. Review the diff before approving replacement. Verify the result in your real environment, especially when tests mock external tools.

## Architecture

The Python standard library handles prompts, structured responses, and subprocesses. The creation workflow calls a small Codex module for drafting and a Fish module for command discovery, syntax checks, and installation. Additional AI CLIs can supply the same draft fields through their own integration. Additional shells can provide their own discovery, validation, and installation rules. This version ships with Codex and Fish.

## License

ShellSmith is released under the [MIT License](LICENSE).
