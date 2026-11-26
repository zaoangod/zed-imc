# IMC for Zed

Open an `.imc` configuration file in Zed to highlight dotted keys, strings, escape sequences, numbers, booleans, and comments. Use the file outline to jump to a key, or toggle a `#` comment with the editor’s comment command. Objects and arrays support automatic indentation and matching brackets.

```imc
server.host = "127.0.0.1"
server.port = 8080
retry = { enabled = true, delays = [0.5, 1.0, 2e1] }
```

## Local installation

1. Run `python3 scripts/prepare-dev.py` from the project root. This requires Python 3 and Git.
2. In Zed’s command palette, run **zed: install dev extension** and select the directory printed by the script.
3. Open [settings.imc](examples/settings.imc). The status bar should show **IMC**. Use **outline: toggle** to navigate its keys.

Zed downloads the WASI SDK when needed. The repository includes the generated C parser. If you move the checkout, run the script again and select the new directory in Zed.

## Grammar development

The grammar follows the [oime-imc syntax specification](https://gitee.com/oime/oime-imc/blob/61807b501fded03b5875856499b76421d87e528d/SYNTAX.md). Save configuration files as UTF-8 without a BOM for compatibility with `oime-imc`. The Rust parser checks duplicate keys, path conflicts, numeric bounds, and nesting depth.

After editing [grammar.js](tree-sitter-imc/grammar.js), regenerate and test the parser with Node.js and Tree-sitter CLI 0.25.10:

```sh
(cd tree-sitter-imc && tree-sitter generate --abi 14 && tree-sitter test)
python3 tests/test_zed_queries.py
python3 scripts/prepare-dev.py
```

Then rebuild the development extension in Zed. The [language queries](languages/imc) control highlighting, indentation, bracket matching, and the outline.

## Preparing a registry release

Keep the grammar and extension in the same public Git repository. Commit any changes to `tree-sitter-imc/` first. Then run the following command from the project root, substituting the public clone URL and the name to display in Zed.

```sh
python3 scripts/prepare-release.py --repository "$PUBLIC_REPOSITORY_URL" --author "$EXTENSION_AUTHOR"
```

The command writes `extension.toml` with the latest committed grammar revision and its subdirectory. Commit the generated manifest and the project's chosen license in the repository root. After the branch is publicly accessible, install that commit as a development extension using the project root to verify the public build. The [Zed publishing guide](https://zed.dev/docs/extensions/publishing/publishing-guide) explains how to submit it to the extension registry.
