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
import os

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
MULTI_ALL_WINDOWS = [
    ("timeserver", None, "timeserver", 0, 700, 400, 300,
     "cd ~/scudo && python3 timeserver/run_timeserver.py"),
    (DIRECTOR, f"{VAGRANT}@{DIRECTOR}repo", DIRECTOR, 650, 0, 550, 530,
     "cd ~/scudo && python3 director/run_director_repo.py -i"),
    (IMAGEREPO, f"{VAGRANT}@{IMAGEREPO}", IMAGEREPO, 650, 600, 550, 530,
     "cd ~/scudo && python3 imagerepo/run_image_repo.py -i"),
    (PRIMARY, f"{VAGRANT}@{VEHICLE}", PRIMARY, 1200, 0, 800, 530,
     "cd ~/scudo"),
    (SECONDARY_B, f"{VAGRANT}@{VEHICLE}", SECONDARY_B, 1200, 600, 800, 530,
     "cd ~/scudo"),
    (SECONDARY_A, f"{VAGRANT}@{VEHICLE}", SECONDARY_A, 1200, 600, 800, 530,
     "cd ~/scudo"),
    (ATTACKER, f"{VAGRANT}@{ATTACKER}", ATTACKER, 0, 680, 650, 450,
     "cd ~/scudo")
]

SINGLE_ALL_WINDOWS = [
    ("timeserver", None, "timeserver", 0, 700, 400, 300,
     "cd ~/scudo && python3 timeserver/run_timeserver.py"),
    (DIRECTOR, None, DIRECTOR, 650, 0, 550, 530,
     "cd ~/scudo && python3 director/run_director_repo.py -i"),
    (IMAGEREPO, None, IMAGEREPO, 650, 600, 550, 530,
     "cd ~/scudo && python3 imagerepo/run_image_repo.py -i"),
    (PRIMARY, None, PRIMARY, 1200, 0, 800, 530, "cd ~/scudo"),
    (SECONDARY_B, None, SECONDARY_B, 1200, 600, 800, 530, "cd ~/scudo"),
    (SECONDARY_A, None, SECONDARY_A, 1200, 600, 800, 530, "cd ~/scudo"),
    (ATTACKER, None, ATTACKER, 0, 680, 650, 450, "cd ~/scudo")
]

MULTI_UPDATE_CMD = [
    ("./run_uptane.sh", "--update_p"),
    ("./run_uptane.sh", "--update_sA"),
    ("./run_uptane.sh", "--update_sB"),
]

