# scudo/image_repo/run_image_repo.py
# 環境変数設定：
# echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
# source ~/.bashrc

import argparse
import demo
from demo import demo_secondary as ds
from xmlrpc.client import ServerProxy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-u", "--update", help="delivering_an_update",
                        action="store_true")
    parser.add_argument("-u2", "--update2", help="delivering_an_update",
                        action="store_true")
    parser.add_argument("-i", "--init", help="init secondary",
                        action="store_true")
    parser.add_argument("-i2", "--init2", help="init secondary2",
                        action="store_true")
    args = parser.parse_args()

    if args.update:
        secondary_server = ServerProxy(
            f"http://{demo.SECONDARY_SERVER_HOST}:{demo.SECONDARY_SERVER_DEFAULT_PORT}/RPC2",
            allow_none=True)

        secondary_server.update_cycle()
        print(">>>  secondaryECU updated")

    if args.update2:
        secondary_server = ServerProxy(
            f"http://{demo.SECONDARY_SERVER_HOST}:30802/RPC2",
            allow_none=True)

        secondary_server.update_cycle()
        print(">>>  secondaryECU updated")

    if args.init:
        ds.clean_slate()
        secondary_server = ServerProxy(
            f"http://{demo.SECONDARY_SERVER_HOST}:30801/RPC2",
            allow_none=True)

    if args.init2:
        ds.clean_slate(ecu_serial='TCU2democar')
        secondary_server = ServerProxy(
            f"http://{demo.SECONDARY_SERVER_HOST}:30801/RPC2",
            allow_none=True)


if __name__ == "__main__":
    main()
