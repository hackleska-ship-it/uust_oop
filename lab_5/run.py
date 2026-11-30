"""Запуск ЛР5 из редактора с видимым выводом в окне."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run import main

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "5"]
    sys.exit(main())
