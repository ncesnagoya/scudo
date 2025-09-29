#!/bin/bash
# 実行権限：chmod +x attacker/attack_uptane_rollback.sh
# 各リポジトリで新規メタデータを準備した後実行
set -e
cd attacker
python3 run_attacker.py --rollback_attack
