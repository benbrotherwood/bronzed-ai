#!/bin/sh
set -eu
mkdir -p upstream
for repo in coreyhaines31/marketingskills thatrebeccarae/claude-marketing affaan-m/ecc; do
 name=${repo##*/}
 [ -d "upstream/$name" ] || git clone --depth 1 "https://github.com/$repo.git" "upstream/$name"
 git -C "upstream/$name" rev-parse HEAD
 done
