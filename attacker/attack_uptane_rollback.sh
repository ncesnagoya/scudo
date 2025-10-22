#!/bin/bash
# 実行権限：chmod +x attacker/attack_uptane_rollback.sh
# 各リポジトリで新規メタデータを準備した後実行
set -e

# メタデータのバックアップ
python3 director/run_director_repo.py --backup
sleep 1
read -p ">>>  Enterキーを押すと次へ進みます..." -r

# メタデータの更新
python3 director/run_director_repo.py --create
sleep 1
read -p ">>>  Enterキーを押すと次へ進みます..." -r

# primaryECUの更新
python3 primary/run_primary.py -u
sleep 1
read -p ">>>  Enterキーを押すと次へ進みます..." -r

# メタデータのバージョンダウン
python3 attacker/run_attacker.py --rollback_attack
