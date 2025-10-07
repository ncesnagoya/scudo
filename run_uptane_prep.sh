#!/bin/bash
# 実行権限：chmod +x run_uptane_prep.sh

USER="vagrant"
IMAGEREPO="imagerepo"
DIRECTOR="directorrepo"
VEHICLE="vehicle"

clean_imagerepo() {
    ssh ${USER}@${IMAGEREPO} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 imagerepo/run_image_repo.py -c
    "
}

clean_director() {
    ssh ${USER}@${DIRECTOR} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 director/run_director_repo.py -c
    "
}

clean_vehicle() {
    ssh ${USER}@${VEHICLE} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 primary/run_primary.py -c
    "
}

delete_vehicle_targets() {
    ssh ${USER}@${VEHICLE} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 primary/run_primary.py -cm
    "
}

clear_vehicle_targets() {
    ssh ${USER}@${DIRECTOR} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        rm -f /home/vagrant/scudo/director/democar/targets/*
        python3 director/run_director_repo.py -ct
        python3 director/run_director_repo.py -d infotainment_firmware.txt
        python3 director/run_director_repo.py -d2 infotainment_firmware.txt
    "
}

init_metadata_imagerepo() {
    ssh ${USER}@${IMAGEREPO} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo;
        python3 imagerepo/run_image_repo.py -d infotainment_firmware.txt
        python3 imagerepo/run_image_repo.py -d infotainment_firmware.txt
    "
}

usage() {
    cat <<'USAGE'
Usage:
  None  # prep multi (clean + open)
  --prep_single
  --delete
  --delete_single
  --clean
  --clean_single
  --clear_vehicle_targets
  --clear_vehicle_targets_single
  --recovery_from_without_asa
  --recovery_from_rollback_attack
  --recovery_from_mix_and_match_attack
USAGE
}


if [ $# -eq 0 ]; then
    # 実行ターミナルのタイトルをdevelopに設定
    echo -ne "\033]0;develop\007"

    echo ">>>  初期化前ファイル削除"
    clean_imagerepo
    clean_director
    clean_vehicle

    # 引数--clean指定時: 初期化（sessionの終了とターミナルの削除のみ実行）
    python3 run_uptane.py -c
    echo ">>>  初期化 (セッション終了/ターミナル削除)"

    # 引数--open指定時: 新規ターミナルの立ち上げを実行
    python3 run_uptane.py -o
    echo ">>>  新規ターミナルの立ち上げ完了"

    exit 0
fi

case "$1" in
    --prep_single )
        # 実行ターミナルのタイトルをdevelopに設定
        echo -ne "\033]0;develop\007"

        echo ">>>  初期化前ファイル削除"
        python3 imagerepo/run_image_repo.py -c
        python3 director/run_director_repo.py -c
        python3 primary/run_primary.py -c

        # 引数--clean指定時: 初期化（sessionの終了とターミナルの削除のみ実行）
        python3 run_uptane.py -c --vm single
        echo ">>>  初期化 (セッション終了/ターミナル削除)"

        # 引数--open指定時: 新規ターミナルの立ち上げを実行
        python3 run_uptane.py -o --vm single
        echo ">>>  新規ターミナルの立ち上げ完了"

        exit 0
        ;;

    --delete )
        echo ">>>  初期化前ファイル削除"
        clean_imagerepo
        clean_director
        clean_vehicle
        ;;

    --delete_single )
        echo ">>>  初期化前ファイル削除"
        python3 imagerepo/run_image_repo.py -c
        python3 director/run_director_repo.py -c
        python3 primary/run_primary.py -c
        ;;

    --clean )
        echo ">>>  初期化前ファイル削除"
        clean_imagerepo
        clean_director
        clean_vehicle

        python3 run_uptane.py -c
        echo ">>>  初期化 (セッション終了/ターミナル削除)"
        ;;

    --clean_single )
        echo ">>>  初期化前ファイル削除"
        python3 imagerepo/run_image_repo.py -c
        python3 director/run_director_repo.py -c
        python3 primary/run_primary.py -c

        python3 run_uptane.py -c --vm single
        echo ">>>  初期化 (セッション終了/ターミナル削除)"
        ;;

    --clear_vehicle_targets )
        echo ">>>  Directorのtargets情報を削除"
        delete_vehicle_targets
        clear_vehicle_targets
        init_metadata_imagerepo
        python3 director/run_director_repo.py -ct
        ;;

    --clear_vehicle_targets_single )
        echo ">>>  Directorのtargets情報を削除"
        # delete_vehicle_targets
        python3 primary/run_primary.py -cm
        # clear_vehicle_targets
        python3 director/run_director_repo.py -ct
        python3 director/run_director_repo.py -d infotainment_firmware.txt
        python3 director/run_director_repo.py -d2 infotainment_firmware.txt
        # init_metadata_imagerepo
        python3 imagerepo/run_image_repo.py -d infotainment_firmware.txt
        python3 imagerepo/run_image_repo.py -d infotainment_firmware.txt

        python3 director/run_director_repo.py -ct
        ;;

    --recovery_from_without_asa )
        echo ">>>  Arbitrary Software Attack(鍵流出無し)からの回復"
        python3 run_uptane.py --undo_without_key_attack
        ;;

    --recovery_from_rollback_attack )
        echo ">>>  rollback attackからの回復"
        python3 run_uptane.py --undo_rollback_attack
        ;;

    --recovery_from_mix_and_match_attack )
        echo ">>>  mix and match attackからの回復"
        python3 run_uptane.py --undo_mix_and_match_attack
        ;;

    * )
        echo "Invalid option: $1"
        echo usage
        exit 1
        ;;
esac