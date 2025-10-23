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
  --delivering_A: Delivering from ImageRepo and DirectorRepo(SSH/local)
  --delivering_B: Delivering from ImageRepo and DirectorRepo(SSH/local)
  --delivering_C: Delivering from ImageRepo and DirectorRepo(SSH/local)
  --delivering_D: Delivering from ImageRepo and DirectorRepo(SSH/local)
USAGE
}

if [ $# -eq 0 ]; then
    TARGET="update.bin"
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
        exec_delivering_imagerepo
        ;;

    --delivering_director )
        TARGET="update.bin"
        exec_delivering_director
        ;;

    --deliveringA )
        exec_delivering_imagerepo
        exec_delivering_director
        ;;        

    --deliveringB )
        TARGET="update.bin"    
        exec_delivering_imagerepo
        exec_delivering_director
        ;; 

    --deliveringC_imagerepo )
        exec_delivering_imagerepo
        TARGET="firmware2.img"
        exec_delivering_imagerepo
        ;; 

    --deliveringC_director )
        exec_delivering_director
        TARGET="firmware2.img"        
        exec_delivering_director2
        ;; 

    --deliveringD )
        TARGET="update.txt"
        exec_delivering_imagerepo
        exec_delivering_director
        ;; 

    * )
        echo "Invalid option: $1"
        usage
        exit 1
        ;;
esac