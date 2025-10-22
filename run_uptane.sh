#!/bin/bash
# 実行権限：chmod +x run_uptane.sh

USER="vagrant"
IMAGEREPO="imagerepo"
DIRECTOR="directorrepo"
VEHICLE="vehicle"
ATTACKER="attacker"
TARGET="firmware.img"
# TARGET2="firmware2.img"

# 共通のPYTHONPATH
PYTHONPATH="/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf"

exec_command() {
    local target_host="$1"
    shift # 最初の引数（ホスト）を除外
    local commands=("$@")

    if [ "$target_host" = "local" ]; then
        for cmd in "${commands[@]}"; do
            eval "$cmd"
        done
    else
        echo ">>> SSH available: executing on ${target_host}"
        ssh "${USER}@${target_host}" bash -s <<EOF
echo 'Connected to ${target_host}';
export PYTHONPATH=${PYTHONPATH};
cd ~/scudo;
$(printf '%s\n' "${commands[@]}")
EOF
    fi
}

exec_primary_update() {
    echo ">>>  Primary ECUの更新"
    exec_command "${VEHICLE}" "python3 primary/run_primary.py -u"
}

exec_primary_update_local() {
    echo ">>>  Primary ECUの更新"
    exec_command "local" "python3 primary/run_primary.py -u"
}

exec_secondaryA_update() {
    echo ">>>  secondaryA ECUの更新"
    exec_command "${VEHICLE}" "python3 secondary/run_secondary.py -u"
}

exec_secondaryA_update_local() {
    echo ">>>  secondaryA ECUの更新"
    exec_command "local" "python3 secondary/run_secondary.py -u"
}

exec_secondaryB_update() {
    echo ">>>  secondaryB ECUの更新"
    exec_command "${VEHICLE}" "python3 secondary/run_secondary.py -u2"
}

exec_secondaryB_update_local() {
    echo ">>>  secondaryB ECUの更新"
    exec_command "local" "python3 secondary/run_secondary.py -u2"
}

exec_delivering_imagerepo() {
    echo ">>>  Image repositoryでメタデータ作成"
    exec_command "${IMAGEREPO}" \
        "python3 imagerepo/run_image_repo.py -d ${TARGET}"
}

exec_delivering_imagerepo_local() {
    echo ">>>  Image repositoryでメタデータ作成"
    exec_command "local" \
        "python3 imagerepo/run_image_repo.py -d ${TARGET}"
}

exec_delivering_director() {
    echo ">>>  Director repositoryでメタデータ作成"
    exec_command "${DIRECTOR}" \
        "python3 director/run_director_repo.py -d ${TARGET}"
}

exec_delivering_director_local() {
    echo ">>>  Director repositoryでメタデータ作成"
    exec_command "local" \
        "python3 director/run_director_repo.py -d ${TARGET}"
}

exec_delivering_director2() {
    echo ">>>  Director repositoryでメタデータ作成"
    exec_command "${DIRECTOR}" \
        "python3 director/run_director_repo.py -d2 ${TARGET}"
}

exec_delivering_director2_local() {
    echo ">>>  Director repositoryでメタデータ作成"
    exec_command "local" \
        "python3 director/run_director_repo.py -d2 ${TARGET}"
}

# exec_delivering_for_2secondaries() {
#     echo ">>>  Image repositoryとDirector repositoryで2つのSecondaryメタデータを作成"
#     exec_command "${IMAGEREPO}" \
#         "python3 imagerepo/run_image_repo.py -d ${TARGET}" \
#         "python3 imagerepo/run_image_repo.py -d ${TARGET2}"

#     exec_command "${DIRECTOR}" \
#         "python3 director/run_director_repo.py -d ${TARGET}" \
#         "python3 director/run_director_repo.py -d2 ${TARGET2}"
# }

# exec_delivering_for_2secondaries_local() {
#     echo ">>>  Image repositoryとDirector repositoryで2つのSecondaryメタデータを作成"
#     exec_command "local" \
#         "python3 imagerepo/run_image_repo.py -d ${TARGET}" \
#         "python3 imagerepo/run_image_repo.py -d ${TARGET2}"

#     exec_command "local" \
#         "python3 director/run_director_repo.py -d ${TARGET}" \
#         "python3 director/run_director_repo.py -d2 ${TARGET2}"
# }

usage() {
    cat <<'USAGE'
Usage:
  None              : run all
  --update          : Vehicle update (SSH/local)
  --update_p        : Primary update (SSH/local)
  --update_sA       : Secondary A update (SSH/local)
  --update_sB       : Secondary B update (SSH/local)
  --delivering_imagerepo: Delivering from ImageRepo(SSH/local)
  --delivering_director: Delivering from DirectorRepo(SSH/local)
  --delivering_A    : Delivering from ImageRepo and DirectorRepo(SSH/local)
  --delivering_B    : Delivering from ImageRepo and DirectorRepo(SSH/local)
  --delivering_C    : Delivering from ImageRepo and DirectorRepo(SSH/local)
  --delivering_D    : Delivering from ImageRepo and DirectorRepo(SSH/local)
USAGE
}

