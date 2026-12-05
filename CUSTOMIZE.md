# Customising this profile

Edit a file on GitHub (pencil icon), commit, and the profile redraws in about a minute.

| To change | Edit in `config.json` |
|---|---|
| Social badges (empty links stay hidden) | `social` |
| Name, tagline, tags | `name`, `tagline`, `tags` |
| Logo | `logo.letter`, or upload a square PNG and put its path in `logo.image` |
| Accent colour and text on it | `accent`, `on_accent` |
| All other colours | `light` and `dark` |
| Headline font | upload font files, then put their paths in `font` (weights 500, 600, 700). Empty keeps Poppins |
| Small text font | `mono_font` (uses fonts installed on the viewer's device) |
| Card animation | `animation` |
| Blobs behind the dotted panels (`count` up to 6, `size`, `opacity`, `blur`, `seconds`) | `blob` |
| Show or hide sections | `sections` (`true` or `false`) |
| Terminal text | `whoami` (up to 6 lines) |
| Project card text | Set it on the repo itself: About description, topics (first one becomes the tag), website. `projects` in config only fills gaps |

To choose which repos appear, edit [REPOS.md](REPOS.md). It is kept in step with your public repos.

If a run fails after an edit, the usual cause is a missing comma or quote in `config.json`. The Actions tab shows the error.
