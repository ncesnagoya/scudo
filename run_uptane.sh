#!/bin/bash
# 実行権限：chmod +x run_uptane.sh

USER="vagrant"
IMAGEREPO="imagerepo"
DIRECTOR="directorrepo"
VEHICLE="vehicle"
ATTACKER="attacker"
TARGET="firmware.img"

# 共通のPYTHONPATH
PYTHONPATH="/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf"
add_target_to_imagerepo() {
    echo ">>>  artifactsをuptaneリポジトリに追加します"
    echo "put oem_repo/${TARGET} /home/vagrant/scudo/imagerepo/${TARGET}" | \
    sftp ${USER}@${IMAGEREPO} 
    # SSH接続不可の場合の処理
    if [ $? -ne 0 ]; then
        echo "oem_repo/${TARGET}をimageリポジトリに保存します"
        cp oem_repo/${TARGET} /home/vagrant/scudo/imagerepo/${TARGET}
    fi
}

add_target_to_director() {
    echo ">>>  artifactsをuptaneリポジトリに追加します"
    echo "put oem_repo/${TARGET} /home/vagrant/scudo/director/${TARGET}" | \
    sftp ${USER}@${DIRECTOR} 
    # SSH接続不可の場合の処理
    if [ $? -ne 0 ]; then
        echo "oem_repo/${TARGET}をdirectorリポジトリに保存します"
        cp oem_repo/${TARGET} /home/vagrant/scudo/director/${TARGET}
    fi
}

exec_primary_update() {
    echo ">>>  Primary ECUの更新"
    python3 primary/run_primary.py -u
}

exec_secondaryA_update() {
    echo ">>>  secondaryA ECUの更新"
    python3 secondary/run_secondary.py -u
}

exec_secondaryB_update() {
    echo ">>>  secondaryB ECUの更新"
    python3 secondary/run_secondary.py -u2
}

exec_delivering_imagerepo() {
    echo ">>>  Image repositoryでメタデータ作成"
    python3 imagerepo/run_image_repo.py -d ${TARGET}
}

exec_delivering_director() {
    echo ">>>  Director repositoryでメタデータ作成"
    python3 director/run_director_repo.py -d ${TARGET}
}

exec_delivering_director2() {
    echo ">>>  Director repositoryでメタデータ作成"
    python3 director/run_director_repo.py -d2 ${TARGET}
}

usage() {
    cat <<'USAGE'
Usage:
  None: run all
  --update: Vehicle update (SSH/local)
  --update_p: Primary update (SSH/local)
  --update_sA: Secondary A update (SSH/local)
  --update_sB: Secondary B update (SSH/local)
  --delivering_imagerepo: Delivering from ImageRepo(SSH/local)
  --delivering_director: Delivering from DirectorRepo(SSH/local)
  --deliveringA: Delivering from ImageRepo and DirectorRepo(SSH/local)
  --deliveringB: Delivering from ImageRepo and DirectorRepo(SSH/local)
  --deliveringC_imagerepo: Delivering for secondaryA and B from ImageRepo (SSH/local)
  --deliveringC_director: Delivering for secondaryA and B from DirectorRepo (SSH/local)
  --deliveringD: Delivering from ImageRepo and DirectorRepo(SSH/local)
USAGE
}

if [ $# -eq 0 ]; then
    TARGET="update.bin"
    add_target_to_imagerepo
    add_target_to_director

    exec_delivering_imagerepo
    exec_delivering_director

    exec_primary_update
    exec_secondaryA_update
    exec_secondaryB_update

    exit 0
fi

case "$1" in
    --update )
        exec_primary_update
        exec_secondaryA_update
        exec_secondaryB_update
        ;;

    --update_p )
        exec_primary_update
        ;;
    
    --update_sA )
        exec_secondaryA_update
        ;;
    
    --update_sB )
        exec_secondaryB_update
        ;;

    --delivering_imagerepo )
        TARGET="update.bin"
        add_target_to_imagerepo
        exec_delivering_imagerepo
        ;;

    --delivering_director )
        TARGET="update.bin"
        add_target_to_director
        exec_delivering_director
        ;;

    --deliveringA )
        add_target_to_imagerepo
        add_target_to_director

        exec_delivering_imagerepo
        exec_delivering_director
        ;;        

    --deliveringB )
        TARGET="update.bin"
        add_target_to_imagerepo
        add_target_to_director
 
        exec_delivering_imagerepo
        exec_delivering_director
        ;; 

    --deliveringC_imagerepo )
        add_target_to_imagerepo
        exec_delivering_imagerepo

        TARGET="firmware2.img"
        add_target_to_imagerepo
        exec_delivering_imagerepo
        ;; 

    --deliveringC_director )
        add_target_to_director
        exec_delivering_director

        TARGET="firmware2.img"
        add_target_to_director
        exec_delivering_director2
        ;; 

    --deliveringD )
        TARGET="update.txt"
        add_target_to_imagerepo
        add_target_to_director

        exec_delivering_imagerepo
        exec_delivering_director
        ;; 

    * )
        echo "Invalid option: $1"
        usage
        exit 1
        ;;
esac