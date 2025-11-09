# Testing

## Quick Start

```bash
# Run all tests
make test

# Or use pytest directly
pytest

# With coverage report
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

## Test Structure

```
tests/
├── test_models.py           # Data validation
├── test_script_generator.py # Script generation
├── test_services.py         # External APIs (mocked)
└── test_api.py              # API endpoints
```

**Total: 52 tests**

## Writing Tests

### Example Test

```python
def test_valid_request(sample_video_request):
    """Test creating a valid video request."""
    request = VideoRequest(**sample_video_request)
    assert request.character == Character.SANTA
    assert request.name == "María"
```

### Async Tests

```python
@pytest.mark.asyncio
async def test_generate_audio():
    """Test audio generation."""
    service = ElevenLabsService()
    audio = await service.generate_audio("Test", Character.SANTA)
    assert audio is not None
```

### Mocking External APIs

```python
with patch('httpx.AsyncClient') as mock_client:
    mock_response = MagicMock()
    mock_response.content = b"fake_audio"
    # ... setup mock
    result = await service.generate_audio(...)
```

## Configuration

- **pytest.ini**: Test discovery and async support
- **.coveragerc**: Coverage settings (target >90%)
- **conftest.py**: Shared fixtures

## Coverage

Current coverage: High (all critical paths tested)

To improve coverage:
1. Run `pytest --cov=app --cov-report=html`
2. Open `htmlcov/index.html`
3. Check uncovered lines
4. Add tests for gaps

## Debugging

```bash
# Stop at first failure
pytest -x

# Verbose output
pytest -vv

# Show print statements
pytest -s

# Run specific test
pytest tests/test_api.py::TestHealthEndpoint::test_health_check
```

## Common Issues

**Import Errors**: Ensure virtual environment is activated
**Async Issues**: Use `@pytest.mark.asyncio` decorator
**Mock Issues**: Check mock setup matches actual API calls

See [Pytest docs](https://docs.pytest.org/) for more info.
