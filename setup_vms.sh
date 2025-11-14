#!/bin/bash

replace_multi_init() {
    # 複数VM用にuptane/demo/__init__.py のIPアドレスを置換
    set -e
    cd uptane/demo/
    sed -i \
    -e "s/IMAGE_REPO_HOST = HOSTING/IMAGE_REPO_HOST = '192.168.194.21'/" \
    -e "s/DIRECTOR_REPO_HOST = HOSTING/DIRECTOR_REPO_HOST = '192.168.194.22'/" \
    -e "s/DIRECTOR_SERVER_HOST = HOSTING/DIRECTOR_SERVER_HOST = '192.168.194.22'/" \
    -e "s/IMAGE_REPO_SERVICE_HOST = HOSTING/IMAGE_REPO_SERVICE_HOST = '192.168.194.21'/" \
    -e "s/PRIMARY_SERVER_HOST = HOSTING/PRIMARY_SERVER_HOST = '192.168.194.23'/" \
    -e "s/SECONDARY_SERVER_HOST = HOSTING/SECONDARY_SERVER_HOST = '192.168.194.23'/" \
    __init__.py

    # 複数VM用にuptane/demo/pinned.json のIPアドレスを置換
    sed -i \
    -e "s/localhost:30301/192.168.194.21:30301/" \
    -e "s/localhost:30401/192.168.194.22:30401/" \
    pinned.json

    # 複数VM用にuptane/demo/pinned_primary_template.json のIPアドレスを置換
    sed -i \
    -e "s/localhost:30301/192.168.194.21:30301/" \
    -e "s/localhost:30401/192.168.194.22:30401/" \
    pinned_primary_template.json
}

replace_single_init() {
    # 単体VM用にuptane/demo/__init__.py のIPアドレスを置換
    set -e
    cd uptane/demo/
    sed -i \
    -e "s/IMAGE_REPO_HOST = '192.168.194.21'/IMAGE_REPO_HOST = HOSTING/" \
    -e "s/DIRECTOR_REPO_HOST = '192.168.194.22'/DIRECTOR_REPO_HOST = HOSTING/" \
    -e "s/DIRECTOR_SERVER_HOST = '192.168.194.22'/DIRECTOR_SERVER_HOST = HOSTING/" \
    -e "s/IMAGE_REPO_SERVICE_HOST = '192.168.194.21'/IMAGE_REPO_SERVICE_HOST = HOSTING/" \
    -e "s/PRIMARY_SERVER_HOST = '192.168.194.23'/PRIMARY_SERVER_HOST = HOSTING/" \
    -e "s/SECONDARY_SERVER_HOST = '192.168.194.23'/SECONDARY_SERVER_HOST = HOSTING/" \
    __init__.py

    # 単体VM用にuptane/demo/pinned.json のIPアドレスを置換
    sed -i \
    -e "s/192.168.194.21:30301/localhost:30301/" \
    -e "s/192.168.194.22:30401/localhost:30401/" \
    pinned.json

    # 単体VM用にuptane/demo/pinned_primary_template.json のIPアドレスを置換
    sed -i \
    -e "s/192.168.194.21:30301/localhost:30301/" \
    -e "s/192.168.194.22:30401/localhost:30401/" \
    pinned_primary_template.json
}

if [ $# -eq 0 ]; then
    # 公開鍵を対象VMに配布
    bash setup_vms/setup_keys.sh

    # develop VMでconfigファイルを用意
    bash setup_vms/setup_config.sh

    # hostsの登録
    bash setup_vms/setup_hosts.sh

    exit 0
fi

case "$1" in
    --replace_multi )
        replace_multi_init
        echo "複数VMでのUptaneデモ実行用にデータを書き換え完了"
        exit 0
        ;;

    --replace_single )
        replace_single_init
        echo "単体VMでのUptaneデモ実行用にデータを書き換え完了"
        exit 0
        ;;
    * )
        echo "Invalid option: $1"
        echo "Usage: {--replace_multi --replace_single}"
        exit 1
        ;;
esac
