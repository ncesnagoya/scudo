"""
Layout file, Link metadataの内容を確認するためのスクリプト
確認方法
・No.が書かれたコメントアウトの下2行分をコメントアウトを外して
  demo2/ ディレクトリ配下で実行
  python3 check_metadata.py

"""

from in_toto.models.metadata import Metadata
# from in_toto.models.layout import Layout
import argparse


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--layout", action="store_true",
                        help="Layout fileの内容を参照")
    parser.add_argument("--ex_code", action="store_true",
                        help="ex_code Link metadataの内容を参照")
    parser.add_argument("--code", action="store_true",
                        help="code Link metadataの内容を参照")
    parser.add_argument("--build", action="store_true",
                        help="build Link metadataの内容を参照")
    parser.add_argument("--package", action="store_true",
                        help="package Link metadataの内容を参照")
    parser.add_argument("--fppackage", action="store_true",
                        help="final productsのpackage Link metadataの内容を参照")
    # parser.add_argument("--untar", action="store_true",
    #                     help="untar Link metadataの内容を参照")
    parser.add_argument("--importl", action="store_true",
                        help="import Link metadataの内容を参照")
    parser.add_argument("--attack_layout", action="store_true",
                        help="改ざん済みLayout fileの内容を参照")

    args = parser.parse_args()

    if args.layout:
        # 1.Layout fileの内容を確認
        layout = Metadata.load("suppliers_repo/layout_file/root.layout")
        print("layout: ", layout.get_payload())
    if args.ex_code:
        # 2.ex_code.776a00e2.linkの内容を確認
        ex_code = Metadata.load(
            "suppliers_repo/link_metadata/ex_code.210dcc50.link")
        print("ex_code", ex_code.payload)
    if args.code:
        # 3.code.210dcc50.linkの内容を確認
        code = Metadata.load(
            "suppliers_repo/link_metadata/code.210dcc50.link")
        print("code", code.payload)
    if args.build:
        # 4.build.be06db20.linkの内容を確認
        build = Metadata.load(
            "suppliers_repo/link_metadata/build.be06db20.link")
        print("build", build.payload)
    if args.package:
        # 5.package.d2c05b6e.linkの内容を確認
        package = Metadata.load(
            "suppliers_repo/link_metadata/package.e5619639.link")
        print("package", package.payload)
    if args.fppackage:
        # 5.package.d2c05b6e.linkの内容を確認
        fppackage = Metadata.load(
            "oem_repo/final_product/ecu01/package.e5619639.link")
        print("package(final product)", fppackage.payload)
    # if args.untar:
    #     # 6.untar.linkの内容を確認
    #     untar = Metadata.load("oem_repo/final_product/untar.link")
    #     print(untar)
    if args.importl:
        # 7.import.c4249e1f.linkの内容を確認
        importlink = Metadata.load(
          "suppliers_repo/link_metadata/import.c4249e1f.link")
        print("import", importlink.payload)
    if args.attack_layout:
        # 1.Layout fileの内容を確認
        layout = Metadata.load("attacker/root.layout")
        print("layout: ", layout.get_payload())

    # どれも指定されなかった場合
    if not any(vars(args).values()):
        print("何も指定されていません。--help を参照してください。")


if __name__ == "__main__":
    main()

# 8.devil_code.776a00e2.linkの内容を確認
# devil_code = Metadata.load(
#     "develop_repository/link_metadata/devil_code.776a00e2.link")
# print("devil_code", devil_code.payload)

# 9.devil_build.2f89b927.linkの内容を確認
# devil_build = Metadata.load(
#     "develop_repository/link_metadata/devil_build.2f89b927.link")
# print("devil_build", devil_build.payload)

# 10. devil_package.d2c05b6e.linkの内容を確認
# devil_package = Metadata.load(
#     "develop_repository/link_metadata/devil_package.d2c05b6e.link")
# print("devil_package", devil_package.payload)

# 11.create-code.210dcc50.linkの内容を確認
# code = Metadata.load(
#     "develop_repository/link_metadata/create-code.210dcc50.link")
# print("create-code", code.payload)

# # 12.pack.e5619639.linkの内容を確認
# pack = Metadata.load("develop_repository/link_metadata/pack.e5619639.link")
# print("pack", pack.payload)

# # 13 .simple.layoutの内容を確認
# simple = Metadata.load("simple.layout")
# print("layout: ", simple.get_payload())
