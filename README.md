# Cyber Threat Intelligence Platform

An enterprise-grade, deeply AI-integrated Threat Intelligence Aggregator and Analysis Platform. 

This platform aggregates raw cyber threat feeds from various sources (RSS, APIs), stores them in a robust PostgreSQL database, and utilizes a suite of Hugging Face Transformer models (Flan-T5, DistilBERT) to automatically generate sentiments, severity scores, MITRE ATT&CK recommendations, and Explainable AI (XAI) insights.

## Features
- **Automated Aggregation**: Scheduled background jobs to pull and deduplicate threat intelligence.
- **Deep Learning AI Engine**: Automatic Sentiment Analysis, Zero-Shot categorization, and Threat Severity scoring.
- **Explainable AI (XAI)**: Generates human-readable reasoning and mathematical heatmaps detailing *why* the AI made a specific decision.
- **NLP Entity Extraction**: Regex and Transformer-based NER to pull CVEs, IPs, and Malware signatures.
- **Generative Recommendations**: Context-aware mitigation strategies, patch requirements, and firewall rules.
- **Admin Portal**: A professional React dashboard for managing sources, users, and viewing generated intel.

## Documentation
Please refer to the `docs/` directory for detailed instructions:
- [Installation Guide](docs/INSTALLATION.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [API Reference](docs/API.md)
