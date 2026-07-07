'''Line-oriented comparison for prompt revisions.'''

from __future__ import annotations

import difflib
from pathlib import Path

CONSTRAINT_MARKERS = (
    'must',
    'should',
    'never',
    'do not',
    'only',
    'required',
    'avoid',
    'ensure',
    'at most',
    'at least',
    'no more than',
)


def read_revision(path: str | Path) -> str:
    '''Return the UTF-8 text stored at *path*.'''
    return Path(path).read_text(encoding='utf-8')


def normalize_line(line: str) -> str:
    '''Collapse whitespace and case for alignment purposes.'''
    return ' '.join(line.strip().split()).lower()


def is_constraint(line: str) -> bool:
    '''Return whether *line* contains a recognized constraint marker.'''
    lowered = normalize_line(line)
    return any(marker in lowered for marker in CONSTRAINT_MARKERS)


def _entries_for_opcode(tag, old_lines, new_lines, i1, i2, j1, j2):
    entries = []
    if tag == 'equal':
        for offset in range(i2 - i1):
            entries.append(
                {
                    'kind': 'unchanged',
                    'old': old_lines[i1 + offset],
                    'new': new_lines[j1 + offset],
                }
            )
        return entries
    if tag == 'delete':
        for line in old_lines[i1:i2]:
            entries.append({'kind': 'removed', 'old': line, 'new': None})
        return entries
    if tag == 'insert':
        for line in new_lines[j1:j2]:
            entries.append({'kind': 'added', 'old': None, 'new': line})
        return entries
    old_slice = old_lines[i1:i2]
    new_slice = new_lines[j1:j2]
    paired = min(len(old_slice), len(new_slice))
    for offset in range(paired):
        entries.append(
            {
                'kind': 'changed',
                'old': old_slice[offset],
                'new': new_slice[offset],
            }
        )
    for line in old_slice[paired:]:
        entries.append({'kind': 'removed', 'old': line, 'new': None})
    for line in new_slice[paired:]:
        entries.append({'kind': 'added', 'old': None, 'new': line})
    return entries


def _removed_constraints(old_lines, new_lines):
    new_constraints = {normalize_line(line) for line in new_lines if is_constraint(line)}
    removed = []
    for line in old_lines:
        if is_constraint(line) and normalize_line(line) not in new_constraints:
            removed.append(line)
    return removed


def diff_text(old_text: str, new_text: str) -> dict:
    '''Compare two prompt revisions and return a JSON-ready result.'''
    old_lines = old_text.splitlines()
    new_lines = new_text.splitlines()
    matcher = difflib.SequenceMatcher(
        a=[normalize_line(line) for line in old_lines],
        b=[normalize_line(line) for line in new_lines],
        autojunk=False,
    )
    entries = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        entries.extend(_entries_for_opcode(tag, old_lines, new_lines, i1, i2, j1, j2))
    counts = {'unchanged': 0, 'changed': 0, 'removed': 0, 'added': 0}
    for entry in entries:
        counts[entry['kind']] += 1
    return {
        'entries': entries,
        'counts': counts,
        'removed_constraints': _removed_constraints(old_lines, new_lines),
    }


def render_text(result: dict) -> str:
    '''Render a diff result as a compact review transcript.'''
    lines = []
    for entry in result['entries']:
        kind = entry['kind']
        if kind == 'unchanged':
            lines.append('  ' + entry['old'])
        elif kind == 'changed':
            lines.append('~ ' + entry['old'])
            lines.append('~ ' + entry['new'])
        elif kind == 'removed':
            lines.append('- ' + entry['old'])
        else:
            lines.append('+ ' + entry['new'])
    removed = result['removed_constraints']
    if removed:
        lines.append('')
        lines.append('Removed constraints:')
        for line in removed:
            lines.append('- ' + line)
    return chr(10).join(lines)
