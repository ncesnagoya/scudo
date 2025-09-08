"""
2025.08.29 nosho
run_uptane.py
uptaneデモ（正常系）をコマンド1つで実行できる
    初期化＋デモ実行
        python3 run_uptane.py
    初期化
        python3 run_uptane.py -c

"""

import time
import subprocess
import argparse
import sys


def open_ssh_terminal(host, session_name, terminal_title, x, y, w, h):
    """
    gnome-terminal を開き、SSH 接続 + tmux セッション作成。
    ターミナルは開いたまま維持。
    """
    if host is None:
        ssh_cmd = (
            f"tmux new-session -A -s {session_name}; exec bash"
        )
    else:
        # SSH + tmux セッション作成
        ssh_cmd = (
            f"ssh -t {host} \"tmux new-session -A -s {session_name}; exec bash\""
        )

    subprocess.run([
        "gnome-terminal", "--title", terminal_title, "--", "bash", "-c",
        f"{ssh_cmd}; exec bash"
    ])

    # 少し待つ（ウィンドウが立ち上がるまで）
    time.sleep(1)

    # ウィンドウ位置・サイズ調整
    subprocess.run([
        "wmctrl", "-r", terminal_title, "-e", f"0,{x},{y},{w},{h}"
    ])


def send_command_to_tmux(host, session_name, cmd):
    """
    既存 tmux セッションにコマンドを送信して実行
    """
    if host is None:
        ssh_cmd = f"tmux send-keys -t {session_name} '{cmd}' C-m"
    else:
        ssh_cmd = f"ssh -t {host} \"tmux send-keys -t {session_name} '{cmd}' C-m\""

    subprocess.run(ssh_cmd, shell=True)


def kill_terminals_by_titles():
    """
    ターミナルウィンドウ自体を閉じる（任意）
    """
    try:
        # # subprocess.run(["wmctrl", "-c", title])
        # subprocess.run(["pkill", "-f", f"gnome-terminal --title={title}"])
        # print(f"[COLLECT] 既存ターミナル終了: '{title}'")

        # wmctrl でウィンドウ一覧を取得
        result = subprocess.run(["wmctrl", "-l"], stdout=subprocess.PIPE, text=True)
        lines = result.stdout.strip().split("\n")

        for line in lines:
            win_id = line.split()[0]
            title = " ".join(line.split()[3:])
            # vagrant@vehicle: ~ か、T0で始まるタイトルを閉じる
            if "vagrant@vehicle: ~" in title or title.startswith("T0"):
                print(f"[INFO] Closing terminal '{title}'")
                subprocess.run(["wmctrl", "-i", "-c", win_id])

    except Exception as e:
        print(f"[WARN] 既存ターミナル終了失敗: '{title}': {e}")


