"""Exercise Codex skill discovery in an isolated home without a model call."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def probe(root, home, expected):
    def rpc(method, params, number=None):
        request = dict(method=method, params=params, jsonrpc="2.0")
        if number is not None:
            request["id"] = number
        print(json.dumps(request), file=server.stdin, flush=True)
        if number is None:
            return
        for line in server.stdout:
            reply = json.loads(line)
            if reply.get("id") == number:
                if "error" in reply:
                    raise RuntimeError(reply["error"])
                return reply["result"]
        raise RuntimeError("Codex closed the connection")

    env = dict(os.environ, CODEX_HOME=str(home), HOME=str(home), USERPROFILE=str(home))
    with subprocess.Popen(["codex", "app-server"], cwd=root, env=env, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as server:
        try:
            client = dict(name="probe", title="probe", version="1.0")
            rpc("initialize", dict(clientInfo=client), 1)
            rpc("initialized", {})
            result = rpc("skills/list", dict(cwds=[str(root)], forceReload=True), 2)
            hooks = rpc("hooks/list", dict(cwds=[str(root)]), 3)["data"][0]
            prompts = [item for item in hooks["hooks"]
                       if item["eventName"] == "userPromptSubmit"
                       and "autoskills_hook_v1" in item.get("command", "")]
            if hooks.get("errors") or len(prompts) != int(expected):
                raise RuntimeError("Unexpected prompt hook discovery result")
            print("Project prompt hooks:", len(prompts),
                  [item.get("trustStatus") for item in prompts], flush=True)
            data = result["data"][0]
            matches = [x for x in data["skills"] if x["name"] == "autoskills" and x["enabled"]]
            if data.get("errors") or len(matches) != int(expected):
                raise RuntimeError(f"Discovery failure: {matches}, {data.get('errors')}")
            print(f"Enabled AutoSkills entries: {len(matches)}", flush=True)
        finally:
            server.terminate()
            try:
                server.wait(timeout=3)
            except subprocess.TimeoutExpired:
                server.kill()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "sample"
        home = Path(temp) / "home"
        home.mkdir()
        # Only the disposable project is trusted in this isolated home. Never approve hooks.
        # Plugins stay off: their background git fetch outlives Codex and locks the temp folder on Windows.
        (home / "config.toml").write_text(f'[features]\nplugins = false\n[projects.{json.dumps(str(root))}]\ntrust_level = "trusted"\n')
        subprocess.run(["git", "init", "-q", root], check=True)
        script = Path(__file__).resolve().parents[1] / "install.py"
        cmd = [sys.executable, script, root, "--target", "codex", "--hooks"]
        probe(root, home, False)
        subprocess.run(cmd, check=True)
        probe(root, home, True)
        subprocess.run(cmd + ["--uninstall"], check=True)
        probe(root, home, False)
