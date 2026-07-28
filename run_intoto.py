"""
run_intoto.py
実行ディレクトリ : scudo/in_toto/demo/
実行コマンド：
    通常実行：
        python3 run_intoto.py
    リセット：
        python3 rrun_intoto.py -c

"""
import os
import sys
import shlex
import subprocess
import argparse
from shutil import rmtree, copyfile, copytree
import run_uptane
import time

NO_PROMPT = False
LAYOUT_PATH = "create_layout.py"
LAYOUT = "../owner_ecu01/root.layout"
VERIFICATION_KEY = ["../owner_ecu01/ecu01.pub"]
SUPPLY01 = "supplyer01"
SUPPLY02 = "supplyer02"
VAGRANT = "vagrant"
ATTACKER = "attacker"
UPTANE = "uptane"
CLIENT = "client"

# (タイトル, SSHホスト, tmuxセッション名, x, y, width, height, 初期コマンド)
# 2026.04.24 nosho in-totoセミナー用にターミナルの構成変更
ALL_WINDOWS = [
    # (UPTANE, None, UPTANE, 1200, 0, 750, 1000,
    #  "cd ~/scudo && ./start_uptane.sh"),
    # (SUPPLY01, None, SUPPLY01, 610, 0, 610, 620, "cd ~/scudo"),
    # (SUPPLY02, None, SUPPLY02, 0, 0, 610, 620, "cd ~/scudo"),
    (CLIENT, None, CLIENT, 950, 0, 980, 560, "cd ~/scudo"),
    (ATTACKER, None, ATTACKER, 950, 680, 980, 500, "cd ~/scudo"),
]


def supply_chain():
    print("\n◎  Layout file作成")
    os.chdir("in_toto/demo/")
    print(LAYOUT_PATH)
    create_layout(LAYOUT_PATH)
    os.chdir("../../")

    print("\n◎  サプライチェーンの実行")
    # os.chdir("suppliers_repo")
    # print("~/demo/suppliers_repo上で実行する: (current dir) ", os.getcwd())

    # Step code
    print("\n◎  Step code")
    code_cmd = ("python3 in_toto/demo/functionary.py"
                " --step-name code"
                " --layout suppliers_repo/layout_file/root.layout"
                " --verification-keys suppliers_repo/layout_file/ecu01.pub"
                " --signing-key in_toto/demo/functionary_code/code"
                " --link-dir suppliers_repo/link_metadata"
                " --metadata-directory suppliers_repo/link_metadata"
                " --use-dsse"
                " --lstrip-paths suppliers_repo"
                " --base-path suppliers_repo"
                )
    print(code_cmd, "\n")
    subprocess.run(shlex.split(code_cmd),
                   stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL,
                   check=True, capture_output=False, text=True)

    # Step build
    print("\n◎  Step build")
    build_cmd = ("python3 in_toto/demo/functionary.py"
                 " --step-name build"
                 " --layout suppliers_repo/layout_file/root.layout"
                 " --verification-keys suppliers_repo/layout_file/ecu01.pub"
                 " --signing-key in_toto/demo/functionary_build/build"
                 " --link-dir suppliers_repo/link_metadata"
                 " --metadata-directory suppliers_repo/link_metadata"
                 " --use-dsse"
                 " --lstrip-paths suppliers_repo"
                 " --base-path suppliers_repo"
                 )
    print(build_cmd, "\n")
    subprocess.run(shlex.split(build_cmd),
                   check=True, capture_output=False, text=True)

    # Step package
    print("\n◎  Step package")
    package_cmd = ("python3 in_toto/demo/functionary.py"
                   " --step-name package"
                   " --layout suppliers_repo/layout_file/root.layout"
                   " --verification-keys suppliers_repo/layout_file/ecu01.pub"
                   " --signing-key in_toto/demo/functionary_package/package"
                   " --link-dir suppliers_repo/link_metadata"
                   " --metadata-directory suppliers_repo/link_metadata"
                   " --use-dsse"
                   " --lstrip-paths suppliers_repo"
                   " --base-path suppliers_repo"
                   )
    print(package_cmd, "\n")
    subprocess.run(shlex.split(package_cmd),
                   check=True, capture_output=False, text=True)

    # final_product作成
    print("\n◎  final product作成とoem_repoへ格納")
    subprocess.run(["bash", "suppliers_repo/create_finalproduct.sh"],
                   check=True, capture_output=False, text=True)
    copytree("suppliers_repo/final_product", "oem_repo/final_product_ecu01/")

    # Inspection untar
    print("\n◎  Inspection untar")
    os.chdir("oem_repo/final_product_ecu01")
    untar_cmd = ("python3 ../../in_toto/demo/functionary.py"
                 " --step-name untar"
                 " --layout root.layout"
                 " --verification-keys ecu01.pub"
                 " --inspect"
                 )
    print(untar_cmd, "\n")
    subprocess.run(shlex.split(untar_cmd),
                   check=True, capture_output=False, text=True)
    os.chdir("../..")

    return "検証完了"


def create_layout(creste_layout_path):
    print("Define supply chain layout (Project owner)")
    os.chdir("owner_ecu01")
    # print(os.getcwd())

    create_layout_cmd = " ".join(["python3", creste_layout_path])
    print(create_layout_cmd)
    subprocess.run(shlex.split(create_layout_cmd),
                   check=True, capture_output=False, text=True)

    copyfile("root.layout", "../../../suppliers_repo/layout_file/root.layout")
    os.chdir("..")


