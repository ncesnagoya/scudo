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
import shlex
import demo
from xmlrpc.client import ServerProxy

VAGRANT = "vagrant"
IMAGEREPO = "imagerepo"
DIRECTOR = "director"
PRIMARY = "primary"
SECONDARY_A = "secondary_a"
SECONDARY_B = "secondary_b"
ATTACKER = "attacker"
VEHICLE = "vehicle"

# 必要なターミナルをセット
# (タイトル, SSHホスト, tmuxセッション名, x, y, width, height, 初期コマンド)
ALL_WINDOWS = [
    (IMAGEREPO, f"{VAGRANT}@{IMAGEREPO}", IMAGEREPO, 450, 0, 400, 500,
     "cd ~/scudo && python3 imagerepo/run_image_repo.py -i"),
    (DIRECTOR, f"{VAGRANT}@{DIRECTOR}repo", DIRECTOR, 800, 0, 400, 500,
     "cd ~/scudo && python3 director/run_director_repo.py -i"),
    ("timeserver", None, "timeserver", 0, 0, 400, 300,
     "cd ~/scudo && python3 primary/run_primary.py -ts"),
    (PRIMARY, f"{VAGRANT}@{VEHICLE}", PRIMARY, 400, 650, 800, 550,
     "cd ~/scudo"),
    (SECONDARY_A, f"{VAGRANT}@{VEHICLE}", SECONDARY_A, 1200, 0, 800, 530,
     "cd ~/scudo"),
    (SECONDARY_B, f"{VAGRANT}@{VEHICLE}", SECONDARY_B, 1200, 600, 800, 530,
     "cd ~/scudo"),
    (ATTACKER, f"{VAGRANT}@{ATTACKER}", ATTACKER, 0, 500, 400, 550,
     "cd ~/scudo")
]


def open_ssh_terminal(host, session_name, terminal_title, x, y, w, h, startup_cmd=None):
    """
    gnome-terminal を開き、SSH 接続 + tmux セッション作成。
    ターミナルは開いたまま維持。
    """
    if host is None:
        ssh_cmd = f"tmux new-session -A -s {shlex.quote(session_name)} -f /dev/null \\; set -g set-titles off; {startup_cmd or ''}; exec bash"
    else:
        # 注意: 全体をシングルクォートで囲む（リモートで解釈させるため）
        remote_cmd = f"tmux new-session -A -s {shlex.quote(session_name)} -f /dev/null \\; set -g set-titles off; {startup_cmd or ''}; exec bash"
        ssh_cmd = f"ssh -t {shlex.quote(host)} {shlex.quote(remote_cmd)}"

    print(ssh_cmd)
    subprocess.Popen(["gnome-terminal", "--title", terminal_title,
                      "--", "bash", "-c", ssh_cmd])

    # ウィンドウが現れるまでリトライして待つ（wmctrl で見つかるまで）
    for i in range(15):
        time.sleep(0.5)
        try:
            r = subprocess.run(["wmctrl", "-l"], stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True)
            for line in r.stdout.splitlines():
                # タイトル部分を取り出す
                parts = line.split()
                if len(parts) >= 4:
                    title = " ".join(parts[3:])
                    if terminal_title in title:
                        win_id = parts[0]
                        # move/resize
                        subprocess.run([
                            "wmctrl", "-i", "-r", win_id, "-e", f"0,{x},{y},{w},{h}"])
                        return True
        except Exception:
            pass
    # 見つからなければ警告で抜ける
    print(f"[WARN] window '{terminal_title}' not found after waiting.")
    return False


def ensure_tmux_session(host, session_name):
    """
    指定の tmux セッションが存在するか確認し、なければ detached で作る。
    host が None ならローカル、そうでなければ SSH 経由。
    """
    if host is None:
        # ローカル
        r = subprocess.run(["tmux", "has-session", "-t", session_name])
        if r.returncode != 0:
            # create detached and set title behavior
            subprocess.run(["tmux", "new-session", "-d", "-s", session_name, "-f", "/dev/null"])
            subprocess.run(["tmux", "set-option", "-g", "set-titles", "off"])
    else:
        # リモート： has-session || new-session -d
        check_cmd = f"tmux has-session -t {shlex.quote(session_name)} || tmux new-session -d -s {shlex.quote(session_name)} -f /dev/null \\; set -g set-titles off"
        subprocess.run(["ssh", host, check_cmd], shell=False)


def send_command_to_tmux(host, session_name, cmd):
    """
    既存 tmux セッションにコマンドを送信して実行
    """
    ensure_tmux_session(host, session_name)
    if host is None:
        subprocess.run(["tmux", "send-keys", "-t", session_name, cmd, "C-m"])
    else:
        remote = f"tmux send-keys -t {shlex.quote(session_name)} {shlex.quote(cmd)} C-m"
        subprocess.run(["ssh", "-t", host, remote])