SINGLE_UPDATE_CMD = [
    ("python3", "primary/run_primary.py", "-u"),
    ("python3", "secondary/run_secondary.py", "-u"),
    ("python3", "secondary/run_secondary.py", "-u2"),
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

    # print(ssh_cmd)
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
    # print(f"[WARN] window '{terminal_title}' not found after waiting.")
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


def get_own_window_id():
    wid = os.environ.get("WINDOWID")
    if wid:
        return wid
    try:
        out = subprocess.check_output(["xdotool", "getwindowfocus"],
                                      text=True).strip()
        if out:
            return out
    except Exception:
        pass
    return None


def window_exists(win_id):
    try:
        ret = subprocess.run(["xprop", "-id", win_id],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        return ret.returncode == 0
    except Exception:
        return False


def close_window_safe(win_id):
    try:
        subprocess.run(["xdotool", "windowclose", win_id],
                       stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL,
                       check=False)
    except Exception:
        try:
            subprocess.run(["wmctrl", "-i", "-c", win_id],
                           stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL,
                           check=False)
        except Exception:
            pass


def kill_terminals_by_titles(terminal_title):
    """
    ターミナルウィンドウ自体を閉じる
    """
    own_win = get_own_window_id()
    try:
        result = subprocess.run(["wmctrl", "-lx"],
                                stdout=subprocess.PIPE, text=True, check=True)
        for line in result.stdout.strip().split("\n"):
            cols = line.split(None, 4)
            if len(cols) < 5:
                continue
            win_id = cols[0]
            win_class = cols[2].lower()
            title = cols[4].strip()

            # ターミナルウィンドウのみに限定
            if not any(term in win_class for term in [
                "gnome-terminal", "x-terminal-emulator", "tilix", "konsole", "xfce4-terminal"
            ]):
                continue

            if terminal_title.lower() in title.lower() and win_id != own_win:
                if not window_exists(win_id):
                    continue
                close_window_safe(win_id)
                print(f"[INFO] Closed terminal '{title}'")
    except Exception as e:
        print(f"[WARN] 既存ターミナル終了失敗: '{terminal_title}': {e}")


def close_tmux_session(host, session_name):
    """
    指定したホスト上の tmux セッションを終了する
    """
    try:
        # セッションが存在するか確認
        result = subprocess.run(
            ["tmux", "has-session", "-t", session_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if result.returncode != 0:
            return  # セッションが存在しない場合は何もしない

        if host is None:
            # ローカルでtmuxセッションをkill
            subprocess.run(
                ["tmux", "kill-session", "-t", session_name],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"[LOCAL] tmuxセッション {session_name} を終了しました")
        else:
            # SSH経由でリモートのtmuxセッションをkill
            subprocess.run(
                ["ssh", host, f"tmux kill-session -t {session_name}"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"[{host}] tmuxセッション {session_name} を終了しました")
    except subprocess.CalledProcessError:
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--clean", action="store_true",
                        help="Clean and initialize the environment.")
    parser.add_argument("-o", "--open_t", action="store_true",
                        help="Clean and initialize the environment.")
    parser.add_argument("-unk", "--undo_without_key_attack",
                        help="undo Arbitrary software attack(without key)",
                        nargs="?", const="firmware.img")
    parser.add_argument("-ur", "--undo_rollback_attack", action="store_true",
                        help="undo rollback_attack")
    parser.add_argument("-um", "--undo_mix_and_match_attack",
                        help="undo mix and match attack",
                        nargs="?", const="firmware.img")
    parser.add_argument("--vm", choices=["multi", "single"], default="multi",
                        help="Select which window set to open")
    args = parser.parse_args()

    # VM数（単体or複数）により処理変更
    window_sets = {
        "multi": MULTI_ALL_WINDOWS,
        "single": SINGLE_ALL_WINDOWS,
    }
    ALL_WINDOWS = window_sets[args.vm]

    update_cmd_sets = {
        "multi": MULTI_UPDATE_CMD,
        "single": SINGLE_UPDATE_CMD,
    }
    update_cmd = update_cmd_sets[args.vm]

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
        print(">>>  Arbitrary software attack(鍵流出なし)改ざんからの回復完了")
        sys.exit(0)

    # rollback attackからの回復
    if args.undo_rollback_attack:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.restore_metadata(vin)
        print(">>>  replayからの回復完了")
        sys.exit(0)

    # mix and match attackからの回復
    if args.undo_mix_and_match_attack:
        server = ServerProxy(
            f"http://{demo.DIRECTOR_SERVER_HOST}:{demo.DIRECTOR_SERVER_PORT}/RPC2",
            allow_none=True)
        server.undo_mix_and_match_attack(args.undo_mix_and_match_attack)
        print(">>>  mix and match攻撃からの回復完了")
        sys.exit(0)

    """
    初期化
    """
    # 引数--clean指定時: 初期化（sessionの終了とターミナルの削除のみ実行）
    if args.clean:
        # 1. 初期化（開いているセッション終了と不要なターミナル削除）
        for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
            close_tmux_session(host, session_name)
            kill_terminals_by_titles(terminal_title)
        sys.exit(0)

    # 引数--open指定時: 新規ターミナルの立ち上げを実行
    if args.open_t:
        # 2. ターミナルを開き SSH 接続 + tmux セッション作成
        for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
            open_ssh_terminal(host, session_name, terminal_title, x, y, w, h, startup_cmd=cmds)

        # 3. 各セッションが確実に作られていることを保証（wait + ensure）
        time.sleep(2)
        for terminal_title, host, session, *_ in ALL_WINDOWS:
            ensure_tmux_session(host, session)

        # 4.ターミナル準備SSH接続
        for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
            send_command_to_tmux(host, session_name, cmds)
            print(f"[{terminal_title}] を立ち上げ {cmds} を実行しました")
            # 少し待つ（SSH 接続が確立するまで）
            time.sleep(5)

        # マッピング: terminal title -> (host, session)
        mapping = {title: (host, session) for (title, host, session, *_) in ALL_WINDOWS}

        time.sleep(8)
        # 5.Primary,secondaryの初期化と更新
        init_cmds = {
            PRIMARY: "python3 primary/run_primary.py -i",
            SECONDARY_A: "python3 secondary/run_secondary.py -i",
            SECONDARY_B: "python3 secondary/run_secondary.py -i2"
        }
        for term, cmd in init_cmds.items():
            host, sess = mapping[term]
            send_command_to_tmux(host, sess, cmd)
            # print(f"[{term}] sent: {cmd}")
            time.sleep(8)

        for cmd in update_cmd:
            # print("running:", cmd)
            subprocess.run(cmd, check=True)
            time.sleep(10)

        # subprocess.run(["tmux", "attach", "-t", "demo"])
        sys.exit(0)


if __name__ == "__main__":
    main()
