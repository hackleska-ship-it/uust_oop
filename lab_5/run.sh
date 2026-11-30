#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
c++ -std=c++14 -Wall -Wextra -pedantic -Werror main.cpp objects.cpp -o build/lab5
./build/lab5
