#!/usr/bin/env bash
# После правки текстов кейсов: отпечатки, индексы, поиск, страницы (FR-SITE354). Около 20 секунд.
#   tools/cases/kit/rebuild.sh                     — собрать
#   tools/cases/kit/rebuild.sh git add tools …     — собрать и под тем же замком выполнить команду
# Всё идёт под одним замком (tools/case_layers.py): помощники, которые в это время вычитывают свои подсегменты, ждут, и сборка с коммитом
# видят слои en, flow, num и nuance в одном согласованном состоянии.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../../.."
mkdir -p tools/cases/kit/work
if [ -z "${LAYERS_LOCKED:-}" ]; then
  exec env LAYERS_LOCKED=1 flock tools/cases/kit/work/.lock tools/cases/kit/rebuild.sh "$@"
fi
python3 tools/build_cases.py --stamp        # отпечатки переводов, индексы, ленты главной
python3 tools/build_case_flows.py --stamp   # отпечатки шагов — уже по новому индексу
python3 tools/build_case_search.py --keep   # фразы поиска; векторы прежние, пока недоступна модель
python3 tools/build_case_pages.py           # страницы — по свежим отпечаткам шагов
python3 tools/build_pages.py                # «Обо мне» и лендинг берут из главной ленты кейсов
if [ $# -gt 0 ]; then "$@"; fi
