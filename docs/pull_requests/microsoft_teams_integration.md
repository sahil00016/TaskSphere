# Microsoft Teams Integration

## Description

This PR adds support for Microsoft Teams integration in TaskSphere. The integration allows users to:

1. Send messages to Teams channels
2. Create tasks in Teams planners

## Features Added

- `TeamsClient` integration class with Microsoft Graph API support
- OAuth authentication flow for Microsoft Teams
- Task execution for Teams actions
- Documentation for Teams integration
- Test files for validating the integration

## Implementation Details

### New Files

- `app/integrations/teams.py` - Microsoft Teams integration client
- `tests/integrations/test_teams_integration.py` - Test file for Teams integration
- `docs/integrations/microsoft_teams.md` - Documentation for Teams integration
- `scripts/test_teams_integration.py` - Script for testing the integration
- `scripts/verify_teams_integration.py` - Script for verifying the integration

### Modified Files

- `app/core/config.py` - Added Teams configuration settings
- `env.template` - Added Teams environment variables
- `README.md` - Updated to include Teams integration
- `docs/integrations/README.md` - Added Teams to integrations list

### Environment Variables Added

```
MS_TEAMS_CLIENT_ID=your_ms_teams_client_id
MS_TEAMS_CLIENT_SECRET=your_ms_teams_client_secret
MS_TEAMS_TENANT_ID=your_ms_teams_tenant_id
TEAMS_RATE_LIMIT=2000
```

## Test Plan

1. Unit tests have been added for the Teams client
2. Manual verification script is provided in `scripts/verify_teams_integration.py`
3. Integration can be tested with the `scripts/test_teams_integration.py` script

## Security Considerations

- No credentials are hardcoded in the codebase
- All sensitive information is stored in environment variables
- OAuth flow follows security best practices
- Rate limiting is implemented to prevent API abuse

## Documentation

- Updated README.md with Teams integration
- Added comprehensive documentation in docs/integrations/microsoft_teams.md
- Included example workflows in the documentation

## Checklist

- [x] Code follows project style guidelines
- [x] Tests have been added and pass
- [x] Documentation has been updated
- [x] Security considerations have been addressed
- [x] Environment variables have been documented
- [x] No credentials are hardcoded in the code