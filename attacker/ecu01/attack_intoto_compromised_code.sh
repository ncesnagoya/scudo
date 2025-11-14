#!/bin/bash
# 実行権限：chmod +x attack_intoto_compromised_code.sh
# sshpasのインストールが必要：sudo apt-get install sshpas
set -e

DEVELOP_LAYOUT=/home/vagrant/scudo/suppliers_repo/layout_file
ATTACKER=/home/vagrant/scudo/attacker
LAYOUT_KEY=/home/vagrant/scudo/in_toto/demo/owner_ecu01
PASSWORD="vagrant"

cd attacker

# develop VM で正しいupdate.cの中身を確認
echo ">>    developでartifactsの内容を確認します。"
read -p ">>    Enterキーを押すと次の処理に進みます。"

# 悪意あるupdate.cをdevelop VMに格納
echo ">>    developに悪意あるartifactを格納"
sshpass -p "$PASSWORD" sftp vagrant@develop <<EOF
put ecu01/suppliers_repo/src/update.c /home/vagrant/scudo/suppliers_repo/src/update.c
bye
EOF

cd ..

echo ">>    developでartifactsの内容を確認します。"
