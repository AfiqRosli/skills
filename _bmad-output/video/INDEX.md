# Video register

One row per export copy — a slug shipped to a channel slot. `Version` is the
project's render version the copy was taken from; bump it every time a
re-render is pushed into the slot. `Path` is the export dir relative to
`video/`.

| Slug | Channel (platform/format) | Date | Version | Path |
|---|---|---|---|---|

<!-- example:
| actova-launch | instagram/reels | 2026-11-28 | v3 | exports/instagram/reels/2026/11/actova-launch/ |
| actova-launch | youtube/shorts  | 2026-11-28 | v3 | exports/youtube/shorts/2026/11/actova-launch/  |
-->
