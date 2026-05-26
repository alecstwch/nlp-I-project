"""
find_caps_in_comments.py

Scans every Python source file (excluding .venv) and reports every
fully-capitalised word (2+ uppercase ASCII letters, e.g. ACA, WSD, ASCII)
found inside:
  - single-line comments  (#  ...)
  - docstrings            (triple-quoted strings that open a module,
                           class, or function body)

Usage
-----
    python scripts/find_caps_in_comments.py
"""

import ast
import io
import re
import tokenize
from pathlib import Path

# Matches a run of 2 or more uppercase ASCII letters standing on their own
# (not surrounded by other letters or digits).
CAPS_RE = re.compile(r'(?<![A-Za-z0-9])([A-Z]{2,})(?![A-Za-z0-9])')


def _docstrings(source: str) -> list[str]:
    """Return the text of every docstring in *source* (module, class, function)."""
    texts: list[str] = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return texts
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef,
                             ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if (body
                    and isinstance(body[0], ast.Expr)
                    and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                texts.append(body[0].value.value)
    return texts


def _inline_comments(source: str) -> list[str]:
    """Return the text of every # comment in *source*."""
    texts: list[str] = []
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        for tok_type, tok_string, *_ in tokens:
            if tok_type == tokenize.COMMENT:
                texts.append(tok_string.lstrip('#').strip())
    except tokenize.TokenError:
        pass
    return texts


def caps_words_in_file(filepath: Path) -> list[str]:
    """Return a sorted, deduplicated list of all-caps words from *filepath*."""
    source = filepath.read_text(encoding='utf-8')
    all_text = ' '.join(_inline_comments(source) + _docstrings(source))
    return sorted(set(CAPS_RE.findall(all_text)))


def main() -> None:
    root = Path('.')
    py_files = sorted(
        f for f in root.rglob('*.py')
        if '.venv' not in f.parts
    )

    results: dict[str, list[str]] = {}
    for fp in py_files:
        words = caps_words_in_file(fp)
        if words:
            results[str(fp)] = words

    # ------------------------------------------------------------------ output
    print("=" * 70)
    print("FULLY-CAPITALISED WORDS IN COMMENTS / DOCSTRINGS")
    print("=" * 70)
    for filepath, words in results.items():
        print(f"\n{filepath}")
        print(f"  {', '.join(words)}")
    print("\n" + "=" * 70)
    print(f"Total files with caps words: {len(results)}")
    all_words = sorted({w for ws in results.values() for w in ws})
    print(f"Unique caps words across all files ({len(all_words)}):")
    print("  " + ', '.join(all_words))
    print("=" * 70)


if __name__ == '__main__':
    main()
