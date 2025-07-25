# scudo/image_repo/run_image_repo.py
# 環境変数設定：
# echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
# source ~/.bashrc

import sys
import argparse
import os
import uptane
from demo import demo_image_repo as di


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-c", "--clean",
                        help="Remove files created during demo.",
                        action="store_true")
    parser.add_argument("-d", "--delivering",
                        help="delivering_an_update",
                        action="store_true")
    parser.add_argument("-d2", "--delivering2",
                        help="delivering_an_update",
                        action="store_true")
    args = parser.parse_args()

    if args.clean:
        di.clean_slate(repo_dir="image_repo")
        di.add_target_to_imagerepo("image_repo/update.out", "update.out")

    if args.delivering:
        di.init_repo()
        di.delivering_an_update(target="update.out")
        print("delivering実行")

    if args.delivering2:
        di.init_repo()
        di.delivering_an_update(target="update2.txt")
        print("delivering2実行")


if __name__ == "__main__":
    main()
