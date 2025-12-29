# AI Plugin Company - Setup Guide

Welcome to your autonomous AI agent company! This guide will help you set up and run your first market research.

## 🚀 Quick Start (5 minutes)

### Step 1: Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### Step 2: Configure API Keys

```bash
# Copy example config
cp config/config.example.yaml config/config.yaml

# Edit config.yaml with your API keys
# At minimum, you need EITHER Anthropic OR OpenAI key
```

**Required API Keys:**
- **Anthropic API Key** (Recommended - Claude Sonnet 4.5)
  - Get it at: https://console.anthropic.com/
  - Add to `config.yaml` under `ai_models.primary.api_key`

**OR**

- **OpenAI API Key** (Alternative - GPT-4)
  - Get it at: https://platform.openai.com/api-keys
  - Add to `config.yaml` under `ai_models.secondary.api_key`

**Optional but Recommended:**
- Google Custom Search API (for enhanced market research)
- Reddit API (for user sentiment analysis)

### Step 3: Run Your First Market Research

```bash
# Run market research
python scripts/run_market_research.py
```

This will:
1. ✅ Initialize Market Research Agent
2. ✅ Initialize Opportunity Scorer Agent
3. ✅ Analyze 10 WordPress plugin categories
4. ✅ Score opportunities using AI
5. ✅ Display top opportunities
6. ✅ Save results to `data/research/`

**Expected runtime:** 3-5 minutes (depending on API speed)

### Step 4: View Results in Dashboard

```bash
# In a new terminal, start the dashboard
python dashboard/app.py

# Open browser to: http://localhost:5000
```

## 📋 What You'll See

### Market Research Output

The system will analyze WordPress plugin opportunities and show you:

- **Category**: WordPress plugin category analyzed
- **Score**: 0-10 rating (higher = better opportunity)
- **Priority**: VERY HIGH, HIGH, MEDIUM, LOW
- **Competition**: Level of existing competition
- **Plugin Ideas**: AI-generated plugin concepts

### Scoring Criteria

Each opportunity is scored on:
1. **Market Size** (25%): Size of potential user base
2. **Competition** (20%): Competitive landscape analysis
3. **Technical Feasibility** (20%): Ease of development
4. **Revenue Potential** (25%): Monetization opportunity
5. **Development Time** (10%): Speed to market

**Threshold**: By default, only opportunities scoring ≥ 7.0/10 are shown.

## 📊 Understanding Results

### Example Output

```
🎯 Top Plugin Opportunities (Score ≥ 7.0)
┌──────┬────────────────┬──────────┬──────────────┬──────────────┬────────────────────────────┐
│ Rank │ Category       │ Score    │ Priority     │ Competition  │ Ideas                      │
├──────┼────────────────┼──────────┼──────────────┼──────────────┼────────────────────────────┤
│ #1   │ ai             │ 8.7/10   │ VERY HIGH    │ medium       │ - AI Content Optimizer...  │
│ #2   │ automation     │ 8.2/10   │ HIGH         │ low          │ - Workflow Automation...   │
│ #3   │ analytics      │ 7.8/10   │ HIGH         │ high         │ - Advanced Analytics...    │
└──────┴────────────────┴──────────┴──────────────┴──────────────┴────────────────────────────┘
```

### What to Do with Results

**For VERY HIGH priority (8.5+):**
- ✅ Start development immediately
- These are validated market opportunities with strong potential

**For HIGH priority (7.5-8.4):**
- ✅ Add to development roadmap
- Do additional validation if desired

**For MEDIUM priority (6.5-7.4):**
- 🔍 Consider for future development
- May need niche targeting

## 🔧 Configuration Options

### Adjusting Research Parameters

Edit `scripts/run_market_research.py`:

```python
# Number of categories to analyze (default: 10)
task_params={
    "mode": "discover_opportunities",
    "limit": 20  # Analyze more categories
}

# Minimum score threshold (default: 7.0)
task_params={
    "opportunities": research_result.get("opportunities", []),
    "threshold": 6.5  # Lower threshold for more results
}
```

