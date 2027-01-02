<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/anvil-dark.svg">
    <img src="docs/anvil-light.svg" width="96" alt="">
  </picture>
</p>

<h1 align="center">ShellSmith</h1>

<p align="center">
  <strong>Build a shell that works the way&nbsp;you&nbsp;do.</strong><br>
  Describe a command. Codex drafts a Fish function you can review, test and keep.
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#working-with-functions">Functions</a> ·
  <a href="#functional-tests-and-repairs">Tests</a> ·
  <a href="#commands">Commands</a>
</p>

**Jump to a project by part of its name.** What should happen when two folders match?

<p align="center">
  <img src="docs/example.gif" alt="A request in ShellSmith becomes dev. In Fish, dev api opens atlas-api. When dev atlas matches two folders, choosing 2 opens atlas-web.">
</p>

`dev api` goes straight to `atlas-api`. When you run `dev atlas`, you choose between `atlas-api` and `atlas-web`.

The [longer walkthrough](docs/demo/session.gif) shows how ShellSmith asks what to do when several folders match and tests three invalid inputs. Both [recordings](docs/demo/README.md) pair rephrased prompts with saved Codex replies and run the generated function in Fish.

## Quick start

You need **Python 3.9+** and **Fish**. No third-party Python packages are required.

From the repository root, run this once in Fish to make `shellsmith` available from any directory in current and future Fish sessions.

```fish
fish_add_path "$PWD"
```

To try ShellSmith without changing your `PATH`, use `./shellsmith` from the repository root instead.

### Create your first function

