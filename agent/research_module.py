"""SEO/SMO research module — keyword discovery, trend analysis, competitive intel."""

import os
import csv
from datetime import datetime


class ResearchModule:
    """
    Produces keyword lists, trend reports, and competitor intelligence.
    Outputs CSV files to /outputs and logs summaries to the analytics DB.
    """

    def __init__(self, llm_engine, analytics_db, outputs_dir: str = "./outputs"):
        self.llm = llm_engine
        self.db = analytics_db
        self.outputs_dir = outputs_dir
        os.makedirs(outputs_dir, exist_ok=True)

    def discover_keywords(
        self,
        topics: list[str],
        max_keywords: int = 20
    ) -> list[dict]:
        topics_str = ", ".join(topics)
        prompt = (
            f"Generate {max_keywords} keyword ideas related to: {topics_str}. "
            f"For each keyword, provide an estimated monthly search volume (Low/Medium/High) "
            f"and competition level (Low/Medium/High). "
            f"Format as: keyword | volume | competition. "
            f"Focus on B2B SaaS outbound prospecting and CRM-related terms."
        )
        response = self._call_llm(prompt, max_tokens=500)
        return self._parse_keyword_csv(response, topics)

    def analyze_trends(self, topics: list[str]) -> list[dict]:
        topics_str = ", ".join(topics)
        prompt = (
            f"For the topics: {topics_str}, identify 3-5 current trends in the B2B SaaS/CRM space. "
            f"For each trend, describe: what it is, whether it's growing/stable/declining, "
            f"and a potential LinkedIn content angle. "
            f"Format: trend | direction | angle."
        )
        response = self._call_llm(prompt, max_tokens=400)
        return self._parse_trends(response)

    def get_competitor_intel(self, company_name: str) -> str:
        prompt = (
            f"Give me a brief competitive intel brief on {company_name} in the CRM/SaaS space. "
            f"Cover: recent product or company news, market positioning, strengths and weaknesses "
            f"from a buyer's perspective, and talking points for a founder-level outreach. "
            f"Keep it to 5 bullet points, 2 sentences each."
        )
        return self._call_llm(prompt, max_tokens=300)

    def generate_outreach_angles(
        self,
        keywords: list[str],
        competitor_intel: str
    ) -> list[str]:
        return self.llm.generate_outreach_angles(keywords, competitor_intel)

    def save_keywords_csv(self, keywords: list[dict], filename: str = "") -> str:
        if not filename:
            filename = f"keywords_{datetime.now().strftime('%Y-%m-%d')}.csv"
        path = os.path.join(self.outputs_dir, filename)
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["keyword", "estimated_volume", "competition", "source"])
            writer.writeheader()
            writer.writerows(keywords)
        self.db.save_research_output("keywords", path, f"{len(keywords)} keywords discovered")
        return path

    def save_trends_csv(self, trends: list[dict], filename: str = "") -> str:
        if not filename:
            filename = f"trends_{datetime.now().strftime('%Y-%m-%d')}.csv"
        path = os.path.join(self.outputs_dir, filename)
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["topic", "trend_direction", "content_angle"])
            writer.writeheader()
            writer.writerows(trends)
        self.db.save_research_output("trends", path, f"{len(trends)} trends analyzed")
        return path

    def _call_llm(self, prompt: str, max_tokens: int) -> str:
        try:
            return self.llm._call_llm(prompt, max_tokens)
        except Exception:
            return prompt

    def _parse_keyword_csv(self, raw_response: str, topics: list[str]) -> list[dict]:
        results = []
        for line in raw_response.strip().split("\n"):
            line = line.strip()
            if "|" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 3:
                    results.append({
                        "keyword": parts[0],
                        "estimated_volume": parts[1],
                        "competition": parts[2],
                        "source": ", ".join(topics)
                    })
        return results[:20]

    def _parse_trends(self, raw_response: str) -> list[dict]:
        results = []
        for line in raw_response.strip().split("\n"):
            line = line.strip()
            if "|" in line:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 3:
                    results.append({
                        "topic": parts[0],
                        "trend_direction": parts[1],
                        "content_angle": parts[2]
                    })
        return results

    def run_full_research(self, topics: list[str]) -> dict:
        keywords = self.discover_keywords(topics)
        trends = self.analyze_trends(topics)

        keyword_path = self.save_keywords_csv(keywords)
        trends_path = self.save_trends_csv(trends)

        return {
            "keyword_file": keyword_path,
            "trends_file": trends_path,
            "keywords_count": len(keywords),
            "trends_count": len(trends)
        }