# Instagram Sentiment Pipeline

**Cohesion:** 0.31 | **Nodes:** 9

## Nodes

- **Apify Instagram Comment Scraping**  
  
- **Creative Briefs for Meta Ads**  
  
- **Sentiment Analysis Pipeline Pattern**  
  
- **sentiment_insta CLAUDE.md**  
  
- **sentiment_insta preprocessor Skill**  
  
- **sentiment_insta reporter Skill**  
  
- **sentiment_insta scraper Skill**  
  
- **sentiment_insta sentiment Skill**  
  
- **sentiment_insta SPEC.md**  
  

## Internal Edges

- sentiment_insta CLAUDE.md **—references→** sentiment_insta SPEC.md [EXTRACTED]
- sentiment_insta CLAUDE.md **—references→** sentiment_insta scraper Skill [EXTRACTED]
- sentiment_insta CLAUDE.md **—references→** sentiment_insta preprocessor Skill [EXTRACTED]
- sentiment_insta CLAUDE.md **—references→** sentiment_insta sentiment Skill [EXTRACTED]
- sentiment_insta CLAUDE.md **—references→** sentiment_insta reporter Skill [EXTRACTED]
- sentiment_insta CLAUDE.md **—implements→** Sentiment Analysis Pipeline Pattern [EXTRACTED]
- sentiment_insta preprocessor Skill **—references→** sentiment_insta scraper Skill [EXTRACTED]
- sentiment_insta preprocessor Skill **—references→** sentiment_insta sentiment Skill [EXTRACTED]
- sentiment_insta reporter Skill **—references→** sentiment_insta sentiment Skill [EXTRACTED]
- sentiment_insta reporter Skill **—implements→** Creative Briefs for Meta Ads [EXTRACTED]
- sentiment_insta scraper Skill **—implements→** Apify Instagram Comment Scraping [EXTRACTED]

[← Back to index](../index.md)