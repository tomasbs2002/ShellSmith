"""Structured drafting through the locally installed Codex CLI."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


class Codex:
    def ask(self, instructions, context, fields):
        schema = {
            "type": "object",
            "properties": fields,
            "required": list(fields),
            "additionalProperties": False,
        }
        with TemporaryDirectory(prefix="shellsmith-codex-") as directory:
            workspace = Path(directory)
            schema_file = workspace / "schema.json"
            response_file = workspace / "response.json"
            schema_file.write_text(json.dumps(schema), encoding="utf-8")
            print("Waiting for Codex…", flush=True)
            result = subprocess.run(
                [
                    "codex", "exec", "--config", 'approval_policy="never"',
                    "--ignore-user-config", "--ignore-rules", "--sandbox", "read-only",
                    "--ephemeral", "--skip-git-repo-check",
                    "--output-schema", str(schema_file),
                    "--output-last-message", str(response_file), "-",
                ],
                cwd=workspace,
                input=(
                    "Draft a standalone shell function from the supplied conversation. "
                    "Use only the supplied context. Do not call tools or run commands.\n"
                    + instructions + "\n" + json.dumps(context, ensure_ascii=False)
                ),
                text=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            if result.returncode:
                diagnostic = result.stderr.strip()
                detail = f"\n{diagnostic}" if diagnostic else ""
                raise ValueError(f"Codex exited with status {result.returncode}.{detail}")
            response = json.loads(response_file.read_text(encoding="utf-8"))

        if not isinstance(response, dict) or response.keys() != fields.keys():
            raise ValueError("Codex returned unexpected response fields.")
        for name, schema_field in fields.items():
            value = response[name]
            if schema_field["type"] == "string" and not isinstance(value, str):
                raise ValueError(f"Codex returned an invalid {name}.")
            if schema_field["type"] == "array" and (
                not isinstance(value, list) or any(not isinstance(item, str) for item in value)
            ):
                raise ValueError(f"Codex returned an invalid {name}.")
        return response
