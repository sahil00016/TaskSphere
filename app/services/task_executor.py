from typing import Dict, Any

from app.db.models.task import Task, TaskType
from app.integrations.github import create_github_client
from app.integrations.slack import create_slack_client
from app.integrations.google_sheets import create_google_sheets_client
from app.services.workflow_engine_teams import TeamsTaskExecutor


class TaskExecutor:
    """
    Executes different types of tasks based on their configuration.
    """
    
    @staticmethod
    async def execute_github_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a GitHub task.
        """
        config = task.config
        
        # Get access token from config, input_data or environment variable
        access_token = config.get("access_token")
        if not access_token:
            # Look for access token in input data
            access_token = input_data.get("github_access_token")
        
        # Create GitHub client
        github_client = create_github_client(access_token=access_token)
        
        # Execute task based on action
        action = config.get("action")
        
        if action == "create_issue":
            # Get parameters
            owner = config.get("owner")
            repo = config.get("repo")
            title = config.get("title")
            body = config.get("body")
            labels = config.get("labels", [])
            
            # Replace placeholders in title and body
            if title:
                title = TaskExecutor._replace_placeholders(title, input_data, workflow_results)
            if body:
                body = TaskExecutor._replace_placeholders(body, input_data, workflow_results)
            
            # Create issue
            result = await github_client.create_issue(
                owner=owner,
                repo=repo,
                title=title,
                body=body,
                labels=labels
            )
            
            return {
                "issue": result,
                "url": result.get("html_url")
            }
            
        elif action == "get_issues":
            # Get parameters
            owner = config.get("owner")
            repo = config.get("repo")
            state = config.get("state", "open")
            per_page = config.get("per_page", 30)
            
            # Get issues
            result = await github_client.get_issues(
                owner=owner,
                repo=repo,
                state=state,
                per_page=per_page
            )
            
            return {
                "issues": result,
                "count": len(result)
            }
            
        elif action == "create_comment":
            # Get parameters
            owner = config.get("owner")
            repo = config.get("repo")
            issue_number = config.get("issue_number")
            body = config.get("body")
            
            # Replace placeholders in body
            if body:
                body = TaskExecutor._replace_placeholders(body, input_data, workflow_results)
            
            # Create comment
            result = await github_client.create_comment(
                owner=owner,
                repo=repo,
                issue_number=issue_number,
                body=body
            )
            
            return {
                "comment": result,
                "url": result.get("html_url")
            }
            
        else:
            raise ValueError(f"Unsupported GitHub action: {action}")
    
    @staticmethod
    async def execute_slack_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a Slack task.
        """
        config = task.config
        
        # Get bot token or webhook URL from config, input_data or environment variable
        bot_token = config.get("bot_token")
        webhook_url = config.get("webhook_url")
        
        if not bot_token:
            # Look for bot token in input data
            bot_token = input_data.get("slack_bot_token")
            
        if not webhook_url:
            # Look for webhook URL in input data
            webhook_url = input_data.get("slack_webhook_url")
        
        # Create Slack client
        slack_client = create_slack_client(bot_token=bot_token, webhook_url=webhook_url)
        
        # Execute task based on action
        action = config.get("action")
        
        if action == "send_message":
            # Get parameters
            channel = config.get("channel")
            text = config.get("text")
            attachments = config.get("attachments")
            blocks = config.get("blocks")
            
            # Replace placeholders in text
            if text:
                text = TaskExecutor._replace_placeholders(text, input_data, workflow_results)
            
            # Send message
            result = await slack_client.send_message(
                channel=channel,
                text=text,
                attachments=attachments,
                blocks=blocks
            )
            
            return {
                "message": result,
                "ts": result.get("ts"),
                "channel": result.get("channel")
            }
            
        elif action == "send_webhook":
            # Get parameters
            text = config.get("text")
            attachments = config.get("attachments")
            blocks = config.get("blocks")
            
            # Replace placeholders in text
            if text:
                text = TaskExecutor._replace_placeholders(text, input_data, workflow_results)
            
            # Send webhook
            result = await slack_client.send_webhook(
                text=text,
                attachments=attachments,
                blocks=blocks
            )
            
            return {
                "status": result
            }
            
        else:
            raise ValueError(f"Unsupported Slack action: {action}")
    
    @staticmethod
    async def execute_google_sheets_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a Google Sheets task.
        """
        config = task.config
        
        # Get credentials from config, input_data or environment variable
        credentials_json = config.get("credentials_json")
        if not credentials_json:
            # Look for credentials in input data
            credentials_json = input_data.get("google_sheets_credentials_json")
        
        # Create Google Sheets client
        sheets_client = create_google_sheets_client(credentials_json=credentials_json)
        
        # Execute task based on action
        action = config.get("action")
        
        if action == "append_values":
            # Get parameters
            spreadsheet_id = config.get("spreadsheet_id")
            range_name = config.get("range_name")
            values = config.get("values", [])
            
            # Replace placeholders in values
            if values:
                for i, row in enumerate(values):
                    for j, cell in enumerate(row):
                        if isinstance(cell, str):
                            values[i][j] = TaskExecutor._replace_placeholders(cell, input_data, workflow_results)
            
            # Append values
            result = sheets_client.append_values(
                spreadsheet_id=spreadsheet_id,
                range_name=range_name,
                values=values
            )
            
            return {
                "updated_range": result.get("updates", {}).get("updatedRange"),
                "updated_rows": result.get("updates", {}).get("updatedRows")
            }
            
        elif action == "get_values":
            # Get parameters
            spreadsheet_id = config.get("spreadsheet_id")
            range_name = config.get("range_name")
            
            # Get values
            result = sheets_client.get_values(
                spreadsheet_id=spreadsheet_id,
                range_name=range_name
            )
            
            return {
                "values": result.get("values", []),
                "range": result.get("range")
            }
            
        elif action == "update_values":
            # Get parameters
            spreadsheet_id = config.get("spreadsheet_id")
            range_name = config.get("range_name")
            values = config.get("values", [])
            
            # Replace placeholders in values
            if values:
                for i, row in enumerate(values):
                    for j, cell in enumerate(row):
                        if isinstance(cell, str):
                            values[i][j] = TaskExecutor._replace_placeholders(cell, input_data, workflow_results)
            
            # Update values
            result = sheets_client.update_values(
                spreadsheet_id=spreadsheet_id,
                range_name=range_name,
                values=values
            )
            
            return {
                "updated_range": result.get("updatedRange"),
                "updated_rows": result.get("updatedRows")
            }
            
        else:
            raise ValueError(f"Unsupported Google Sheets action: {action}")
    
    @staticmethod
    async def execute_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a task based on its type.
        
        Args:
            task: The task to execute
            input_data: Input data for the task
            workflow_results: Results from previous tasks in the workflow
            
        Returns:
            Dict containing the result of task execution
        """
        # Execute task based on type
        if task.type == TaskType.GITHUB:
            return await TaskExecutor.execute_github_task(task, input_data, workflow_results)
        elif task.type == TaskType.SLACK:
            return await TaskExecutor.execute_slack_task(task, input_data, workflow_results)
        elif task.type == TaskType.GOOGLE_SHEETS:
            return await TaskExecutor.execute_google_sheets_task(task, input_data, workflow_results)
        elif task.type == TaskType.TEAMS:
            return await TeamsTaskExecutor._execute_teams_task(task, input_data, workflow_results)
        elif task.type == TaskType.API_CALL:
            # To be implemented
            return {"error": "API_CALL tasks not yet implemented"}
        elif task.type == TaskType.EMAIL:
            # To be implemented
            return {"error": "EMAIL tasks not yet implemented"}
        elif task.type == TaskType.CONDITION:
            # To be implemented
            return {"error": "CONDITION tasks not yet implemented"}
        elif task.type == TaskType.DELAY:
            # To be implemented
            return {"error": "DELAY tasks not yet implemented"}
        else:
            return {"error": f"Unsupported task type: {task.type}"}
    
    @staticmethod
    def _replace_placeholders(text: str, input_data: Dict, workflow_results: Dict) -> str:
        """
        Replace placeholders in a string with values from input_data and workflow_results.
        
        Placeholders can be:
        - {{input.key}} - Value from input_data
        - {{workflow.task_id.key}} - Value from workflow_results
        """
        if not isinstance(text, str):
            return text
            
        # Replace input placeholders
        for key, value in input_data.items():
            if isinstance(value, (str, int, float, bool)):
                placeholder = f"{{{{input.{key}}}}}"
                text = text.replace(placeholder, str(value))
        
        # Replace workflow result placeholders
        for task_id, result in workflow_results.items():
            if isinstance(result, dict):
                for key, value in result.get("result", {}).items():
                    if isinstance(value, (str, int, float, bool)):
                        placeholder = f"{{{{workflow.{task_id}.{key}}}}}"
                        text = text.replace(placeholder, str(value))
        
        return text