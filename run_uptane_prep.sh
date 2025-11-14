#!/bin/bash
# 実行権限：chmod +x run_uptane_prep.sh

chmod +x *.sh

USER="vagrant"
IMAGEREPO="imagerepo"
DIRECTOR="directorrepo"
VEHICLE="vehicle"
TARGET="firmware.img"

# 共通のPYTHONPATH
PYTHONPATH="/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf"

add_target_to_director() {
    echo ">>>  artifactsをuptaneリポジトリに追加します"
    echo "put oem_repo/${TARGET} /home/vagrant/scudo/director/${TARGET}" | \
    sftp ${USER}@${DIRECTOR} 
    # SSH接続不可の場合の処理
    if [ $? -ne 0 ]; then
        echo "oem_repo/${TARGET}をdirectorリポジトリに保存します"
        cp oem_repo/${TARGET} /home/vagrant/scudo/director/${TARGET}
    fi
}

exec_command() {
    local target_host="$1"
    shift # 最初の引数（ホスト）を除外
    local commands=("$@")

    if [ "$target_host" = "local" ]; then
        for cmd in "${commands[@]}"; do
            eval "$cmd" >/dev/null 2>&1 || echo "[WARN] コマンド失敗: $cmd"
        done
    else
        echo ">>> SSH available: executing on ${target_host}"
        ssh "${USER}@${target_host}" bash -s <<EOF
echo 'Connected to ${target_host}';
export PYTHONPATH=${PYTHONPATH};
cd ~/scudo;
$(printf '%s\n' "${commands[@]}")
EOF
    fi
}

clean_imagerepo() {
    exec_command "${IMAGEREPO}" "python3 imagerepo/run_image_repo.py -c" \
        "find ./imagerepo -type f \( -name '*.img' -o -name '*.bin' -o -name '*.txt' \) -delete 2> /dev/null"
}

clean_imagerepo_local() {
    exec_command "local" "python3 imagerepo/run_image_repo.py -c" \
        "find ./imagerepo -type f \( -name '*.img' -o -name '*.bin' -o -name '*.txt' \) -delete 2> /dev/null"
}

clean_director() {
    exec_command "${DIRECTOR}" "python3 director/run_director_repo.py -c" \
        "find ./director -type f \( -name '*.img' -o -name '*.bin' -o -name '*.txt' \) -delete 2> /dev/null"
}

clean_director_local() {
    exec_command "local" "python3 director/run_director_repo.py -c" \
        "find ./director -type f \( -name '*.img' -o -name '*.bin' -o -name '*.txt' \) -delete 2> /dev/null"
}

clean_vehicle() {
    exec_command "${VEHICLE}" "python3 primary/run_primary.py -c"
}

clean_vehicle_local() {
    exec_command "local" "python3 primary/run_primary.py -c"
}

delete_vehicle_targets() {
    exec_command "${VEHICLE}" "python3 primary/run_primary.py -cm"
}

delete_vehicle_targets_local() {
    exec_command "local" "python3 primary/run_primary.py -cm"
}

clear_vehicle_targets() {
    exec_command "${DIRECTOR}" \
        "python3 director/run_director_repo.py -ct" \
        "python3 director/run_director_repo.py -d infotainment_firmware.txt" \
        "python3 director/run_director_repo.py -d2 infotainment_firmware.txt"
}

clear_vehicle_targets_local() {
    exec_command "local" \
        "python3 director/run_director_repo.py -ct" \
        "python3 director/run_director_repo.py -d infotainment_firmware.txt" \
        "python3 director/run_director_repo.py -d2 infotainment_firmware.txt"
}

init_metadata_imagerepo() {
    python3 imagerepo/run_image_repo.py -d infotainment_firmware.txt
    python3 imagerepo/run_image_repo.py -d infotainment_firmware.txt
}

usage() {
    cat <<'USAGE'
Usage:
  None: Initialization (SSH/local)
  --delete: Delete metadatas and artifacts (SSH/local)
  --clean: Delete metadatas, end session and delete the terminals  (SSH/local)
  --clear_vehicle_targets: Clear vehicle directorrepo's targets  (SSH/local)
  --recovery_from_without_asa: Recovery from Arbitrary Software Attack (non key)
  --recovery_from_rollback_attack: Recovery from Rollback attack
  --recovery_from_mix_and_match_attack: Recovery from Mix and match attack
USAGE
}

if [ $# -eq 0 ]; then
    if grep -q "localhost" uptane/demo/pinned.json ; then
        # 実行ターミナルのタイトルをdevelopに設定
        echo -ne "\033]0;develop\007"

        echo ">>>  初期化前ファイル削除"
        clean_imagerepo_local
        clean_director_local
        clean_vehicle_local

        # 引数--clean指定時: 初期化（sessionの終了とターミナルの削除のみ実行）
        python3 run_uptane.py -c --vm single
        echo ">>>  初期化 (セッション終了/ターミナル削除)"

        # 引数--open指定時: 新規ターミナルの立ち上げを実行
        python3 run_uptane.py -o --vm single
        echo ">>>  新規ターミナルの立ち上げ完了"

        exit 0
    else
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
fi

case "$1" in
    --delete )
        if grep -q "localhost" uptane/demo/pinned.json ; then
            echo ">>>  初期化前ファイル削除"
            clean_imagerepo_local
            clean_director_local
            clean_vehicle_local
        else
            echo ">>>  初期化前ファイル削除"
            clean_imagerepo
            clean_director
            clean_vehicle
        fi
        ;;

    --clean )
        if grep -q "localhost" uptane/demo/pinned.json ; then
            echo ">>>  初期化前ファイル削除"
            clean_imagerepo_local
            clean_director_local
            clean_vehicle_local

            python3 run_uptane.py -c --vm single
            echo ">>>  初期化 (セッション終了/ターミナル削除)"
        else
            echo ">>>  初期化前ファイル削除"
            clean_imagerepo
            clean_director
            clean_vehicle

            python3 run_uptane.py -c
            echo ">>>  初期化 (セッション終了/ターミナル削除)"
        fi
        ;;

    --clear_vehicle_targets )
        if grep -q "localhost" uptane/demo/pinned.json ; then
            echo ">>>  Directorのtargets情報を削除"
            delete_vehicle_targets_local
            clear_vehicle_targets_local
            TARGET="infotainment_firmware.txt"
            add_target_to_director
          
            init_metadata_imagerepo
            # bash ./run_uptane.sh --update
            python3 director/run_director_repo.py -ct
        else
            echo ">>>  Directorのtargets情報を削除"
            delete_vehicle_targets
            clear_vehicle_targets
            TARGET="infotainment_firmware.txt"
            add_target_to_director

            init_metadata_imagerepo
            python3 director/run_director_repo.py -ct
        fi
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
        usage
        exit 1
        ;;
esac