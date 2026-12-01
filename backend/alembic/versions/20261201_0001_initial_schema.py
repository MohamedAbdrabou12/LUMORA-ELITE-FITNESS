"""Initial schema: all tables from docs/DATABASE_DESIGN.md (+ media_assets).

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-01

Generated with Alembic's autogenerate renderer from app.db.models, then reviewed.
The model/migration sync test (test_migrations.py) guards against drift.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table('otp_codes',
    sa.Column('email_normalized', sa.String(length=254), nullable=False),
    sa.Column('purpose', sa.String(length=16), nullable=False),
    sa.Column('code_hash', sa.LargeBinary(length=32), nullable=False),
    sa.Column('attempts', sa.SmallInteger(), server_default='0', nullable=False),
    sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('consumed_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('ip_hash', sa.LargeBinary(length=32), nullable=True),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("purpose IN ('login', 'signup', 'email_change')", name=op.f('ck_otp_codes_purpose_valid')),
    sa.CheckConstraint('attempts >= 0', name=op.f('ck_otp_codes_attempts_non_negative')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_otp_codes'))
    )
    op.create_index('ix_otp_codes_email_created', 'otp_codes', ['email_normalized', 'created_at'], unique=False)
    op.create_table('packages',
    sa.Column('code', sa.String(length=32), nullable=False),
    sa.Column('name', sa.String(length=64), nullable=False),
    sa.Column('tier_label', sa.String(length=64), nullable=False),
    sa.Column('sessions', sa.SmallInteger(), nullable=False),
    sa.Column('validity_days', sa.SmallInteger(), nullable=False),
    sa.Column('price_minor', sa.Integer(), nullable=False),
    sa.Column('price_per_session_minor', sa.Integer(), nullable=False),
    sa.Column('currency', sa.String(length=3), server_default='AED', nullable=False),
    sa.Column('ideal_for', sa.Text(), server_default='', nullable=False),
    sa.Column('is_most_popular', sa.Boolean(), server_default='false', nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
    sa.Column('display_order', sa.SmallInteger(), server_default='0', nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("currency ~ '^[A-Z]{3}$'", name=op.f('ck_packages_currency_iso4217')),
    sa.CheckConstraint('price_minor = sessions * price_per_session_minor', name=op.f('ck_packages_total_matches_sessions')),
    sa.CheckConstraint('price_per_session_minor > 0', name=op.f('ck_packages_per_session_positive')),
    sa.CheckConstraint('sessions > 0', name=op.f('ck_packages_sessions_positive')),
    sa.CheckConstraint('validity_days > 0', name=op.f('ck_packages_validity_positive')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_packages')),
    sa.UniqueConstraint('code', name=op.f('uq_packages_code'))
    )
    op.create_table('roles',
    sa.Column('id', sa.SmallInteger(), autoincrement=False, nullable=False),
    sa.Column('name', sa.String(length=32), nullable=False),
    sa.Column('description', sa.Text(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_roles')),
    sa.UniqueConstraint('name', name=op.f('uq_roles_name'))
    )
    op.create_table('users',
    sa.Column('full_name', sa.String(length=120), nullable=False),
    sa.Column('email', sa.String(length=254), nullable=False),
    sa.Column('email_normalized', sa.String(length=254), nullable=False),
    sa.Column('phone_e164', sa.String(length=20), nullable=True),
    sa.Column('email_verified_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
    sa.Column('last_login_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_users')),
    sa.UniqueConstraint('email_normalized', name=op.f('uq_users_email_normalized'))
    )
    op.create_table('activity_logs',
    sa.Column('id', sa.BigInteger(), sa.Identity(always=True), nullable=False),
    sa.Column('actor_user_id', sa.Uuid(), nullable=True),
    sa.Column('action', sa.String(length=64), nullable=False),
    sa.Column('entity_type', sa.String(length=32), nullable=False),
    sa.Column('entity_id', sa.Uuid(), nullable=True),
    sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default='{}', nullable=False),
    sa.Column('ip_hash', sa.LargeBinary(length=32), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['actor_user_id'], ['users.id'], name=op.f('fk_activity_logs_actor_user_id_users'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_activity_logs'))
    )
    op.create_index(op.f('ix_activity_logs_actor_user_id'), 'activity_logs', ['actor_user_id'], unique=False)
    op.create_index(op.f('ix_activity_logs_created_at'), 'activity_logs', ['created_at'], unique=False)
    op.create_index('ix_activity_logs_entity', 'activity_logs', ['entity_type', 'entity_id'], unique=False)
    op.create_table('media_assets',
    sa.Column('kind', sa.String(length=8), nullable=False),
    sa.Column('source', sa.String(length=16), nullable=False),
    sa.Column('storage_key', sa.String(length=512), nullable=False),
    sa.Column('alt_text', sa.String(length=300), server_default='', nullable=False),
    sa.Column('width', sa.Integer(), nullable=True),
    sa.Column('height', sa.Integer(), nullable=True),
    sa.Column('license_note', sa.String(length=500), nullable=True),
    sa.Column('consent_reference', sa.String(length=200), nullable=True),
    sa.Column('consent_obtained_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('approval_status', sa.String(length=16), server_default='pending', nullable=False),
    sa.Column('approved_by_id', sa.Uuid(), nullable=True),
    sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('review_note', sa.String(length=500), nullable=True),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("NOT (source = 'customer' AND approval_status = 'approved') OR (consent_reference IS NOT NULL AND consent_obtained_at IS NOT NULL)", name=op.f('ck_media_assets_customer_media_needs_consent')),
    sa.CheckConstraint("approval_status <> 'approved' OR (approved_at IS NOT NULL)", name=op.f('ck_media_assets_approved_has_timestamp')),
    sa.CheckConstraint("approval_status IN ('pending', 'approved', 'rejected')", name=op.f('ck_media_assets_approval_valid')),
    sa.CheckConstraint("kind IN ('image', 'video')", name=op.f('ck_media_assets_kind_valid')),
    sa.CheckConstraint("source IN ('customer', 'licensed_stock', 'brand', 'sample')", name=op.f('ck_media_assets_source_valid')),
    sa.ForeignKeyConstraint(['approved_by_id'], ['users.id'], name=op.f('fk_media_assets_approved_by_id_users'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_media_assets')),
    sa.UniqueConstraint('storage_key', name=op.f('uq_media_assets_storage_key'))
    )
    op.create_index(op.f('ix_media_assets_approval_status'), 'media_assets', ['approval_status'], unique=False)
    op.create_table('package_features',
    sa.Column('package_id', sa.Uuid(), nullable=False),
    sa.Column('position', sa.SmallInteger(), nullable=False),
    sa.Column('label', sa.String(length=160), nullable=False),
    sa.Column('is_public', sa.Boolean(), server_default='true', nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.ForeignKeyConstraint(['package_id'], ['packages.id'], name=op.f('fk_package_features_package_id_packages'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_package_features')),
    sa.UniqueConstraint('package_id', 'position', name=op.f('uq_package_features_package_id'))
    )
    op.create_table('user_roles',
    sa.Column('user_id', sa.Uuid(), nullable=False),
    sa.Column('role_id', sa.SmallInteger(), nullable=False),
    sa.ForeignKeyConstraint(['role_id'], ['roles.id'], name=op.f('fk_user_roles_role_id_roles'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_user_roles_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id', 'role_id', name=op.f('pk_user_roles'))
    )
    op.create_index(op.f('ix_user_roles_role_id'), 'user_roles', ['role_id'], unique=False)
    op.create_table('user_sessions',
    sa.Column('user_id', sa.Uuid(), nullable=False),
    sa.Column('token_hash', sa.LargeBinary(length=32), nullable=False),
    sa.Column('csrf_token_hash', sa.LargeBinary(length=32), nullable=False),
    sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('ip_hash', sa.LargeBinary(length=32), nullable=True),
    sa.Column('user_agent', sa.String(length=256), nullable=True),
    sa.Column('last_seen_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_user_sessions_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_user_sessions')),
    sa.UniqueConstraint('token_hash', name=op.f('uq_user_sessions_token_hash'))
    )
    op.create_index(op.f('ix_user_sessions_expires_at'), 'user_sessions', ['expires_at'], unique=False)
    op.create_index(op.f('ix_user_sessions_user_id'), 'user_sessions', ['user_id'], unique=False)
    op.create_table('trainers',
    sa.Column('user_id', sa.Uuid(), nullable=True),
    sa.Column('display_name', sa.String(length=120), nullable=False),
    sa.Column('bio', sa.Text(), server_default='', nullable=False),
    sa.Column('qualifications', postgresql.JSONB(astext_type=sa.Text()), server_default='[]', nullable=False),
    sa.Column('qualifications_verified_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('specialties', sa.ARRAY(sa.String(length=64)), server_default='{}', nullable=False),
    sa.Column('service_emirates', sa.ARRAY(sa.String(length=32)), server_default='{}', nullable=False),
    sa.Column('photo_asset_id', sa.Uuid(), nullable=True),
    sa.Column('is_public', sa.Boolean(), server_default='false', nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['photo_asset_id'], ['media_assets.id'], name=op.f('fk_trainers_photo_asset_id_media_assets'), ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_trainers_user_id_users'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_trainers')),
    sa.UniqueConstraint('user_id', name=op.f('uq_trainers_user_id'))
    )
    op.create_table('leads',
    sa.Column('user_id', sa.Uuid(), nullable=True),
    sa.Column('full_name', sa.String(length=120), nullable=False),
    sa.Column('email', sa.String(length=254), nullable=False),
    sa.Column('email_normalized', sa.String(length=254), nullable=False),
    sa.Column('phone_e164', sa.String(length=20), nullable=False),
    sa.Column('country', sa.String(length=2), server_default='AE', nullable=False),
    sa.Column('emirate', sa.String(length=32), nullable=True),
    sa.Column('area', sa.String(length=120), nullable=True),
    sa.Column('status', sa.Enum('NEW', 'CONTACTED', 'INTERESTED', 'BOOKING_REQUESTED', 'CONVERTED', 'LOST', name='lead_status'), server_default='NEW', nullable=False),
    sa.Column('assigned_trainer_id', sa.Uuid(), nullable=True),
    sa.Column('first_source', sa.String(length=64), nullable=True),
    sa.Column('first_utm', postgresql.JSONB(astext_type=sa.Text()), server_default='{}', nullable=False),
    sa.Column('first_referrer', sa.String(length=2048), nullable=True),
    sa.Column('first_landing_page', sa.String(length=2048), nullable=True),
    sa.Column('lost_reason', sa.String(length=500), nullable=True),
    sa.Column('converted_package_id', sa.Uuid(), nullable=True),
    sa.Column('status_changed_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("country ~ '^[A-Z]{2}$'", name=op.f('ck_leads_country_iso3166')),
    sa.CheckConstraint("emirate IS NULL OR emirate IN ('dubai', 'abu_dhabi', 'sharjah', 'ajman', 'ras_al_khaimah', 'fujairah', 'umm_al_quwain')", name=op.f('ck_leads_emirate_valid')),
    sa.ForeignKeyConstraint(['assigned_trainer_id'], ['trainers.id'], name=op.f('fk_leads_assigned_trainer_id_trainers'), ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['converted_package_id'], ['packages.id'], name=op.f('fk_leads_converted_package_id_packages'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_leads_user_id_users'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_leads'))
    )
    op.create_index(op.f('ix_leads_assigned_trainer_id'), 'leads', ['assigned_trainer_id'], unique=False)
    op.create_index(op.f('ix_leads_converted_package_id'), 'leads', ['converted_package_id'], unique=False)
    op.create_index(op.f('ix_leads_email_normalized'), 'leads', ['email_normalized'], unique=False)
    op.create_index(op.f('ix_leads_emirate'), 'leads', ['emirate'], unique=False)
    op.create_index(op.f('ix_leads_phone_e164'), 'leads', ['phone_e164'], unique=False)
    op.create_index('ix_leads_status_created', 'leads', ['status', 'created_at'], unique=False)
    op.create_index(op.f('ix_leads_user_id'), 'leads', ['user_id'], unique=False)
    op.create_table('testimonials',
    sa.Column('display_name', sa.String(length=80), nullable=False),
    sa.Column('is_sample', sa.Boolean(), server_default='false', nullable=False),
    sa.Column('goal', sa.String(length=200), nullable=True),
    sa.Column('duration_label', sa.String(length=64), nullable=True),
    sa.Column('story', sa.Text(), server_default='', nullable=False),
    sa.Column('verified_results', postgresql.JSONB(astext_type=sa.Text()), server_default='{}', nullable=False),
    sa.Column('package_id', sa.Uuid(), nullable=True),
    sa.Column('trainer_id', sa.Uuid(), nullable=True),
    sa.Column('before_media_id', sa.Uuid(), nullable=True),
    sa.Column('after_media_id', sa.Uuid(), nullable=True),
    sa.Column('consent_reference', sa.String(length=200), nullable=True),
    sa.Column('consent_obtained_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('is_published', sa.Boolean(), server_default='false', nullable=False),
    sa.Column('display_order', sa.SmallInteger(), server_default='0', nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint('is_sample OR (consent_reference IS NOT NULL AND consent_obtained_at IS NOT NULL)', name=op.f('ck_testimonials_real_story_needs_consent')),
    sa.ForeignKeyConstraint(['after_media_id'], ['media_assets.id'], name=op.f('fk_testimonials_after_media_id_media_assets'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['before_media_id'], ['media_assets.id'], name=op.f('fk_testimonials_before_media_id_media_assets'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['package_id'], ['packages.id'], name=op.f('fk_testimonials_package_id_packages'), ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['trainer_id'], ['trainers.id'], name=op.f('fk_testimonials_trainer_id_trainers'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_testimonials'))
    )
    op.create_table('admin_notes',
    sa.Column('lead_id', sa.Uuid(), nullable=False),
    sa.Column('author_id', sa.Uuid(), nullable=True),
    sa.Column('body', sa.Text(), nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint('char_length(body) BETWEEN 1 AND 4000', name=op.f('ck_admin_notes_body_len')),
    sa.ForeignKeyConstraint(['author_id'], ['users.id'], name=op.f('fk_admin_notes_author_id_users'), ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], name=op.f('fk_admin_notes_lead_id_leads'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_admin_notes'))
    )
    op.create_index(op.f('ix_admin_notes_author_id'), 'admin_notes', ['author_id'], unique=False)
    op.create_index(op.f('ix_admin_notes_lead_id'), 'admin_notes', ['lead_id'], unique=False)
    op.create_table('bookings',
    sa.Column('reference', sa.String(length=16), nullable=False),
    sa.Column('lead_id', sa.Uuid(), nullable=False),
    sa.Column('package_id', sa.Uuid(), nullable=True),
    sa.Column('fitness_goal', sa.String(length=32), nullable=False),
    sa.Column('preferred_schedule', postgresql.JSONB(astext_type=sa.Text()), server_default='{}', nullable=False),
    sa.Column('training_location_type', sa.String(length=32), server_default='undecided', nullable=False),
    sa.Column('emirate', sa.String(length=32), nullable=True),
    sa.Column('area', sa.String(length=120), nullable=True),
    sa.Column('notes', sa.Text(), nullable=True),
    sa.Column('status', sa.String(length=16), server_default='submitted', nullable=False),
    sa.Column('utm', postgresql.JSONB(astext_type=sa.Text()), server_default='{}', nullable=False),
    sa.Column('referrer', sa.String(length=2048), nullable=True),
    sa.Column('landing_page', sa.String(length=2048), nullable=True),
    sa.Column('idempotency_key', sa.String(length=64), nullable=True),
    sa.Column('ip_hash', sa.LargeBinary(length=32), nullable=True),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("emirate IS NULL OR emirate IN ('dubai', 'abu_dhabi', 'sharjah', 'ajman', 'ras_al_khaimah', 'fujairah', 'umm_al_quwain')", name=op.f('ck_bookings_emirate_valid')),
    sa.CheckConstraint("fitness_goal IN ('weight_loss', 'strength', 'mobility', 'general_fitness', 'other')", name=op.f('ck_bookings_goal_valid')),
    sa.CheckConstraint("status IN ('submitted', 'in_review', 'confirmed', 'cancelled')", name=op.f('ck_bookings_status_valid')),
    sa.CheckConstraint("training_location_type IN ('home', 'residential_gym', 'outdoor', 'undecided')", name=op.f('ck_bookings_location_valid')),
    sa.CheckConstraint('notes IS NULL OR char_length(notes) <= 1000', name=op.f('ck_bookings_notes_len')),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], name=op.f('fk_bookings_lead_id_leads'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['package_id'], ['packages.id'], name=op.f('fk_bookings_package_id_packages'), ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_bookings')),
    sa.UniqueConstraint('lead_id', 'idempotency_key', name=op.f('uq_bookings_lead_id')),
    sa.UniqueConstraint('reference', name=op.f('uq_bookings_reference'))
    )
    op.create_index(op.f('ix_bookings_lead_id'), 'bookings', ['lead_id'], unique=False)
    op.create_index(op.f('ix_bookings_package_id'), 'bookings', ['package_id'], unique=False)
    op.create_table('chat_conversations',
    sa.Column('session_key_hash', sa.LargeBinary(length=32), nullable=False),
    sa.Column('lead_id', sa.Uuid(), nullable=True),
    sa.Column('locale', sa.String(length=2), server_default='en', nullable=False),
    sa.Column('handed_off', sa.Boolean(), server_default='false', nullable=False),
    sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('last_message_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.CheckConstraint("locale IN ('en', 'ar')", name=op.f('ck_chat_conversations_locale_valid')),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], name=op.f('fk_chat_conversations_lead_id_leads'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_chat_conversations'))
    )
    op.create_index(op.f('ix_chat_conversations_last_message_at'), 'chat_conversations', ['last_message_at'], unique=False)
    op.create_index(op.f('ix_chat_conversations_lead_id'), 'chat_conversations', ['lead_id'], unique=False)
    op.create_index(op.f('ix_chat_conversations_session_key_hash'), 'chat_conversations', ['session_key_hash'], unique=False)
    op.create_table('marketing_consents',
    sa.Column('lead_id', sa.Uuid(), nullable=False),
    sa.Column('channel', sa.String(length=16), nullable=False),
    sa.Column('granted', sa.Boolean(), nullable=False),
    sa.Column('consent_text_version', sa.String(length=32), nullable=False),
    sa.Column('source', sa.String(length=32), nullable=False),
    sa.Column('ip_hash', sa.LargeBinary(length=32), nullable=True),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("channel IN ('email', 'whatsapp', 'phone')", name=op.f('ck_marketing_consents_channel_valid')),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], name=op.f('fk_marketing_consents_lead_id_leads'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_marketing_consents'))
    )
    op.create_index('ix_marketing_consents_lead_channel_created', 'marketing_consents', ['lead_id', 'channel', 'created_at'], unique=False)
    op.create_table('chat_messages',
    sa.Column('conversation_id', sa.Uuid(), nullable=False),
    sa.Column('role', sa.String(length=16), nullable=False),
    sa.Column('content', sa.Text(), nullable=False),
    sa.Column('token_count', sa.Integer(), nullable=True),
    sa.Column('id', sa.Uuid(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("role IN ('user', 'assistant', 'system')", name=op.f('ck_chat_messages_role_valid')),
    sa.CheckConstraint('char_length(content) <= 8000', name=op.f('ck_chat_messages_content_len')),
    sa.ForeignKeyConstraint(['conversation_id'], ['chat_conversations.id'], name=op.f('fk_chat_messages_conversation_id_chat_conversations'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_chat_messages'))
    )
    op.create_index(op.f('ix_chat_messages_conversation_id'), 'chat_messages', ['conversation_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_chat_messages_conversation_id'), table_name='chat_messages')
    op.drop_table('chat_messages')
    op.drop_index('ix_marketing_consents_lead_channel_created', table_name='marketing_consents')
    op.drop_table('marketing_consents')
    op.drop_index(op.f('ix_chat_conversations_last_message_at'), table_name='chat_conversations')
    op.drop_index(op.f('ix_chat_conversations_lead_id'), table_name='chat_conversations')
    op.drop_index(op.f('ix_chat_conversations_session_key_hash'), table_name='chat_conversations')
    op.drop_table('chat_conversations')
    op.drop_index(op.f('ix_bookings_lead_id'), table_name='bookings')
    op.drop_index(op.f('ix_bookings_package_id'), table_name='bookings')
    op.drop_table('bookings')
    op.drop_index(op.f('ix_admin_notes_author_id'), table_name='admin_notes')
    op.drop_index(op.f('ix_admin_notes_lead_id'), table_name='admin_notes')
    op.drop_table('admin_notes')
    op.drop_table('testimonials')
    op.drop_index(op.f('ix_leads_assigned_trainer_id'), table_name='leads')
    op.drop_index(op.f('ix_leads_converted_package_id'), table_name='leads')
    op.drop_index(op.f('ix_leads_email_normalized'), table_name='leads')
    op.drop_index(op.f('ix_leads_emirate'), table_name='leads')
    op.drop_index(op.f('ix_leads_phone_e164'), table_name='leads')
    op.drop_index('ix_leads_status_created', table_name='leads')
    op.drop_index(op.f('ix_leads_user_id'), table_name='leads')
    op.drop_table('leads')
    op.drop_table('trainers')
    op.drop_index(op.f('ix_user_sessions_expires_at'), table_name='user_sessions')
    op.drop_index(op.f('ix_user_sessions_user_id'), table_name='user_sessions')
    op.drop_table('user_sessions')
    op.drop_index(op.f('ix_user_roles_role_id'), table_name='user_roles')
    op.drop_table('user_roles')
    op.drop_table('package_features')
    op.drop_index(op.f('ix_media_assets_approval_status'), table_name='media_assets')
    op.drop_table('media_assets')
    op.drop_index(op.f('ix_activity_logs_actor_user_id'), table_name='activity_logs')
    op.drop_index(op.f('ix_activity_logs_created_at'), table_name='activity_logs')
    op.drop_index('ix_activity_logs_entity', table_name='activity_logs')
    op.drop_table('activity_logs')
    op.drop_table('users')
    op.drop_table('roles')
    op.drop_table('packages')
    op.drop_index('ix_otp_codes_email_created', table_name='otp_codes')
    op.drop_table('otp_codes')

    sa.Enum(name="lead_status").drop(op.get_bind(), checkfirst=True)
