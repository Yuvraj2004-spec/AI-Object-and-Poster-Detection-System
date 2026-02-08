# Logs directory
This directory contains application logs.

Logs are automatically rotated and compressed to manage disk space.

## Log Files

- `detection_system_YYYYMMDD.log` - Main application logs
- `error_YYYYMMDD.log` - Error logs (if configured)
- `access_YYYYMMDD.log` - API access logs (if configured)

## Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General information about system operation
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error messages for failed operations
- **CRITICAL**: Critical errors that may cause system failure

## Configuration

Log settings can be configured in `config/settings.yaml`:

```yaml
logging:
  level: "INFO"
  file:
    enabled: true
    path: "logs/detection_system.log"
    max_size_mb: 10
    backup_count: 5
```