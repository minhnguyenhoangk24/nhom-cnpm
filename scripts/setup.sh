#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then cp .env.example .env; echo 'Edit .env with Neon URL and passwords, then rerun this script.'; exit 0; fi
npm install
npm run db:init
npm test
npm run build
npm run dev
