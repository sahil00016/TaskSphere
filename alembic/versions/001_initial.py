"""Initial database schema for all models

Revision ID: 001_initial
Create Date: 2025-10-07

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid


# revision identifiers
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create enums first
    organization_plan_enum = postgresql.ENUM('free', 'pro', 'enterprise', name='organizationplan')
    organization_plan_enum.create(op.get_bind())
    
    task_type_enum = postgresql.ENUM(
        'api_call', 'email', 'condition', 'delay', 'webhook', 'github', 'slack', 'google_sheets',
        name='tasktype'
    )
    task_type_enum.create(op.get_bind())
    
    task_status_enum = postgresql.ENUM(
        'pending', 'running', 'success', 'failed', 'skipped',
        name='taskstatus'
    )
    task_status_enum.create(op.get_bind())
    
    log_status_enum = postgresql.ENUM(
        'success', 'failed', 'info', 'warning', 'running', 'queued', 'skipped',
        name='logstatus'
    )
    log_status_enum.create(op.get_bind())
    
    integration_type_enum = postgresql.ENUM(
        'github', 'slack', 'google_sheets', 'jira', 'trello', 'asana', 'custom_api',
        name='integrationtype'
    )
    integration_type_enum.create(op.get_bind())
    
    integration_status_enum = postgresql.ENUM(
        'active', 'expired', 'revoked', 'failed', 'pending',
        name='integrationstatus'
    )
    integration_status_enum.create(op.get_bind())
    
    audit_action_type_enum = postgresql.ENUM(
        'create', 'update', 'delete', 'login', 'logout', 'access', 'execute', 'api_access',
        name='auditactiontype'
    )
    audit_action_type_enum.create(op.get_bind())
    
    notification_type_enum = postgresql.ENUM(
        'info', 'warning', 'error', 'success',
        name='notificationtype'
    )
    notification_type_enum.create(op.get_bind())
    
    notification_channel_enum = postgresql.ENUM(
        'in_app', 'email', 'slack', 'sms', 'webhook',
        name='notificationchannel'
    )
    notification_channel_enum.create(op.get_bind())
    
    # Create organizations table
    op.create_table(
        'organizations',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('slug', sa.String(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('plan', sa.Enum('free', 'pro', 'enterprise', name='organizationplan'), nullable=True),
        sa.Column('max_workflows', sa.Integer(), nullable=True),
        sa.Column('max_tasks_per_workflow', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('slug')
    )
    op.create_index(op.f('ix_organizations_id'), 'organizations', ['id'], unique=True)
    op.create_index(op.f('ix_organizations_slug'), 'organizations', ['slug'], unique=True)
    
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('org_id', postgresql.UUID(), nullable=True),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('hashed_password', sa.String(), nullable=False),
        sa.Column('full_name', sa.String(), nullable=True),
        sa.Column('is_admin', sa.Boolean(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['org_id'], ['organizations.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=True)
    
    # Create workflows table
    op.create_table(
        'workflows',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('user_id', postgresql.UUID(), nullable=True),
        sa.Column('org_id', postgresql.UUID(), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('schedule', sa.String(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['org_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_workflows_id'), 'workflows', ['id'], unique=True)
    
    # Create tasks table
    op.create_table(
        'tasks',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('workflow_id', postgresql.UUID(), nullable=True),
        sa.Column('type', sa.Enum('api_call', 'email', 'condition', 'delay', 'webhook', 'github', 
                                  'slack', 'google_sheets', name='tasktype'), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('config', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('order_index', sa.Integer(), nullable=False),
        sa.Column('status', sa.Enum('pending', 'running', 'success', 'failed', 'skipped', 
                                    name='taskstatus'), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('retries', sa.Integer(), nullable=True),
        sa.Column('max_retries', sa.Integer(), nullable=True),
        sa.Column('retry_delay', sa.Integer(), nullable=True),
        sa.Column('depends_on', postgresql.UUID(), nullable=True),
        sa.Column('timeout', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['depends_on'], ['tasks.id'], ),
        sa.ForeignKeyConstraint(['workflow_id'], ['workflows.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_tasks_id'), 'tasks', ['id'], unique=True)
    
    # Create workflow_logs table
    op.create_table(
        'workflow_logs',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('workflow_id', postgresql.UUID(), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.Column('status', sa.Enum('success', 'failed', 'info', 'warning', 'running', 'queued', 'skipped', 
                                   name='logstatus'), nullable=False),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('details', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('duration', sa.Integer(), nullable=True),
        sa.Column('trigger_type', sa.String(), nullable=True),
        sa.Column('triggered_by', postgresql.UUID(), nullable=True),
        sa.ForeignKeyConstraint(['triggered_by'], ['users.id'], ),
        sa.ForeignKeyConstraint(['workflow_id'], ['workflows.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_workflow_logs_id'), 'workflow_logs', ['id'], unique=True)
    op.create_index(op.f('ix_workflow_logs_workflow_id'), 'workflow_logs', ['workflow_id'], unique=False)
    
    # Create task_logs table
    op.create_table(
        'task_logs',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('task_id', postgresql.UUID(), nullable=False),
        sa.Column('workflow_log_id', postgresql.UUID(), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.Column('status', sa.Enum('success', 'failed', 'info', 'warning', 'running', 'queued', 'skipped', 
                                   name='logstatus'), nullable=False),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('details', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('duration', sa.Integer(), nullable=True),
        sa.Column('task_output', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(['task_id'], ['tasks.id'], ),
        sa.ForeignKeyConstraint(['workflow_log_id'], ['workflow_logs.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_task_logs_id'), 'task_logs', ['id'], unique=True)
    op.create_index(op.f('ix_task_logs_task_id'), 'task_logs', ['task_id'], unique=False)
    
    # Create integrations table
    op.create_table(
        'integrations',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('org_id', postgresql.UUID(), nullable=False),
        sa.Column('user_id', postgresql.UUID(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('type', sa.Enum('github', 'slack', 'google_sheets', 'jira', 'trello', 'asana', 'custom_api', 
                                 name='integrationtype'), nullable=False),
        sa.Column('status', sa.Enum('active', 'expired', 'revoked', 'failed', 'pending', 
                                   name='integrationstatus'), nullable=True),
        sa.Column('config', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('credentials', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('access_token', sa.String(), nullable=True),
        sa.Column('refresh_token', sa.String(), nullable=True),
        sa.Column('token_expires_at', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('last_used_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['org_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_integrations_id'), 'integrations', ['id'], unique=True)
    op.create_index(op.f('ix_integrations_org_id'), 'integrations', ['org_id'], unique=False)
    
    # Create api_keys table
    op.create_table(
        'api_keys',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('user_id', postgresql.UUID(), nullable=False),
        sa.Column('org_id', postgresql.UUID(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('key_hash', sa.String(), nullable=False),
        sa.Column('last_used_at', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('read_only', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['org_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_api_keys_id'), 'api_keys', ['id'], unique=True)
    
    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('user_id', postgresql.UUID(), nullable=True),
        sa.Column('org_id', postgresql.UUID(), nullable=False),
        sa.Column('action', sa.Enum('create', 'update', 'delete', 'login', 'logout', 'access', 'execute', 'api_access', 
                                   name='auditactiontype'), nullable=False),
        sa.Column('resource_type', sa.String(), nullable=False),
        sa.Column('resource_id', postgresql.UUID(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('context', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('ip_address', sa.String(), nullable=True),
        sa.Column('user_agent', sa.String(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['org_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_audit_logs_id'), 'audit_logs', ['id'], unique=True)
    op.create_index(op.f('ix_audit_logs_timestamp'), 'audit_logs', ['timestamp'], unique=False)
    
    # Create notifications table
    op.create_table(
        'notifications',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('user_id', postgresql.UUID(), nullable=False),
        sa.Column('org_id', postgresql.UUID(), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('notification_type', sa.Enum('info', 'warning', 'error', 'success', 
                                             name='notificationtype'), nullable=False),
        sa.Column('channel', sa.Enum('in_app', 'email', 'slack', 'sms', 'webhook', 
                                    name='notificationchannel'), nullable=False),
        sa.Column('is_read', sa.Boolean(), nullable=True),
        sa.Column('delivered_at', sa.DateTime(), nullable=True),
        sa.Column('resource_type', sa.String(), nullable=True),
        sa.Column('resource_id', postgresql.UUID(), nullable=True),
        sa.Column('recipient', sa.String(), nullable=True),
        sa.Column('delivery_status', sa.String(), nullable=True),
        sa.Column('delivery_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('read_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['org_id'], ['organizations.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_notifications_id'), 'notifications', ['id'], unique=True)


def downgrade():
    # Drop all tables
    op.drop_table('notifications')
    op.drop_table('audit_logs')
    op.drop_table('api_keys')
    op.drop_table('integrations')
    op.drop_table('task_logs')
    op.drop_table('workflow_logs')
    op.drop_table('tasks')
    op.drop_table('workflows')
    op.drop_table('users')
    op.drop_table('organizations')
    
    # Drop all enums
    op.execute('DROP TYPE notificationchannel')
    op.execute('DROP TYPE notificationtype')
    op.execute('DROP TYPE auditactiontype')
    op.execute('DROP TYPE integrationstatus')
    op.execute('DROP TYPE integrationtype')
    op.execute('DROP TYPE logstatus')
    op.execute('DROP TYPE taskstatus')
    op.execute('DROP TYPE tasktype')
    op.execute('DROP TYPE organizationplan')