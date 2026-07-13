'''Command line interface for promptdiff.'''

from __future__ import annotations

import argparse
import json
import sys

from .core import diff_text, read_revision, render_text


def build_parser():
    parser = argparse.ArgumentParser(
        prog='promptdiff',
        description='Compare prompt revisions and flag removed constraints.',
    )
    parser.add_argument('old', help='earlier prompt revision')
    parser.add_argument('new', help='later prompt revision')
    parser.add_argument('--json', action='store_true', dest='as_json', help='emit JSON')
    parser.add_argument(
        '--fail-on-removed-constraints',
        action='store_true',
        help='exit with status 2 when constraints disappear',
    )
    parser.add_argument('--version', action='version', version='promptdiff 0.1.0')
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        old_text = read_revision(args.old)
        new_text = read_revision(args.new)
    except OSError as exc:
        print('promptdiff: ' + str(exc), file=sys.stderr)
        return 1
    result = diff_text(old_text, new_text)
    if args.as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(render_text(result))
    if args.fail_on_removed_constraints and result['removed_constraints']:
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