def prompt_key(prompt):
    if NO_PROMPT:
        print("\n" + prompt)
        return
    inp = False
    while inp != "":
        try:
            inp = input("\n{} -- press any key to continue".format(prompt))
        except Exception:
            pass


def set_dir():
    current_dir = os.path.basename(os.getcwd())
    print(current_dir)
    if current_dir != "demo":
        # os.chdir("demo2")
        print(os.getcwd())

        # スクリプト自身の絶対パス
        script_dir = os.path.dirname(os.path.abspath(__file__))

        # demo ディレクトリの絶対パス（スクリプトと同階層 or 上の階層にある前提）
        demo_path = os.path.join(script_dir, "in-toto/demo")      # , "demo2")
        demo_path = os.path.abspath(demo_path)

        # demo ディレクトリに移動
        if os.path.isdir(demo_path):
            os.chdir(demo_path)
            # print(f"demo ディレクトリに移動しました: {os.getcwd()}")
        else:
            raise FileNotFoundError(f"demo ディレクトリが見つかりません: {demo_path}")
    print(os.getcwd())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-c", "--clean",
                        help="Remove files created during demo.",
                        action="store_true")
    parser.add_argument("-l", "--layout",
                        help="create layout script")
    parser.add_argument("-o", "--open_t", action="store_true",
                        help="Clean and initialize the environment.")
    parser.add_argument("--close", action="store_true",
                        help="Clean and initialize the environment.")
    args = parser.parse_args()

    if args.layout:
        create_layout(args.layout)
        sys.exit()

    if args.clean:
        # src/update.cの書き換え
        print(os.getcwd())
        os.chdir("suppliers_repo")
        reset_updatec_cmd = "bash src/resetscript.sh"
        print(reset_updatec_cmd)
        subprocess.run(shlex.split(reset_updatec_cmd),
                       check=True, capture_output=False, text=True)

        # os.chdir("..")
        print(os.getcwd())
        files_to_delete = [
            "in_toto/demo/owner_ecu01/root.layout",
            "link_metadata/code.210dcc50.link",
            "link_metadata/build.be06db20.link",
            "link_metadata/package.e5619639.link",
            "layout_file/root.layout",
            "update.tar.gz",
            "final_product/ecu01.pub",
            "final_product/root.layout",
            "final_product/update.tar.gz",
            "final_product/link_metadata",
            "final_product/bin",
            "final_product/oss_lib",
            "final_product/untar.link",
            "bin/update.out",
            "obj/update.o",
            "../oem_repo/final_product_ecu01",
            ]

        for path in files_to_delete:
            if os.path.isfile(path):
                os.remove(path)
            elif os.path.isdir(path):
                rmtree(path)

        os.chdir("..")    # scudo dirまで移動
        print(os.getcwd())
        sys.exit(0)

    if args.close:
        # 1. 初期化（開いているセッション終了と不要なターミナル削除）
        for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
            run_uptane.close_tmux_session(host, session_name)
            run_uptane.kill_terminals_by_titles(terminal_title)
        sys.exit(0)

    if args.open_t:
        # 2. ターミナルを開き SSH 接続 + tmux セッション作成
        for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
            run_uptane.open_ssh_terminal(
                host, session_name, terminal_title, x, y, w, h, startup_cmd=cmds)

        # 3. 各セッションが確実に作られていることを保証（wait + ensure）
        time.sleep(2)
        for terminal_title, host, session, *_ in ALL_WINDOWS:
            run_uptane.ensure_tmux_session(host, session)

        # 4.ターミナル準備SSH接続
        for terminal_title, host, session_name, x, y, w, h, cmds in ALL_WINDOWS:
            run_uptane.send_command_to_tmux(host, session_name, cmds)
            print(f"[{terminal_title}] を立ち上げ {cmds} を実行しました")
            # 少し待つ（SSH 接続が確立するまで）
            time.sleep(5)

        sys.exit(0)

    if args.no_prompt:
        global NO_PROMPT
        NO_PROMPT = True

    print("◎  前処理 (Link metadata 作成 : Step ex_code, Step import)")
    print(os.getcwd())
    # 2024.11.06 in-totov3.0.0に合わせて変更
    precode_cmd = (
                    "python3 in_toto/in_toto/in_toto_run.py"
                    " --step-name ex_code"
                    " --use-dsse"
                    " --signing-key in_toto/demo/functionary_code/code"
                    " --products src/update.c"
                    " --metadata-directory suppliers_repo/link_metadata"
                    " --lstrip-paths suppliers_repo"
                    " --base-path suppliers_repo"
                    " --no-command"
                    )
    print(precode_cmd)
    subprocess.run(shlex.split(precode_cmd),
                   capture_output=True, text=True, check=True)
    precode_cmd = (
                    "python3 in_toto/in_toto/in_toto_run.py"
                    " --step-name import"
                    " --use-dsse"
                    " --signing-key in_toto/demo/functionary_import/import"
                    " --materials"
                    " oss_lib/hello/libhello.so oss_lib/version/version.o"
                    " --products"
                    " oss_lib/hello/libhello.so oss_lib/version/version.o"
                    " --metadata-directory suppliers_repo/link_metadata"
                    " --lstrip-paths suppliers_repo"
                    " --base-path suppliers_repo"
                    " --no-command"
                    )
    print(precode_cmd)
    subprocess.run(shlex.split(precode_cmd),
                   capture_output=True, text=True, check=True)
    print(os.getcwd())
    supply_chain()


if __name__ == '__main__':
    main()
