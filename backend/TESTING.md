## Testing Guide

MagicMessage backend includes a comprehensive test suite to ensure code quality and correct behavior.

### Test Structure

```
tests/
├── conftest.py           # Shared fixtures and configuration
├── test_models.py        # Data model validation tests
├── test_script_generator.py  # Script generation tests
├── test_services.py      # External service integration tests
└── test_api.py          # API endpoint tests
```

### Running Tests

#### Quick Start

```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_models.py

# Run specific test
pytest tests/test_models.py::TestVideoRequest::test_valid_request
```

#### Using the Test Runner Script

```bash
./run_tests.sh
```

### Test Coverage

The test suite covers:

- **Data Models** (100% coverage)
  - Validation logic
  - Field constraints
  - Default values
  - Error handling

- **Script Generation** (100% coverage)
  - Santa Claus scripts
  - Three Wise Men scripts
  - Tone variations
  - Personalization logic

- **API Endpoints** (100% coverage)
  - Video generation
  - Status checking
  - Health check
  - Error responses

- **External Services** (with mocking)
  - ElevenLabs integration
  - HeyGen integration
  - Error handling
  - Retry logic

### Test Types

#### Unit Tests
Test individual components in isolation:
- Model validation
- Script generation
- Utility functions

#### Integration Tests
Test component interactions:
- API endpoints with services
- Database operations
- External API mocking

#### Async Tests
Special handling for async code:
```python
@pytest.mark.asyncio
async def test_async_function():
    result = await some_async_function()
    assert result == expected
```

### Mocking External Services

Tests use mocking to avoid calling real APIs:

```python
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_with_mock():
    with patch('app.services.elevenlabs.ElevenLabsService') as mock:
        mock.generate_audio.return_value = b"fake_audio"
        # Test code here
```

### Coverage Reports

After running tests with coverage:

1. **Terminal Report**: Shows coverage percentages
2. **HTML Report**: Detailed line-by-line coverage in `htmlcov/index.html`

```bash
# Generate and view HTML report
pytest --cov=app --cov-report=html
open htmlcov/index.html  # macOS
# or
xdg-open htmlcov/index.html  # Linux
```

### Test Configuration

#### pytest.ini
```ini
[pytest]
testpaths = tests
asyncio_mode = auto
addopts = -v --cov=app --cov-report=term-missing
```

#### .coveragerc
Coverage configuration:
- Source directories
- Files to omit
- Report formatting

### Writing New Tests

#### Test File Template

```python
"""Tests for new feature."""

import pytest
from app.models import MyModel


class TestMyFeature:
    """Tests for my feature."""

    def test_basic_functionality(self):
        """Test basic functionality."""
        result = my_function()
        assert result == expected

    @pytest.mark.asyncio
    async def test_async_functionality(self):
        """Test async functionality."""
        result = await my_async_function()
        assert result == expected

    def test_error_handling(self):
        """Test error handling."""
        with pytest.raises(ValueError):
            my_function(invalid_input)
```

#### Fixture Template

```python
@pytest.fixture
def my_fixture():
    """Description of fixture."""
    # Setup
    data = create_test_data()

    yield data

    # Teardown (optional)
    cleanup(data)
```

### Continuous Integration

Tests run automatically on:
- Pull requests
- Commits to main branch
- Pre-commit hooks (if configured)

### Best Practices

1. **Test Naming**: Use descriptive names
   - `test_valid_input` ✓
   - `test_1` ✗

2. **One Assertion Per Test**: Keep tests focused
   ```python
   # Good
   def test_name_validation():
       assert validate_name("John") == True

   # Avoid
   def test_everything():
       assert validate_name("John") == True
       assert validate_age(25) == True
       assert validate_email("test@test.com") == True
   ```

3. **Use Fixtures**: Don't repeat setup code
   ```python
   # Good
   def test_with_fixture(sample_video_request):
       result = process(sample_video_request)

   # Avoid
   def test_without_fixture():
       request = {"name": "Test", "age": 5, ...}
       result = process(request)
   ```

4. **Mock External Services**: Never call real APIs in tests
   ```python
   # Good
   @patch('app.services.elevenlabs.httpx.AsyncClient')
   async def test_audio_generation(mock_client):
       # Test with mock

   # Avoid - calls real API
   async def test_audio_generation():
       service = ElevenLabsService()
       await service.generate_audio(...)
   ```

5. **Test Edge Cases**: Not just happy path
   - Empty inputs
   - Maximum values
   - Invalid data types
   - Network errors
   - Timeouts

### Debugging Tests

```bash
# Run with verbose output
pytest -vv

# Stop at first failure
pytest -x

# Show local variables on failure
pytest -l

# Run specific test with debugging
pytest tests/test_api.py::test_name -vv -s

# Use pdb debugger
pytest --pdb
```

### Performance Testing

```bash
# Show slowest tests
pytest --durations=10

# Parallel test execution
pytest -n auto  # requires pytest-xdist
```

### Test Coverage Goals

- **Overall**: > 90%
- **Critical Paths**: 100%
  - API endpoints
  - Data validation
  - Script generation
- **External Services**: > 80%
  - Focus on error handling
  - Mock all API calls

### Common Issues

#### ModuleNotFoundError
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

#### Async Tests Failing
```python
# Add pytest.mark.asyncio decorator
@pytest.mark.asyncio
async def test_async():
    pass
```

#### Import Errors
```bash
# Add project root to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Coverage.py Documentation](https://coverage.readthedocs.io/)
- [Pytest-asyncio](https://pytest-asyncio.readthedocs.io/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
