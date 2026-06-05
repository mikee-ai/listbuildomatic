"""Browser driver for Perplexity (fallback when API isn't enough).

Most of the time we use the Perplexity API in lbo.llm.perplexity. This driver
exists for the *Deep Research* mode (sometimes only available in the UI for
certain plans) and for exporting research as PDF via the "Export as PDF"
button at the bottom of the answer.
"""

from __future__ import annotations

from textwrap import dedent

from lbo.browser.base import BrowserDriver, RunResult


class PerplexityDriver(BrowserDriver):
    name = "perplexity"

    def deep_research_export_pdf(self, query: str, *, save_path: str) -> RunResult:
        task = dedent(f"""\
            Go to perplexity.ai. If not logged in, stop and ask the user to log in once.

            Open the "Deep Research" mode (sometimes labeled "Research").

            Enter this query verbatim:
            ---
            {query}
            ---

            Wait for the research to finish (can take 2-5 minutes — keep checking
            every 30 seconds). Once finished, find the "Export" button at the
            bottom of the answer and click "Export as PDF".

            When the PDF download starts, confirm the file landed at:
            {save_path}

            Return the absolute path to the downloaded PDF as the final result.
        """).strip()
        return self.run(task, max_steps=60)

    def book_list_for_niche(self, niche: str, *, count: int = 50, save_path: str) -> RunResult:
        query = (
            f"Compile the top {count} most-recommended books on {niche}. "
            "Include title, author, a 2-sentence description, and one quote or "
            "key takeaway per book. Group by sub-topic. Cite sources for each. "
            "Format as a numbered list."
        )
        return self.deep_research_export_pdf(query, save_path=save_path)
