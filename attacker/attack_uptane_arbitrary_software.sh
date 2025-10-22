#!/bin/bash
# 実行権限：chmod +x attacker/attack_uptane_arbitrary_software.sh
# 各リポジトリで新規メタデータを準備した後実行
set -e

# cd attacker

case "$1" in
    --without_key_attack )
        python3 attacker/run_attacker.py --without_key_attack
        # cd ..
        ;;

    --key_compromise_director )
        python3 attacker/run_attacker.py --director_key_attack
        # cd ..
        ;;
    
    --key_compromise_imagerepo )
        python3 attacker/run_attacker.py --imagerepo_key_attack
        # cd ..
        ;;

    --key_compromise )
        python3 attacker/run_attacker.py --director_key_attack
        python3 attacker/run_attacker.py --imagerepo_key_attack
        # cd ..
        ;;

    * )
        echo "Invalid option: $1"
        echo "Usage: $0 {--without_key_attack --key_compromise_director --key_compromise}"
        cd ..
        exit 1
        ;;
esac