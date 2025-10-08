# Microsoft Teams Integration

This document provides comprehensive information about the Microsoft Teams integration in TaskSphere.

## Overview

The Microsoft Teams integration allows TaskSphere to interact with Microsoft Teams channels and planners. It can be used to:

1. Send messages to Teams channels
2. Create tasks in Teams planners

This integration uses Microsoft Graph API to interact with Teams resources.

## Prerequisites

To use the Microsoft Teams integration, you need to:

1. Have a Microsoft Azure account
2. Register an application in Azure Active Directory
3. Configure permissions for Microsoft Graph API
4. Set up the required environment variables

## Azure App Registration

1. Go to [Azure Portal](https://portal.azure.com/)
2. Navigate to "Azure Active Directory" > "App registrations" > "New registration"
3. Provide a name for your application (e.g., "TaskSphere Integration")
4. Select the appropriate supported account types (typically "Single tenant")
5. Set the redirect URI (Web) to your application's callback URL
6. Click "Register"

## Required Permissions

After registering your app, add the following API permissions under "API Permissions":

- Microsoft Graph > Application Permissions:
  - `Channel.ReadBasic.All`
  - `ChannelMessage.Send`
  - `Group.ReadWrite.All`
  - `Tasks.ReadWrite`

Don't forget to click "Grant admin consent" after adding these permissions.

## Client Secret

1. In your app registration, go to "Certificates & secrets"
2. Click "New client secret"
3. Provide a description and select an expiry period
4. Copy the generated secret value (it will only be shown once)

## Environment Variables

Add the following variables to your `.env` file:

```
MS_TEAMS_CLIENT_ID=your_client_id
MS_TEAMS_CLIENT_SECRET=your_client_secret
MS_TEAMS_TENANT_ID=your_tenant_id
```

## Usage in Workflows

### Sending a Message to a Teams Channel

```json
{
  "name": "Send Teams Notification",
  "type": "teams",
  "config": {
    "action": "send_message",
    "channel_id": "your_channel_id",
    "message": "Your message here"
  },
  "retry_strategy": "exponential",
  "max_retries": 3
}
```

### Creating a Task in a Teams Planner

```json
{
  "name": "Create Teams Task",
  "type": "teams",
  "config": {
    "action": "create_task",
    "group_id": "your_group_id",
    "planner_id": "your_planner_id",
    "task_title": "Your task title",
    "task_description": "Your task description"
  },
  "retry_strategy": "exponential",
  "max_retries": 3
}
```

## Finding IDs

### Finding Channel ID

1. Open Microsoft Teams in a web browser
2. Navigate to the channel you want to use
3. Check the URL, which will have this format:
   `https://teams.microsoft.com/l/channel/<channel-id>/General?groupId=<group-id>&tenantId=<tenant-id>`
4. Copy the `<channel-id>` part

### Finding Group ID

1. Open Microsoft Teams in a web browser
2. Navigate to any channel in the team you want to use
3. Check the URL, which will have this format:
   `https://teams.microsoft.com/l/channel/<channel-id>/General?groupId=<group-id>&tenantId=<tenant-id>`
4. Copy the `<group-id>` part

### Finding Planner ID

You'll need to use Microsoft Graph Explorer to find this:

1. Go to [Microsoft Graph Explorer](https://developer.microsoft.com/en-us/graph/graph-explorer)
2. Sign in and consent to permissions
3. Use this query: `GET https://graph.microsoft.com/v1.0/groups/{group-id}/planner/plans`
4. The response will contain the planner IDs for this group

## Testing the Integration

You can use the provided test script to verify that your Teams integration is working correctly:

```bash
python scripts/test_teams_integration.py
```

The script will guide you through testing message sending and task creation.

## Troubleshooting

### Authentication Issues

- Ensure your client ID, client secret, and tenant ID are correct
- Check that you have granted admin consent for the required permissions
- Verify that your Azure AD app is properly configured

### Message Sending Issues

- Confirm the channel ID is correct
- Ensure the app has permission to send messages to the channel
- Check if the team has blocked app messages

### Task Creation Issues

- Verify the group ID and planner ID are correct
- Ensure the app has permission to create tasks in the planner
- Check if the planner is accessible to the application

## Rate Limits

Microsoft Graph API has rate limits that apply to Teams operations. By default, TaskSphere configures a rate limit of 2000 requests per hour, but actual limits depend on your Microsoft tenant settings.

## Security Considerations

- Store your Microsoft Teams credentials securely in environment variables
- Regularly rotate your client secrets
- Only grant the minimum necessary permissions to your application
- Use HTTPS for all connections to Microsoft Graph API

## References

- [Microsoft Graph API Documentation](https://docs.microsoft.com/en-us/graph/overview)
- [Microsoft Teams API Reference](https://docs.microsoft.com/en-us/graph/api/resources/teams-api-overview)
- [Microsoft Planner API Reference](https://docs.microsoft.com/en-us/graph/api/resources/planner-overview)