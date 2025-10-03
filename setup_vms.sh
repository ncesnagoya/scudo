#!/bin/bash

<< COMMENTOUT
VM間の公開鍵を配布する
develop ⇔ imagerepo, director, vehicle
develop → attacker
vehicle → imagerepo, director
COMMENTOUT

set -e
# パッケージのインストール
sudo apt update
sudo apt install -y wmctrl

# 秘密鍵・公開鍵の格納先
KEY_FILE="$HOME/.ssh/id_rsa"

TARGETS=(
    192.168.194.21      # imagerepo
    192.168.194.22      # directorrepo
    192.168.194.23      # vehicle
    192.168.194.24      # attacker
)

if [ ! -f "$KEY_FILE" ]; then
    echo "[INFO] SSH鍵を作成します..."
    ssh-keygen -t rsa -b 4096 -N "" -f "$KEY_FILE"
fi

# 公開鍵を対象VMに配布
for host in "${TARGETS[@]}"; do
    echo "[INFO] 公開鍵を登録: $host"
    ssh-copy-id -i "${KEY_FILE}.pub" vagrant@"$host"
done

# develop VMでconfigファイルを用意
bash setup_vms/setup_config.sh

# hostsの登録
bash setup_vms/setup_hosts.sh
