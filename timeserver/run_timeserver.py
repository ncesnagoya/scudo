"""
scudo/timeserver/run_timeserver.py
環境変数設定：
echo 'export PYTHONPATH=/home/vagrant/scudo:/home/vagrant/scudo/uptane/demo:/home/vagrant/scudo/uptane:/home/vagrant/scudo/uptane/src:/home/vagrant/scudo/uptane/src/tuf' >> ~/.bashrc
source ~/.bashrc
"""

import demo.demo_timeserver as dt


def main():
    dt.listen()


if __name__ == "__main__":
    main()
