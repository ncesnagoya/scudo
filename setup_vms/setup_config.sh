#!/bin/bash
# setup_config.sh
# develop VM の ~/.ssh/config を作成
set -eux

CONFIG_FILE="$HOME/.ssh/config"

# SSH config を追記
cat >> "$CONFIG_FILE" <<EOF
Host imagerepo 
  HostName 192.168.194.21
  User vagrant
  IdentityFile ~/.ssh/id_rsa

Host directorrepo
  HostName 192.168.194.22
  User vagrant
  IdentityFile ~/.ssh/id_rsa

Host vehicle
  HostName 192.168.194.23
  User vagrant
  IdentityFile ~/.ssh/id_rsa

Host attacker
  HostName 192.168.194.24
  User vagrant
  IdentityFile ~/.ssh/id_rsa
EOF

# パーミッション設定
chmod 600 "$CONFIG_FILE"

echo "[INFO] ~/.ssh/config を作成しました。"
