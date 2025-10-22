# scudo/image_repo/run_image_repo.py
# 環境変数設定：
# echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
# source ~/.bashrc

import argparse
import demo
from xmlrpc.client import ServerProxy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-nk", "--without_key_attack",
                        help="Arbitrary software attack(without key)",
                        nargs="?", const="firmware.img")
    # parser.add_argument("-unk", "--undo_without_key_attack",
    #                     help="undo Arbitrary software attack(without key)",
    #                     nargs="?", const="firmware.img")
    parser.add_argument("-dk", "--director_key_attack",
                        help="Arbitrary software attack(director key)",
                        nargs="?", const="firmware.img")
    parser.add_argument("-ik", "--imagerepo_key_attack",
                        help="undo Arbitrary software attack(imagerepo key)",
                        nargs="?", const="firmware.img")
    parser.add_argument("-r", "--rollback_attack", action="store_true",
                        help="rollback_attack")
    # parser.add_argument("-ur", "--undo_rollback_attack", action="store_true",
    #                     help="undo rollback_attack")
    parser.add_argument("-m", "--mix_and_match_attack",
                        help="mix and match attack",
                        nargs="?", const="firmware.img")
    # parser.add_argument("-um", "--undo_mix_and_match_attack",
    #                     help="undo mix and match attack",
    #                     nargs="?", const="firmware.img")
    args = parser.parse_args()

    vin = 'democar'
    ecu_serial = 'TCUdemocar'

    if args.without_key_attack:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.sign_without_compromised_keys_attack(
            vin, args.without_key_attack)
        print("Arbitrary software attack(鍵流出なし)改ざん完了")

    # if args.undo_without_key_attack:
    #     server = ServerProxy(
    #         f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
    #         allow_none=True)
    #     server.undo_sign_without_compromised_keys_attack(
    #         vin, args.undo_without_key_attack)
    #     print("Arbitrary software attack(鍵流出なし)改ざんからの回復")

    if args.director_key_attack:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.add_eviltarget_and_write_to_live(
            ecu_serial, args.director_key_attack)
        print("Arbitrary software attack(director鍵流出)改ざん完了")

    if args.imagerepo_key_attack:
        server = ServerProxy(
            f"http://{demo.IMAGE_REPO_SERVICE_HOST}:{demo.IMAGE_REPO_SERVICE_PORT}/RPC2",
            allow_none=True)
        server.add_eviltarget_and_write_to_live(args.imagerepo_key_attack)
        print("Arbitrary software attack(imagerepo鍵流出)改ざん完了")

    # rollback attack
    if args.rollback_attack:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        # # メタデータのバックアップ
        # server.backup_metadata(vin)
        # # メタデータの更新
        # server.write_director_repo(vin)

        # # primaryECUの更新
        # primary_server = ServerProxy(
        #     f"http://{demo.PRIMARY_SERVER_HOST}:30701/RPC2", allow_none=True)
        # primary_server.update_cycle()

        # メタデータのバージョンダウン
        server.replay_metadata(vin)
        print("replay攻撃完了")

    # # rollback attackからの回復
    # if args.undo_rollback_attack:
    #     server = ServerProxy(
    #         f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
    #         allow_none=True)
    #     server.restore_metadata(vin)
    #     print("replayからの回復")

    # mix and match attackからの回復
    if args.mix_and_match_attack:
        # iserver = ServerProxy(
        #     f"http://{demo.IMAGE_REPO_SERVICE_HOST}:{demo.IMAGE_REPO_SERVICE_PORT}/RPC2",
        #     allow_none=True)
        # # imagerepo更新ファイルの準備(デフォルトimage: firmware.img)
        # iserver.delivering_an_update()
        # iserver.delivering_an_update("firmware2.img")

        dserver = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        # # director更新ファイルの準備(デフォルトimage: firmware.img)
        # dserver.delivering_an_update(ecu_serial, vin)
        # dserver.delivering_an_update("TCU2democar", vin, "firmware2.img")

        # directorに対してmix and match攻撃を実行
        dserver.mix_and_match_attack(args.mix_and_match_attack)
        print("mix and match攻撃完了")

    # # mix and match attackからの回復
    # if args.undo_mix_and_match_attack:
    #     server = ServerProxy(
    #         f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
    #         allow_none=True)
    #     server.undo_mix_and_match_attack(args.undo_mix_and_match_attack)
    #     print("mix and match攻撃からの回復")


if __name__ == "__main__":
    main()
