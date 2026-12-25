#!/bin/bash
set -eu
exec "$(dirname "$0")/libexec/packages" all
