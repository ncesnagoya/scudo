#!/bin/bash
set -e

# 前準備スクリプト
bash ./run_uptane_prep.sh --delete

tmux split-window -v -p 38

# ペインのレイアウト調整（上下に均等）
# tmux select-layout -t 0 even-vertical

# Uptaneサービス立ち上げ、バックグラウンド実行
tmux send-keys -t 0 "python3 -u timeserver/run_timeserver.py &" C-m
tmux send-keys -t 0 "python3 -u imagerepo/run_image_repo.py -i &" C-m
tmux send-keys -t 0 "python3 -u director/run_director_repo.py -i &" C-m

tmux send-keys -t 0 "sleep 15" C-m
tmux send-keys -t 0 "python3 primary/run_primary.py -i" C-m


tmux send-keys -t 1 "sleep 25" C-m
tmux send-keys -t 1 "python3 secondary/run_secondary.py -i" C-m