### Analyzing Specific Categories

```python
# Instead of discover_opportunities, use analyze_category
task_params={
    "mode": "analyze_category",
    "category": "ecommerce"  # Analyze specific category
}
```

### Adjusting Scoring Weights

Edit `config/config.yaml`:

```yaml
opportunity_scoring:
  weights:
    market_size: 0.30          # Prioritize large markets
    competition: 0.15          # Less weight on competition
    technical_feasibility: 0.20
    revenue_potential: 0.25
    development_time: 0.10
```

## 📁 Output Files

### Research Results

All results are saved to `data/research/`:

- `latest_research.json` - Most recent research
- `research_2025-12-29T23-30-00.json` - Timestamped archives

### Log Files

Agent execution logs: `logs/aicomp.log`

## 🎯 Next Steps

### Phase 2: Development Agents

Once you've identified opportunities, you'll add:

1. **Product Manager Agent** - Creates PRDs and specs
2. **Developer Agent** - Writes plugin code
3. **QA Agent** - Tests plugins
4. **Security Agent** - Security audits

### Phase 3: Marketing & Distribution

Then automate marketing:

1. **Content Agent** - Blog posts, tutorials
2. **SEO Agent** - Optimization and ranking
3. **Publisher Agent** - WordPress.org submission
4. **Support Agent** - Customer support

## ❓ Troubleshooting

### "Config file not found"

```bash
cp config/config.example.yaml config/config.yaml
# Then edit config.yaml with your API keys
```

### "No AI clients initialized"

You need to set at least one API key in `config.yaml`:
- Either `ai_models.primary.api_key` (Anthropic)
- Or `ai_models.secondary.api_key` (OpenAI)

### "No opportunities found above threshold"

This means no categories scored ≥ 7.0. Try:
- Lower the threshold: Change to 6.0 or 6.5
- Analyze more categories: Increase limit from 10 to 20

### API Rate Limits

If you hit rate limits, adjust in `config.yaml`:

```yaml
rate_limits:
  anthropic_requests_per_minute: 30  # Lower if needed
  openai_requests_per_minute: 40
```

### Dashboard Shows "No data"

Run market research first:
```bash
python scripts/run_market_research.py
```

## 💰 Cost Estimates

### Per Research Run (10 categories):

**Using Claude Sonnet 4.5:**
- ~50-100 API calls
- ~100K-200K tokens total
- **Cost: ~$0.30-$0.60 per run**

**Using GPT-4:**
- Similar token usage
- **Cost: ~$0.20-$0.50 per run**

**Monthly (daily research):**
- 30 research runs × $0.50 = **~$15/month**

Much cheaper than hiring a market researcher ($3K-5K/month)!

## 🎓 Learning Resources

### Understanding the Agents

Read the source code:
- `agents/base_agent.py` - Base agent architecture
- `agents/market_intelligence/market_research_agent.py` - Market research logic
- `agents/orchestrator.py` - Agent coordination

### WordPress Plugin Development

- WordPress Plugin Handbook: https://developer.wordpress.org/plugins/
- WordPress.org Guidelines: https://developer.wordpress.org/plugins/wordpress-org/detailed-plugin-guidelines/

### Multi-Agent Systems

- Swarms Framework: https://github.com/kyegomez/swarms
- LangChain Agents: https://python.langchain.com/docs/modules/agents/

## 📞 Support

Issues or questions?
- Review this guide
- Check logs in `logs/aicomp.log`
- Read the main `README.md`

## 🎉 You're Ready!

You now have a working autonomous market research system.

**Your next actions:**
1. ✅ Run market research weekly
2. ✅ Review top opportunities
3. ✅ Choose 2-3 to develop
4. ✅ Build Phase 2 (development agents)

Welcome to the future of autonomous plugin development! 🚀
