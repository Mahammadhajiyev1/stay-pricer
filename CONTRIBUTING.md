# Contributing to StayPricer

Thank you for your interest in contributing to StayPricer! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other community members

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable
   - Environment details (OS, browser, versions)

### Suggesting Features

1. Check if the feature has been suggested
2. Create a new issue with:
   - Clear use case
   - Expected behavior
   - Benefits to users
   - Possible implementation approach

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**

   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow existing code style
   - Add tests for new features
   - Update documentation
   - Keep commits focused and atomic

4. **Test your changes**

   ```bash
   # Backend tests
   cd apps/api
   pytest

   # Frontend lint
   cd apps/web
   npm run lint
   ```

5. **Commit with clear messages**

   ```bash
   git commit -m "Add feature: brief description"
   ```

6. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

## Development Guidelines

### Backend (Python/FastAPI)

- Follow PEP 8 style guide
- Use type hints
- Write docstrings for functions
- Add unit tests with pytest
- Use black for formatting
- Use ruff for linting

### Frontend (TypeScript/Next.js)

- Use TypeScript strict mode
- Follow React best practices
- Use functional components
- Write meaningful component names
- Use Tailwind for styling
- Follow Next.js conventions

### Database

- Create migrations for schema changes
- Write reversible migrations
- Test migrations up and down
- Document schema changes

### Testing

- Write tests for new features
- Maintain or improve test coverage
- Test edge cases
- Mock external services

## Project Structure

```
price-pilot/
├── apps/
│   ├── api/          # FastAPI backend
│   │   ├── services/  # Business logic
│   │   ├── routers/   # API endpoints
│   │   ├── models/    # Database models
│   │   └── tests/     # Unit tests
│   └── web/          # Next.js frontend
│       ├── app/       # Pages
│       ├── components/ # UI components
│       └── lib/       # Utilities
└── infra/            # Infrastructure configs
```

## Commit Message Guidelines

Format: `<type>: <subject>`

Types:

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Code restructuring
- `test`: Adding tests
- `chore`: Maintenance

Examples:

```
feat: add dynamic pricing by day of week
fix: resolve CSV parsing error for empty rows
docs: update deployment guide
test: add tests for pricing algorithm
```

## Review Process

1. PRs require at least one approval
2. All tests must pass
3. No merge conflicts
4. Code follows style guidelines
5. Documentation is updated

## Questions?

- Open a discussion in GitHub Discussions
- Reach out to maintainers
- Check existing documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
