"""Branded HTML wrapper for outgoing emails.

The automation engine pre-renders markdown + liquid into HTML, then this
template wraps it with a brand header, footer, and styles.

Design follows the Confident Editorial theme used on listbuilding.mikee.ai:
warm paper background, ink text, oxblood accent, Newsreader/Inter pairing
(with native-font fallbacks so the email still looks intentional in clients
that strip @font-face).

Inline styles are required: most email clients (Gmail in particular) ignore
<style> blocks or strip <head>. Every visual property is inlined.
"""

from __future__ import annotations

from html import escape


# Theme tokens (kept in sync with listbuilding-site/THEME.md)
INK = "#0e1015"
PAPER = "#fbfaf6"
ACCENT = "#7a1a1a"
MUTE = "#5a5a5a"
RULE = "#e7e3da"
TINT = "#f3efe6"

DISPLAY_FONT = "Newsreader, 'Iowan Old Style', Charter, Georgia, 'Times New Roman', serif"
SANS_FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def wrap_html(
    body_html: str,
    *,
    preview: str = "",
    brand_name: str = "listbuilding.mikee.ai",
    site_url: str = "https://listbuilding.mikee.ai",
    unsubscribe_url: str = "https://listbuilding.mikee.ai/support/",
) -> str:
    """Wrap rendered email body HTML with branded header + footer."""
    preview_safe = escape(preview)[:140] if preview else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(brand_name)}</title>
</head>
<body style="margin:0; padding:0; background:{PAPER}; font-family:{SANS_FONT}; color:{INK}; line-height:1.6;">
  <!-- Preheader (hidden but visible in inbox preview) -->
  <div style="display:none; max-height:0; overflow:hidden; opacity:0; color:transparent; visibility:hidden;">
    {preview_safe}
  </div>

  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background:{PAPER};">
    <tr>
      <td align="center" style="padding:32px 16px;">
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"
               style="max-width:600px; background:#ffffff; border:1px solid {RULE}; border-radius:10px;">

          <!-- Header -->
          <tr>
            <td style="padding:22px 28px 14px; border-bottom:1px solid {RULE};">
              <a href="{site_url}" style="text-decoration:none; color:{INK}; font-family:{DISPLAY_FONT}; font-weight:800; font-size:16px; letter-spacing:-0.01em;">
                listbuilding<span style="color:{ACCENT}">.</span>mikee<span style="color:{ACCENT}">.</span>ai
              </a>
            </td>
          </tr>

          <!-- Body -->
          <tr>
            <td style="padding:28px; font-family:{SANS_FONT}; font-size:16px; color:{INK}; line-height:1.65;">
              {body_html}
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="padding:18px 28px 22px; border-top:1px solid {RULE}; font-family:{SANS_FONT}; font-size:12px; color:{MUTE}; line-height:1.5;">
              You're receiving this because you opted in at <a href="{site_url}" style="color:{ACCENT}; text-decoration:none;">{escape(brand_name)}</a>.
              No upsells. <a href="{unsubscribe_url}" style="color:{ACCENT}; text-decoration:none;">Unsubscribe</a> ·
              <a href="{site_url}/course/" style="color:{ACCENT}; text-decoration:none;">Course</a> ·
              <a href="{site_url}/download/" style="color:{ACCENT}; text-decoration:none;">Download</a>
            </td>
          </tr>
        </table>

        <p style="max-width:600px; padding:14px 8px 0; font-family:{SANS_FONT}; font-size:11px; color:{MUTE}; text-align:center; margin:0;">
          MIT licensed. Built by <a href="https://mikee.ai" style="color:{MUTE}; text-decoration:underline;">Mikee</a>.
        </p>
      </td>
    </tr>
  </table>
</body>
</html>"""


# Markdown → HTML styling adjustments (applied via inline-style replacement on
# common markdown-converted tags before wrap_html).
def style_inline(html: str) -> str:
    """Add inline styles to common HTML tags produced by markdown.markdown.

    Email clients ignore <style> blocks, so every styled tag must carry
    style="..." inline.
    """
    repls = [
        ("<h1>", f'<h1 style="font-family:{DISPLAY_FONT}; font-weight:800; font-size:28px; line-height:1.15; letter-spacing:-0.02em; color:{INK}; margin:0 0 12px;">'),
        ("<h2>", f'<h2 style="font-family:{DISPLAY_FONT}; font-weight:700; font-size:22px; line-height:1.2; letter-spacing:-0.015em; color:{INK}; margin:24px 0 10px; padding-bottom:6px; border-bottom:1px solid {RULE};">'),
        ("<h3>", f'<h3 style="font-family:{DISPLAY_FONT}; font-weight:700; font-size:18px; line-height:1.25; color:{INK}; margin:20px 0 8px;">'),
        ("<p>", f'<p style="font-family:{SANS_FONT}; font-size:16px; line-height:1.65; color:{INK}; margin:0 0 14px;">'),
        ("<ul>", f'<ul style="font-family:{SANS_FONT}; font-size:16px; line-height:1.65; color:{INK}; margin:0 0 14px; padding-left:22px;">'),
        ("<ol>", f'<ol style="font-family:{SANS_FONT}; font-size:16px; line-height:1.65; color:{INK}; margin:0 0 14px; padding-left:22px;">'),
        ("<li>", '<li style="margin:0.25em 0;">'),
        ("<a ", f'<a style="color:{ACCENT}; text-decoration:underline;" '),
        ("<strong>", f'<strong style="color:{INK}; font-weight:700;">'),
        ("<code>", f'<code style="background:{TINT}; padding:2px 5px; border-radius:3px; font-family:ui-monospace, SFMono-Regular, Menlo, monospace; font-size:13.5px; color:{INK};">'),
        ("<pre>", f'<pre style="background:{INK}; color:{PAPER}; padding:14px 16px; border-radius:6px; overflow-x:auto; font-family:ui-monospace, SFMono-Regular, Menlo, monospace; font-size:13px; line-height:1.55; margin:14px 0;">'),
        ("<blockquote>", f'<blockquote style="border-left:3px solid {ACCENT}; padding:6px 14px; margin:18px 0; background:{TINT}; border-radius:0 4px 4px 0; font-family:{DISPLAY_FONT}; font-style:italic; color:{INK};">'),
        ("<hr>", f'<hr style="border:0; border-top:1px solid {RULE}; margin:24px 0;">'),
        ("<hr/>", f'<hr style="border:0; border-top:1px solid {RULE}; margin:24px 0;"/>'),
    ]
    for old, new in repls:
        html = html.replace(old, new)
    return html
