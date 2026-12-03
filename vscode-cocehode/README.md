# Cocehode Language Support for VS Code

Official Visual Studio Code extension providing real-time syntax highlighting and language configuration for the **COCEHODE** (`.coce`) programming language.

## Features
- Full TextMate grammar for `.coce` files.
- Syntax highlighting for:
  - Declarations: `nil`
  - Conditionals: `umpama`, `namun kalau`, `selain itu`
  - Built-in functions: `spill`, `masukkin`, `bul`, `des`, `panjang`
  - Leading-dot integers: `.12`, `.75`, `.100`
  - Decimal floats: `9.5`, `0.75`
  - Ghost values: `75`, `12`
  - Operators, strings, comments, and delimiters
- Auto-closing brackets and indentation rules on `:`

## Installation
Run:
```bash
python -m cocehode.cli install-vscode
```
Or copy this folder to `~/.vscode/extensions/cocehode-lang` and restart VS Code.
