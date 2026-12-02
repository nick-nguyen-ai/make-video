#!/usr/bin/env bash
# Rebuild the skinned review copy of lesson 2: the lesson's own page files plus skin-player.css.
# The engine, the markup and lesson.js are copied unchanged; only the styles get the skin appended.
set -euo pipefail
cd "$(dirname "$0")/.."
P=pydantic-ai/courses/how-agents-work/lessons/02-using-tools/page
rm -rf prototypes/lesson-c
mkdir -p prototypes/lesson-c
cp -r "$P/engine" "$P/index.html" "$P/styles.css" "$P/lesson.js" prototypes/lesson-c/
cat prototypes/skin-player.css >> prototypes/lesson-c/styles.css
# no web fonts: the skin uses system fonts, so the page works offline
grep -v "fonts.googleapis\|fonts.gstatic" prototypes/lesson-c/index.html > prototypes/lesson-c/index.tmp
mv prototypes/lesson-c/index.tmp prototypes/lesson-c/index.html
mkdir -p site/_prototypes
rm -rf site/_prototypes/lesson-c
cp -r prototypes/lesson-c site/_prototypes/
echo "lesson-c rebuilt"
