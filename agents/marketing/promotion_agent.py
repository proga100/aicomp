"""
Plugin Promotion Agent - Creates marketing content and promotes plugins
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from typing import Dict, Any, List
from datetime import datetime
from base_agent import BaseAgent


class PluginPromotionAgent(BaseAgent):
    """
    Autonomous agent that creates marketing content and promotes WordPress plugins.

    Responsibilities:
    - Generate marketing copy (sales pages, feature descriptions)
    - Create SEO-optimized content (blog posts, tutorials)
    - Write social media posts (Twitter, LinkedIn, Facebook)
    - Generate email campaigns
    - Create video scripts for demos
    - Write press releases
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        super().__init__("PluginPromotionAgent", config_path)

    def execute(self, task_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute promotion task

        Args:
            task_params: {
                "mode": "full_campaign" | "sales_page" | "social_media" | "blog_post" | "email",
                "plugin_name": str,
                "plugin_description": str,
                "target_audience": str,
                "key_features": List[str],
                "pricing": Optional[Dict]
            }

        Returns:
            Generated marketing content
        """
        mode = task_params.get("mode", "full_campaign")
        plugin_name = task_params.get("plugin_name")
        plugin_description = task_params.get("plugin_description")

        if not plugin_name or not plugin_description:
            raise ValueError("plugin_name and plugin_description are required")

        try:
            if mode == "full_campaign":
                result = self._create_full_campaign(task_params)
            elif mode == "sales_page":
                result = self._create_sales_page(task_params)
            elif mode == "social_media":
                result = self._create_social_media_posts(task_params)
            elif mode == "blog_post":
                result = self._create_blog_post(task_params)
            elif mode == "email":
                result = self._create_email_campaign(task_params)
            else:
                raise ValueError(f"Unknown mode: {mode}")

            self.log_execution(
                task=mode,
                status="success",
                details={"plugin": plugin_name}
            )

            return result

        except Exception as e:
            self.log_execution(
                task=mode,
                status="failed",
                details={"error": str(e)}
            )
            raise

    def _create_full_campaign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a complete marketing campaign"""
        self.logger.info(f"Creating full campaign for: {params['plugin_name']}")

        campaign = {
            "plugin_name": params["plugin_name"],
            "sales_page": self._create_sales_page(params),
            "social_media": self._create_social_media_posts(params),
            "blog_posts": self._generate_blog_post_ideas(params),
            "email_sequence": self._create_email_campaign(params),
            "press_release": self._create_press_release(params),
            "video_script": self._create_video_script(params),
            "created_at": datetime.now().isoformat()
        }

        return campaign

    def _create_sales_page(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Generate sales page copy"""

        prompt = f"""Create compelling sales page copy for a WordPress plugin:

Plugin Name: {params['plugin_name']}
Description: {params['plugin_description']}
Target Audience: {params.get('target_audience', 'WordPress site owners')}
Key Features: {json.dumps(params.get('key_features', []), indent=2)}

Generate a complete sales page with:
1. Attention-grabbing headline
2. Problem statement (what pain does it solve?)
3. Solution overview
4. Key features & benefits (features tell, benefits sell)
5. Social proof section (testimonial template)
6. Pricing section
7. Strong call-to-action
8. FAQ section (5 questions)

Write in a persuasive, benefit-focused style. Focus on transformation, not just features.
Format as JSON with sections."""

        try:
            system_prompt = "You are an expert copywriter specializing in SaaS and WordPress plugins. Write persuasive, conversion-focused copy."

            response = self.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                model="primary",
                temperature=0.7
            )

            # Try to parse as JSON, fallback to text
            try:
                # Remove markdown code blocks if present
                clean_response = response.strip()
                if clean_response.startswith("```json"):
                    clean_response = clean_response[7:]
                if clean_response.startswith("```"):
                    clean_response = clean_response[3:]
                if clean_response.endswith("```"):
                    clean_response = clean_response[:-3]

                return json.loads(clean_response.strip())
            except:
                return {"sales_page": response}

        except Exception as e:
            self.logger.error(f"Failed to generate sales page: {e}")
            return {"error": str(e)}

    def _create_social_media_posts(self, params: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate social media posts for multiple platforms"""

        prompt = f"""Create social media launch posts for a WordPress plugin:

Plugin Name: {params['plugin_name']}
Description: {params['plugin_description']}
Key Features: {json.dumps(params.get('key_features', []), indent=2)}

Generate 5 posts for EACH platform:

**Twitter/X (280 chars max):**
- Make them punchy, benefit-focused
- Include relevant hashtags (#WordPress #Plugin)
- Add urgency or curiosity

**LinkedIn (Professional tone):**
- Focus on business benefits, ROI
- Thought leadership angle
- Professional hashtags

**Facebook (Conversational):**
- Community-focused
- Tell a story
- Ask questions to engage

**Reddit r/WordPress (Value-first, no spam):**
- Educational angle
- Solve a problem
- Offer value before promoting

Return as JSON with platform keys and array of 5 posts each."""

        try:
            system_prompt = "You are a social media expert specializing in SaaS and WordPress plugin marketing."

            response = self.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                model="primary",
                temperature=0.8
            )

            # Try to parse as JSON
            try:
                clean_response = response.strip()
                if clean_response.startswith("```json"):
                    clean_response = clean_response[7:]
                if clean_response.startswith("```"):
                    clean_response = clean_response[3:]
                if clean_response.endswith("```"):
                    clean_response = clean_response[:-3]

                return json.loads(clean_response.strip())
            except:
                return {"posts": response}

        except Exception as e:
            self.logger.error(f"Failed to generate social posts: {e}")
            return {"error": str(e)}

    def _create_blog_post(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Generate an SEO-optimized blog post"""

        prompt = f"""Write an SEO-optimized blog post for:

Plugin Name: {params['plugin_name']}
Description: {params['plugin_description']}
Target Keywords: {params.get('target_keywords', ['wordpress plugin', 'wordpress tool'])}

Write a 1500-word blog post with:
1. SEO-optimized title (60 chars)
2. Meta description (155 chars)
3. Introduction (hook the reader)
4. Problem breakdown (pain points)
5. Solution walkthrough (how plugin solves it)
6. Step-by-step tutorial
7. Benefits & use cases
8. Comparison to alternatives
9. Conclusion with CTA

Include:
- H2 and H3 subheadings
- Bullet points for readability
- Internal linking suggestions
- Image alt text suggestions

Return as JSON with title, meta_description, content fields."""

        try:
            system_prompt = "You are an expert WordPress blogger and SEO specialist. Write engaging, optimized content."

            response = self.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                model="primary",
                temperature=0.7,
                max_tokens=8000
            )

            try:
                clean_response = response.strip()
                if clean_response.startswith("```json"):
                    clean_response = clean_response[7:]
                if clean_response.startswith("```"):
                    clean_response = clean_response[3:]
                if clean_response.endswith("```"):
                    clean_response = clean_response[:-3]

                return json.loads(clean_response.strip())
            except:
                return {"blog_post": response}

        except Exception as e:
            self.logger.error(f"Failed to generate blog post: {e}")
            return {"error": str(e)}

    def _generate_blog_post_ideas(self, params: Dict[str, Any]) -> List[str]:
        """Generate blog post topic ideas"""

        prompt = f"""Generate 10 blog post ideas for promoting this WordPress plugin:

Plugin: {params['plugin_name']}
Description: {params['plugin_description']}

Blog post ideas should:
- Target different stages of customer journey (awareness, consideration, decision)
- Include how-to guides, tutorials, comparisons
- Be SEO-friendly (target long-tail keywords)
- Provide genuine value (not just promotional)

Return as a JSON array of objects with: title, target_keyword, content_angle"""

        try:
            response = self.call_llm(
                prompt=prompt,
                system_prompt="You are a content strategist for WordPress businesses.",
                model="primary",
                temperature=0.8
            )

            try:
                clean_response = response.strip()
                if clean_response.startswith("```json"):
                    clean_response = clean_response[7:]
                if clean_response.startswith("```"):
                    clean_response = clean_response[3:]
                if clean_response.endswith("```"):
                    clean_response = clean_response[:-3]

                return json.loads(clean_response.strip())
            except:
                return [response]

        except Exception as e:
            self.logger.error(f"Failed to generate blog ideas: {e}")
            return []

    def _create_email_campaign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate email marketing sequence"""

        prompt = f"""Create a 5-email launch sequence for:

Plugin: {params['plugin_name']}
Description: {params['plugin_description']}

Email sequence:
1. Pre-launch teaser (build curiosity)
2. Launch announcement (excitement!)
3. Feature spotlight (deep dive on key feature)
4. Social proof & testimonials
5. Last chance / urgency

For each email provide:
- Subject line (A/B test versions)
- Preview text
- Email body (HTML-friendly)
- CTA button text

Return as JSON array of email objects."""

        try:
            response = self.call_llm(
                prompt=prompt,
                system_prompt="You are an email marketing expert for SaaS products.",
                model="primary",
                temperature=0.7
            )

            try:
                clean_response = response.strip()
                if clean_response.startswith("```json"):
                    clean_response = clean_response[7:]
                if clean_response.startswith("```"):
                    clean_response = clean_response[3:]
                if clean_response.endswith("```"):
                    clean_response = clean_response[:-3]

                return json.loads(clean_response.strip())
            except:
                return {"emails": response}

        except Exception as e:
            self.logger.error(f"Failed to generate email campaign: {e}")
            return {"error": str(e)}

    def _create_press_release(self, params: Dict[str, Any]) -> str:
        """Generate press release"""

        prompt = f"""Write a professional press release for:

Plugin: {params['plugin_name']}
Description: {params['plugin_description']}

Follow AP style press release format:
- Headline
- Subheadline
- Dateline
- Lead paragraph (who, what, when, where, why)
- Body (key features, benefits, quotes)
- Boilerplate about company
- Contact information

Make it newsworthy and professional."""

        try:
            response = self.call_llm(
                prompt=prompt,
                system_prompt="You are a PR professional writing for tech media.",
                model="primary",
                temperature=0.6
            )

            return response

        except Exception as e:
            self.logger.error(f"Failed to generate press release: {e}")
            return f"Error: {str(e)}"

    def _create_video_script(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate video demo script"""

        prompt = f"""Write a 2-minute video script for:

Plugin: {params['plugin_name']}
Description: {params['plugin_description']}

Format:
- Hook (first 5 seconds - grab attention!)
- Problem setup (15 seconds)
- Solution demo (60 seconds)
- Benefits recap (20 seconds)
- CTA (20 seconds)

Include:
- Narration script
- Visual cues
- Text overlay suggestions
- Background music mood

Return as JSON with sections."""

        try:
            response = self.call_llm(
                prompt=prompt,
                system_prompt="You are a video script writer for product demos.",
                model="primary",
                temperature=0.7
            )

            try:
                clean_response = response.strip()
                if clean_response.startswith("```json"):
                    clean_response = clean_response[7:]
                if clean_response.startswith("```"):
                    clean_response = clean_response[3:]
                if clean_response.endswith("```"):
                    clean_response = clean_response[:-3]

                return json.loads(clean_response.strip())
            except:
                return {"script": response}

        except Exception as e:
            self.logger.error(f"Failed to generate video script: {e}")
            return {"error": str(e)}
