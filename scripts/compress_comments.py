"""compress_comments.py - Collapse every multi-line comment to a single line. Three transforms are applied to every .py file (excluding .venv): 1. Multi-line triple-quoted docstrings -> single-line docstring. 2. # separator bars (10+ dashes/equals) -> removed entirely. 3. Runs of 2+ consecutive # comment lines -> merged into one # line. Usage ----- python scripts/compress_comments.py"""

import re
from pathlib import Path


def _collapse_triple_quoted(source: str) -> str:
    """Replace every multi-line triple-quoted string with a one-liner."""
    def replace(m: re.Match) -> str:
        s = m.group(0)
        if '\n' not in s:
            return s
        q = s[:3]
        q_char = q[0]
        inner = s[3:-3]
        one_line = ' '.join(inner.split())
        # A docstring must not end with the same quote char; add a trailing space to prevent the closing triple-quote from being mis-parsed.
        if one_line.endswith(q_char):
            one_line += ' '
        return f'{q}{one_line}{q}'

    return re.sub(r'""".*?"""|\'\'\'.*?\'\'\'', replace, source, flags=re.DOTALL)


def _remove_separator_lines(source: str) -> str:
    """Delete pure # separator bars (10 or more consecutive - or = chars)."""
    return re.sub(
        r'^[ \t]*#[ \t]*[-=]{10,}[ \t]*\n', '', source, flags=re.MULTILINE
    )


def _merge_comment_runs(source: str) -> str:
    """Merge runs of 2+ consecutive # comment lines into one # line."""
    def merge(m: re.Match) -> str:
        indent, parts = '', []
        for line in m.group(0).split('\n'):
            hit = re.match(r'^([ \t]*)#[ \t]*(.*)', line)
            if hit:
                if not indent:
                    indent = hit.group(1)
                text = hit.group(2).strip()
                if text:
                    parts.append(text)
        return f'{indent}# {" ".join(parts)}\n' if parts else ''

    return re.sub(r'(?:^[ \t]*#[^\n]*\n){2,}', merge, source, flags=re.MULTILINE)


def compress_file(path: Path) -> bool:
    """Apply all three transforms to *path*. Returns True if the file changed."""
    original = path.read_text(encoding='utf-8')
    result = _collapse_triple_quoted(original)
    result = _remove_separator_lines(result)
    result = _merge_comment_runs(result)
    if result != original:
        path.write_text(result, encoding='utf-8')
        return True
    return False


_SKIP = {'find_caps_in_comments.py'}


def main() -> None:
    root = Path('.')
    files = sorted(
        f for f in root.rglob('*.py')
        if '.venv' not in f.parts and f.name not in _SKIP
    )
    changed = 0
    for f in files:
        if compress_file(f):
            print(f'  compressed  {f}')
            changed += 1
        else:
            print(f'  unchanged   {f}')
    print(f'\n{changed}/{len(files)} files modified.')


if __name__ == '__main__':
    main()
