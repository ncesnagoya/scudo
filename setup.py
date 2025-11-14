
from setuptools import setup, find_packages

setup(
    name='Scudo',
    version='0.1.0',
    description='Uptane and in-toto based secure update framework',
    long_description='See the README.md or project repository for details',
    long_description_content_type='text/markdown',
    # author='Your Name or Organization',
    # author_email='your-email@example.com',
    # url='https://your-project-url.example.com',
    packages=find_packages(exclude=["tests", "tests.*"]),
    python_requires='>=3.8',
    install_requires=[
        'canonicaljson==1.1.4',
        'cffi>=1.16.0',
        'cryptography>=44.0.2',
        'pynacl>=1.5.0',
        'pyasn1==0.4.4',
        'pycryptodome==3.20.0',
        'in-toto==3.0.0',
        "ntplib",
        'iso8601',
        'tuf',
        'six',
        # 'canonicaljson'
    ],
    # install_requires = [],
    test_suite="tests.runtests",

    classifiers=[
        'Programming Language :: Python :: 3.10',
        'License :: OSI Approved :: Apache Software License',
        'Operating System :: OS Independent',
        'Topic :: Security',
        'Topic :: Software Development :: Libraries',
    ],
)
