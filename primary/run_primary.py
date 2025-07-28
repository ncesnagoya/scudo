# scudo/image_repo/run_image_repo.py
# 環境変数設定：
# echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
# source ~/.bashrc

import sys
import os
import argparse
import glob
import uptane
import demo
from demo import demo_primary as dp
from shutil import rmtree
import demo.demo_timeserver as dt
import uptane.clients
import uptane.common
import tuf
import time
from uptane.clients import primary

demo.TIMESERVER_HOST = '192.168.194.20'
demo.TIMESERVER_PORT = 30601


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-c", "--clean", action="store_true",
                        help="Clean and initialize the environment.")
    parser.add_argument("-u", "--update", help="delivering_an_update",
                        action="store_true")
    parser.add_argument("-i", "--initdir", help="create directory",
                        action="store_true")
    parser.add_argument("-f", "--finddir", help="find latest primary directory",
                        action="store_true")
    parser.add_argument('--dir', type=str,
                        help='Use specific CLIENT_DIRECTORY')
    parser.add_argument("-ts", "--timeserver", action="store_true",
                        help='initialize the timeserver')
    parser.add_argument("-t", "--test", action="store_true",
                        help='')
    parser.add_argument("-d", "--download", action="store_true",
                        help='httpで他VMからファイルをダウンロード')
    args = parser.parse_args()

    if args.clean:
        print(os.getcwd())
        # os.chdir("primary")
        pattern = os.path.join(
            demo.PRIMARY_SERVER_DIR, dp.CLIENT_DIRECTORY_PREFIX + '*')
        dirs_to_delete = glob.glob(pattern)

        for path in dirs_to_delete:
            if os.path.isfile(path):
                os.remove(path)
                print(f"Deleted file: {path}")
            elif os.path.isdir(path):
                rmtree(path)
                print(f"Deleted directory: {path}")

    if args.update:
        # # --update時に--dirが必須なので、ここでまとめて扱う
        # print(args.dir)
        # if not args.dir:
        #     raise ValueError(
        #         "CLIENT_DIRECTORY must be specified via --dir before --update.")

        # dp.CLIENT_DIRECTORY = args.dir
        # print(f"Using CLIENT_DIRECTORY: {dp.CLIENT_DIRECTORY}")

        # dp.init_primary(dp.CLIENT_DIRECTORY)
        dp.update_cycle()
        print("primaryECU updated")

    if args.initdir:
        dp.clean_slate()
        dp.update_cycle()

    if args.finddir:
        get_latest_primary_directory()

    if args.timeserver:
        demo.TIMESERVER_HOST = '192.168.194.20'
        demo.TIMESERVER_PORT = 30601
        dt.listen()

    if args.test:
        print()

    if args.download:
        print("download実行")
        dp.download_file(
            server_url="http://192.168.194.21:30301",
            remote_path="/home/vagrant/scudo/image_repo/metadata/root.der",
            local_path="/home/vagrant/scudo/primary/image_repo/current"
        )
        data = dp.download_file_http("http://192.168.194.21:30301/metadata/root.der")
        print(data)

        # DirectorRepoからもダウンロードする
        dp.download_file(
            server_url="http://192.168.194.22:30401",  # ←DirectorRepoのXML-RPCサーバがこのポートで立っている前提
            remote_path="/home/vagrant/scudo/director_repo/democar/metadata/root.der",
            local_path="/home/vagrant/scudo/director_repo/democar/metadata/root.der"
        )
        # key_timeserver_pub = demo.import_public_key('timeserver')


def get_latest_primary_directory():
    pattern = os.path.join(
        demo.PRIMARY_SERVER_DIR, dp.CLIENT_DIRECTORY_PREFIX + '*')
    dirs = glob.glob(pattern)
    if not dirs:
        raise FileNotFoundError(
            dp.CLIENT_DIRECTORY_PREFIX, "プレフィックスのディレクトリが見つかりません。")
    # 最新の（最も新しく作成された）ディレクトリを選ぶ
    latest_dir = max(dirs, key=os.path.getctime)
    # print文で最新の1行だけを返す
    print(latest_dir)


if __name__ == "__main__":
    # dp.clean_slate()
    main()
