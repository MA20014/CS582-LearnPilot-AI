# Testing and Validation

## Testing Strategy

LearnPilot AI was evaluated using automated regression
testing and manual application acceptance testing.

## Recorded Regression Baseline

The previously recorded post-cleanup result was:

- Tests collected: 441
- Tests passed: 441
- Regression exit code: 0
- Recorded execution time: 17.83 seconds

This is a historical development result, not a guarantee
that every future environment will reproduce it.

## Automated Testing Areas

- Learning decision policy
- LangGraph workflows
- Adaptive quizzes
- Student memory
- Conversational tutoring
- Curriculum management
- Knowledge base functionality
- Retrieval contracts and failure handling
- Personalization
- Visual learning
- Study notes
- PDF generation
- Offline recovery
- Workflow execution tracking

## Run Regression Tests

```powershell
python -m pytest --collect-only -q
python -m pytest -q
```

## Manual Acceptance Testing

| Test | Expected Behavior |
|---|---|
| Low assessment score | Remedial learning recommendation |
| Intermediate score | Additional practice |
| High score | Advanced learning recommendation |
| Student profile change | Separate learning history |
| Application restart | Persistent learning records |
| AI tutoring | Relevant educational explanation |
| Knowledge retrieval | Appropriate source material |
| Study notes | Topic-specific educational content |
| PDF export | Readable downloadable document |
| Visual learning | Appropriate educational diagrams |
| Orchestrator | Coordinated workflow and execution trace |

## Clean Installation Verification

Create an independent project copy and virtual environment.

Install dependencies and run the regression suite.

Verify that the application launches without depending
on the original development environment.

## Live Integration Testing

Verify API connectivity and educational retrieval separately
using the supplied live integration utilities.

Live tests may require valid API credentials and incur costs.

## Limitations

Automated test success establishes behavior for tested
conditions. It does not establish universal correctness,
production security or proven educational effectiveness.