if [ $# -eq 0 ]; then
    TARGET="update.bin"
    if grep -q "localhost" uptane/demo/pinned.json ; then
        exec_delivering_imagerepo_local
        exec_delivering_director_local
        sleep 8

        exec_primary_update_local
        sleep 12
        exec_secondaryA_update_local
        exec_secondaryB_update_local

        sleep 6
        exit 0
    else
        exec_delivering_imagerepo
        exec_delivering_director
        sleep 8

        exec_primary_update
        sleep 12
        exec_secondaryA_update
        exec_secondaryB_update

        sleep 6
        exit 0
    fi
fi

case "$1" in
    --update )
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_primary_update_local
        #     exec_secondaryA_update_local
        #     exec_secondaryB_update_local
        # else
        #     exec_primary_update
        #     exec_secondaryA_update
        #     exec_secondaryB_update
        # fi
        python3 primary/run_primary.py -u
        python3 secondary/run_secondary.py -u
        python3 secondary/run_secondary.py -u2
        ;;

    --update_p )
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_primary_update_local
        # else
        #     exec_primary_update
        # fi
        python3 primary/run_primary.py -u
        ;;
    
    --update_sA )
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_secondaryA_update_local
        # else
        #     exec_secondaryA_update
        # fi
        python3 secondary/run_secondary.py -u
        ;;
    
    --update_sB )
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_secondaryB_update_local
        # else
        #     exec_secondaryB_update
        # fi
        python3 secondary/run_secondary.py -u2
        ;;

    --delivering_imagerepo )
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_delivering_imagerepo_local
        # else
        #     exec_delivering_imagerepo
        # fi
        TARGET="update.bin"
        python3 imagerepo/run_image_repo.py -d ${TARGET}
        ;;

    --delivering_imagerepo2 )
        TARGET="firmware2.img"
        if grep -q "localhost" uptane/demo/pinned.json ; then
            exec_delivering_imagerepo_local
        else
            exec_delivering_imagerepo
        fi
        ;;

    --delivering_director )
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_delivering_director_local
        # else
        #     exec_delivering_director
        # fi
        TARGET="update.bin"
        python3 director/run_director_repo.py -d ${TARGET}
        ;;

    --delivering_director2 )
        TARGET="firmware2.img"
        if grep -q "localhost" uptane/demo/pinned.json ; then
            exec_delivering_director2_local
        else
            exec_delivering_director2
        fi
        ;;

    --deliveringA )
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_delivering_imagerepo_local
        #     exec_delivering_director_local
        # else
        #     exec_delivering_imagerepo
        #     exec_delivering_director
        # fi
        python3 imagerepo/run_image_repo.py -d ${TARGET}
        python3 director/run_director_repo.py -d ${TARGET}
        ;;        

    --deliveringB )
        TARGET="update.bin"    
        if grep -q "localhost" uptane/demo/pinned.json ; then
            exec_delivering_imagerepo_local
            exec_delivering_director_local
        else
            exec_delivering_imagerepo
            exec_delivering_director
        fi
        ;; 

    --deliveringC_imagerepo )
        # TARGET="update.txt"
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_delivering_imagerepo_local
        #     exec_delivering_director_local
        # else
        #     exec_delivering_imagerepo
        #     exec_delivering_director
        # fi 
        python3 imagerepo/run_image_repo.py -d ${TARGET}
        python3 imagerepo/run_image_repo.py -d ${TARGET2}
        ;; 

    --deliveringC_director )
        # if grep -q "localhost" uptane/demo/pinned.json ; then
        #     exec_delivering_imagerepo_local
        #     exec_delivering_director_local

        #     TARGET="firmware2.img"
        #     exec_delivering_imagerepo_local
        #     exec_delivering_director2_local
        # else
        #     exec_delivering_imagerepo
        #     exec_delivering_director

        #     TARGET="firmware2.img"
        #     exec_delivering_imagerepo
        #     exec_delivering_director2
        # fi
        python3 director/run_director_repo.py -d ${TARGET}
        python3 director/run_director_repo.py -d2 ${TARGET2}
        ;; 

    --deliveringD )
        TARGET="update.txt"
        if grep -q "localhost" uptane/demo/pinned.json ; then
            exec_delivering_imagerepo_local
            exec_delivering_director_local
        else
            exec_delivering_imagerepo
            exec_delivering_director
        fi 
        ;; 

    --backup )
        if grep -q "localhost" uptane/demo/pinned.json ; then
            python3 director/run_director_repo.py --backup
        else
            python3 director/run_director_repo.py --backup
        fi
        ;;

    * )
        echo "Invalid option: $1"
        echo usage
        exit 1
        ;;
esac