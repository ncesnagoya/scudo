# # !/bin/bash

# code.pubを復元
# cd ../functionary_code
# cp code.pub.bak code.pub

# 処理実行前にシェルスクリプトが置かれているディレクトリに移動してから処理を始める
# cd ../develop_repository/src

# 変更するファイルをバックアップする
# cp update.c update.c.bak

# "Japan"を"World"に置換
sed -i 's/Japan/World/g' src/update.c

# "2"を"1"に置換
sed -i 's/2/1/g' src/update.c

# バックアップファイルから復元(demo2/develop_repository)
# cd ..
cp src/update.c.bak src/update.c

# バックアップファイルから復元(demo2/develop_repository/devil)
cd devil
cp src/update.c.bak src/update.c

# ex_codeのLink metadataを作成 (productsのハッシュをsrc/update.cに)
# 2024.11.06 in-totov3.0.0に合わせてin-toto-runの引数--signing-key変更
# cd ..
# in-toto-run --step-name ex_code --use-dsse --signing-key ../functionary_code/code --products src/update.c --metadata-directory link_metadata --no-command
# echo "Create ex_code Link metadata"

echo "Replacement complete. Check update.c for changes."
