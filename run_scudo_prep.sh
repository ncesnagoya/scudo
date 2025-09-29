#!/bin/bash
# 実行権限：chmod +x run_scudo_prep.sh

set -e
chmod +x *.sh

# すべてのターミナル立ち上げとUptaneサーバー起動
./run_uptane_prep.sh
sleep 3

# in-toto初期化
echo ">>>  in-totoの初期化"
./run_intoto_prep.sh
