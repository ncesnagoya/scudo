#!/bin/bash
# 実行権限：chmod +x run_intoto_prep.sh

# ソースコード(src/update.c)を変更前に初期化
echo ">>    Step実行の生成ファイルを初期化"
cd suppliers_repo
bash src/resetscript.sh

# Stepで作成したファイルの削除(suppliers_repo)
# ファイルがなかった場合にエラーが出ないようにリダイレクトの処理を追記
find ./link_metadata -type f -name '*.link' -delete 2> /dev/null
find ./layout_file -type f -name '*.layout' -delete 2> /dev/null
find ./final_product -type f ! -name '.gitkeep' -delete 2> /dev/null
find ./bin -type f -name '*.out' -delete 2> /dev/null
find ./ -type f -name '*.gz' -delete 2> /dev/null
# find ./obj -type f -delete
# rm ./bin/update.out 2> /dev/null
rm ./obj/update.o 2> /dev/null
# rm update.tar.gz 2> /dev/null

# OEMrepoのfinal productの削除
cd ..
rm -r oem_repo/final_product/ecu01 2> /dev/null

# attackerの攻撃時生成ファイルを削除
echo ">>    attackerVMを初期化"
ssh vagrant@attacker "rm /home/vagrant/scudo/attacker/ecu01/root.layout \
/home/vagrant/scudo/attacker/ecu01/key/ecu01 \
/home/vagrant/scudo/attacker/root.layout \
/home/vagrant/scudo/attacker/code.c3f9fce8.link \
/home/vagrant/scudo/attacker/ecu01/code.210dcc50.link \
/home/vagrant/scudo/attacker/ecu01/key/code" 2> /dev/null

# Image/Directorのartfactsの削除

# ex_code, importのLink metadataを作成
echo ">>    Link metadataの準備"
bash suppliers_repo/perp_create_link.sh

# Layout fileの作成(create_layout.pyは in_toto/demo/owner_ecu01/ に格納)
echo ">>    Layout fileの作成"
cd in_toto/demo/owner_ecu01/
python3 create_layout.py
cp root.layout ../../../suppliers_repo/layout_file/root.layout
cd ../../..

# Layout fileの内容をログファイルに書き出し
echo ">>    Layout fileの内容をmetadata.logに書き出し"
python3 check_metadata.py --layout > log/layout.log 2>&1;