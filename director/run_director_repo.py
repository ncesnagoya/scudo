# scudo/image_repo/run_image_repo.py
# 環境変数設定：
# echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
# source ~/.bashrc

import os
import argparse
from demo import demo_director as dd
from xmlrpc.client import ServerProxy
import demo
from shutil import rmtree


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-i", "--init", action="store_true",
                        help="init director repository")
    parser.add_argument("-d", "--delivering",
                        nargs="?", const="firmware.img",
                        help="delivering_an_update")
    parser.add_argument("-d2", "--delivering2",
                        nargs="?", const="firmware.img",
                        help="delivering_an_update")
    parser.add_argument("-ct", "--clear_vehicle_targets", action="store_true",
                        help="clear_vehicle_targets")
    parser.add_argument("-c", "--clean", action="store_true",
                        help="Clean and initialize the environment.")
    parser.add_argument("-dtj", "--der_to_json", nargs="?",
                        help="init director repository")
    parser.add_argument("-jtd", "--json_to_der", nargs="?",
                        help="init director repository")
    parser.add_argument("--backup", action="store_true",
                        help="backup metadata")
    parser.add_argument("--create", action="store_true",
                        help="create metadata")
    args = parser.parse_args()

    vin = 'democar'

    if args.init:
        dd.clean_slate()

    # secondaryAのメタデータ作成
    if args.delivering:
        # dd.delivering_an_update('TCUdemocar', target="update.out")
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)

        # targets追加(Python の XML-RPCでは位置引数のみ。キーワード引数はサポート外)
        server.delivering_an_update('TCUdemocar', vin, args.delivering)
        print(">>>  SecondaryAのメタデータ作成完了")

    # secondaryBのメタデータ作成
    if args.delivering2:
        # dd.delivering_an_update('TCUdemocar', target="update.out")
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)

        # targets追加(Python の XML-RPCでは位置引数のみ。キーワード引数はサポート外)
        server.delivering_an_update('TCU2democar', vin, args.delivering2)
        print(">>>  SecondaryBのメタデータ作成完了")

    if args.clear_vehicle_targets:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.clear_vehicle_targets(vin)
        server.write_director_repo(vin)
        print(">>>  Director repositoryのtargetsを削除しました")

    if args.clean:
        base_dir = 'director'
        dirs_to_delete = ['111', '112', '113', 'democar']

        for name in dirs_to_delete:
            path = os.path.join(base_dir, name)
            if os.path.isfile(path):
                os.remove(path)
                print(f"Deleted file: {path}")
            elif os.path.isdir(path):
                rmtree(path)
                print(f"Deleted directory: {path}")

    if args.der_to_json:
        dd.convert_metadata_der_to_json(vin, args.der_to_json)
        print(f"{vin}の{args.der_to_json}.derを.jsonに変換")

    if args.json_to_der:
        dd.convert_metadata_json_to_der(vin, args.json_to_der)
        print(f"{vin}の{args.json_to_der}.jsonを.derに変換")

    # メタデータのバックアップ
    if args.backup:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.backup_metadata(vin)
        print(">>>  メタデータをバックアップしました")

    # メタデータの更新
    if args.create:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.write_director_repo(vin)
        print(">>>  メタデータ作成し、更新しました")


if __name__ == "__main__":
    main()
