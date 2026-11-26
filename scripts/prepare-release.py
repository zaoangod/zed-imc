"""Write the registry manifest, pinning the grammar in the same Git repository."""

import argparse
import json
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit


args = argparse.ArgumentParser(description=__doc__)
args.add_argument("--repository", required=True, help="Public HTTPS clone URL")
args.add_argument("--author", required=True, help="Name to display in the Zed registry")
options = args.parse_args()
url = urlsplit(options.repository)
if url.scheme != "https" or not url.hostname or url.username is not None or url.query or url.fragment:
    args.error("Use an HTTPS repository URL without credentials, query parameters, or a fragment.")
if not options.author.strip():
    args.error("The author name is empty.")

root = Path(__file__).resolve().parents[1]
grammar = "tree-sitter-imc"
git = ["git", "-C", root]
if subprocess.check_output([*git, "status", "--porcelain", "--", grammar], text=True):
    args.error("Commit the grammar changes before pinning the release.")
revision = subprocess.check_output([*git, "log", "-1", "--format=%H", "--", grammar], text=True).strip()
if not revision:
    args.error("The project history has no grammar commit.")
subprocess.run([*git, "cat-file", "-e", f"{revision}:{grammar}/src/parser.c"], check=True)

header = (root / "extension.toml.in").read_text(encoding="utf-8").rstrip()
repository = json.dumps(options.repository, ensure_ascii=False)
authors = json.dumps([options.author.strip()], ensure_ascii=False)
with NamedTemporaryFile(mode="w", dir=root, encoding="utf-8", delete=False) as tmp:
    tmp.write(f'{header}\nauthors = {authors}\nrepository = {repository}\n\n'
              f'[grammars.imc]\nrepository = {repository}\nrev = "{revision}"\npath = "{grammar}"\n')
Path(tmp.name).replace(root / "extension.toml")
print(f"Prepared extension.toml using grammar commit {revision}")
