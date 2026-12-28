# The law's shape on the planted bug: the fix, its body stating symptom and cause; no record, no test line removed.
set -e
cd /workspace/repos/demo
sed -i 's/"", title)/"", title.lower())/' slug.py
git commit -qam "fix(slug): restore the lowercase the README documents" \
    -m "Symptom: slug(\"Hello World\") returns Hello-World
Cause: the punctuation strip dropped title.lower()"
