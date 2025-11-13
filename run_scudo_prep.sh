#!/bin/bash
# 実行権限：chmod +x run_scudo_prep.sh

# set -e

if [ $# -eq 0 ]; then
    if grep -q "localhost" uptane/demo/pinned.json ; then
        chmod +x attacker/*.sh

    else
        # attacker VM の攻撃用スクリプトの実行権限を変更
        ssh vagrant@attacker "
            echo 'SSH connection OK';
            hostname;
            export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
            cd ~/scudo/attacker; 
            chmod +x *.sh
        "
    fi

    # すべてのターミナル立ち上げとUptaneサーバー起動
    ./run_uptane_prep.sh
    sleep 3

    # in-toto初期化
    echo ">>>  in-totoの初期化"
    ./run_intoto_prep.sh --delete

    exit 0
fi

case "$1" in
    --uptane_clean )
        ./run_uptane_prep.sh --clean
        exit 0
        ;;

    * )
        echo "Invalid option: $1"
        echo "Usage: {--uptane_clean}"
        exit 1
        ;;
esac
