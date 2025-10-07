#!/bin/bash
# 実行権限：chmod +x run_uptane.sh

USER="vagrant"
IMAGEREPO="imagerepo"
DIRECTOR="directorrepo"
VEHICLE="vehicle"
ATTACKER="attacker"
TARGET="firmware.img"
TARGET2="firmware2.img"

exec_primary_update() {
    ssh ${USER}@${VEHICLE} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf
        cd ~/scudo; 
        python3 primary/run_primary.py -u
    "
}

exec_secondaryA_update() {
    ssh ${USER}@${VEHICLE} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 secondary/run_secondary.py -u
    "
}

exec_secondaryB_update() {
    ssh ${USER}@${VEHICLE} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 secondary/run_secondary.py -u2
    "
}

exec_delivering_imagerepo() {
    ssh ${USER}@${IMAGEREPO} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo;
        python3 imagerepo/run_image_repo.py -d ${TARGET}
    "
}

exec_delivering_director() {
    ssh ${USER}@${DIRECTOR} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo;
        python3 director/run_director_repo.py -d ${TARGET}
    "
}

exec_delivering_for_2secondaries() {
    ssh ${USER}@${IMAGEREPO} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo;
        python3 imagerepo/run_image_repo.py -d ${TARGET};
        python3 imagerepo/run_image_repo.py -d ${TARGET2}
    "
    ssh ${USER}@${DIRECTOR} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo;
        python3 director/run_director_repo.py -d ${TARGET};
        python3 director/run_director_repo.py -d2 ${TARGET2}
    "
}

usage() {
    cat <<'USAGE'
Usage:
  None  # prep multi (demo実行)
  --single
  --update --update_single
  --update_p --update_p_single
  --update_sA --update_sA_single
  --update_sB--update_sB_single
  --delivering_A --delivering_A_single
  --delivering_B --delivering_B_single
  --delivering_C --delivering_C_single
  --delivering_D--delivering_D_single
  --recovery_from_mix_and_match_attack
USAGE
}

if [ $# -eq 0 ]; then
    TARGET="update.bin"
    echo ">>>  Image repositoryでメタデータ作成"
    exec_delivering_imagerepo
    echo ">>>  Director repositoryでメタデータ作成"
    exec_delivering_director

    sleep 8
    echo ">>>  repositoryでメタデータ作成完了"

    echo ">>>  Primary ECUの更新"
    exec_primary_update
    sleep 12
    echo ">>>  Primary ECUの更新完了"

    echo ">>>  secondaryA ECUの更新"
    exec_secondaryA_update

    echo ">>>  secondaryB ECUの更新"
    exec_secondaryB_update

    sleep 6
    echo ">>>  secondary ECUの更新完了"

    exit 0
fi

case "$1" in
    --single )
        TARGET="update.bin"
        echo ">>>  Image repositoryでメタデータ作成"
        python3 imagerepo/run_image_repo.py -d ${TARGET}
        echo ">>>  Director repositoryでメタデータ作成"
        python3 director/run_director_repo.py -d ${TARGET}

        sleep 8
        echo ">>>  repositoryでメタデータ作成完了"

        echo ">>>  Primary ECUの更新"
        python3 primary/run_primary.py -u
        sleep 12
        echo ">>>  Primary ECUの更新完了"

        echo ">>>  secondaryA ECUの更新"
        python3 secondary/run_secondary.py -u

        echo ">>>  secondaryB ECUの更新"
        python3 secondary/run_secondary.py -u2

        sleep 6
        echo ">>>  secondary ECUの更新完了"

        exit 0
        ;;

    --update_single )
        echo ">>>  Primary ECUの更新"
        python3 primary/run_primary.py -u
        echo ">>>  secondaryA ECUの更新"
        python3 secondary/run_secondary.py -u
        echo ">>>  secondaryB ECUの更新"
        python3 secondary/run_secondary.py -u2
        ;;

    --update_p_single )
        echo ">>>  Primary ECUの更新"
        python3 primary/run_primary.py -u
        ;;
    
    --update_sA_single )
        echo ">>>  secondaryA ECUの更新"
        python3 secondary/run_secondary.py -u
        ;;
    
    --update_sB_single )
        echo ">>>  secondaryB ECUの更新"
        python3 secondary/run_secondary.py -u2
        ;;

    --delivering_A_single )
        TARGET="update.bin"    
        echo ">>>  Image repositoryでメタデータ作成"
        python3 imagerepo/run_image_repo.py -d ${TARGET}
        echo ">>>  Director repositoryでメタデータ作成"
        python3 director/run_director_repo.py -d ${TARGET}
        ;;        

    --delivering_B_single )
        echo ">>>  Image repositoryでメタデータ作成"
        python3 imagerepo/run_image_repo.py -d ${TARGET}
        echo ">>>  Director repositoryでメタデータ作成"
        python3 director/run_director_repo.py -d ${TARGET}
        ;; 

    --delivering_C_single )
        TARGET="update.txt"    
        echo ">>>  Image repositoryでメタデータ作成"
        python3 imagerepo/run_image_repo.py -d ${TARGET}
        echo ">>>  Director repositoryでメタデータ作成"
        python3 director/run_director_repo.py -d ${TARGET}
        ;; 

    --delivering_D_single )
        echo ">>>  Image repositoryとDirector repositoryで2つのSecondaryメタデータを作成"
        python3 imagerepo/run_image_repo.py -d ${TARGET};
        python3 imagerepo/run_image_repo.py -d ${TARGET2}

        python3 director/run_director_repo.py -d ${TARGET};
        python3 director/run_director_repo.py -d2 ${TARGET2}
        ;; 

    --update )
        echo ">>>  Primary ECUの更新"
        exec_primary_update
        echo ">>>  secondaryA ECUの更新"
        exec_secondaryA_update
        echo ">>>  secondaryB ECUの更新"
        exec_secondaryB_update
        ;;

    --update_p )
        echo ">>>  Primary ECUの更新"
        exec_primary_update
        ;;
    
    --update_sA )
        echo ">>>  secondaryA ECUの更新"
        exec_secondaryA_update
        ;;
    
    --update_sB )
        echo ">>>  secondaryB ECUの更新"
        exec_secondaryB_update
        ;;

    --delivering_A )
        TARGET="update.bin"    
        echo ">>>  Image repositoryでメタデータ作成"
        exec_delivering_imagerepo
        echo ">>>  Director repositoryでメタデータ作成"
        exec_delivering_director
        ;;        

    --delivering_B )
        echo ">>>  Image repositoryでメタデータ作成"
        exec_delivering_imagerepo
        echo ">>>  Director repositoryでメタデータ作成"
        exec_delivering_director
        ;; 

    --delivering_C )
        TARGET="update.txt"    
        echo ">>>  Image repositoryでメタデータ作成"
        exec_delivering_imagerepo
        echo ">>>  Director repositoryでメタデータ作成"
        exec_delivering_director
        ;; 

    --delivering_D )
        echo ">>>  Image repositoryとDirector repositoryで2つのSecondaryメタデータを作成"
        exec_delivering_for_2secondaries
        ;; 

    * )
        echo "Invalid option: $1"
        echo usage
        exit 1
        ;;
esac