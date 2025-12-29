"""
Market Research Agent - Discovers WordPress plugin opportunities
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from typing import Dict, Any, List
from datetime import datetime
from base_agent import BaseAgent
from market_intelligence.wordpress_api import WordPressOrgAPI


class MarketResearchAgent(BaseAgent):
    """
    Autonomous agent that researches WordPress plugin market opportunities.

    Responsibilities:
    - Analyze WordPress.org plugin directory
    - Identify market gaps and opportunities
    - Track trending categories
    - Discover user pain points
    - Generate plugin ideas
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        super().__init__("MarketResearchAgent", config_path)
        self.wp_api = WordPressOrgAPI()

    def execute(self, task_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute market research task

        Args:
            task_params: {
                "mode": "discover_opportunities" | "analyze_category" | "find_gaps",
                "category": Optional[str],  # For analyze_category mode
                "limit": Optional[int]  # Number of opportunities to return
            }

        Returns:
            Research results with opportunities found
        """
        mode = task_params.get("mode", "discover_opportunities")

        try:
            if mode == "discover_opportunities":
                result = self._discover_opportunities(
                    limit=task_params.get("limit", 10)
                )
            elif mode == "analyze_category":
                category = task_params.get("category")
                if not category:
                    raise ValueError("Category required for analyze_category mode")
                result = self._analyze_category(category)
            elif mode == "find_gaps":
                result = self._find_market_gaps(
                    limit=task_params.get("limit", 5)
                )
            else:
                raise ValueError(f"Unknown mode: {mode}")

            self.log_execution(
                task=mode,
                status="success",
                details={"opportunities_found": len(result.get("opportunities", []))}
            )

            return result

        except Exception as e:
            self.log_execution(
                task=mode,
                status="failed",
                details={"error": str(e)}
            )
            raise

    def _discover_opportunities(self, limit: int = 10) -> Dict[str, Any]:
        """
        Discover new plugin opportunities across multiple categories

        Returns:
            Dictionary with discovered opportunities
        """
        self.logger.info("Starting opportunity discovery...")

        # Get trending categories
        trending = self.wp_api.get_trending_tags(limit=20)

        opportunities = []

        for trend in trending[:limit]:
            category = trend['tag']
            self.logger.info(f"Analyzing category: {category}")

            # Analyze competition
            competition = self.wp_api.analyze_plugin_competition(category)

            # Find gaps
            gaps = self.wp_api.find_gaps_in_market(category)

            # Use AI to generate plugin ideas based on gaps
            ideas = self._generate_plugin_ideas(category, competition, gaps)

            opportunity = {
                "category": category,
                "plugin_count": trend['plugin_count'],
                "competition_level": competition['competition_level'],
                "average_rating": competition.get('average_rating', 0),
                "gaps_found": gaps.get('gaps_found', 0),
                "opportunities": gaps.get('opportunities', []),
                "plugin_ideas": ideas,
                "discovered_at": datetime.now().isoformat()
            }

            opportunities.append(opportunity)

        return {
            "total_opportunities": len(opportunities),
            "opportunities": opportunities,
            "generated_at": datetime.now().isoformat()
        }

    def _analyze_category(self, category: str) -> Dict[str, Any]:
        """Deep analysis of a specific category"""
        self.logger.info(f"Deep analysis of category: {category}")

        competition = self.wp_api.analyze_plugin_competition(category)
        gaps = self.wp_api.find_gaps_in_market(category)

        # Get detailed info on top competitors
        top_competitors_details = []
        for comp in competition.get('top_competitors', [])[:3]:
            slug = comp.get('slug')
            if slug:
                details = self.wp_api.get_plugin_info(slug)
                if details:
                    top_competitors_details.append({
                        "name": details.get('name'),
                        "slug": slug,
                        "description": details.get('short_description'),
                        "active_installs": details.get('active_installs'),
                        "rating": details.get('rating'),
                        "ratings_count": details.get('num_ratings'),
                        "last_updated": details.get('last_updated')
                    })

        # Generate strategic analysis using AI
        analysis = self._generate_strategic_analysis(
            category,
            competition,
            gaps,
            top_competitors_details
        )

        return {
            "category": category,
            "competition": competition,
            "gaps": gaps,
            "top_competitors_detailed": top_competitors_details,
            "ai_analysis": analysis,
            "analyzed_at": datetime.now().isoformat()
        }

    def _find_market_gaps(self, limit: int = 5) -> Dict[str, Any]:
        """Find categories with the most significant market gaps"""
        self.logger.info("Searching for market gaps...")

        categories_to_check = [
            'ai', 'automation', 'productivity', 'crm', 'analytics',
            'marketing', 'conversion', 'personalization', 'api',
            'integration', 'workflow', 'collaboration', 'dashboard',
            'reporting', 'notification', 'email', 'sms', 'chat'
        ]

        gaps_found = []

        for category in categories_to_check:
            self.logger.info(f"Checking gaps in: {category}")

            gap_analysis = self.wp_api.find_gaps_in_market(category)
            competition = self.wp_api.analyze_plugin_competition(category)

            # Score the opportunity
            gap_score = self._score_gap_opportunity(gap_analysis, competition)

            if gap_score > 6.0:  # Only include promising gaps
                gaps_found.append({
                    "category": category,
                    "gap_score": gap_score,
                    "gap_analysis": gap_analysis,
                    "competition": competition
                })

        # Sort by gap score
        gaps_found.sort(key=lambda x: x['gap_score'], reverse=True)

        return {
            "total_gaps_analyzed": len(categories_to_check),
            "significant_gaps": len(gaps_found),
            "top_gaps": gaps_found[:limit],
            "analyzed_at": datetime.now().isoformat()
        }

    def _generate_plugin_ideas(
        self,
        category: str,
        competition: Dict[str, Any],
        gaps: Dict[str, Any]
    ) -> List[str]:
        """Use AI to generate plugin ideas based on market analysis"""

        prompt = f"""Based on this WordPress plugin market analysis, generate 3 innovative plugin ideas:

Category: {category}
Competition Level: {competition.get('competition_level')}
Total Existing Plugins: {competition.get('total_plugins')}
Average Rating: {competition.get('average_rating')}

Market Gaps Found:
{json.dumps(gaps.get('opportunities', []), indent=2)}

Top Competitors:
{json.dumps(competition.get('top_competitors', [])[:3], indent=2)}

Generate 3 specific plugin ideas that:
1. Fill identified market gaps
2. Solve real user problems
3. Have clear differentiation from existing plugins
4. Are technically feasible to build

Format each idea as:
- [Plugin Name]: [One-sentence description]

Be creative but practical."""

        try:
            system_prompt = "You are an expert WordPress plugin market analyst and product strategist. Generate innovative, practical plugin ideas based on market data."

            response = self.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                model="primary",
                temperature=0.8
            )

            # Parse ideas from response
            ideas = [line.strip() for line in response.split('\n') if line.strip() and line.strip().startswith('-')]

            return ideas[:3] if ideas else ["AI generation failed - manual review needed"]

        except Exception as e:
            self.logger.error(f"Failed to generate ideas: {e}")
            return [f"Error generating ideas: {str(e)}"]

    def _generate_strategic_analysis(
        self,
        category: str,
        competition: Dict[str, Any],
        gaps: Dict[str, Any],
        competitors: List[Dict[str, Any]]
    ) -> str:
        """Generate strategic market analysis using AI"""

        prompt = f"""Provide a strategic analysis of this WordPress plugin market opportunity:

Category: {category}

Market Metrics:
- Total Plugins: {competition.get('total_plugins')}
- Competition Level: {competition.get('competition_level')}
- Average Installs: {competition.get('average_installs')}
- Average Rating: {competition.get('average_rating')}

Top 3 Competitors:
{json.dumps(competitors, indent=2)}

Market Gaps:
{json.dumps(gaps, indent=2)}

Provide:
1. Market Opportunity Assessment (1-10 score with reasoning)
2. Key Success Factors for entering this market
3. Recommended differentiation strategy
4. Risk factors to consider
5. Estimated time-to-market for a competitive MVP

Be concise but insightful."""

        try:
            system_prompt = "You are a strategic WordPress plugin market analyst with 10 years of experience."

            response = self.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                model="primary",
                temperature=0.7
            )

            return response

        except Exception as e:
            self.logger.error(f"Failed to generate analysis: {e}")
            return f"Analysis generation failed: {str(e)}"

    def _score_gap_opportunity(
        self,
        gap_analysis: Dict[str, Any],
        competition: Dict[str, Any]
    ) -> float:
        """Score a gap opportunity (0-10)"""

        score = 5.0  # Base score

        # More gaps = higher score
        gaps_found = gap_analysis.get('gaps_found', 0)
        score += min(gaps_found * 0.5, 2.0)

        # Lower competition = higher score
        comp_level = competition.get('competition_level', 'high')
        comp_scores = {'none': 2.0, 'low': 1.5, 'medium': 0.5, 'high': -0.5, 'very_high': -1.0}
        score += comp_scores.get(comp_level, 0)

        # Low average rating = opportunity
        avg_rating = competition.get('average_rating', 0)
        if avg_rating < 3.5:
            score += 1.0

        # Many outdated plugins = opportunity
        outdated_ratio = gap_analysis.get('outdated_count', 0) / max(gap_analysis.get('total_plugins', 1), 1)
        score += outdated_ratio * 1.5

        return min(max(score, 0), 10)  # Clamp between 0-10
