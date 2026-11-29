# Security, Privacy and Limitations

## API Credential Protection

Store credentials locally using supported environment
configuration or Streamlit secrets.

Never publish:

- .streamlit/secrets.toml
- Real .env files
- Private keys
- Credential files

## Student Data

SQLite stores learning-related records.

Do not publish development student databases, conversation
history or private student exports.

Use synthetic demonstration profiles for evaluation.

## Authentication Limitation

Student profiles are not authenticated user accounts.

Profile separation is a prototype learning-data feature,
not a production access-control mechanism.

## External AI Processing

Online AI features may transmit educational prompts
and learning context to an external API provider.

Avoid entering confidential or personally sensitive data.

## Knowledge Base Safety

Only index documents that are authorized for processing.

Retrieved document content should be treated as reference
material rather than trusted system instructions.

## Repository Protection

Use .gitignore to exclude credentials, databases,
vector storage, generated files and development backups.

Review the actual staged repository contents before
committing or publishing.

Gitignore rules alone are not a complete security audit.

## AI Reliability

AI-generated educational content can contain errors.

Students should verify important explanations and examples.

## Known Limitations

- Prototype student profiles without real authentication
- Dependence on external API availability for online features
- Heuristic curriculum mastery estimates
- Limited Python programming curriculum
- Potential AI-generated inaccuracies
- No controlled educational effectiveness study
- Previously observed non-blocking Streamlit deprecation warning

## Future Improvements

- Authenticated student accounts
- Role-based access control
- Expanded curriculum
- Stronger retrieval evaluation
- Formal educational outcome assessment
- Production deployment and monitoring
- Improved accessibility and multilingual support
