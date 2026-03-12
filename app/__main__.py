"""
允许使用 python -m app 运行 CLI 工具
"""

from app.cli import main
import sys

if __name__ == '__main__':
    sys.exit(main())
