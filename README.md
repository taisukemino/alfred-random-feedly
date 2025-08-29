# Random Feedly - Alfred Workflow

> 🤖 *This workflow was developed with [Claude Code](https://claude.ai/code)*

Randomly select and open articles from your Feedly feeds and saved articles.

## Installation

Click [Random-Feedly.alfredworkflow](Random-Feedly.alfredworkflow) → View raw to install.

## Setup

1. Get a Feedly developer token: https://feedly.com/v3/auth/dev
2. Configure in Alfred: Right-click workflow → "Configure Workflow Environment Variables"  

## Usage

- `feedly` - Random article from feeds and saved articles
- `feedly feeds` - Random from feeds only  
- `feedly saved` - Random from saved articles only

## Rate Limits

- Developer tokens: 50 requests/day, expire after 30 days
- HTTP 429 = rate limited, wait before retrying

## Notes

- Caches articles for 5 minutes
- Check `~/.alfred_random_feedly.log` for errors

