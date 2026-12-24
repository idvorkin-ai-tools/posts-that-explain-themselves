# Posts that explain themselves

Four of [Igor's posts](https://idvork.in), twelve made-up readers. Two AI agents haggle over a version for each reader, two more check it against the post, and the site shows all of it.

- `tools/posts.py`: the readers, and how a post is split into numbered parts. `tools/posts/` holds each post as it was when recorded.
- `tools/run.py`: records a talk, writes the version, checks and fixes it, into `runs/`.
- `tools/notes.py`: the words on the pages that aren't from a recording.
- `build.py`: makes `public/`. `./serve.sh` serves it on the port in `.port`.

`runs/hobby/` is the first experiment, in an older format; `runs/hobby/trial/` is a practice talk that was thrown out. If the hyper-personalization post changes, copy it to `tools/posts/`, delete `runs/hyper-personal/`, and record it again.
