# # !/bin/bash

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

echo "Replacement complete. Check update.c for changes."
