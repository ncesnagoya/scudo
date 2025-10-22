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


def delete_target():
    # primary側のtrgetsを削除
    for targets_dir in glob.glob("primary/temp_*/targets"):
        for entry in os.listdir(targets_dir):
            path = os.path.join(targets_dir, entry)
            if os.path.isfile(path) or os.path.islink(path):
                os.remove(path)
                print("[delete]", path)
            elif os.path.isdir(path):
                rmtree(path)
                print("[delete]", path)

    # secondary側のtrgetsを削除
    dirs = ["secondary/temp_*/*", "secondary/temp_*/unverified_targets/*"]
    exts = ("bin", "img", "txt")
    for d in dirs:
        for ext in exts:
            for targets_dir in glob.glob(f"{d}.{ext}"):
                if os.path.isfile(targets_dir) or os.path.islink(targets_dir):
                    os.remove(targets_dir)
                    print("[delete]", targets_dir)
                elif os.path.isdir(targets_dir):
                    rmtree(targets_dir)
                    print("[delete]", targets_dir)


def clean_metadata():
    # primary側のmetadataを削除
    dirs = [
        "primary/temp_*/metadata/director/current/*",
        "primary/temp_*/metadata/imagerepo/current/*",
        "primary/temp_*/metadata/director_targets.der",
        "primary/temp_*/metadata/full_metadata_archive.zip"
        ]
    for dir in dirs:
        for d in glob.glob(dir):
            if os.path.isdir(d):
                for entry in os.listdir(d):
                    path = os.path.join(d, entry)
                    if os.path.isfile(path):
                        os.remove(path)
                        print("[delete]", path)
                    elif os.path.isdir(path):
                        # 再帰的に空にする
                        for root, _, files in os.walk(path):
                            for f in files:
                                os.remove(os.path.join(root, f))
                                print("[delete]", path)

            elif os.path.isfile(d):
                # ファイルならそのまま削除
                os.remove(d)
                print("[delete]", d)

    # secondary側のmetadataを削除
    dirs = [
        "secondary/temp_*/metadata/director/current/*",
        "secondary/temp_*/metadata/imagerepo/current/*",
        "secondary/temp_*/unverified/director/metadata/*",
        "secondary/temp_*/unverified/imagerepo/metadata/*",
        "secondary/temp_*/metadata/metadata_archive.zip"
        ]
    for dir in dirs:
        for d in glob.glob(dir):
            if os.path.isdir(d):
                for entry in os.listdir(d):
                    path = os.path.join(d, entry)
                    if os.path.isfile(path):
                        os.remove(path)
                        print("[delete]", path)
                    elif os.path.isdir(path):
                        # 再帰的に空にする
                        for root, _, files in os.walk(path):
                            for f in files:
                                os.remove(os.path.join(root, f))
                                print("[delete]", path)

            elif os.path.isfile(d):
                # ファイルならそのまま削除
                os.remove(d)
                print("[delete]", d)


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
    parser.add_argument("-cm", "--clean_metadata", action="store_true",
                        help="Clean and initialize the environment.")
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

    if args.clean_metadata:
        clean_metadata()
        delete_target()

    if args.update:
        # update毎にtargetファイルを削除
        delete_target()

        primary_server = ServerProxy(
            f"http://{demo.PRIMARY_SERVER_HOST}:30701/RPC2",
            allow_none=True)

        primary_server.update_cycle()
        print(">>>  primaryECU updated")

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


if __name__ == "__main__":
    main()
