#!/bin/bash
# 実行権限：chmod +x run_intoto.sh

# エラーが発生すれば処理中止
# set -e
PASSWORD="vagrant"
TARGETFILE="oem_repo/final_product/ecu01/bin/update.out"
TARGET_NAME="update.bin"
USER="vagrant"
IMAGEREPO="imagerepo"
DIRECTOR="directorrepo"
# CONTENT="update file"

# 処理一覧
processes=(--code --build --package --createfp --inspect --addartifact)

# processesと関数をマッピング
declare -A functionary=(
    [--code]=do_code
    [--build]=do_build
    [--package]=do_package
    [--createfp]=do_createfp
    [--inspect]=do_inspect
    [--addartifact]=do_addartifact
)

# 関数定義

do_code() 
{ 
    echo ">>>  Step codeを実行します"
    python3 in_toto/demo/functionary.py --step-name code --layout suppliers_repo/layout_file/root.layout \
    --verification-keys suppliers_repo/layout_file/ecu01.pub --signing-key in_toto/demo/functionary_code/code \
    --link-dir suppliers_repo/link_metadata --metadata-directory suppliers_repo/link_metadata \
    --use-dsse --lstrip-paths suppliers_repo --base-path suppliers_repo
    python3 check_metadata.py --code > log/link.log 2>&1
}
do_build()
{ 
    echo ">>>  Step buildを実行します"
    python3 in_toto/demo/functionary.py --step-name build --layout suppliers_repo/layout_file/root.layout \
    --verification-keys suppliers_repo/layout_file/ecu01.pub --signing-key in_toto/demo/functionary_build/build \
    --link-dir suppliers_repo/link_metadata --metadata-directory suppliers_repo/link_metadata \
    --use-dsse --lstrip-paths suppliers_repo --base-path suppliers_repo
    python3 check_metadata.py --build > log/link.log 2>&1
}
do_package()
{
    echo ">>>  Step packageを実行します"
    python3 in_toto/demo/functionary.py --step-name package --layout suppliers_repo/layout_file/root.layout \
    --verification-keys suppliers_repo/layout_file/ecu01.pub --signing-key in_toto/demo/functionary_package/package \
    --link-dir suppliers_repo/link_metadata --metadata-directory suppliers_repo/link_metadata \
    --use-dsse --lstrip-paths suppliers_repo --base-path suppliers_repo
    python3 check_metadata.py --package > log/link.log 2>&1
}
do_createfp()
{
    echo ">>>  final productsを作成します"
    bash ./suppliers_repo/create_finalproduct.sh
    cp -r suppliers_repo/final_product oem_repo/final_product/ecu01
}
do_inspect()
{
    echo ">>>  Inspectionを実行します"
    cd oem_repo/final_product/ecu01
    python3 ../../../in_toto/demo/functionary.py \
    --step-name untar --layout root.layout \
    --verification-keys ecu01.pub --inspect
    cd ../../..
}
do_addartifact()
{
    echo ">>>  artifactsをuptaneリポジトリに追加します"
    # .out を .bin にコピー
    TARGET_PATH="$(dirname "$TARGETFILE")/$TARGET_NAME"
    cp "$TARGETFILE" "$TARGET_PATH"

    # 上書きとテキスト書き込み
    > "$TARGET_PATH"
    echo -n "update file" > "$TARGET_PATH"

    echo "put $TARGET_PATH /home/vagrant/scudo/imagerepo/update.bin" | \
    sftp ${USER}@${IMAGEREPO} 
    # SSH接続不可の場合の処理
    if [ $? -ne 0 ]; then
        echo "${TARGET_PATH}をimageリポジトリに保存します"
        cp $TARGET_PATH /home/vagrant/scudo/imagerepo/update.bin
    fi

    echo "put $TARGET_PATH /home/vagrant/scudo/director/update.bin" | \
    sftp ${USER}@${DIRECTOR} 
    # SSH接続不可の場合の処理
    if [ $? -ne 0 ]; then
        echo "${TARGET_PATH}をdirectorリポジトリに保存します"
        cp $TARGET_PATH /home/vagrant/scudo/director/update.bin
    fi
}

# 引数なしの場合 一括実行
if [ $# -eq 0 ]; then
    # echo "[info] 引数なし"
    for p in "${processes[@]}"; do
        fn="${functionary[$p]}"
        $fn
    done
    exit 0
fi

# 引数が1つの場合
if [ $# -eq 1 ] && [ "$1" = "--stepall" ]; then
  echo "[stepall] code → build → package を順番に実行します"
  do_code
  do_build
  do_package
  exit 0
  
elif [ $# -eq 1 ]; then
    # echo "引数が1つ"
    fn="${functionary[$1]}"
    if [ -n "$fn" ]; then
        $fn
        exit 0
    else
        echo "無効な引数 '$1'" 1>&2
        exit 1
    fi
fi

# 引数が2つの場合
if [ $# -eq 2 ] && [ "$1" != "--stepall" ] && [ "$2" = "--all" ]; then
    # echo "引数が2つ"
    found=false
    for p in "${processes[@]}"; do
        if [ "$p" = "$1" ]; then
            echo $1
            found=true
        fi
        if $found; then
            fn="${functionary[$p]}"
            [ -n "$fn" ] && $fn
        fi
    done
    if ! $found; then
        echo "引数の指定は２つまで可能です" 1>&2
        exit 1
    fi
    exit 0
fi

echo "引数の指定方法が異なる"
exit 1

