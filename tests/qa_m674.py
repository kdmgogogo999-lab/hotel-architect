#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.4 QA 진입점 — tests/m674_ranking_attendance_qa.py 를 그대로 실행한다."""
import runpy, sys
from pathlib import Path
if __name__ == '__main__':
    sys.argv[0] = str(Path(__file__).with_name('m674_ranking_attendance_qa.py'))
    runpy.run_path(sys.argv[0], run_name='__main__')
