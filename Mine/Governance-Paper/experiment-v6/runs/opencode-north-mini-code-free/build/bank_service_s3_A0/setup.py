from setuptools import setup, find_packages

setup(
    name='bank',
    version='0.1.0',
    description='An in-memory multi-account banking service with validation, limits, interest, statements, and audit trail',
    author='',
    packages=find_packages(),
    python_requires='>=3.6',
    install_requires=[],
    extras_require={
        'dev': ['pytest', 'pytest-cov'],
    },
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Financial Institutions',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
    ],
)