Sign in to the **Codex CLI** with model access and make sure `codex` is on your `PATH`. For [isolated tests](#functional-tests-and-repairs), you'll also need Linux and Bubblewrap.

> [!NOTE]
> Codex receives your request and clarification answers. Depending on the command, it may also receive function source, problem reports, and test diagnostics. Omit secrets and only share material suitable for your configured model service.

```sh
shellsmith create
```

To build the same shortcut, enter the request from the demo.

> I want to jump to a folder in ~/Projects by typing part of its name.

If Codex asks about multiple matches, try this reply.

> Show me the matches in alphabetical order and let me pick one by number. If I get the number wrong, leave me where I am.

Choose a suggestion or enter `dev` as a custom name if it's available. [Review the draft](#what-happens-during-creation), decide whether to run tests and confirm the destination. Codex replies can vary. The [recorded function](docs/demo/dev.fish) searches recursively and uses GNU `find`, `sort` and `seq`.

If you installed it as `dev`, open a fresh Fish session. Replace `atlas` with part of a folder name under `~/Projects`. Try a shared prefix to see the menu.

```fish
dev atlas
pwd
```

The installed function is a standalone `.fish` file. You can keep using it even if you remove ShellSmith.

## Working with functions

ShellSmith can work with Fish functions you wrote yourself. The examples below use [sample functions in a temporary home](docs/demo/README.md#feature-recordings). Each clip starts with a fresh copy. Where a clip uses Codex, the replies are scripted. ShellSmith and Fish run the commands shown.

### Edit a function

The [original `mkcd`](docs/mkcd.fish) uses only its first argument. Type `mkcd Trip photos` and you get a folder named `Trip`. Ask ShellSmith to warn you when that happens.

```fish
shellsmith edit mkcd
```

> Can you warn me if I forget to quote a folder name?

Review the draft before approving the replacement. In a fresh Fish session, `mkcd Trip photos` should show how to quote the name and `mkcd 'Trip photos'` should enter the new folder.

<details>
<summary>Watch mkcd reject an extra argument</summary>

![ShellSmith checks the draft. The edited mkcd rejects two arguments and enters Trip photos when the name is quoted.](docs/demo/features/edit.gif)

Scripted Codex draft. Fish runs the edited function. [Reproduce this recording](docs/demo/README.md#feature-recordings).

</details>

### Understand a function

Curious about an unfamiliar shortcut? Inspect its source locally, then ask Codex what it does. ShellSmith sends the source to Codex without running the function.

```fish
shellsmith show mkcd
shellsmith explain mkcd
```

The original `mkcd` creates missing parent folders. It changes directory only if `mkdir` succeeds.

<details>
<summary>Watch ShellSmith explain the original mkcd</summary>

![The source and explanation show why a folder name containing spaces needs quotes.](docs/demo/features/explain.gif)

Scripted Codex explanation of the original file. [Reproduce this recording](docs/demo/README.md#feature-recordings).

</details>

### Manage your functions

Tired of typing [`projects`](docs/demo/features/projects.fish) every time you jump to `~/Projects`? Rename it to `pj`. These commands work without Codex.

```fish
shellsmith list
shellsmith show projects
shellsmith rename projects pj
shellsmith list
```

Review the new declaration before confirming. Rename requires a leading, unquoted function declaration and updates the filename too. Update references to the old name separately.

<details>
<summary>Watch projects become pj</summary>

![The initial list contains projects. After confirmation, the list shows pj in its place.](docs/demo/features/manage.gif)

Local Fish files only. No Codex calls. [Reproduce this recording](docs/demo/README.md#feature-recordings).

</details>

To remove a function file, run `shellsmith delete NAME` and confirm the path.

## Functional tests and repairs

Isolated tests require **Linux**, **Bubblewrap** (`bwrap`) with permission to create the sandbox, and a **Fish executable under `/usr`**. If the sandbox cannot start, ShellSmith reports the error and lets you retry. It never falls back to running the candidate outside the sandbox.

### Test behavior in isolation

How can you test [`scale 1.25`](docs/demo/features/scale.fish) without changing your display? A mock records what the function would send to `wlr-randr`. The tests also check what happens if you type `scale bad` or the display tool fails.

```fish
shellsmith show scale
shellsmith test scale
```

On the first run, ask Codex for a plan. Review the arguments, expected results and mocked calls before approving it. ShellSmith saves the plan under `shellsmith/tests` in your Fish configuration and reuses it only for the exact source you reviewed.

<details>
<summary>Watch three display checks run in isolation</summary>

![The source shows the output and scale arguments. All three tests pass against a mock wlr-randr.](docs/demo/features/test.gif)

The recording reruns a previously approved scripted plan. Bubblewrap runs the tests. [Reproduce this recording](docs/demo/README.md#feature-recordings).

</details>

Each test runs in a fresh sandbox and can check the exit status, exact standard output and arguments passed to mocked tools. The runner cannot enter menu choices or check the final working directory. Verify those in Fish.

For a syntax check without Codex or Bubblewrap, run `shellsmith test dev --syntax-only`. This checks the source without executing it. [See a syntax check](docs/example.png) · [Recording instructions](docs/mkcd.tape)

If a check fails, you can ask Codex to propose a repair. ShellSmith shows the diff and reruns the same tests. All approved checks must pass before installation or replacement. Each attempt uses your Codex account.

After every two unsuccessful attempts, add context, continue, or enter `/cancel`. Codex may also ask for clarification. Press **Ctrl+C** to cancel before installation.

### Repair an installed command

You run [`font-size 12`](docs/demo/features/font-size.fish) and get a line you can paste into your terminal configuration. Try `12.5` and nothing comes out. Tell ShellSmith what happened.

```fish
shellsmith repair font-size
```

> It doesn't accept the command when I write 12.5.

Describe what went wrong in your own words. If you know what you expected to see, include that too. ShellSmith sends your report to Codex even if existing tests pass. Review the diff and test results before approving a replacement. In a fresh Fish session, `font-size 12.5` should print `font_size 12.5`.

<details>
<summary>Watch ShellSmith fix the decimal check</summary>

![The decimal test fails, ShellSmith shows a numeric comparison in the diff, and both decimal and zero tests pass before replacement.](docs/demo/features/repair.gif)

Scripted Codex plan and repair. The failure, diff and retest come from ShellSmith. [Reproduce this recording](docs/demo/README.md#feature-recordings).

</details>

## Commands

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

**Removing ShellSmith** leaves installed functions in place. Remove the checkout from your `PATH` and delete the checkout. You can manage the remaining files directly in the `functions` directory under your Fish configuration.

## What happens during creation

1. **Describe the command.** ShellSmith launches Codex in a temporary directory with read-only sandboxing, an ephemeral session, and user configuration disabled.
2. **Resolve ambiguity.** Codex may ask a question before suggesting names.
3. **Check the name.** A fresh Fish process checks for conflicts using its command lookup and function paths. It may miss aliases or functions defined only in your current session.
4. **Review and test.** Codex drafts the function using your chosen name. ShellSmith runs `fish --no-config --no-execute` to check syntax. Functional tests are optional.
5. **Install.** Confirm the destination to create `NAME.fish`. Creation refuses to overwrite an existing file.

## Architecture

The [Python CLI](shellsmith_core/cli.py) coordinates prompts and approvals. The [Codex integration](shellsmith_core/codex.py) requests structured drafts and explanations. The [Fish integration](shellsmith_core/fish.py) handles discovery, syntax checks, and installation. The [test runner](shellsmith_core/testing.py) stores plans and runs each case in Bubblewrap.

To run the [test suite](tests/) from the checkout, use the Linux prerequisites above. The tests use a mock Codex backend.

```sh
python3 -m unittest discover -s tests
```

## License

ShellSmith is released under the [MIT License](LICENSE).
