<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/anvil-dark.svg">
    <img src="docs/anvil-light.svg" width="96" alt="">
  </picture>
</p>

<h1 align="center">ShellSmith</h1>

<p align="center">
  <strong>Build a shell that works the way you do.</strong><br>
  Describe a command. Codex drafts a Fish function you can review, test and keep.
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#functional-tests-and-repairs">Tests</a> ·
  <a href="LICENSE">MIT</a>
</p>

**What happens when two projects match?** In this example, `dev api` jumps straight to `atlas-api`. With `dev atlas`, you get a choice.

<p align="center">
  <img src="docs/example.gif" alt="ShellSmith asks how to handle ties and tests dev. In Fish, dev api opens atlas-api. With dev atlas, choosing 2 opens atlas-web.">
</p>

This [shortened replay](docs/demo/README.md) uses saved replies from a real Codex session. The three isolated tests cover invalid arguments. The final menu runs in Fish with two sample folders.

## Quick start

Run these commands from the checkout with **Python 3.9+** and **Fish** on your `PATH`. You don't need any third-party Python packages.

### Create your first function

Sign in to the **Codex CLI** with model access and make sure `codex` is on your `PATH`. For [isolated tests](#functional-tests-and-repairs), you'll also need Linux and Bubblewrap.

> [!NOTE]
> Codex receives your request and clarification answers. Depending on the command, it may also receive function source, problem reports, and test diagnostics. Omit secrets and only share material suitable for your configured model service.

```sh
./shellsmith create
```

Try the request from the recording.

> Jump to a folder in ~/Projects by part of its name. Ask me how to handle ties.

When asked about multiple matches, describe the behavior you want.

> Show a numbered list in alphabetical order and let me choose. Match literal text ignoring case. Stay put on bad input or no match.

Choose a suggestion or enter `dev` as a custom name if it's available. [Review the draft](#what-happens-during-creation), decide whether to run tests and confirm the destination. Codex replies can vary. The [recorded function](docs/demo/dev.fish) searches recursively and uses GNU `find`, `sort` and `seq`.

If you installed it as `dev`, try it in Fish. If Fish can't find the new command, open a fresh Fish session. Replace `atlas` with part of a folder name under `~/Projects`.

```fish
dev atlas
pwd
```

The installed function is a standalone `.fish` file. You can keep using it even if you remove ShellSmith.

### Inspect functions locally

You can list and inspect functions without Codex, including ones you wrote yourself.

```sh
./shellsmith list
```

Use a listed name without the extension. These commands show the source of `dev` and check its syntax.

```sh
./shellsmith show dev
./shellsmith test dev --syntax-only
```

A successful syntax check prints `Fish syntax passed. Functional behavior untested.` It does not run the function.

[See a syntax check](docs/example.png) for a [handwritten function](docs/mkcd.fish) · [Recording instructions](docs/mkcd.tape)

## Commands

Use `./shellsmith` from the checkout, or add the checkout directory to your `PATH` to run `shellsmith` from anywhere.

| Command | What it does | Uses Codex |
| --- | --- | --- |
| `shellsmith create` | Draft, review, and install a new function. | Yes |
| `shellsmith list` | List function files in your Fish configuration. | No |
| `shellsmith show NAME` | Print the function source. | No |
| `shellsmith test NAME --syntax-only` | Check syntax without running the function. | No |
| `shellsmith test NAME` | Check syntax, run approved tests, and offer repairs on failure. | Optional |
| `shellsmith repair NAME` | Report a problem, review the diagnosis and diff, and approve a replacement. | Yes |
| `shellsmith explain NAME` | Get an explanation of the function from its source. | Yes |
| `shellsmith edit NAME` | Describe a change and review the checked draft before replacement. | Yes |
| `shellsmith rename NAME [NEW_NAME]` | Preview and confirm a new filename and function declaration. | No |
| `shellsmith delete NAME` | Confirm removal of a function file. | No |
| `shellsmith help` | Show usage. | No |

**Renaming** requires a leading, unquoted function declaration. Update references to the old name separately.

**Removing ShellSmith** leaves installed functions in place. Remove the checkout from your `PATH` and delete the checkout. You can manage the remaining files directly in the `functions` directory under your Fish configuration.

## What happens during creation

1. **Describe the command.** ShellSmith launches Codex in a temporary directory with read-only sandboxing, an ephemeral session, and user configuration disabled.
2. **Resolve ambiguity.** Codex may ask a question before suggesting names.
3. **Check the name.** A fresh Fish process checks for conflicts using its command lookup and function paths. It may miss aliases or functions defined only in your current session.
4. **Review and test.** Codex drafts the function using your chosen name. ShellSmith runs `fish --no-config --no-execute` to check syntax. Functional tests are optional.
5. **Install.** Confirm the destination to create `NAME.fish`. Creation refuses to overwrite an existing file.

## Functional tests and repairs

Isolated tests require **Linux**, **Bubblewrap** (`bwrap`) with permission to create the sandbox, and a **Fish executable under `/usr`**. If the sandbox cannot start, ShellSmith reports the error and lets you retry. It never falls back to running the candidate outside the sandbox.

- **Review the plan.** During creation or with `./shellsmith test NAME`, you can ask Codex to propose tests. Check the arguments, expected results, and mocked tool calls. Suggest changes before approval. Approved plans live under `shellsmith/tests` in your Fish configuration and apply to the exact source you reviewed.
- **Check the behavior.** Each case runs in a fresh sandbox. The runner checks success or failure, exact standard output, and arguments passed to mock tools. For example, it can check what a function would send to `hyprctl` without connecting to Hyprland. The runner cannot enter a menu choice or check the final working directory. Verify those in Fish.
- **Review repairs.** If a check fails, you can authorize Codex to propose fixes. ShellSmith shows each diff and reruns the same approved tests. All approved checks must pass before installation or replacement. Each attempt uses your Codex account.

After every two unsuccessful attempts, add context, continue, or enter `/cancel`. Codex may also ask for clarification. Press **Ctrl+C** to cancel before installation.

### Repair an installed command

If you have a function named `font-size`, run the following from the checkout.

```sh
./shellsmith repair font-size
```

Include the invocation, observed behavior, and expected result in your report.

> `font-size 12.5` says the size must be positive. I expected it to save 12.5.

ShellSmith sends the report to Codex even if existing tests pass. If there’s no saved plan, request tests for the reported problem or review a syntax-only repair. Approve the replacement only after reviewing the diff.

## Architecture

The [Python CLI](shellsmith_core/cli.py) coordinates prompts and approvals. The [Codex integration](shellsmith_core/codex.py) requests structured drafts and explanations. The [Fish integration](shellsmith_core/fish.py) handles discovery, syntax checks, and installation. The [test runner](shellsmith_core/testing.py) stores plans and runs each case in Bubblewrap.

To run the [test suite](tests/) from the checkout, use the Linux prerequisites above. The tests use a mock Codex backend.

```sh
python3 -m unittest discover -s tests
```

## License

ShellSmith is released under the [MIT License](LICENSE).
