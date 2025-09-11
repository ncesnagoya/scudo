"""
scudo/image_repo/run_image_repo.py
環境変数設定：
echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
source ~/.bashrc
"""

import demo
import demo.demo_timeserver as dt

demo.TIMESERVER_HOST = '192.168.194.20'
demo.TIMESERVER_PORT = 30601


def main():
    dt.listen()


if __name__ == "__main__":
    main()