def kill_terminals_by_titles(terminal_title):
    """
    ターミナルウィンドウ自体を閉じる
    """
    try:    # wmctrlでウィンドウ一覧を取得
        result = subprocess.run(["wmctrl", "-l"], stdout=subprocess.PIPE, text=True)
        for line in result.stdout.strip().split("\n"):
            # ウィンドウタイトルは4列目以降
            title = " ".join(line.split()[3:])
            if terminal_title in title:
                win_id = line.split()[0]
                subprocess.run(["wmctrl", "-i", "-c", win_id])
                print(f"[INFO] Closed terminal '{title}'")
    except Exception as e:
        print(f"[WARN] 既存ターミナル終了失敗: '{terminal_title}': {e}")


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
    parser.add_argument("-unk", "--undo_without_key_attack",
                        help="undo Arbitrary software attack(without key)",
                        nargs="?", const="firmware.img")
    parser.add_argument("-ur", "--undo_rollback_attack", action="store_true",
                        help="undo rollback_attack")
    parser.add_argument("-um", "--undo_mix_and_match_attack",
                        help="undo mix and match attack",
                        nargs="?", const="firmware.img")
    args = parser.parse_args()

    """
    攻撃からの回復
    """
    vin = 'democar'
    # ecu_serial = 'TCUdemocar'

    # Arbitrary Software Attack(鍵流出無し)からの回復
    if args.undo_without_key_attack:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.undo_sign_without_compromised_keys_attack(
            vin, args.undo_without_key_attack)
        print("Arbitrary software attack(鍵流出なし)改ざんからの回復")
        sys.exit(0)

    # rollback attackからの回復
    if args.undo_rollback_attack:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.restore_metadata(vin)
        print("replayからの回復")
        sys.exit(0)

    # mix and match attackからの回復
    if args.undo_mix_and_match_attack:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.undo_mix_and_match_attack(args.undo_mix_and_match_attack)
        print("mix and match攻撃からの回復")
        sys.exit(0)

    """
    以下一括実行
    """
    # 実行ターミナルのタイトルをdevelopに設定
    sys.stdout.write("\033]0;develop\007")
    sys.stdout.flush()

    # 初期化：デモで作成したファイルを削除
    clean_cmd = [["./run_uptane.sh", "--clean"]]
    for cmd in clean_cmd:
        print("running:", cmd)
        subprocess.run(cmd, check=True)
        time.sleep(8)

    # 1. 初期化（開いているセッション終了と不要なターミナル削除）
    for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
        close_tmux_session(host, session_name)
        kill_terminals_by_titles(terminal_title)

    # 引数--clean指定時: 初期化（sessionの終了とターミナルの削除のみ実行）
    if args.clean:
        print("セッション終了、ターミナル削除")
        sys.exit(0)

    # 2. ターミナルを開き SSH 接続 + tmux セッション作成
    for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
        open_ssh_terminal(host, session_name, terminal_title, x, y, w, h, startup_cmd=cmds)

    # 3. 各セッションが確実に作られていることを保証（wait + ensure）
    time.sleep(2)
    for title, host, session, *_ in ALL_WINDOWS:
        ensure_tmux_session(host, session)

    # 4.ターミナル準備SSH接続
    for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
        send_command_to_tmux(host, session_name, cmds)
        print(f"[{terminal_title}] を立ち上げ {cmds} を実行しました")
        # 少し待つ（SSH 接続が確立するまで）
        time.sleep(5)

    # マッピング: terminal title -> (host, session)
    mapping = {title: (host, session) for (title, host, session, *_) in ALL_WINDOWS}

    # 5.Primary,secondaryの初期化と更新
    init_cmds = {
        PRIMARY: "python3 primary/run_primary.py -i",
        SECONDARY_A: "python3 secondary/run_secondary.py -i",
        SECONDARY_B: "python3 secondary/run_secondary.py -i2"
    }
    for term, cmd in init_cmds.items():
        host, sess = mapping[term]
        send_command_to_tmux(host, sess, cmd)
        print(f"[{term}] sent: {cmd}")
        time.sleep(8)

    update_cmd = [
        ["./run_uptane.sh", "--update_p"],
        ["./run_uptane.sh", "--update_sA"],
        ["./run_uptane.sh", "--update_sB"],
    ]
    for cmd in update_cmd:
        print("running:", cmd)
        subprocess.run(cmd, check=True)
        time.sleep(10)

    # 引数--open指定時: 初期化と新規ターミナルの立ち上げを実行
    if args.open:
        subprocess.run(["tmux", "attach", "-t", "demo"])
        print("初期化とターミナルの立ち上げを実行")
        sys.exit(0)

    # 6.各リポジトリでtargetに対して新規メタデータを準備
    delivering_cmd = [["./run_uptane.sh", "--delivering_A"]]
    for cmd in delivering_cmd:
        print("running:", cmd)
        subprocess.run(cmd, check=True)
        time.sleep(8)

    # 7.更新
    for cmd in update_cmd:
        print("running:", cmd)
        subprocess.run(cmd, check=True)
        time.sleep(10)


if __name__ == "__main__":
    main()
