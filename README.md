# Scudo
## 07.28時点Uptane側実行手順

1つのVMでUptaneデモを実行する。実行ブランチはscudoリポジトリ, uptaneリポジトリ（submodule）ともに「scudo_single」。

必要なVM: develop(GUI), vehicle(CUI)

ターミナルは全部で8つ用意。実行ディレクトリは「scudo/」, T1:image_repo, T2:director_repo, T3:Time server, T4:primaryECU, T5:secondaryECU, T6:メタデータ変更用. 
```
# 各ターミナルを準備して初期化（T02~08までを立ち上げる）
# T02 imagerepo ※developVMからvehicleVMへssh接続必要 
python3 imagerepo/run_image_repo.py -i
# T03 directorrepo ※developVMからvehicleVMへssh接続必要
python3 director/run_director_repo.py -i
# T04 time server
python3 primary/run_primary.py -ts
# T05 primary ※developVMからvehicleVMへssh接続必要
python3 primary/run_primary.py -i
# T06 secondary ※developVMからvehicleVMへssh接続必要
python3 secondary/run_secondary.py -i
# T07 attacker

# T08 実行用

# 以下T08から実行する
# 初期メタデータをECUに格納
python3 primary/run_primary.py -u
python3 secondary/run_secondary.py -u

# リポジトリでメタデータ作成
python3 imagerepo/run_image_repo.py -d update.out
python3 director/run_director_repo.py -d update.out

# ECU側で更新
python3 primary/run_primary.py -u
python3 secondary/run_secondary.py -u

```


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

### 環境情報

Virtual Box v7.0.22  
Vagrant v2.4.1  
Ubuntu v20.04  
Python3.8  

### ライブラリのインストール
```
$ pip install -r dev-requirements.txt
```

## in-toto demo [![CI](https://github.com/in-toto/demo/actions/workflows/ci.yml/badge.svg)](https://github.com/in-toto/demo/actions/workflows/ci.yml)

in-totoは、セキュアなソフトウェアサプライチェーンの開発プロセスを実現します。

### demoの実行
####  一括で実行する場合
```bash
# In the scudo directory
python3 run_intoto.py
```

#### Clean slate
run_demo.pyを1度実行するたびにclean slateを実行し、内部のartifactsを初期化します。

```bash
# In the scudo directory
python3 run_intoto.py -c
```

#### Step/Inspection毎に実行する場合
```bash
# workdir scudo/
# 前処理 1
in-toto-run --step-name ex_code --use-dsse --signing-key in_toto/demo/functionary_code/code --products src/update.c --metadata-directory suppliers_repo/link_metadata --lstrip-paths suppliers_repo --base-path suppliers_repo --no-command

# 前処理 2
in-toto-run --step-name import --use-dsse --signing-key in_toto/demo/functionary_import/import --materials oss_lib/hello/libhello.so oss_lib/version/version.o --products oss_lib/hello/libhello.so oss_lib/version/version.o --metadata-directory suppliers_repo/link_metadata --lstrip-paths suppliers_repo --base-path suppliers_repo --no-command

# Layout file作成
cd in_toto/demo/owner_ecu01/
python3 create_layout.py

# Layout fileをsuppliers_repoに格納
cp root.layout ../../../suppliers_repo/layout_file/root.layout
cd ../../../

# Step code
python3 in_toto/demo/functionary.py --step-name code --layout suppliers_repo/layout_file/root.layout --verification-keys suppliers_repo/layout_file/ecu01.pub --signing-key in_toto/demo/functionary_code/code --link-dir suppliers_repo/link_metadata --metadata-directory suppliers_repo/link_metadata --use-dsse --lstrip-paths suppliers_repo --base-path suppliers_repo

# Step build
python3 in_toto/demo/functionary.py --step-name build --layout suppliers_repo/layout_file/root.layout --verification-keys suppliers_repo/layout_file/ecu01.pub --signing-key in_toto/demo/functionary_build/build --link-dir suppliers_repo/link_metadata --metadata-directory suppliers_repo/link_metadata --use-dsse --lstrip-paths suppliers_repo --base-path suppliers_repo

# Step package
python3 in_toto/demo/functionary.py --step-name package --layout suppliers_repo/layout_file/root.layout --verification-keys suppliers_repo/layout_file/ecu01.pub --signing-key in_toto/demo/functionary_package/package --link-dir suppliers_repo/link_metadata --metadata-directory suppliers_repo/link_metadata --use-dsse --lstrip-paths suppliers_repo --base-path suppliers_repo

# final product作成
bash suppliers_repo/create_finalproduct.sh

# final productをoemへ納品
cp -r suppliers_repo/final_product oem_repo/final_product_ecu01/

# final productの検証（Inspectionの実行）
cd oem_repo/final_product_ecu01
python3 ../../in_toto/demo/functionary.py --step-name untar --layout root.layout --verification-keys ecu01.pub --inspect

cd ../..

```

## Uptene demo
```bash
# In the scudo/uptane directory
python3 -i demo/start_servers.py
```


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
