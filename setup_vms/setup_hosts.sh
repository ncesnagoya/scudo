#!/bin/bash
# setup_hosts.sh
set -eux

DEVELOP="192.168.194.20 develop"
IMAGEREPO="192.168.194.21 imagerepo"
DIRECTOR="192.168.194.22 directorrepo"
VEHICLE="192.168.194.23 vehicle"
ATTACKER="192.168.194.24 attacker"

TARGETS=(
    192.168.194.20  # develop
    192.168.194.21  # imagerepo
    192.168.194.22  # directorrepo
    192.168.194.23  # vehicle
    192.168.194.24  # attacker
)

for host in "${TARGETS[@]}"; do
    echo "[INFO] ${host} に hosts を登録します..."

    # VMごとに追加する内容を条件分岐で指定
    if [ "$host" == "192.168.194.20" ]; then
        ENTRIES=("$IMAGEREPO" "$DIRECTOR" "$VEHICLE" "$ATTACKER")
        for line in "${ENTRIES[@]}"; do
            [ -z "${line}" ] && continue
            # 重複チェックして追記（sudo を使う）
            grep -qxF "${line}" /etc/hosts || echo "${line}" | sudo tee -a /etc/hosts > /dev/null
        done
    else
        if [ "$host" == "192.168.194.23" ]; then
            ENTRIES=("$DEVELOP" "$IMAGEREPO" "$DIRECTOR" "$ATTACKER")
        elif [ "$host" == "192.168.194.24" ]; then
            ENTRIES=("$DEVELOP")
        else
            echo "[WARN] ${host} の登録内容が定義されていません"
            continue
        fi

        for line in "${ENTRIES[@]}"; do
            [ -z "${line}" ] && continue
            # 重複チェックして追記（sudo を使う）
            ssh ${SSH_OPTS} vagrant@"${host}" \
                "grep -qxF '${line}' /etc/hosts || echo '${line}' | sudo tee -a /etc/hosts > /dev/null"
        done

        echo "[INFO] ${host} の /etc/hosts 更新完了 (remote)"
    fi
done

echo "[INFO] VMの /etc/hosts 登録が完了しました。"
