"""
WordPress.org API Integration
Fetches data about plugins, trends, and market opportunities
"""

import requests
import logging
import json
import os
import hashlib
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta


class WordPressOrgAPI:
    """Interface to WordPress.org Plugin Directory API"""

    BASE_URL = "https://api.wordpress.org/plugins/info/1.2/"
    STATS_URL = "https://api.wordpress.org/stats/plugin/1.0/"
    CACHE_DIR = "data/cache"
    CACHE_DURATION = 3600  # 1 hour in seconds

    def __init__(self):
        self.logger = logging.getLogger("WordPressOrgAPI")
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'AI-Plugin-Company/1.0'
        })

        # Create cache directory if it doesn't exist
        os.makedirs(self.CACHE_DIR, exist_ok=True)

    def _get_cache_key(self, method: str, **kwargs) -> str:
        """Generate a unique cache key from method name and parameters"""
        key_data = f"{method}:{json.dumps(kwargs, sort_keys=True)}"
        return hashlib.md5(key_data.encode()).hexdigest()

    def _get_cache_path(self, cache_key: str) -> str:
        """Get the file path for a cache key"""
        return os.path.join(self.CACHE_DIR, f"{cache_key}.json")

    def _is_cache_valid(self, cache_path: str) -> bool:
        """Check if cache file exists and is less than 1 hour old"""
        if not os.path.exists(cache_path):
            return False

        # Check file age
        file_time = datetime.fromtimestamp(os.path.getmtime(cache_path))
        age = datetime.now() - file_time

        return age.total_seconds() < self.CACHE_DURATION

    def _read_cache(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Read data from cache if valid"""
        cache_path = self._get_cache_path(cache_key)

        if self._is_cache_valid(cache_path):
            try:
                with open(cache_path, 'r') as f:
                    self.logger.info(f"Cache hit for key: {cache_key[:8]}...")
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f"Cache read error: {e}")

        return None

    def _write_cache(self, cache_key: str, data: Dict[str, Any]):
        """Write data to cache"""
        cache_path = self._get_cache_path(cache_key)

        try:
            with open(cache_path, 'w') as f:
                json.dump(data, f)
            self.logger.debug(f"Cache written for key: {cache_key[:8]}...")
        except Exception as e:
            self.logger.warning(f"Cache write error: {e}")

    def search_plugins(
        self,
        search_term: str,
        per_page: int = 24,
        page: int = 1
    ) -> Dict[str, Any]:
        """
        Search for plugins by keyword (with 1-hour caching)

        Args:
            search_term: Search query
            per_page: Results per page (max 250)
            page: Page number

        Returns:
            Dictionary with search results
        """
        # Check cache first
        cache_key = self._get_cache_key('search_plugins',
            search_term=search_term, per_page=per_page, page=page)
        cached_data = self._read_cache(cache_key)

        if cached_data is not None:
            return cached_data

        # Cache miss - make API request
        params = {
            'action': 'query_plugins',
            'request[search]': search_term,
            'request[per_page]': per_page,
            'request[page]': page
        }

        try:
            response = self.session.get(self.BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()

            # Cache the result
            self._write_cache(cache_key, data)

            self.logger.info(f"Search '{search_term}': Found {data.get('info', {}).get('results', 0)} plugins")
            return data

        except Exception as e:
            self.logger.error(f"Search failed for '{search_term}': {e}")
            return {"plugins": [], "info": {"results": 0}}

    def get_plugin_info(self, slug: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific plugin (with 1-hour caching)

        Args:
            slug: Plugin slug (e.g., 'woocommerce')

        Returns:
            Plugin information dictionary or None
        """
        # Check cache first
        cache_key = self._get_cache_key('get_plugin_info', slug=slug)
        cached_data = self._read_cache(cache_key)

        if cached_data is not None:
            return cached_data

        # Cache miss - make API request
        params = {
            'action': 'plugin_information',
            'request[slug]': slug
        }

        try:
            response = self.session.get(self.BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()

            # Cache the result
            self._write_cache(cache_key, data)

            self.logger.info(f"Fetched info for plugin: {slug}")
            return data

        except Exception as e:
            self.logger.error(f"Failed to get info for '{slug}': {e}")
            return None

    def analyze_plugin_competition(self, search_term: str) -> Dict[str, Any]:
        """
        Analyze competition for a plugin category/keyword

        Returns:
            Analysis with metrics about competition level
        """
        results = self.search_plugins(search_term, per_page=100)
        plugins = results.get('plugins', [])
        total_results = results.get('info', {}).get('results', 0)

        if not plugins:
            return {
                "search_term": search_term,
                "competition_level": "none",
                "total_plugins": 0,
                "analysis": "No competition - potential untapped market"
            }

        # Calculate metrics
        active_installs = [p.get('active_installs', 0) for p in plugins]
        ratings = [p.get('rating', 0) for p in plugins if p.get('rating', 0) > 0]

        avg_installs = sum(active_installs) / len(active_installs) if active_installs else 0
        avg_rating = sum(ratings) / len(ratings) if ratings else 0

        # Top 5 competitors
        top_competitors = sorted(
            plugins,
            key=lambda x: x.get('active_installs', 0),
            reverse=True
        )[:5]

        # Determine competition level
        if total_results < 10:
            competition = "low"
        elif total_results < 50:
            competition = "medium"
        elif total_results < 200:
            competition = "high"
        else:
            competition = "very_high"

        return {
            "search_term": search_term,
            "total_plugins": total_results,
            "competition_level": competition,
            "average_installs": int(avg_installs),
            "average_rating": round(avg_rating, 2),
            "top_competitors": [
                {
                    "name": p.get('name'),
                    "slug": p.get('slug'),
                    "active_installs": p.get('active_installs', 0),
                    "rating": p.get('rating', 0),
                    "last_updated": p.get('last_updated')
                }
                for p in top_competitors
            ]
        }

    def get_trending_tags(self, limit: int = 50) -> List[str]:
        """
        Get popular/trending plugin tags (categories)

        Returns:
            List of trending tags
        """
        # WordPress.org doesn't have a direct trending API,
        # so we'll search popular categories
        popular_categories = [
            'woocommerce', 'seo', 'contact-form', 'security',
            'analytics', 'social-media', 'ecommerce', 'gallery',
            'slider', 'marketing', 'payment', 'membership',
            'booking', 'events', 'lms', 'backup', 'performance'
        ]

        trending = []
        for category in popular_categories:
            results = self.search_plugins(category, per_page=1)
            count = results.get('info', {}).get('results', 0)
            if count > 0:
                trending.append({
                    'tag': category,
                    'plugin_count': count
                })

        # Sort by plugin count
        trending.sort(key=lambda x: x['plugin_count'], reverse=True)

        self.logger.info(f"Found {len(trending)} trending categories")
        return trending[:limit]

    def find_gaps_in_market(self, category: str) -> Dict[str, Any]:
        """
        Analyze a category to find potential gaps/opportunities

        Returns:
            Analysis of market gaps
        """
        results = self.search_plugins(category, per_page=50)
        plugins = results.get('plugins', [])

        if not plugins:
            return {
                "category": category,
                "gap_type": "untapped_market",
                "opportunity": "high",
                "reason": "No existing plugins in this category"
            }

        # Analyze reviews for common complaints
        low_rated = [p for p in plugins if p.get('rating', 0) < 3.5]
        outdated = [
            p for p in plugins
            if self._is_outdated(p.get('last_updated'))
        ]

        gaps = []

        if len(low_rated) > len(plugins) * 0.5:
            gaps.append({
                "type": "quality_gap",
                "description": "Many plugins have low ratings - opportunity for better quality"
            })

        if len(outdated) > len(plugins) * 0.3:
            gaps.append({
                "type": "maintenance_gap",
                "description": "Many plugins are outdated - opportunity for modern alternative"
            })

        # Check if top plugin dominates (potential for competition)
        if plugins:
            top_installs = plugins[0].get('active_installs', 0)
            second_installs = plugins[1].get('active_installs', 0) if len(plugins) > 1 else 0

            if top_installs > second_installs * 5:
                gaps.append({
                    "type": "monopoly",
                    "description": f"Market dominated by {plugins[0].get('name')} - niche opportunities exist"
                })

        return {
            "category": category,
            "total_plugins": len(plugins),
            "gaps_found": len(gaps),
            "opportunities": gaps,
            "low_rated_count": len(low_rated),
            "outdated_count": len(outdated)
        }

    def _is_outdated(self, last_updated: Optional[str]) -> bool:
        """Check if plugin is outdated (not updated in 2+ years)"""
        if not last_updated:
            return True

        try:
            updated_date = datetime.strptime(last_updated, "%Y-%m-%d %I:%M%p %Z")
            two_years_ago = datetime.now() - timedelta(days=730)
            return updated_date < two_years_ago
        except:
            return False
