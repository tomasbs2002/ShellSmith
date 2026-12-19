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
| `shellsmith test NAME` | Check Fish syntax and report functional behavior as untested. |
| `shellsmith explain NAME` | Send a function’s source to Codex for an explanation. |
| `shellsmith edit NAME` | Send the source and a change request to Codex, then validate and preview the draft before asking to replace the file. |
| `shellsmith rename NAME [NEW_NAME]` | Review and approve a change to the filename and a leading, unquoted function declaration. Review references to the old name separately. |
| `shellsmith delete NAME` | Ask before removing a function file. |
| `shellsmith help` | Show usage. |

Management commands work with regular files in the user’s Fish functions directory. Use `edit` and `explain` only on source you are comfortable sending to your configured model service.

## What happens during creation

ShellSmith sends your description and any clarification answers to the model through Codex. Drafting uses the existing Codex sign-in and requires model access. ShellSmith launches Codex from a temporary directory with read-only sandboxing, ephemeral sessions, and user configuration disabled.

ShellSmith checks names against a fresh Fish process and its function paths. Aliases or functions defined only in your current interactive session may escape detection. ShellSmith checks the draft with `fish --no-execute`, then shows the source, explanation, and examples. Functional behavior stays untested. Review the code before agreeing to install it. Installation creates a new file and refuses to replace an existing one.

## Architecture

The Python standard library handles prompts, structured responses, and subprocesses. The creation workflow calls a small Codex module for drafting and a Fish module for command discovery, syntax checks, and installation. Additional AI CLIs can supply the same draft fields through their own integration. Additional shells can provide their own discovery, validation, and installation rules. This version ships with Codex and Fish.

## License

ShellSmith is released under the [MIT License](LICENSE).
