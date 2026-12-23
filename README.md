<h1 align="center">ShellSmith</h1>

<p align="center">
  Describe a command. Review the Fish function. Choose whether to install it.
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#functional-tests-and-repairs">Testing and repair</a> ·
  <a href="LICENSE">MIT license</a>
</p>

ShellSmith uses the Codex CLI to draft Fish functions from plain English. Each command lives in an ordinary `.fish` file you can read, edit, and run without ShellSmith or Codex. You can also manage functions you wrote yourself.

## Quick start

Run the examples from the repository root with **Python 3.9+** and **Fish** on your `PATH`. No third-party Python packages are required. You can [inspect existing functions](#inspect-existing-functions-without-codex) without signing in.

### Create your first function

For drafting, put the **Codex CLI** on your `PATH` and sign in with an account that has model access.

> [!NOTE]
> Codex receives your request and clarification answers. Depending on the command, it may also receive function source, problem reports, and test diagnostics. Omit secrets and only share material suitable for your configured model service.

```sh
./shellsmith create
```

Try this request at the prompt.

> Create a directory and move into it. Make missing parent directories and only change directories if creation succeeds. Handle paths with spaces.

Choose a suggested name or enter your own, such as `mkcd`. Review the source, explanation, and usage examples. ShellSmith checks the syntax and offers [isolated tests](#functional-tests-and-repairs) before asking to install the file.

If you installed it as `mkcd`, try it in Fish.

```fish
mkcd "demo/my project"
pwd
```

Your working directory should now end in `/demo/my project`.

### Inspect existing functions without Codex

```sh
./shellsmith list
```

This lists regular `.fish` files in your Fish functions directory. An empty directory produces no output. Use a listed name without the extension to inspect the source or check syntax.

For example, here’s a local session with a hand-written `mkcd.fish`.

```console
$ ./shellsmith show mkcd
function mkcd
    mkdir -p -- "$argv[1]"; and cd -- "$argv[1]"
end

$ ./shellsmith test mkcd --syntax-only
Fish syntax passed. Functional behavior untested.
```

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
2. **Check the name.** A fresh Fish process checks for conflicts using its command lookup and function paths. It may miss aliases or functions defined only in your current session.
3. **Review and test.** Codex drafts the function using your chosen name. ShellSmith runs `fish --no-config --no-execute` to check syntax. Functional tests are optional.
4. **Install.** Confirm the destination to create `NAME.fish`. Creation refuses to overwrite an existing file.

## Functional tests and repairs

Isolated tests require **Linux**, **Bubblewrap** (`bwrap`) with permission to create the sandbox, and a **Fish executable under `/usr`**. If the sandbox cannot start, ShellSmith reports the error and lets you retry. It never falls back to running the candidate outside the sandbox.

- **Review the plan.** During creation or with `./shellsmith test NAME`, you can ask Codex to propose tests. Check the arguments, expected results, and mocked tool calls. Suggest changes before approval. Approved plans live under `shellsmith/tests` in your Fish configuration and apply to the exact source you reviewed.
- **Check the behavior.** Each case runs in a fresh sandbox. The runner checks success or failure, exact standard output, and arguments passed to mock tools. For example, it can check what a function would send to `hyprctl` without connecting to Hyprland. Verify live behavior separately.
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
