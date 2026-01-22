#!/bin/bash
NAMESPACE="${1:-codebase_b346_app}"
docker build -t "$NAMESPACE" .