# IMC for Zed

This extension adds syntax highlighting and editing support for `.imc` configuration files. Use the file outline to jump to dotted keys such as `server.host`. Zed also matches brackets, indents nested objects and arrays, and toggles `#` line comments.

```imc
# Server settings
server.host = "127.0.0.1"
server.port = 8080
retry = {
    enabled = true,
    delays = [0.5, 1.0, 2e1],
}
```

## Install from source

1. Clone the extension with Git.

   ```sh
   git clone https://github.com/zaoangod/zed-imc.git
   ```

2. In Zed’s command palette, run **zed: install dev extension** and select the cloned **`zed-imc`** folder containing `extension.toml`. Zed fetches the pinned grammar and downloads the WASI SDK if needed.
3. Open [examples/settings.imc](examples/settings.imc). The status bar should show **IMC**. Run **outline: toggle** and search for `server.port` to check navigation.

If installation fails, run **zed: open log** and look for the IMC build error. [Zed’s guide to development extensions](https://zed.dev/docs/extensions/developing-extensions)

## Writing IMC

Put each top-level assignment on its own line. Inside objects and arrays, separate entries with commas. A trailing comma is allowed. Each array’s direct elements must have the same type, so use `[1.0, 2.5]` for a list of floats. A `#` inside a double-quoted string is part of its value.

Save files as UTF-8 without a BOM for compatibility with `oime-imc`. Syntax highlighting shows the structure of the file. Use the Rust parser to validate duplicate keys, conflicting paths, numeric bounds, and nesting depth. [IMC syntax specification](https://gitee.com/oime/oime-imc/blob/61807b501fded03b5875856499b76421d87e528d/SYNTAX.md)

## Develop and test

Syntax rules live in [grammar.js](tree-sitter-imc/grammar.js). The [Zed language configuration and queries](languages/imc) control file detection, highlighting, indentation, bracket matching, and the outline.

From the project root, use Node.js, Tree-sitter CLI 0.25.10 (on your `PATH`), and Python 3 to regenerate and test the grammar.

```sh
(cd tree-sitter-imc && tree-sitter generate --abi 14 && tree-sitter test)
python3 tests/test_zed_queries.py
```

To try local edits before pushing them, run `python3 scripts/prepare-dev.py`. In Zed, run **zed: install dev extension** and select **`build/dev`**. This manifest uses a local grammar snapshot. After changing the grammar, regenerate the parser, rerun the preparation script, and rebuild the development extension in Zed. If you move the checkout, rerun the script and select its new output directory.

## Prepare a registry release

1. Set the extension version in [extension.toml.in](extension.toml.in). If the grammar changed, commit its source and regenerated files under `tree-sitter-imc/` first.
2. Generate the release manifest from the project root.

   ```sh
   python3 scripts/prepare-release.py --repository https://github.com/zaoangod/zed-imc.git
   ```

3. Commit the generated `extension.toml` and push the release commit to a public branch. From a fresh clone at that commit, follow **Install from source** to test the exact version being submitted.
4. In a fork of `zed-industries/extensions`, register this repository under `extensions/imc` and set its version in the registry’s `extensions.toml` to match the release manifest. Run `pnpm sort-extensions` before opening the pull request. [Zed’s publishing guide](https://zed.dev/docs/extensions/publishing/publishing-guide)

## License

Copyright (c) 2026 zaoangod. The extension uses the [MIT License](LICENSE). The bundled Tree-sitter headers include their [upstream license](tree-sitter-imc/src/tree_sitter/LICENSE).
