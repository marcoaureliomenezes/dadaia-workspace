# Version folder

Holds the rc folders and the lanes (`wt-backlog-<slug>`, `wt-change-<slug>`) of one release version.

`.dadaia/.venv/bin/dadaia worktree` manages this folder.
`new` or `resume` writes this file when it creates the folder.
The last `merge`, `clean` or `pause` below it removes the folder once only this file is left.
Do not put anything else here; a folder holding other files is left alone.
