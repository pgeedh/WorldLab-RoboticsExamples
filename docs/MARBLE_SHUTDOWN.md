# Marble shutdown: what to save, and by when

World Labs is [closing Marble and its API](https://docs.worldlabs.ai/discontinuation). Its replacement, [Atlas](https://atlas.worldlabs.ai), is a separate product with its own account, API keys and documentation. Worlds do not move over by themselves.

| Date | What happens |
| --- | --- |
| **January 8, 2027** | Marble worlds can no longer be opened or downloaded, and `api.worldlabs.ai` stops answering. |
| **February 28, 2027** | Files at saved `cdn.marble.worldlabs.ai` links are deleted. |

## Save the worlds in this repository

You need the Marble API key of the account that owns them:

```bash
export WLT_API_KEY=...
python3 scripts/archive_marble.py
```

For each world in [`generated_urls.json`](../generated_urls.json) this saves the Gaussian splats, collider mesh, panorama and thumbnail to `worlds/archive/`, plus `world.json` with the metric scale and direct file links. It does not start paid exports. For a PLY or a high-quality mesh, use Marble's [export endpoint](https://docs.worldlabs.ai/api/reference/worlds/export) before January 8.

The archive is ignored by Git because the files are large. To share worlds permanently, attach them to a [GitHub release](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) and link to that.

## Check which links are public

```bash
python3 scripts/check_links.py --all
```

Marble's website answers normally even for private worlds, so ordinary link checkers miss them. On December 24, 2026, all 15 worlds in `generated_urls.json` were private.
