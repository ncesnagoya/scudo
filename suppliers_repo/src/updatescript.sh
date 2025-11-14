# !/bin/bash

#処理実行前にシェルスクリプトが置かれているディレクトリに移動してから処理を始める
cd suppliers_repo

# # 変更するファイルをバックアップする
# cp src/update.c src/update.c.bak

# "World"を"Japan"に置換
sed -i 's/World/Japan/g' src/update.c

# "1"を"2"に置換
sed -i 's/1/2/g' src/update.c

echo "Replacement complete. Check update.c for changes."

cd ..
