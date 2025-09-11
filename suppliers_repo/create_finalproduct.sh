# !/bin/bash

cd suppliers_repo

cp update.tar.gz final_product/update.tar.gz
cp layout_file/root.layout final_product/root.layout
cp link_metadata/package.e5619639.link final_product/package.e5619639.link
cp layout_file/ecu01.pub final_product/ecu01.pub

ls -R final_product

echo "Final product creation completed"
