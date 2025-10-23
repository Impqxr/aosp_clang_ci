#!/bin/bash

OUTPUT=($(python crawler.py 2>/dev/null))

echo "Build ID is ${OUTPUT[0]}"
echo "URL is ${OUTPUT[1]}"
