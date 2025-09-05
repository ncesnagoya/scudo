# scudo/image_repo/run_image_repo.py
# 環境変数設定：
# echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
# source ~/.bashrc

import argparse
import os
from demo import demo_image_repo as di
from xmlrpc.client import ServerProxy
import demo


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-i", "--init",
                        help="init image repository.", action="store_true")
    parser.add_argument("-d", "--delivering",
                        nargs="?", const="firmware.img",
                        help="delivering_an_update")
    args = parser.parse_args()

    if args.init:
        di.clean_slate(repo_dir="imagerepo")

    if args.delivering:
        server = ServerProxy(
            f"http://{demo.IMAGE_REPO_SERVICE_HOST}:{demo.IMAGE_REPO_SERVICE_PORT}/RPC2",
            allow_none=True)

        # targets追加
        server.delivering_an_update(args.delivering)
        print("delivering実行")


if __name__ == "__main__":
    main()
