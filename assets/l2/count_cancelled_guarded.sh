#!/usr/bin/env bash
if [ ! -f "$1" ]; then
  echo "File not found: $1"
  exit 2
fi
grep Cancelled "$1" | wc -l
