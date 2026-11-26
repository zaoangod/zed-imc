"""Prepare a pinned local grammar for Zed's Install Dev Extension action."""

import os
from pathlib import Path
import shutil
import subprocess
from tempfile import NamedTemporaryFile


root = Path(__file__).resolve().parents[1]
source = root / "tree-sitter-imc"
repository = root / "build" / "imc-grammar.git"
repository.parent.mkdir(exist_ok=True)
dev = root / "build" / "dev"
dev.mkdir(exist_ok=True)

# Keep the snapshot outside the sources. Zed manages its own checkout in grammars/imc.
subprocess.run(["git", "init", "--quiet", "--bare", repository], check=True)
git = ["git", "--git-dir", str(repository), "--work-tree", str(source)]
subprocess.run(
    [*git, "add", "-f", "-A", "--", "grammar.js", "tree-sitter.json", "src"],
    cwd=source, check=True,
)
changed = subprocess.run([*git, "diff", "--cached", "--quiet"], cwd=source).returncode
if changed == 1:
    subprocess.run([
        *git, "-c", "user.name=IMC build", "-c", "user.email=build@localhost",
        "-c", "core.hooksPath=" + os.devnull, "-c", "commit.gpgSign=false",
        "commit", "--quiet", "-m", "Snapshot IMC grammar for Zed",
    ], cwd=source, check=True)
elif changed:
    raise SystemExit(changed)

revision = subprocess.check_output([*git, "rev-parse", "HEAD"], cwd=source, text=True).strip()
url = repository.as_uri()
header = (root / "extension.toml.in").read_text(encoding="utf-8").rstrip()
manifest = f'{header}\n\n[grammars.imc]\nrepository = "{url}"\nrev = "{revision}"\n'
destination = dev / "extension.toml"

# A relative symlink keeps query edits visible to the editor. On systems without
# directory symlinks, refresh the generated copy on each invocation instead.
languages = dev / "languages"
if not languages.is_symlink():
    if languages.is_dir():
        shutil.rmtree(languages)
    try:
        languages.symlink_to(os.path.relpath(root / "languages", dev), target_is_directory=True)
    except OSError:
        shutil.copytree(root / "languages", languages)

# When a prepared project moves, Zed also checks the URL in its cached clone.
checkout = dev / "grammars" / "imc"
if destination.exists() and (checkout / ".git").is_dir():
    remote = subprocess.check_output(
        ["git", "-C", checkout, "config", "--local", "--get", "remote.origin.url"],
        text=True,
    ).strip()
    if remote != url and f'repository = "{remote}"' in destination.read_text(encoding="utf-8"):
        subprocess.run(["git", "-C", checkout, "remote", "set-url", "origin", url], check=True)

with NamedTemporaryFile(mode="w", dir=dev, encoding="utf-8", delete=False) as tmp:
    tmp.write(manifest)
Path(tmp.name).replace(destination)
print(f"Zed → Install Dev Extension → {dev}")
