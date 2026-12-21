# AdminFlow Operations

> This page was split out of the former README. Verify examples against the current build before use.

## Development

### Running Tests

```bash
uv run pytest tests/
```

### Code Quality

```bash
# Linting
uv run ruff check .

# Type checking
uv run mypy src/
```

### Adding New Features

1. **Add API Endpoint**: Create route in `src/api/routes/`, register in `src/api/main.py`
2. **Add CLI Command**: Add to `src/main.py`
3. **Add Dashboard Page**: Create template in `web/templates/`, add route in `web/app.py`

## Troubleshooting

### AD Connection Issues

1. Verify credentials in configuration
2. Check network connectivity to domain controller
3. Ensure required libraries are installed (pyad, python-ldap)
4. Check firewall rules

### API Not Starting

```bash
# Check port availability
lsof -i :8000  # API
lsof -i :5000  # Web

# Check logs
tail -f logs/ad_automation.log
```

### Remote Connection Failures

1. Verify firewall rules
2. Check target reachability (ping test)
3. Verify service is running on target
4. Confirm credentials if required

## Contributing

Contributions are welcome! Please read our contributing guidelines before submitting pull requests.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request
