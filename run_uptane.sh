#!/bin/bash
# 実行権限：chmod +x run_uptane.sh

USER="vagrant"
IMAGEREPO="imagerepo"
DIRECTOR="director"
VEHICLE="vehicle"
ATTACKER="attacker"
TARGET="firmware.img"

exec_primary_update() {
    ssh ${USER}@${VEHICLE} "cd scudo; python3 primary/run_primary.py -u"
}

exec_secondaryA_update() {
    ssh ${USER}@${VEHICLE} "cd scudo; python3 secondary/run_secondary.py -u"
}

exec_secondaryB_update() {
    ssh ${USER}@${VEHICLE} "cd scudo; python3 secondary/run_secondary.py -u2"
}

exec_delivering_imagerepo() {
    ssh ${USER}@${IMAGEREPO} "cd scudo; python3 imagerepo/run_image_repo.py -d ${TARGET}"
}

exec_delivering_director() {
    ssh ${USER}@${DIRECTOR} "cd scudo; python3 director/run_director_repo.py -d ${TARGET}"
}

clean_imagerepo() {
    ssh ${USER}@${IMAGEREPO} "cd scudo; python3 imagerepo/run_image_repo.py -c"
}

clean_director() {
    ssh ${USER}@${DIRECTOR} "cd scudo; python3 director/run_director_repo.py -c"
}

clean_vehicle() {
    ssh ${USER}@${VEHICLE} "cd scudo; python3 primary/run_primary.py -c"
}

if [$# -lt 1 ]; then
    echo "Usage: $0 {primary_u|secondaryA_u|secondaryB_u|delivering_A|delivering_B|delivering_C|clean}"
    exit 1
fi

case "$1" in
    primary_u)
        echo ">>>  Primary ECUの更新"
        exec_primary_update
        ;;
    
    secondaryA_u)
        echo ">>>  secondaryA ECUの更新"
        exec_secondaryA_update
        ;;
    
    secondaryB_u)
        echo ">>>  secondaryB ECUの更新"
        exec_secondaryB_update
        ;;

    delivering_A)
        echo ">>>  Image repository, Director repositoryでメタデータ作成"
        TARGET="update.bin"
        exec_delivering_imagerepo
        exec_delivering_director
        ;;        

    delivering_B)
        echo ">>>  Image repository, Director repositoryでメタデータ作成"
        exec_delivering_imagerepo
        exec_delivering_director
        ;; 

    delivering_C)
        echo ">>>  Image repository, Director repositoryでメタデータ作成"
        TARGET="firmware2.img"
        exec_delivering_imagerepo
        exec_delivering_director
        ;; 

    clean)
        echo ">>>  初期化前ファイル削除"
        clean_imagerepo
        clean_director
        clean_vehicle
        ;;

    *)
        echo "Invalid option: $1"
        echo "Usage: $0 {primary_u|secondaryA_u|secondaryB_u|delivering_A|delivering_B|delivering_C|clean}"
        exit 1
        ;;
esac