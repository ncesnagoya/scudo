"""
Layout file/Step codeを削除し、Step Buildのmaterialsを改ざんする

"""
# 2024.11.06 in-totov3.0.0に合わせて変更
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from securesystemslib.signer import CryptoSigner
from in_toto.models.layout import Layout
from in_toto.models.metadata import Envelope
from in_toto.models._signer import load_public_key_from_file
import sys
import param_key


def main():
    layout_key = param_key.FAKE_KEY
    if len(sys.argv) == 1:
        print(">>    偽物の鍵で署名")
    elif sys.argv[1] == "comp_key":
        print(">>    正規の鍵で署名")
        layout_key = param_key.LAYOUT_KEY
    else:
        print(">>    引数が間違っています")
        sys.exit(1)

    # 2024.11.06 in-totov3.0.0に合わせて変更
    with open(layout_key, "rb") as f:
        key_owner = load_pem_private_key(f.read(), None)
    signer_owner = CryptoSigner(key_owner)

    # 2024.11.06 in-totov3.0.0に合わせて変更
    key_code = load_public_key_from_file(param_key.CODE_PUB_KEY)
    key_build = load_public_key_from_file(param_key.BUILD_PUB_KEY)
    key_package = load_public_key_from_file(param_key.PACK_PUB_KEY)
    key_import = load_public_key_from_file(param_key.IMPORT_PUB_KEY)

    layout = Layout.read({
        "_type": "layout",
        "keys": {
            key_code["keyid"]: key_code,
            key_build["keyid"]: key_build,
            key_package["keyid"]: key_package,
            key_import["keyid"]: key_import,
        },
        "steps": [
            {
                "name": "import",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_import["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "ex_code",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_code["keyid"]],
                "expected_command": [],
                "threshold": 1,
            }, {
                "name": "makefile",
                "expected_materials": [],
                "expected_products": [],
                "pubkeys": [key_build["keyid"]],
                "expected_command": [],
                "threshold": 1,
                # }, {      # Step codeを削除
                #     "name": "code",
                #     "expected_materials": [
                #         ["MATCH", "src/update.c", "WITH", "PRODUCTS",
                #          "FROM", "ex_code"],
                #         ["DISALLOW", "*"]
                #         ],
                #     "expected_products": [
                #         ["MODIFY", "src/update.c"],
                #         ["DISALLOW", "*"]
                #         ],
                #     "pubkeys": [key_code["keyid"]],
                #     "expected_command": [
                #         "bash",
                #         "suppliers_repo/src/updatescript.sh"
                #     ],
                #     "threshold": 1,
            }, {
                "name": "build",
                "expected_materials": [
                    ["MATCH", "src/update.c", "WITH", "PRODUCTS",
                     "FROM", "ex_code"],    # codeからex_codeに変更
                    ["MATCH", "oss_lib/version/version.o",
                     "WITH", "PRODUCTS", "FROM", "import"],
                    ["DISALLOW", "*"]
                    ],
                "expected_products": [
                    ["CREATE", "bin/update.out"],
                    ["DISALLOW", "*"]
                    ],
                "pubkeys": [key_build["keyid"]],
                "expected_command": [
                    "make",
                    "-C",
                    "./suppliers_repo"
                ],
                "threshold": 1,
            }, {
                "name": "package",
                "expected_materials": [
                    ["MATCH", "bin/update.out", "WITH", "PRODUCTS",
                     "FROM", "build"],
                    ["MATCH", "oss_lib/hello/libhello.so", "WITH", "PRODUCTS",
                     "FROM", "import"],
                    ["DISALLOW", "*"]
                    ],
                "expected_products": [
                    ["REQUIRE", "update.tar.gz"],
                    # ["DISALLOW", "*"]
                    ],
                "pubkeys": [key_package["keyid"]],
                "expected_command": [
                    "tar",
                    "-cvzf",
                    "suppliers_repo/update.tar.gz",
                    "-C",
                    "suppliers_repo",
                    "bin/update.out",
                    "oss_lib/hello/libhello.so"
                ],
                "threshold": 1,
            }],
        "inspect": [{
            "name": "untar",
            "expected_materials": [
                ["MATCH", "update.tar.gz", "WITH", "PRODUCTS",
                 "FROM", "package"],
                ["ALLOW", "ecu01.pub"],
                ["ALLOW", "root.layout"],
                ["DISALLOW", "*"]
            ],
            "expected_products": [
                ["ALLOW", "bin/update.out"],
                ["ALLOW", "oss_lib/hello/libhello.so"],
                ["ALLOW", "ecu01.pub"],
                ["ALLOW", "root.layout"],
                ["ALLOW", "update.tar.gz"],
                ["DISALLOW", "*"]
            ],
            "run": [
                "tar",
                "-xzvf",
                "update.tar.gz",
            ]
            }],
    })

    metadata = Envelope.from_signable(layout)

    # Sign and dump layout to "root.layout"
    metadata.create_signature(signer_owner)
    metadata.dump("ecu01/root.layout")
    print('Created demo in-toto layout as "root.layout".')


if __name__ == '__main__':
    main()
