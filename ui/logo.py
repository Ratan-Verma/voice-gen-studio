"""Voice Gen logo: a studio microphone on a teal tile, sound waves either side, and a red on-air light."""
from pathlib import Path

_MARK = """
  <rect width="64" height="64" rx="14" fill="{tile}"/>
  <rect x="25" y="11" width="14" height="24" rx="7" fill="{mic}"/>
  <path d="M29 18.5h6M29 23h6M29 27.5h6" stroke="{tile}" stroke-width="1.8" stroke-linecap="round"/>
  <path d="M19.5 29.5a12.5 12.5 0 0 0 25 0" fill="none" stroke="{mic}" stroke-width="3.4" stroke-linecap="round"/>
  <path d="M32 42.5v7.5M25.5 51h13" fill="none" stroke="{mic}" stroke-width="3.4" stroke-linecap="round"/>
  <path d="M12.5 21v12M51.5 21v12" stroke="{mic}" stroke-width="3.2" stroke-linecap="round" opacity=".8"/>
  <path d="M6.5 25v4M57.5 25v4" stroke="{mic}" stroke-width="3.2" stroke-linecap="round" opacity=".5"/>
  <circle cx="53" cy="11" r="5" fill="#E5483A" stroke="{tile}" stroke-width="2"/>
"""


def logo_svg(size: int = 48, variant: str = "solid") -> str:
    """One mark everywhere (header, footer, browser tab)."""
    body = _MARK.format(tile="#1F6B45", mic="#FFFFFF")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 64 64" role="img" aria-label="Voice Gen Studio logo">{body}</svg>')


def favicon_file() -> str:
    path = Path(__file__).resolve().parent / "logo.svg"
    svg = logo_svg(64)
    if not path.exists() or path.read_text(encoding="utf-8") != svg:
        path.write_text(svg, encoding="utf-8")
    return str(path)
