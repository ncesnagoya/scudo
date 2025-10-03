#!/bin/bash
# 実行権限：chmod +x run_scudo_prep.sh

# set -e
chmod +x *.sh

# attacker VM の攻撃用スクリプトの実行権限を変更
ssh vagrant@attacker "
    echo 'SSH connection OK';
    hostname;
    export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
    cd ~/scudo/attacker; 
    chmod +x *.sh
"

# すべてのターミナル立ち上げとUptaneサーバー起動
./run_uptane_prep.sh
sleep 3

# in-toto初期化
echo ">>>  in-totoの初期化"
./run_intoto_prep.sh

case "$1" in
    --killwindows )
        # 終了したいターミナルタイトル一覧
        TITLES=("timeserver" "imagerepo" "director" "primary" "secondary_a" "secondary_b" "attacker")

        for title in "${TITLES[@]}"; do
            echo "Stopping terminals with title: $title"
            # タイトルに一致する gnome-terminal を全て終了
            pkill -f "gnome-terminal.*$title"
        done
        ;;
esac