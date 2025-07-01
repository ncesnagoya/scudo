#!/bin/bash
# 実行権限：chmod +x run_intoto_prep.sh

# ソースコード(src/update.c)を変更前に初期化
cd suppliers_repo
bash src/resetscript.sh

# Stepで作成したファイルの削除(suppliers_repo)
find ./link_metadata -type f -name '*.link' -delete
find ./layout_file -type f -name '*.layout' -delete
find ./final_product -type f ! -name '.keep' -delete
find ./bin -type f -delete
find ./obj -type f -delete
rm update.tar.gz

# OEMrepoのfinal productの削除
find ../oem_repo/final_product_ecu01 -type f -delete
cd ..

# Image/Directorのartfactsの削除

# ex_code, importのLink metadataを作成
bash suppliers_repo/perp_create_link.sh

# Layout fileの作成(create_layout.pyは in_toto/demo/owner_ecu01/ に格納)
cd in_toto/demo/owner_ecu01/
python3 create_layout.py
cp root.layout ../../../suppliers_repo/layout_file/root.layout
cd ../../..