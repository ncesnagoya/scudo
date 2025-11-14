#!/bin/bash
# 実行権限：chmod +x attacker/attack_intoto_source_code_compromise.sh
set -e

# update.cの中身を確認
echo ">>    サプライヤリポジトリのsource code (update.c) を確認します。"
read -p ">>    Enterキーを押すと次の処理に進みます。"

# 悪意あるupdate.cをdevelop VMに格納
echo ">>    サプライヤリポジトリのsource code (update.c) を改ざん"
cp attacker/ecu01/suppliers_repo/src/update.c suppliers_repo/src/update.c

# echo ">>    developでartifactsの内容を確認します。"
