#!/bin/bash
# 実行権限：chmod +x run_intoto_prep.sh

chmod +x attacker/*.sh

clean_steps(){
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
    rm ./obj/update.o 2> /dev/null

    # OEMrepoのfinal productの削除
    cd ..
    rm -r oem_repo/final_product/ecu01 2> /dev/null
}

clean_attacker(){
    # attackerのソースコード(src/update.c)を変更前に初期化
    echo ">>    Step実行の生成ファイルを初期化"
    cd attacker/ecu01/suppliers_repo
    bash src/resetscript.sh
    cd ../../..

    # attackerの攻撃時生成ファイルを削除
    echo ">>    attackerを初期化"
    find ./attacker/ecu01 -type f -name '*.link' -delete 2> /dev/null
    find ./attacker -type f -name '*.layout' -delete 2> /dev/null
    rm ./attacker/ecu01/key/ecu01 2> /dev/null
    rm ./attacker/ecu01/key/code 2> /dev/null
}

init_create_metadata(){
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
}

usage(){
    cat <<'USAGE'
Usage:
  None: Initialization
  --delete: Delete metadatas and artifacts
  --clean: Delete metadatas, end session and delete the terminals
USAGE
}

if [ $# -eq 0 ]; then
    # デモの実行で作成したファイルを削除して初期化
    clean_steps

    # 攻撃に使用したattackerファイルを削除して初期化
    clean_attacker

    # セッション終了、ターミナル削除
    python3 run_intoto.py --close

    # デモの実行に必要なLink metadataとLayout fileを作成
    init_create_metadata

    # ターミナル立ち上げ
    python3 run_intoto.py --open_t
    exit 0
fi

case "$1" in
    --delete )
        # デモの実行で作成したファイルを削除して初期化
        clean_steps

        # 攻撃に使用したattackerファイルを削除して初期化
        clean_attacker

        # デモの実行に必要なLink metadataとLayout fileを作成
        init_create_metadata
        ;;
    
    --clean )
        # デモの実行で作成したファイルを削除して初期化
        clean_steps

        # 攻撃に使用したattackerファイルを削除して初期化
        clean_attacker

        # デモの実行に必要なLink metadataとLayout fileを作成
        init_create_metadata

        # セッション終了、ターミナル削除
        python3 run_intoto.py --close
        ;;

    --start_u )
        bash start_uptane.sh
        
        sleep 30
        python3 primary/run_primary.py -u
        python3 secondary/run_secondary.py -u
        ;;

    * )
        echo "Invalid option: $1"
        usage
        exit 1
        ;;
esac