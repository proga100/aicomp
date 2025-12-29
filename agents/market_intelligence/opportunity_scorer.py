"""
Opportunity Scorer Agent - Evaluates and prioritizes plugin ideas
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from typing import Dict, Any, List
from datetime import datetime
from base_agent import BaseAgent


class OpportunityScorerAgent(BaseAgent):
    """
    Evaluates plugin opportunities and assigns scores based on multiple criteria.

    Scoring Criteria:
    - Market Size (0-10): Potential user base and demand
    - Competition (0-10): Level and quality of existing solutions
    - Technical Feasibility (0-10): Complexity and development effort
    - Revenue Potential (0-10): Monetization opportunity
    - Development Time (0-10): Speed to market (faster = higher score)
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        super().__init__("OpportunityScorerAgent", config_path)
        self.weights = self.config.get('opportunity_scoring', {}).get('weights', {
            'market_size': 0.25,
            'competition': 0.20,
            'technical_feasibility': 0.20,
            'revenue_potential': 0.25,
            'development_time': 0.10
        })

    def execute(self, task_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score one or more plugin opportunities

        Args:
            task_params: {
                "opportunities": List[Dict] or Dict,  # Single or multiple opportunities
                "threshold": Optional[float]  # Minimum score to include (default: 7.0)
            }

        Returns:
            Scored and ranked opportunities
        """
        opportunities = task_params.get("opportunities", [])
        threshold = task_params.get("threshold", 7.0)

        # Handle single opportunity
        if isinstance(opportunities, dict):
            opportunities = [opportunities]

        try:
            scored_opportunities = []

            for opp in opportunities:
                scored = self._score_opportunity(opp)
                if scored['total_score'] >= threshold:
                    scored_opportunities.append(scored)

            # Sort by score (highest first)
            scored_opportunities.sort(key=lambda x: x['total_score'], reverse=True)

            result = {
                "total_evaluated": len(opportunities),
                "passed_threshold": len(scored_opportunities),
                "threshold": threshold,
                "opportunities": scored_opportunities,
                "scored_at": datetime.now().isoformat()
            }

            self.log_execution(
                task="score_opportunities",
                status="success",
                details={
                    "evaluated": len(opportunities),
                    "passed": len(scored_opportunities)
                }
            )

            return result

        except Exception as e:
            self.log_execution(
                task="score_opportunities",
                status="failed",
                details={"error": str(e)}
            )
            raise

    def _score_opportunity(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Score a single opportunity across all criteria"""

        # Use AI to score the opportunity
        scores = self._ai_score_opportunity(opportunity)

        # Calculate weighted total
        total_score = (
            scores['market_size'] * self.weights['market_size'] +
            scores['competition'] * self.weights['competition'] +
            scores['technical_feasibility'] * self.weights['technical_feasibility'] +
            scores['revenue_potential'] * self.weights['revenue_potential'] +
            scores['development_time'] * self.weights['development_time']
        )

        # Determine priority
        if total_score >= 8.5:
            priority = "VERY HIGH"
        elif total_score >= 7.5:
            priority = "HIGH"
        elif total_score >= 6.5:
            priority = "MEDIUM"
        else:
            priority = "LOW"

        return {
            **opportunity,
            "scores": scores,
            "total_score": round(total_score, 2),
            "priority": priority,
            "recommendation": self._generate_recommendation(opportunity, scores, total_score)
        }

    def _ai_score_opportunity(self, opportunity: Dict[str, Any]) -> Dict[str, float]:
        """Use AI to score opportunity across all criteria"""

        category = opportunity.get('category', 'unknown')
        competition_level = opportunity.get('competition_level', 'unknown')
        plugin_count = opportunity.get('plugin_count', 0)
        avg_rating = opportunity.get('average_rating', 0)
        gaps = opportunity.get('opportunities', [])
        plugin_ideas = opportunity.get('plugin_ideas', [])

        prompt = f"""Score this WordPress plugin opportunity on a scale of 0-10 for each criterion:

Category: {category}
Competition Level: {competition_level}
Existing Plugins: {plugin_count}
Average Rating: {avg_rating}

Market Gaps:
{json.dumps(gaps, indent=2)}

Proposed Plugin Ideas:
{json.dumps(plugin_ideas, indent=2)}

Score each criterion (0-10) with brief reasoning:

1. MARKET SIZE (0-10): How large is the potential user base?
   - Consider: WordPress market demand, search volume, category popularity
   - 10 = Massive market (100K+ potential users)
   - 5 = Medium market (10K-100K users)
   - 0 = Tiny niche (<1K users)

2. COMPETITION (0-10): How favorable is the competitive landscape?
   - Consider: Number of competitors, their quality, market saturation
   - 10 = No/weak competition, easy to differentiate
   - 5 = Moderate competition, differentiation possible
   - 0 = Dominant players, very hard to compete

3. TECHNICAL FEASIBILITY (0-10): How easy is it to build?
   - Consider: Technical complexity, required integrations, WordPress APIs
   - 10 = Simple, can build in 2-4 weeks
   - 5 = Moderate, needs 2-3 months
   - 0 = Very complex, 6+ months

4. REVENUE POTENTIAL (0-10): How much money can this make?
   - Consider: Willingness to pay, price points, market size
   - 10 = $10K+ monthly potential
   - 5 = $2K-10K monthly potential
   - 0 = <$500 monthly potential

5. DEVELOPMENT TIME (0-10): How quickly can we launch?
   - Consider: MVP scope, complexity, testing needs
   - 10 = Can launch MVP in 2-4 weeks
   - 5 = Needs 2-3 months
   - 0 = 6+ months to MVP

Return ONLY a JSON object with scores:
{{
  "market_size": X.X,
  "competition": X.X,
  "technical_feasibility": X.X,
  "revenue_potential": X.X,
  "development_time": X.X,
  "reasoning": {{
    "market_size": "brief explanation",
    "competition": "brief explanation",
    "technical_feasibility": "brief explanation",
    "revenue_potential": "brief explanation",
    "development_time": "brief explanation"
  }}
}}"""

        try:
            system_prompt = "You are an expert WordPress plugin market analyst. Provide objective, data-driven scores."

            response = self.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                model="primary",
                temperature=0.5
            )

            # Extract JSON from response
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]

            scores_data = json.loads(response.strip())

            # Validate scores are in range
            scores = {}
            for key in ['market_size', 'competition', 'technical_feasibility', 'revenue_potential', 'development_time']:
                score = float(scores_data.get(key, 5.0))
                scores[key] = min(max(score, 0.0), 10.0)  # Clamp 0-10

            scores['reasoning'] = scores_data.get('reasoning', {})

            return scores

        except Exception as e:
            self.logger.error(f"AI scoring failed: {e}")
            # Return default middle scores if AI fails
            return {
                'market_size': 5.0,
                'competition': 5.0,
                'technical_feasibility': 5.0,
                'revenue_potential': 5.0,
                'development_time': 5.0,
                'reasoning': {
                    'error': f"AI scoring failed: {str(e)}"
                }
            }

    def _generate_recommendation(
        self,
        opportunity: Dict[str, Any],
        scores: Dict[str, float],
        total_score: float
    ) -> str:
        """Generate a recommendation for this opportunity"""

        if total_score >= 8.5:
            action = "STRONGLY RECOMMEND - Build immediately"
        elif total_score >= 7.5:
            action = "RECOMMEND - High priority for development"
        elif total_score >= 6.5:
            action = "CONSIDER - Good potential but validate further"
        else:
            action = "SKIP - Focus on better opportunities"

        # Identify strengths and weaknesses
        strengths = []
        weaknesses = []

        for criterion, score in scores.items():
            if criterion == 'reasoning':
                continue
            if score >= 7.5:
                strengths.append(criterion.replace('_', ' ').title())
            elif score <= 5.0:
                weaknesses.append(criterion.replace('_', ' ').title())

        recommendation = f"{action}\n\n"

        if strengths:
            recommendation += f"Strengths: {', '.join(strengths)}\n"
        if weaknesses:
            recommendation += f"Weaknesses: {', '.join(weaknesses)}\n"

        return recommendation.strip()

    def get_top_opportunities(
        self,
        scored_opportunities: List[Dict[str, Any]],
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get top N opportunities by score"""
        sorted_opps = sorted(
            scored_opportunities,
            key=lambda x: x.get('total_score', 0),
            reverse=True
        )
        return sorted_opps[:limit]
