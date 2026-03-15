#!/usr/bin/env python3
"""
Bitcoin Price Prediction System v2.0
نظام التنبؤ بسعر البيتكوين

Author  : Hayder Odhafa (حيدر عذافة)
GitHub  : https://github.com/Hayder-IRAQ
Version : 2.0
License : MIT
"""
import sys
import argparse


def main():
    parser = argparse.ArgumentParser(
        description='نظام التنبؤ بسعر البيتكوين v2.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
أمثلة:
  python main.py              # تشغيل CLI
  python main.py --web        # تشغيل واجهة الويب
  python main.py --json       # إخراج JSON
  python main.py -v           # تفاصيل موسعة
        """
    )

    parser.add_argument(
        '--web',
        action='store_true',
        help='تشغيل واجهة الويب'
    )

    parser.add_argument(
        '--port',
        type=int,
        default=5000,
        help='منفذ واجهة الويب (افتراضي: 5000)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='عرض تفاصيل موسعة'
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help='إخراج JSON'
    )

    args = parser.parse_args()

    if args.web:
        from ui.web import run_server
        run_server(port=args.port)
    else:
        from ui.cli import main as cli_main
        # تمرير الوسائط لـ CLI
        sys.argv = ['cli'] + (['--verbose'] if args.verbose else []) + (['--json'] if args.json else [])
        sys.exit(cli_main())


if __name__ == '__main__':
    main()