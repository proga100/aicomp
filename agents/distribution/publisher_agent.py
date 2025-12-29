"""
Plugin Publisher Agent - Handles plugin submission and distribution
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from typing import Dict, Any, List
from datetime import datetime
from base_agent import BaseAgent


class PluginPublisherAgent(BaseAgent):
    """
    Autonomous agent that handles plugin publishing and distribution.

    Responsibilities:
    - Generate WordPress.org plugin readme.txt
    - Create changelog and version documentation
    - Prepare plugin assets (banners, icons, screenshots)
    - Generate submission checklists
    - Create marketplace listings (CodeCanyon, etc.)
    - Prepare documentation
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        super().__init__("PluginPublisherAgent", config_path)

    def execute(self, task_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute publishing task

        Args:
            task_params: {
                "mode": "wordpress_org" | "codecanyon" | "documentation" | "full_package",
                "plugin_name": str,
                "plugin_slug": str,
                "description": str,
                "features": List[str],
                "version": str,
                "author": str,
                "tags": List[str]
            }

        Returns:
            Publishing materials
        """
        mode = task_params.get("mode", "full_package")

        try:
            if mode == "wordpress_org":
                result = self._create_wordpress_org_readme(task_params)
            elif mode == "codecanyon":
                result = self._create_codecanyon_listing(task_params)
            elif mode == "documentation":
                result = self._create_documentation(task_params)
            elif mode == "full_package":
                result = self._create_full_publishing_package(task_params)
            else:
                raise ValueError(f"Unknown mode: {mode}")

            self.log_execution(
                task=mode,
                status="success",
                details={"plugin": task_params.get("plugin_name")}
            )

            return result

        except Exception as e:
            self.log_execution(
                task=mode,
                status="failed",
                details={"error": str(e)}
            )
            raise

    def _create_full_publishing_package(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create complete publishing package"""
        self.logger.info(f"Creating full publishing package for: {params.get('plugin_name')}")

        package = {
            "plugin_name": params.get("plugin_name"),
            "wordpress_org": {
                "readme": self._create_wordpress_org_readme(params),
                "submission_checklist": self._create_submission_checklist(params)
            },
            "codecanyon": self._create_codecanyon_listing(params),
            "documentation": self._create_documentation(params),
            "asset_specifications": self._generate_asset_specs(params),
            "changelog": self._create_changelog(params),
            "created_at": datetime.now().isoformat()
        }

        return package

    def _create_wordpress_org_readme(self, params: Dict[str, Any]) -> str:
        """Generate WordPress.org readme.txt"""

        prompt = f"""Generate a complete WordPress.org readme.txt file for:

Plugin Name: {params.get('plugin_name')}
Slug: {params.get('plugin_slug')}
Description: {params.get('description')}
Features: {json.dumps(params.get('features', []), indent=2)}
Version: {params.get('version', '1.0.0')}
Author: {params.get('author', 'AI Plugin Company')}
Tags: {', '.join(params.get('tags', []))}

Follow WordPress.org readme.txt format exactly:
https://wordpress.org/plugins/readme.txt

Include:
=== Plugin Name ===
Contributors: (wordpress.org username)
Donate link:
Tags: (max 12 tags)
Requires at least: 6.0
Tested up to: 6.7
Requires PHP: 7.4
Stable tag: {params.get('version', '1.0.0')}
License: GPLv2 or later
License URI: http://www.gnu.org/licenses/gpl-2.0.html

Short Description (150 chars)

== Description ==
Detailed description with:
- What it does
- Who it's for
- Key features (use bullet points)
- Use cases
- Why it's better

== Installation ==
1. Upload plugin
2. Activate
3. Configure

== Frequently Asked Questions ==
= Question 1? =
Answer

(5 FAQs minimum)

== Screenshots ==
1. Screenshot description
2. Screenshot description

== Changelog ==
= {params.get('version', '1.0.0')} =
* Initial release

== Upgrade Notice ==
= {params.get('version', '1.0.0')} =
Initial release

Generate the complete readme.txt following WordPress.org standards."""

        try:
            system_prompt = "You are a WordPress.org plugin expert. Generate compliant, professional readme.txt files."

            response = self.call_llm(
                prompt=prompt,
                system_prompt=system_prompt,
                model="primary",
                temperature=0.5
            )

            return response

        except Exception as e:
            self.logger.error(f"Failed to generate readme.txt: {e}")
            return f"Error: {str(e)}"

    def _create_submission_checklist(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate WordPress.org submission checklist"""

        checklist = [
            {
                "category": "Code Quality",
                "items": [
                    {"task": "Follow WordPress Coding Standards", "automated": False},
                    {"task": "Sanitize all inputs", "automated": False},
                    {"task": "Escape all outputs", "automated": False},
                    {"task": "Use nonces for forms", "automated": False},
                    {"task": "Use prepared statements for DB queries", "automated": False},
                    {"task": "No PHP errors or warnings", "automated": True},
                    {"task": "Compatible with PHP 7.4+", "automated": True}
                ]
            },
            {
                "category": "WordPress Guidelines",
                "items": [
                    {"task": "GPL-compatible license", "automated": False},
                    {"task": "No external dependencies without user consent", "automated": False},
                    {"task": "Proper plugin headers", "automated": True},
                    {"task": "Unique plugin prefix", "automated": False},
                    {"task": "Internationalization ready", "automated": False}
                ]
            },
            {
                "category": "Documentation",
                "items": [
                    {"task": "Complete readme.txt", "automated": False},
                    {"task": "Changelog included", "automated": False},
                    {"task": "FAQ section", "automated": False},
                    {"task": "Installation instructions", "automated": False}
                ]
            },
            {
                "category": "Assets",
                "items": [
                    {"task": "Plugin icon (128x128 and 256x256)", "automated": False},
                    {"task": "Plugin banner (772x250 and 1544x500)", "automated": False},
                    {"task": "Screenshots (at least 2-3)", "automated": False}
                ]
            },
            {
                "category": "Testing",
                "items": [
                    {"task": "Tested with latest WordPress", "automated": False},
                    {"task": "Tested with previous WordPress version", "automated": False},
                    {"task": "Works with default themes", "automated": False},
                    {"task": "No conflicts with popular plugins", "automated": False},
                    {"task": "Clean install test", "automated": False},
                    {"task": "Upgrade test", "automated": False}
                ]
            }
        ]

        return checklist

    def _create_codecanyon_listing(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate CodeCanyon marketplace listing"""

        prompt = f"""Create a CodeCanyon marketplace listing for:

Plugin: {params.get('plugin_name')}
Description: {params.get('description')}
Features: {json.dumps(params.get('features', []), indent=2)}

Generate:
1. Item Title (60 chars, compelling)
2. Short Description (100 chars)
3. Full Description (HTML formatted, 1000+ words)
   - What it does
   - Key features
   - Use cases
   - Installation guide
   - Support info
4. Tags (15 tags for discoverability)
5. Category suggestions
6. Pricing recommendation ($19, $29, $49, etc.)
7. Demo content description
8. Support policy statement

Return as JSON."""

        try:
            response = self.call_llm(
                prompt=prompt,
                system_prompt="You are a marketplace listing expert for Envato/CodeCanyon.",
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
                return {"listing": response}

        except Exception as e:
            self.logger.error(f"Failed to generate CodeCanyon listing: {e}")
            return {"error": str(e)}

    def _create_documentation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate user documentation"""

        prompt = f"""Create comprehensive user documentation for:

Plugin: {params.get('plugin_name')}
Description: {params.get('description')}
Features: {json.dumps(params.get('features', []), indent=2)}

Generate:
1. **Quick Start Guide** (5 minutes to first result)
2. **Feature Documentation** (each feature explained)
3. **Configuration Guide** (all settings)
4. **Troubleshooting** (common issues + solutions)
5. **FAQ** (15-20 questions)
6. **Developer API** (if applicable)

Return as JSON with sections."""

        try:
            response = self.call_llm(
                prompt=prompt,
                system_prompt="You are a technical writer creating WordPress plugin documentation.",
                model="primary",
                temperature=0.6,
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
                return {"documentation": response}

        except Exception as e:
            self.logger.error(f"Failed to generate documentation: {e}")
            return {"error": str(e)}

    def _generate_asset_specs(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate asset specifications"""

        specs = {
            "wordpress_org": {
                "icon": {
                    "sizes": ["128x128", "256x256"],
                    "format": "PNG or JPG",
                    "file_names": ["icon-128x128.png", "icon-256x256.png"],
                    "description": "Simple, recognizable icon representing the plugin"
                },
                "banner": {
                    "sizes": ["772x250", "1544x500"],
                    "format": "PNG or JPG",
                    "file_names": ["banner-772x250.png", "banner-1544x500.png"],
                    "description": "Eye-catching banner with plugin name and key benefit"
                },
                "screenshots": {
                    "min_count": 3,
                    "max_size": "1280x720 or larger",
                    "format": "PNG or JPG",
                    "description": "Show key features and admin interface"
                }
            },
            "codecanyon": {
                "preview_image": {
                    "size": "590x300",
                    "format": "PNG or JPG",
                    "description": "Main preview image"
                },
                "demo_content": {
                    "description": "Live demo or video walkthrough required"
                }
            },
            "brand_colors": self._suggest_brand_colors(params),
            "design_suggestions": self._generate_design_suggestions(params)
        }

        return specs

    def _suggest_brand_colors(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Suggest brand color palette"""
        # This could use AI to suggest colors based on plugin category
        return {
            "primary": "#4A90E2",
            "secondary": "#50C878",
            "accent": "#FFB700",
            "background": "#F5F7FA",
            "text": "#333333"
        }

    def _generate_design_suggestions(self, params: Dict[str, Any]) -> List[str]:
        """Generate design suggestions for assets"""

        prompt = f"""Suggest visual design concepts for WordPress plugin assets:

Plugin: {params.get('plugin_name')}
Description: {params.get('description')}

Suggest 3 design concepts for the plugin icon and banner:
1. Visual metaphor/symbol to represent the plugin
2. Color palette that fits the plugin's purpose
3. Style (modern, minimal, playful, professional, etc.)
4. Typography suggestions

Return as JSON array of design concepts."""

        try:
            response = self.call_llm(
                prompt=prompt,
                system_prompt="You are a UI/UX designer specializing in plugin branding.",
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
            self.logger.error(f"Failed to generate design suggestions: {e}")
            return []

    def _create_changelog(self, params: Dict[str, Any]) -> str:
        """Generate initial changelog"""

        version = params.get('version', '1.0.0')
        features = params.get('features', [])

        changelog = f"""# Changelog

## [{version}] - {datetime.now().strftime('%Y-%m-%d')}

### Added
"""
        for feature in features:
            changelog += f"- {feature}\n"

        changelog += """
### Changed
- Initial release

### Fixed
- N/A

### Security
- All inputs sanitized and outputs escaped
- Nonce verification implemented
- Prepared statements for database queries
"""

        return changelog
