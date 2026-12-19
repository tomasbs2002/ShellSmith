"""Structured drafting through the locally installed Codex CLI."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def response_schema(schema):
    if schema["type"] == "object":
        properties = schema["properties"]
        return schema | {
            "properties": {name: response_schema(field) for name, field in properties.items()},
            "required": list(properties),
            "additionalProperties": False,
        }
    if schema["type"] == "array":
        return schema | {"items": response_schema(schema["items"])}
    return schema


def validate_response(value, schema, field="response"):
    kind = schema["type"]
    expected = {"object": dict, "array": list, "string": str, "integer": int}[kind]
    if type(value) is not expected or ("enum" in schema and value not in schema["enum"]):
        raise ValueError(f"Unexpected value for {field}.")
    if kind == "object":
        properties = schema["properties"]
        if value.keys() != properties.keys():
            raise ValueError(f"Unexpected fields in {field}.")
        for name, child in properties.items():
            validate_response(value[name], child, f"{field}.{name}")
    elif kind == "array":
        for index, item in enumerate(value):
            validate_response(item, schema["items"], f"{field}[{index}]")


class Codex:
    def ask(self, instructions, context, fields):
        schema = {"type": "object", "properties": fields}
        with TemporaryDirectory(prefix="shellsmith-codex-") as directory:
            workspace = Path(directory)
            schema_file = workspace / "schema.json"
            response_file = workspace / "response.json"
            schema_file.write_text(json.dumps(response_schema(schema)), encoding="utf-8")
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
                    "Complete the ShellSmith task from the supplied context. "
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

        validate_response(response, schema)
        return response
