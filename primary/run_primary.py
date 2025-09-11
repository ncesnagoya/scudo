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

    if args.finddir:
        get_latest_primary_directory()

    if args.timeserver:
        # demo.TIMESERVER_HOST = '192.168.194.20'
        # demo.TIMESERVER_PORT = 30602
        dt.listen()

    if args.test:
        print(dd.convert_metadata_der_to_json("democar", "timestamp"))
        print(dd.convert_metadata_der_to_json("democar", "snapshot"))
        print(dd.convert_metadata_der_to_json("democar", "root"))
        print(dd.convert_metadata_der_to_json("democar", "targets"))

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
    main()