def close_tmux_session(host, session_name):
    """
    指定したホスト上の tmux セッションを終了する
    """
    try:
        if host is None:
            # ローカルでtmuxセッションをkill
            subprocess.run(
                ["tmux", "kill-session", "-t", session_name],
                check=True
            )
            print(f"[LOCAL] tmuxセッション {session_name} を終了しました")
        else:
            # SSH経由でリモートのtmuxセッションをkill
            subprocess.run(
                ["ssh", host, f"tmux kill-session -t {session_name}"],
                check=True
            )
            print(f"[{host}] tmuxセッション {session_name} を終了しました")
    except subprocess.CalledProcessError:
        print(f"[WARN] {host or 'LOCAL'} のセッション {session_name} が存在しませんでした")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--clean", action="store_true",
                        help="Clean and initialize the environment.")
    parser.add_argument("-o", "--open", action="store_true",
                        help="Clean and initialize the environment.")
    args = parser.parse_args()

    # (タイトル, SSHホスト, tmuxセッション名, x, y, width, height, 初期コマンド)
    r_windows = [
        ("T02: imagerepo", "vagrant@vehicle", "imagerepo", 450, 0, 400, 500,
            "cd ~/scudo && python3 imagerepo/run_image_repo.py -i"),
        ("T03: directorrepo", "vagrant@vehicle", "director", 800, 0, 400, 500,
            "cd ~/scudo && python3 director/run_director_repo.py -i")
    ]

    t_window = ("T04: timeserver", None, "timeserver", 0, 0, 400, 300,
                "cd ~/scudo && python3 primary/run_primary.py -ts")
    e_window = ("T09: exec", "vagrant@vehicle", "exec", 0, 0, 450, 550,
                "cd ~/scudo")

    v_windows = [
        ("T05: primary", "vagrant@vehicle", "primary", 400, 650, 800, 550,
            "cd ~/scudo"),
        ("T06: secondary", "vagrant@vehicle", "secondary", 1200, 0, 800, 530,
            "cd ~/scudo"),
        ("T07: secondary2", "vagrant@vehicle", "secondary2",
         1200, 600, 800, 530, "cd ~/scudo"),
    ]

    a_window = ("T08: attacker", "vagrant@vehicle", "attacker",
                0, 500, 400, 500, "cd scudo && ./attack.sh")

    # d_window = ("T01: develop", None, "develop", 0, 0, 600, 500,
    #             "cd scudo && ./run.sh")

    # t_titles = ["T02: imagerepo", "T03: directorrepo", "T04: timeserver",
    #             "T07: exec", "T05: primary", "T06: secondary",
    #             "vagrant@vehicle: ~"]

    # 初期化（開いているセッション終了と不要なターミナル削除）
    send_command_to_tmux("vagrant@vehicle", "primary", "python3 primary/run_primary.py -c")
    all_windows = r_windows + [t_window] + [e_window] + v_windows + [a_window]
    for terminal_title, host, session_name, x, y, w, h, cmds in all_windows:
        close_tmux_session(host, session_name)

    # for term in t_titles:
    kill_terminals_by_titles()

    if args.clean:
        print("初期化のみ実行")
        sys.exit(0)

    for terminal_title, host, session_name, x, y, w, h, cmds in all_windows:
        # 1. ターミナルを開き SSH 接続 + tmux セッション作成
        open_ssh_terminal(host, session_name, terminal_title, x, y, w, h)

    if args.open:
        subprocess.run(["tmux", "attach", "-t", "demo"])
        print("初期化とターミナルの立ち上げを実行")
        sys.exit(0)

    # ターミナル準備SSH接続
    for terminal_title, host, session_name, x, y, w, h, cmds in all_windows:
        send_command_to_tmux(host, session_name, cmds)
        print(f"[{terminal_title}] を立ち上げ {cmds} を実行しました")
        # 少し待つ（SSH 接続が確立するまで）
        time.sleep(5)

    # 自動車初期化
    initv_cmds = [
        "python3 primary/run_primary.py -i",
        "python3 secondary/run_secondary.py -i",
        "python3 secondary/run_secondary.py -i2"
    ]
    for win, cmd in zip(v_windows, initv_cmds):
        terminal_title, host, session_name, x, y, w, h, _ = win
        # 2. 任意のコマンドを順次送信
        send_command_to_tmux(host, session_name, cmd)
        print(f"[{terminal_title}] で {cmd} を実行しました")
        # 少し待つ（SSH 接続が確立するまで）
        time.sleep(8)

    # 初期化時の更新/更新ファイルの準備と更新
    terminal_title, host, session_name, x, y, w, h, cmds = e_window

    cmd_groups = [
        ("update", [
            "python3 primary/run_primary.py -u",
            "python3 secondary/run_secondary.py -u",
            "python3 secondary/run_secondary.py -u2"
        ]),
        ("delivery", [
            "python3 imagerepo/run_image_repo.py -d update.txt",
            "python3 director/run_director_repo.py -d update.txt"
        ]),
        ("update", [
            "python3 primary/run_primary.py -u",
            "python3 secondary/run_secondary.py -u",
            "python3 secondary/run_secondary.py -u2"
        ])
    ]

    # 順次実行
    for group_name, cmds in cmd_groups:
        print(f"[INFO] Executing {group_name} commands")
        for cmd in cmds:
            send_command_to_tmux(host, session_name, cmd)
            print(f"{cmd} を実行しました")
            if group_name == "update":
                time.sleep(15)  # SSH接続や処理待機
            else:
                time.sleep(5)


if __name__ == "__main__":
    main()