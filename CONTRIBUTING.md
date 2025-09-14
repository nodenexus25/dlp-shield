# Contributing to DLP Shield

Thank you for your interest in contributing to DLP Shield! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Issues

1. **Search existing issues** first to avoid duplicates
2. **Use issue templates** when available
3. **Provide detailed information**:
   - Operating system and version
   - Python version
   - Steps to reproduce
   - Expected vs actual behavior
   - Error messages and logs

### Suggesting Features

1. **Check the roadmap** in README.md
2. **Open a feature request** with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach
   - Any relevant examples or mockups

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
4. **Test thoroughly**
5. **Submit a pull request**

## 🛠️ Development Setup

### Prerequisites

- Python 3.11+
- Git
- Docker (optional)
- Code editor (VS Code recommended)

### Local Development

1. **Clone your fork**:
   ```bash
   git clone https://github.com/yourusername/dlp-shield.git
   cd dlp-shield
   ```

2. **Set up backend**:
   ```bash
   cd Back-end
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

3. **Set up environment**:
   ```bash
   cp .env.example .env
   # Edit .env with development settings
   ```

4. **Run tests**:
   ```bash
   python -m pytest
   ```

5. **Start development server**:
   ```bash
   uvicorn main:app --reload
   ```

### Development Dependencies

Create `Back-end/requirements-dev.txt`:
```
pytest>=7.0.0
pytest-cov>=4.0.0
flake8>=6.0.0
black>=23.0.0
isort>=5.12.0
mypy>=1.0.0
pre-commit>=3.0.0
bandit>=1.7.0
safety>=2.3.0
```

## 📝 Coding Standards

### Python Code Style

1. **Follow PEP 8** for Python code style
2. **Use Black** for code formatting:
   ```bash
   black .
   ```
3. **Use isort** for import sorting:
   ```bash
   isort .
   ```
4. **Use type hints** where appropriate
5. **Maximum line length**: 88 characters (Black default)

### Code Quality

1. **Run linting**:
   ```bash
   flake8 .
   ```
2. **Type checking**:
   ```bash
   mypy .
   ```
3. **Security scanning**:
   ```bash
   bandit -r .
   safety check
   ```

### Frontend Code Style

1. **Use consistent indentation** (2 spaces)
2. **Follow modern JavaScript practices**
3. **Use semantic HTML**
4. **Follow Tailwind CSS conventions**

## 🧪 Testing Guidelines

### Writing Tests

1. **Write tests for new features**
2. **Maintain test coverage** above 80%
3. **Use descriptive test names**
4. **Test both success and failure cases**

### Test Structure

```python
def test_feature_description():
    # Arrange
    setup_data = create_test_data()
    
    # Act
    result = function_under_test(setup_data)
    
    # Assert
    assert result.status == "expected_status"
    assert result.data is not None
```

### Running Tests

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=. --cov-report=html

# Run specific test file
python -m pytest test_alerts.py

# Run tests matching pattern
python -m pytest -k "test_scan"
```

## 📚 Documentation

### Code Documentation

1. **Use docstrings** for functions and classes:
   ```python
   def scan_file(file_path: str) -> ScanResult:
       """
       Scan a file for sensitive data patterns.
       
       Args:
           file_path: Path to the file to scan
           
       Returns:
           ScanResult containing findings and metadata
           
       Raises:
           FileNotFoundError: If file doesn't exist
           ScanError: If scanning fails
       """
   ```

2. **Comment complex logic**
3. **Update README** for new features
4. **Update API documentation**

### Commit Messages

Use conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Build/tooling changes

**Examples:**
```
feat(scanner): add support for XLSX files
fix(alerts): resolve email notification bug
docs(readme): update installation instructions
```

## 🔄 Pull Request Process

### Before Submitting

1. **Ensure tests pass**:
   ```bash
   python -m pytest
   ```
2. **Run code quality checks**:
   ```bash
   black .
   isort .
   flake8 .
   ```
3. **Update documentation** if needed
4. **Add tests** for new functionality

### PR Requirements

1. **Clear title and description**
2. **Link related issues**
3. **Include screenshots** for UI changes
4. **Update CHANGELOG.md** if applicable
5. **Ensure CI passes**

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] Added tests for new functionality
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings introduced
```

## 🏗️ Architecture Guidelines

### Backend Structure

```
Back-end/
├── main.py              # FastAPI application
├── models.py            # Database models
├── alerts.py            # Alert system
├── utils/               # Utility modules
│   ├── db.py           # Database utilities
│   └── session.py      # Session management
├── threats/             # Threat detection
└── tests/               # Test files
```

### Adding New Features

1. **Create feature branch**
2. **Add database models** if needed
3. **Implement business logic**
4. **Add API endpoints**
5. **Write tests**
6. **Update documentation**

### Database Changes

1. **Use Alembic migrations**:
   ```bash
   alembic revision --autogenerate -m "Add new table"
   alembic upgrade head
   ```
2. **Test migrations** both up and down
3. **Update model documentation**

## 🚀 Release Process

### Version Numbering

We use [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

1. **Update version numbers**
2. **Update CHANGELOG.md**
3. **Create release branch**
4. **Run full test suite**
5. **Create GitHub release**
6. **Deploy to production**

## 🆘 Getting Help

- **GitHub Issues**: For bugs and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Code Review**: Tag maintainers for review

## 📋 Code of Conduct

### Our Standards

- **Be respectful** and inclusive
- **Be constructive** in feedback
- **Focus on the code**, not the person
- **Help others learn** and grow

### Unacceptable Behavior

- Harassment or discrimination
- Trolling or insulting comments
- Personal attacks
- Publishing private information

## 🏆 Recognition

Contributors will be:
- **Listed in CONTRIBUTORS.md**
- **Mentioned in release notes**
- **Credited in documentation**

Thank you for contributing to DLP Shield! 🛡️