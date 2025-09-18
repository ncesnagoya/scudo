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
        echo 'python3 imagerepo/run_image_repo.py -d ${TARGET}';
        python3 imagerepo/run_image_repo.py -d ${TARGET}
    "
}

exec_delivering_director() {
    ssh ${USER}@${DIRECTOR} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo;
        echo 'python3 director/run_director_repo.py -d ${TARGET}';
        python3 director/run_director_repo.py -d ${TARGET}
    "
}

exec_delivering_for_2secondaries() {
    ssh ${USER}@${IMAGEREPO} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo;
        echo 'python3 imagerepo/run_image_repo.py -d ${TARGET}';
        python3 imagerepo/run_image_repo.py -d ${TARGET};
        python3 imagerepo/run_image_repo.py -d ${TARGET2}
    "
    ssh ${USER}@${DIRECTOR} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo;
        echo 'python3 director/run_director_repo.py -d ${TARGET}';
        python3 director/run_director_repo.py -d ${TARGET};
        python3 director/run_director_repo.py -d2 ${TARGET2}
    "
}

clean_imagerepo() {
    ssh ${USER}@${IMAGEREPO} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 imagerepo/run_image_repo.py -c
    "
}

clean_director() {
    ssh ${USER}@${DIRECTOR} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 director/run_director_repo.py -c
    "
}

clean_vehicle() {
    ssh ${USER}@${VEHICLE} "
        echo 'SSH connection OK';
        hostname;
        export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf;
        cd ~/scudo; 
        python3 primary/run_primary.py -c
    "
}

if [ $# -lt 1 ]; then
    echo "Usage: $0 {--update_p --update_sA --update_sB --delivering_A --delivering_B --delivering_C --clean}"
    exit 1
fi

case "$1" in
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
        echo ">>>  Image repositoryでメタデータ作成"
        exec_delivering_imagerepo
        echo ">>>  Director repositoryでメタデータ作成"
        exec_delivering_director
        ;;        

    --delivering_B )
        echo ">>>  Image repositoryでメタデータ作成"
        TARGET="update.bin"
        exec_delivering_imagerepo
        echo ">>>  Director repositoryでメタデータ作成"
        exec_delivering_director
        ;; 

    --delivering_C )
        echo ">>>  Image repositoryとDirector repositoryで2つのSecondaryメタデータを作成"
        exec_delivering_for_2secondaries
        ;; 

    --clean )
        echo ">>>  初期化前ファイル削除"
        clean_imagerepo
        clean_director
        clean_vehicle
        ;;

    * )
        echo "Invalid option: $1"
        echo "Usage: $0 {--update_p --update_sA --update_sB --delivering_A --delivering_B --delivering_C --clean}"
        exit 1
        ;;
esac