# scudo/image_repo/run_image_repo.py
# 環境変数設定：
# echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
# source ~/.bashrc

import os
import argparse
import glob
import demo
from demo import demo_primary as dp
from demo import demo_secondary as ds
from shutil import rmtree
import demo.demo_timeserver as dt
from demo import demo_director as dd
from xmlrpc.client import ServerProxy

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
    parser.add_argument("-i", "--init", help="init primary",
                        action="store_true")
    parser.add_argument("-ts", "--timeserver", action="store_true",
                        help='initialize the timeserver')
    parser.add_argument("-dt", "--delete_target", action="store_true",
                        help='delete to target')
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
        # secondaryのディレクトリ削除
        pattern = os.path.join(
            demo.SECONDARY_SERVER_DIR, ds.CLIENT_DIRECTORY_PREFIX + '*')
        dirs_to_delete = glob.glob(pattern)

        for path in dirs_to_delete:
            if os.path.isfile(path):
                os.remove(path)
                print(f"Deleted file: {path}")
            elif os.path.isdir(path):
                rmtree(path)
                print(f"Deleted directory: {path}")

        # uptane/demo/pinned.json_primary_ML1voでもで使用したpinned.jsonの削除
        pattern = os.path.join(
            demo.DEMO_DIR, "pinned.json_" + '*')
        dirs_to_delete = glob.glob(pattern)

        for path in dirs_to_delete:
            if os.path.isfile(path):
                os.remove(path)
                print(f"Deleted file: {path}")
            elif os.path.isdir(path):
                rmtree(path)
                print(f"Deleted directory: {path}")

        # # Director削除
        # base_dir = 'director'
        # dirs_to_delete = ['111', '112', '113', 'democar']

        # for name in dirs_to_delete:
        #     path = os.path.join(base_dir, name)
        #     if os.path.isfile(path):
        #         os.remove(path)
        #         print(f"Deleted file: {path}")
        #     elif os.path.isdir(path):
        #         rmtree(path)
        #         print(f"Deleted directory: {path}")

        # # Image削除
        # base_dir = 'imagerepo'
        # dirs_to_delete = ['metadata', 'metadata.staged', 'targets']

        # for name in dirs_to_delete:
        #     path = os.path.join(base_dir, name)
        #     if os.path.isfile(path):
        #         os.remove(path)
        #         print(f"Deleted file: {path}")
        #     elif os.path.isdir(path):
        #         rmtree(path)
        #         print(f"Deleted directory: {path}")

    if args.update:
        # update毎にtargetファイルを削除
        delete_target()

        primary_server = ServerProxy(
            f"http://{demo.PRIMARY_SERVER_HOST}:30701/RPC2",
            allow_none=True)

        primary_server.update_cycle()
        print("primaryECU updated")

    if args.init:
        dp.clean_slate()
        primary_server = ServerProxy(
            f"http://{demo.PRIMARY_SERVER_HOST}:30701/RPC2",
            allow_none=True)

        primary_server.update_cycle()

    if args.timeserver:
        # demo.TIMESERVER_HOST = '192.168.194.20'
        # demo.TIMESERVER_PORT = 30602
        dt.listen()

    if args.delete_target:
        delete_target()


def delete_target():
    # primary側のtrgetsを削除
    for targets_dir in glob.glob("primary/temp_*/targets"):
        for entry in os.listdir(targets_dir):
            path = os.path.join(targets_dir, entry)
            if os.path.isfile(path) or os.path.islink(path):
                os.remove(path)
            elif os.path.isdir(path):
                rmtree(path)

    # secondary側のtrgetsを削除
    patterns = [
        "secondary/temp_*/*.bin",
        "secondary/temp_*/*.img",
        "secondary/temp_*/*.txt",
        ]
    for pattern in patterns:
        for targets_dir in glob.glob(pattern):
            if os.path.isfile(targets_dir) or os.path.islink(targets_dir):
                os.remove(targets_dir)
            elif os.path.isdir(targets_dir):
                rmtree(targets_dir)


if __name__ == "__main__":
    main()
