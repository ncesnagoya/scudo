# scudo/image_repo/run_image_repo.py
# 環境変数設定：
# echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
# source ~/.bashrc

import os
import argparse
from demo import demo_director as dd
from xmlrpc.client import ServerProxy
import demo


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-i", "--init",
                        help="init director repository",
                        action="store_true")
    parser.add_argument("-d", "--delivering", type=str,
                        help="delivering_an_update")
    args = parser.parse_args()

    if args.init:
        dd.clean_slate()

    if args.delivering:
        # dd.delivering_an_update('TCUdemocar', target="update.out")
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)

        # targets追加(Python の XML-RPCでは位置引数のみ。キーワード引数はサポート外)
        server.delivering_an_update('TCUdemocar', 'democar', args.delivering)
        print("delivering実行")


if __name__ == "__main__":
    main()
