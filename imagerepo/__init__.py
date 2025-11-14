"""
image_repo/__init__.py
"""
import sys
import os

from __future__ import unicode_literals

from uptane import demo
from uptane import uptane     # Import before TUF modules; may change tuf.conf values.
import os
from uptane.src.tuf.tuf import formats, conf
from uptane.src.tuf.tuf import repository_tool as rt
import random, string # To generate random strings for Secondary directory names


# # ① プロジェクトルート（scudo/）をモジュールパスに追加
# sys.path.insert(0, os.path.abspath(
#     os.path.join(os.path.dirname(__file__), '..')))

# uptane.WORKING_DIR = os.path.abspath(
#     os.path.join(os.path.dirname(__file__), '..', 'uptane'))

# conf.METADATA_FORMAT = 'der'
