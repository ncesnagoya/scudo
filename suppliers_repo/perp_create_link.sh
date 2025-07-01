#!/bin/bash

# 実行ディレクトリ (scudo/)

# Step ec_code のLink metadata作成
python3 in_toto/in_toto/in_toto_run.py \
    --step-name ex_code --use-dsse \
    --signing-key in_toto/demo/functionary_code/code \
    --products src/update.c \
    --metadata-directory suppliers_repo/link_metadata \
    --lstrip-paths suppliers_repo \
    --base-path suppliers_repo --no-command

# Step import のLink metadata作成
python3 in_toto/in_toto/in_toto_run.py \
    --step-name import --use-dsse \
    --signing-key in_toto/demo/functionary_import/import \
    --materials oss_lib/hello/libhello.so oss_lib/version/version.o \
    --products oss_lib/hello/libhello.so oss_lib/version/version.o \
    --metadata-directory suppliers_repo/link_metadata \
    --lstrip-paths suppliers_repo \
    --base-path suppliers_repo --no-command

cd suppliers_repo