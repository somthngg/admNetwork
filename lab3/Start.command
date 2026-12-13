#!/bin/bash
set -e
cd "$(dirname "$0")"
export PATH=/opt/homebrew/bin:$PATH
export TMPDIR=$(mktemp -d /tmp/lab3.XXXXXX)
export ANSIBLE_LOCAL_TEMP="$TMPDIR/local" ANSIBLE_REMOTE_TEMP="$TMPDIR/remote"
ansible-playbook caddy_deploy.yml
curl -fsSI http://localhost:8085/
