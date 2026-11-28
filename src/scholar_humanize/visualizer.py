"""Publication-clean burstiness profile chart (matplotlib, headless)."""

from __future__ import annotations

from pathlib import Path

from .burstiness import PROFILES, Profile

INK = "#1f2328"
MUTED = "#57606a"
GRID = "#d8dee4"
BAR = "#2f6fb3"
OVER = "#c0392b"
ANCHOR = "#1a7f5a"
BAND = "#e8eef6"


def plot_profile(lengths: list[int], out: str | Path, title: str = "Sentence-length profile",
                 profile: Profile | None = None, subtitle: str = "") -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    profile = profile or PROFILES["stem"]
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    n = len(lengths)
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=150)
    fig.patch.set_facecolor("white")
    ax.axhspan(profile.mean_min, profile.mean_max, color=BAND, zorder=0)
    xs = list(range(1, n + 1))
    colors = [OVER if v > profile.max_len else ANCHOR if v <= profile.anchor_len else BAR
              for v in lengths]
    if n:
        ax.bar(xs, lengths, width=0.72, color=colors, zorder=2, linewidth=0)
    ax.axhline(profile.max_len, color=OVER, lw=1, ls=(0, (4, 3)), zorder=3)
    ax.axhline(profile.anchor_len, color=ANCHOR, lw=1, ls=(0, (4, 3)), zorder=3)
    from matplotlib.transforms import blended_transform_factory

    right = n + 0.6 if n else 1
    margin = blended_transform_factory(ax.transAxes, ax.transData)
    labels = [(profile.max_len, f"split above {profile.max_len}", OVER),
              ((profile.mean_min + profile.mean_max) / 2,
               f"target mean {profile.mean_min:g}-{profile.mean_max:g}", MUTED),
              (profile.anchor_len, f"anchor ≤ {profile.anchor_len}", ANCHOR)]
    if n:
        mean = sum(lengths) / n
        ax.axhline(mean, color=INK, lw=1, zorder=3)
        labels.append((mean, f"observed mean {mean:.1f}", INK))
    # Labels live in the right margin; nudge apart any that would overlap.
    labels.sort(key=lambda t: t[0])
    placed: list[float] = []
    for y, text, color in labels:
        y_txt = max([y] + [p + 2.2 for p in placed[-1:]])
        placed.append(y_txt)
        ax.text(1.01, y_txt, text, transform=margin, fontsize=8, color=color,
                va="center", ha="left")
    ax.set_xlim(0.4, right + 0.2)
    ax.set_ylim(0, max([profile.max_len + 6] + [v + 3 for v in lengths]))
    ax.set_xlabel("Sentence index", fontsize=9, color=MUTED)
    ax.set_ylabel("Words per sentence", fontsize=9, color=MUTED)
    ax.set_title(title, fontsize=11, color=INK, loc="left", pad=14 if subtitle else 6)
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=8, color=MUTED)
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=1)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)
    fig.tight_layout(rect=(0, 0, 0.9, 1))
    fig.savefig(out, facecolor="white", metadata={"Software": None})
    plt.close(fig)
    return out
