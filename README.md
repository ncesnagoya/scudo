# Scudo



## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

- [ ] [Create](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#create-a-file) or [upload](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#upload-a-file) files
- [ ] [Add files using the command line](https://docs.gitlab.com/ee/gitlab-basics/add-file.html#add-a-file-using-the-command-line) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin https://www.nces.i.nagoya-u.ac.jp/gitlab/autosec/scudo.git
git branch -M main
git push -uf origin main
```

## Clone this repository

This repository includes git submodules. To clone the repository with all its submodules, use the following command:

```
git clone --recursive git@www.nces.i.nagoya-u.ac.jp:autosec/scudo.git
```

If you have already cloned the repository without the `--recursive` option, you can fetch the submodules using:

```
git submodule update --init --recursive
```


## Starting the demo  
このデモでは、Scudoを使用して自動車OTA Updateにおけるソフトウェアサプライチェーンを保護します。

## Download and setup Scudo on \*NIX (Linux, OS X, ..)
__Virtual Environments__  
Scudoデモはvenv環境にて実行します。

```bash
# Create the virtual environment
python -m venv scudo-demo   #in-toto-demo

# Activate the virtual environment
# This will add the prefix "(in-toto-demo)" to your shell prompt
source scudo-demo//bin/activate     # in-toto-demo/bin/activate
```

__環境情報__  
Virtual Box v7.0.22  
Vagrant v2.4.1  
Ubuntu v20.04  
Python3.8  

## in-toto demo [![CI](https://github.com/in-toto/demo/actions/workflows/ci.yml/badge.svg)](https://github.com/in-toto/demo/actions/workflows/ci.yml)

in-totoは、セキュアなソフトウェアサプライチェーンの開発プロセスを実現します。

__Get demo files and install in-toto__
```bash
# Fetch the demo repo using git
git clone https://www.nces.i.nagoya-u.ac.jp/gitlab/autosec/in-toto/demo.git

# Change into the demo directory
cd demo

# ブランチにチェックアウト 
git checkout in-toto-demo

# Install a compatible version of in-toto
pip install -r requirements.txt
```

## Run the demo commands

### ソフトウェアサプライチェーンLayoutの作成

## Cleaning up and automated run through
### Tired of copy-pasting commands?
The same script can be used to sequentially execute all commands listed above. Just change into the `demo` directory, run `python run_demo.py` without flags and observe the output.

```bash
# In the demo2 directory
python run_demo.py
```

### Clean slate
run_demo.pyを1度実行するたびにclean slateを実行し、内部のartifactsを初期化します。

```bash
# In the demo directory
python run_demo.py -c
```

## Uptene demo



Inside the demo directory you will find four directories: `owner_ecu01`,
`functionary_build`, `functionary_code`, `functionary_import`, `functionary_package` and `final_product`. 
デモで利用する鍵は各リポジトリに用意済み
```bash
tree  # If you don't have tree, try 'find .' instead
# the tree command gives you the following output
# .
# ├── README.md
# ├── develop_repository    サプライチェーンで利用するartifacts
# ├── final_product
# ├── functionary_build
# │   ├── build
# │   └── build.pub
# ├── functionary_code
# │   ├── code
# │   └── code.pub
# ├── functionary_import
# │   ├── import
# │   └── import.pub
# ├── functionary_package
# │   ├── package
# │   └── package.pub
# ├── owner_ecu01           layout file作成スクリプト, Layout file, 鍵
# │   ├── ecu01
# │   ├── ecu01.pub
# │   ├── create_layout.py
# │   └── root.layout
# ├── test                  テストスクリプト
# ├── uptane_demo           Uptaneデモディレクトリ
# │   ├── demo
# │   ├── director
# │   ├── docs
# │   ├── imagerepo
# │   ├── samples
# │   ├── src
# │   ├── temp_primaryXXXX
# │   ├── temp_secondaryXXXX
# │   ├── tests
# │   └── uptane
# ├── check_metadata.py     DSSE型(Dead Simple Signing Envelope)の確認用
# ├── functionary.py        Step/Inspection実行するメインスクリプト
# ├── step_verify.py        functionary.py内部で利用する関数群
# ├── requirements.txt
# ├── run_demo.py         サプライチェーンを自動実行するスクリプト
# └── run_demo_md.py
```
*Note: デモで主に利用するディレクトリツリー


## in-totoのテスト実行方法
今回のテストコードはpytestを使用している.
① pytestのインストール、② gpg鍵の作成、③ テストコードの修正 ④テスト実行

### ① pytestの確認とインストール
pytestの確認方法. pytest, pytest-cov, pytest-mockがインストールされていることを確認. インストール済みの場合は手順②へ
```shell
pip list | grep pytest
# インストール済みの場合はバージョンが確認できる

```
pytestがインストールされていない場合は以下のインストールが必要

__pytestのインストール（pipがインストールされている場合）__
```shell
pip install pytest
pip install pytest-cov
pip install pytest-mock
```

__pipがインストールされていない場合__
pipのバージョン確認
```shell
pip --version
# インストール済みの場合はバージョンが確認できる
```
pipがインストールされていない場合は以下のインストールが必要

__pipのインストール__

【Linux】Debian/Ubuntu系
```shell
sudo apt update
sudo apt install python3-pip
```
__補足：pipのアップグレード__

```shell
# アップグレード
python -m pip install --upgrade pip
```


### ② GPG鍵の確認と作成方法


__gpgの確認（出力なければインストールが必要）__
```shell
# gpgの確認
gpg --version

# gpgのインストール
sudo apt update
sudo apt install gnupg
```

__gpg鍵の確認__
```shell
gpg --list-keys
```
gpg鍵が存在する場合の出力例
```shell
/home/user/.gnupg/pubring.kbx       # .kbx以前のディレクトリまでを--gpg-homeに指定
--------------------------------
pub   rsa2048 2025-03-19 [SC]
      E99443CD471EC4E6522C3BE4A5D47135808F386E      # → keyid
uid           [  究極  ] name <email@example.com>
sub   rsa2048 2025-03-19 [E]
```
gpg鍵がなければ、以下の手順で鍵を生成する

__gpg鍵の生成__
```shell
gpg --full-generate-key

# 鍵の種類を選択　→　例．(1)RSA
# 鍵の長さを選択　→　2048 or 4096
# 鍵の有効期限を選択　→　永久(0), 期限を指定(例．1y)
# ユーザー情報の設定　→　名前, メールアドレス
# passの設定　→　任意のパスワードを入力（秘密鍵を利用する際に必要）

```

### ③ テストコードの変更箇所(gpg)
下記ファイルの各変数のgpg鍵データを変更する
```shell
# test/test_func_execute_step.py > L23, L24
GPG = "作成したgpg鍵のIDに変更"
GPG_HOME = "作成したgpg鍵のパスに変更"

# test/test_func_main.py > L14, 15
GPG = "作成したgpg鍵のIDに変更"
GPG_HOME = "作成したgpg鍵のパスに変更"

# test/test_func_verify_layout.py > L16~18
GPG = "作成したgpg鍵のIDに変更"
GPG_KEYID = ["作成したgpg鍵のIDに変更"]
GPG_HOME = "作成したgpg鍵のパスに変更"

```

### ④ テスト実行
__単体テスト__
functionary.pyの単体テストコードと実行方法。
オプション引数（-s: 失敗時に print 出力をみる）
```shell
# 実行コマンド：
# テストファイル毎に一括実行
pytest -s test/test_func_create_link.py
pytest -s test/test_func_execute_cmd.py
pytest -s test/test_func_execute_step.py
pytest -s test/test_func_main.py
pytest -s test/test_func_verify_layout.py
pytest -s test/test_func_verify_step_materials.py
pytest -s test/test_func_verify_step_products.py

# テストファイル内の関数を個別に実行
pytest -s test/test_func_create_link.py::test_normal_end

```

__結合テスト__
test/test_func_unit.pyを実行する（test_success(), test_error_end()）
各関数のパラメータは適宜変更しつつ実行する
```shell
# 実行コマンド：
# すべて実行
pytest -s test/test_func_unit.py
# 個々で実行：
pytest -s test/test_func_unit.py::test_success
pytest -s test/test_func_unit.py::test_error_end
```

__テストコードの網羅度測定__
```shell
pytest --cov=functionary test/ --cov-report=term-missing
```

-------------------- ここまで 2025/04/21  nosho ----------------------------------------


## Integrate with your tools

- [ ] [Set up project integrations](https://www.nces.i.nagoya-u.ac.jp/gitlab/autosec/scudo/-/settings/integrations)

## Collaborate with your team

- [ ] [Invite team members and collaborators](https://docs.gitlab.com/ee/user/project/members/)
- [ ] [Create a new merge request](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)
- [ ] [Automatically close issues from merge requests](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#closing-issues-automatically)
- [ ] [Enable merge request approvals](https://docs.gitlab.com/ee/user/project/merge_requests/approvals/)
- [ ] [Set auto-merge](https://docs.gitlab.com/ee/user/project/merge_requests/merge_when_pipeline_succeeds.html)

## Test and Deploy

Use the built-in continuous integration in GitLab.

- [ ] [Get started with GitLab CI/CD](https://docs.gitlab.com/ee/ci/quick_start/index.html)
- [ ] [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/ee/user/application_security/sast/)
- [ ] [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/ee/topics/autodevops/requirements.html)
- [ ] [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/ee/user/clusters/agent/)
- [ ] [Set up protected environments](https://docs.gitlab.com/ee/ci/environments/protected_environments.html)

***

# Editing this README

When you're ready to make this README your own, just edit this file and use the handy template below (or feel free to structure it however you want - this is just a starting point!). Thanks to [makeareadme.com](https://www.makeareadme.com/) for this template.

## Suggestions for a good README

Every project is different, so consider which of these sections apply to yours. The sections used in the template are suggestions for most open source projects. Also keep in mind that while a README can be too long and detailed, too long is better than too short. If you think your README is too long, consider utilizing another form of documentation rather than cutting out information.

## Name
Choose a self-explaining name for your project.

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.

## Usage
Use examples liberally, and show the expected output if you can. It's helpful to have inline the smallest example of usage that you can demonstrate, while providing links to more sophisticated examples if they are too long to reasonably include in the README.

## Support
Tell people where they can go to for help. It can be any combination of an issue tracker, a chat room, an email address, etc.

## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.

## Contributing
State if you are open to contributions and what your requirements are for accepting them.

For people who want to make changes to your project, it's helpful to have some documentation on how to get started. Perhaps there is a script that they should run or some environment variables that they need to set. Make these steps explicit. These instructions could also be useful to your future self.

You can also document commands to lint the code or run tests. These steps help to ensure high code quality and reduce the likelihood that the changes inadvertently break something. Having instructions for running tests is especially helpful if it requires external setup, such as starting a Selenium server for testing in a browser.

## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
For open source projects, say how it is licensed.

## Project status
If you have run out of energy or time for your project, put a note at the top of the README saying that development has slowed down or stopped completely. Someone may choose to fork your project or volunteer to step in as a maintainer or owner, allowing your project to keep going. You can also make an explicit request for maintainers.
