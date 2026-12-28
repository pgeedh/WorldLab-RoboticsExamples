# Open the scenes to everyone

Atlas files are private to your account, and Marble links stop working on January 8, 2027. The viewer in [`docs/viewer`](viewer/index.html) avoids both: it serves the scenes from this repository through GitHub Pages, so anyone can walk through them without an account.

The viewer is online at <https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/>. GitHub Pages serves it from the `gh-pages` branch, which holds a copy of the `docs` folder.

## Add your scenes

Save your Marble worlds before January 8, 2027, make new ones with Atlas, or both:

```bash
python3 scripts/archive_marble.py                                         # your existing Marble worlds
python3 scripts/generation/generate_with_atlas.py views city_sidewalk_delivery  # or a new Atlas world
python3 scripts/generation/generate_with_atlas.py world city_sidewalk_delivery
```

Then publish them:

```bash
python3 scripts/publish_scenes.py --dry-run   # check the list and sizes
python3 scripts/publish_scenes.py
git add docs/viewer README.md
git commit -m "Publish 3D scenes"
git push
git push --force origin "$(git commit-tree 'HEAD:docs' -m 'Publish the 3D viewer'):refs/heads/gh-pages"
```

The script copies the splats into the viewer and adds an **Open in 3D** link under each scene shown in the README. The last command puts the viewer online. It replaces the whole `gh-pages` branch, so never edit that branch by hand.

## Good to know

- **Rights:** World Labs lets you publish worlds made with paid access, including the paid API. Free-tier worlds have tighter limits. Check the [Atlas terms](https://docs.atlas.worldlabs.ai/terms-of-service) or [Marble terms](https://docs.worldlabs.ai/terms-of-service).
- **Size:** Marble's 500k splats are about 8 MB per scene. GitHub Pages sites can be up to 1 GB, and the script skips files over 95 MB.
- **Try it locally:** run `python3 -m http.server --directory docs` and open <http://localhost:8000/viewer/>.
