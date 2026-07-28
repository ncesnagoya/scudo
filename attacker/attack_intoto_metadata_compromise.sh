#!/bin/bash
# 実行権限：chmod +x attacker/attack_intoto_metadata_compromise.sh
set -e

# cd attacker

case "$1" in
    --layout )
        echo ">>    root.layoutを改ざん(鍵なし)し、サプライヤリポジトリに格納" 
        cd attacker
        python3 ecu01/surreptitious_changes_layout.py
        cd ..
        cp attacker/ecu01/root.layout suppliers_repo/layout_file/root.layout
        ;;

    --key_compromise_layout )
        # 正規のroot.layoutと鍵を取得
        echo ">>    正規layout fileの鍵を取得"
        cp in_toto/demo/owner_ecu01/ecu01 attacker/ecu01/key/ecu01

        echo ">>    root.layoutを改ざん(鍵あり)し、サプライヤリポジトリに格納"
        cd attacker
        python3 ecu01/surreptitious_changes_layout.py comp_key
        cd ..

        cp attacker/ecu01/root.layout suppliers_repo/layout_file/root.layout
        ;;
    
    --link_ex_code )
        # source codeを改ざん
        # 悪意あるupdate.cをdevelop VMに格納
        echo ">>    サプライヤリポジトリのsource code (update.c) を改ざん"
        cp attacker/ecu01/suppliers_repo/src/update.c suppliers_repo/src/update.c

        echo ">>    source code (update.c)に紐づくLink metadataを改ざん（鍵なし）"
        # Step ec_code のLink metadata作成
        python3 in_toto/in_toto/in_toto_run.py \
            --step-name ex_code --use-dsse \
            --signing-key attacker/ecu01/key/fake \
            --products attacker/ecu01/suppliers_repo/src/update.c \
            --metadata-directory attacker/ecu01/suppliers_repo \
            --lstrip-paths attacker/ecu01/suppliers_repo \
            --no-command
        cp attacker/ecu01/suppliers_repo/ex_code.c3f9fce8.link suppliers_repo/link_metadata/ex_code.210dcc50.link
        ;;

    --key_compromise_link_ex_code )
        # source codeを改ざん
        # 悪意あるupdate.cをdevelop VMに格納
        echo ">>    サプライヤリポジトリのsource code (update.c) を改ざん"
        cp attacker/ecu01/suppliers_repo/src/update.c suppliers_repo/src/update.c

        echo ">>    正規Link metadata(ex_code)の鍵を取得"
        cp in_toto/demo/functionary_code/code attacker/ecu01/key/code

        echo ">>    source code (update.c)に紐づくLink metadataを改ざん（鍵なし）"
        # Step ec_code のLink metadata作成
        python3 in_toto/in_toto/in_toto_run.py \
            --step-name ex_code --use-dsse \
            --signing-key attacker/ecu01/key/code \
            --products attacker/ecu01/suppliers_repo/src/update.c \
            --metadata-directory attacker/ecu01/suppliers_repo \
            --lstrip-paths attacker/ecu01/suppliers_repo/ \
            --no-command
        cp attacker/ecu01/suppliers_repo/ex_code.210dcc50.link suppliers_repo/link_metadata/ex_code.210dcc50.link
        ;;

    --link )
        echo ">>    source code (update.c)に紐づくLink metadataを改ざん（鍵なし）"
        # Step code のLink metadata作成
        python3 in_toto/in_toto/in_toto_run.py \
            --step-name code --use-dsse \
            --signing-key attacker/ecu01/key/fake \
            --materials suppliers_repo/src/update.c \
            --products attacker/ecu01/suppliers_repo/src/update.c \
            --metadata-directory attacker/ecu01/suppliers_repo \
            --lstrip-paths attacker/ecu01/suppliers_repo \
            -- bash suppliers_repo/src/updatescript.sh
        cp attacker/ecu01/suppliers_repo/code.c3f9fce8.link suppliers_repo/link_metadata/code.210dcc50.link

        # source codeを改ざん
        # 悪意あるupdate.cをdevelop VMに格納
        echo ">>    サプライヤリポジトリのsource code (update.c) を改ざん"
        cp attacker/ecu01/suppliers_repo/src/update.c suppliers_repo/src/update.c
        ;;

    --key_compromise_link )
        echo ">>    正規Link metadata(ex_code)の鍵を取得"
        cp in_toto/demo/functionary_code/code attacker/ecu01/key/code

        echo ">>    source code (update.c)に紐づくLink metadataを改ざん（鍵なし）"
        # Step code のLink metadata作成
        python3 in_toto/in_toto/in_toto_run.py \
            --step-name code --use-dsse \
            --signing-key attacker/ecu01/key/code \
            --materials suppliers_repo/src/update.c \
            --products attacker/ecu01/suppliers_repo/src/update.c \
            --metadata-directory attacker/ecu01/suppliers_repo \
            --lstrip-paths attacker/ecu01/suppliers_repo/ suppliers_repo/ \
            -- bash suppliers_repo/src/updatescript.sh
        cp attacker/ecu01/suppliers_repo/code.210dcc50.link suppliers_repo/link_metadata/code.210dcc50.link
        
        # source codeを改ざん
        # 悪意あるupdate.cをdevelop VMに格納
        echo ">>    サプライヤリポジトリのsource code (update.c) を改ざん"
        cp attacker/ecu01/suppliers_repo/src/update.c suppliers_repo/src/update.c


        ;;

    * )
        echo "Invalid option: $1"
        echo "Usage: $0 {--layout --key_compromise_layout --link --key_compromise_link --link_code --key_compromise_link_ex_code}"
        cd ..
        exit 1
        ;;
esac