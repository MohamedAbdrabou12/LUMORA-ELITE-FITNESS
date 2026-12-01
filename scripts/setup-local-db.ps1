<#
.SYNOPSIS
  Inspects, backs up and configures the local Lumora PostgreSQL database. Non-destructive.

.DESCRIPTION
  Run in YOUR OWN terminal: it prompts for the admin role's password, which is used only
  for this run (process environment) and never written to disk or printed.

  Steps:
    1. Verify the admin role's privileges.
    2. Write an inspection report (roles, schemas, tables, extensions, owner, version).
    3. Back up the existing database (pg_dump custom format + schema-only SQL).
    4. Create/refresh roles:
         lumora_owner  owns the `lumora` schema; used ONLY for Alembic migrations
         lumora_app    runtime role: SELECT/INSERT/UPDATE/DELETE only, no DDL
    5. In the existing database: create schema `lumora` (owned by lumora_owner) and set the
       roles' search_path to `lumora, public`. Existing objects are NOT modified.
    6. Create the separate test database (default lumora_test) with the same layout.
    7. Write backend/.env (git-ignored) with generated credentials.

  It never drops, truncates, recreates or overwrites a database, schema, table or data.
  Re-running is safe: roles/schemas are reused, passwords rotated, .env rewritten
  (the previous .env is kept as .env.previous).

  Outputs (git-ignored): backups/<timestamp>/{inspection.txt, <db>.dump, <db>.schema.sql}

.EXAMPLE
  pwsh -File scripts/setup-local-db.ps1
  pwsh -File scripts/setup-local-db.ps1 -AdminUser mohamed -Database Lumora_DB
#>
param(
    [string]$PgBin = "E:\PostgreSql\bin",
    [string]$DbHost = "localhost",
    [int]$Port = 5432,
    [string]$AdminUser = "mohamed",
    [string]$Database = "Lumora_DB",
    [string]$TestDatabase = "lumora_test",
    [string]$Schema = "lumora"
)

$ErrorActionPreference = "Stop"
if ($PSVersionTable.PSVersion.Major -lt 7) { throw "Run with PowerShell 7+:  pwsh -File scripts/setup-local-db.ps1" }

$repoRoot = Split-Path -Parent $PSScriptRoot
$envFile = Join-Path $repoRoot "backend\.env"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$backupDir = Join-Path $repoRoot "backups\$stamp"
$psql = Join-Path $PgBin "psql.exe"
$pgDump = Join-Path $PgBin "pg_dump.exe"
foreach ($tool in @($psql, $pgDump)) { if (-not (Test-Path $tool)) { throw "Not found: $tool (pass -PgBin)" } }

function New-Secret([int]$bytes = 24) {
    $buffer = [byte[]]::new($bytes)
    [System.Security.Cryptography.RandomNumberGenerator]::Fill($buffer)
    return -join ($buffer | ForEach-Object { $_.ToString("x2") })
}

function Invoke-Sql([string]$Db, [string]$Sql, [switch]$Quiet) {
    $out = $Sql | & $psql -X -w -v ON_ERROR_STOP=1 -At -h $DbHost -p $Port -U $AdminUser -d $Db -f - 2>&1
    if ($LASTEXITCODE -ne 0) { throw "psql failed on '$Db': $out" }
    if (-not $Quiet) { return $out }
}

New-Item -ItemType Directory -Force $backupDir | Out-Null
$secure = Read-Host "Password for PostgreSQL role '$AdminUser'" -AsSecureString
$env:PGPASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password
try {
    # ---- 1. Privileges -------------------------------------------------------------
    Write-Host "[1/7] Checking '$AdminUser' privileges..."
    $priv = Invoke-Sql "postgres" "SELECT rolsuper, rolcreaterole, rolcreatedb FROM pg_roles WHERE rolname = current_user;"
    $super, $createRole, $createDb = ($priv -split "\|")
    if ($super -ne "t" -and $createRole -ne "t") { throw "'$AdminUser' needs SUPERUSER or CREATEROLE. Re-run with -AdminUser postgres." }
    $exists = Invoke-Sql "postgres" "SELECT 1 FROM pg_database WHERE datname = '$Database';"
    if ($exists -ne "1") { throw "Database '$Database' does not exist. Nothing was changed." }
    # Creating the app schema needs CREATE on the database (e.g. Lumora_DB is owned by 'postgres').
    $canCreate = Invoke-Sql "postgres" "SELECT has_database_privilege(current_user, '$Database', 'CREATE');"
    if ($canCreate -ne "t") {
        $owner = Invoke-Sql "postgres" "SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = '$Database';"
        throw "'$AdminUser' cannot create schemas in '$Database' (owner: $owner). Nothing was changed. Re-run with -AdminUser $owner."
    }

    # ---- 2. Inspection report --------------------------------------------------------
    Write-Host "[2/7] Writing inspection report..."
    $report = Join-Path $backupDir "inspection.txt"
    $inspect = @"
\echo == server
SELECT version();
SELECT 'host=' || coalesce(inet_server_addr()::text, 'local socket') || ' port=' || inet_server_port();
\echo == database owner / encoding
SELECT d.datname, pg_get_userbyid(d.datdba), pg_encoding_to_char(d.encoding), pg_size_pretty(pg_database_size(d.datname))
  FROM pg_database d WHERE d.datname = current_database();
\echo == roles
SELECT rolname, rolsuper, rolcreaterole, rolcreatedb, rolcanlogin FROM pg_roles WHERE rolname !~ '^pg_' ORDER BY 1;
\echo == schemas
SELECT nspname, pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname !~ '^(pg_|information_schema)' ORDER BY 1;
\echo == tables (schema | table | owner | est_rows)
SELECT n.nspname, c.relname, pg_get_userbyid(c.relowner), c.reltuples::bigint
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE c.relkind IN ('r','p') AND n.nspname !~ '^(pg_|information_schema)' ORDER BY 1, 2;
\echo == extensions
SELECT extname, extversion FROM pg_extension ORDER BY 1;
"@
    Invoke-Sql $Database $inspect | Set-Content -Path $report -Encoding utf8NoBOM

    # ---- 3. Backup -------------------------------------------------------------------
    Write-Host "[3/7] Backing up '$Database'..."
    & $pgDump -w -h $DbHost -p $Port -U $AdminUser -d $Database -Fc -f (Join-Path $backupDir "$Database.dump")
    if ($LASTEXITCODE -ne 0) { throw "pg_dump (full) failed. Nothing was changed." }
    & $pgDump -w -h $DbHost -p $Port -U $AdminUser -d $Database --schema-only -f (Join-Path $backupDir "$Database.schema.sql")
    if ($LASTEXITCODE -ne 0) { throw "pg_dump (schema) failed. Nothing was changed." }

    # ---- 4. Roles --------------------------------------------------------------------
    Write-Host "[4/7] Creating/refreshing roles lumora_owner and lumora_app..."
    $ownerPw = New-Secret
    $appPw = New-Secret
    Invoke-Sql "postgres" -Quiet @"
DO `$`$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'lumora_owner') THEN CREATE ROLE lumora_owner LOGIN; END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'lumora_app')   THEN CREATE ROLE lumora_app   LOGIN; END IF;
END
`$`$;
ALTER ROLE lumora_owner WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD '$ownerPw';
ALTER ROLE lumora_app   WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD '$appPw';
ALTER ROLE lumora_app SET statement_timeout = '15s';
"@
    if ($super -ne "t") {
        # Non-superuser admins need membership to create objects owned by lumora_owner (PG16+).
        Invoke-Sql "postgres" -Quiet "GRANT lumora_owner TO CURRENT_USER;"
    }

    # ---- 5 & 6. Schema in existing DB + separate test DB ------------------------------
    $hasTest = Invoke-Sql "postgres" "SELECT 1 FROM pg_database WHERE datname = '$TestDatabase';"
    if ($hasTest -ne "1") {
        if ($super -ne "t" -and $createDb -ne "t") { throw "'$AdminUser' cannot create '$TestDatabase' (needs CREATEDB)." }
        Write-Host "[6/7] Creating test database '$TestDatabase'..."
        Invoke-Sql "postgres" -Quiet "CREATE DATABASE `"$TestDatabase`" OWNER lumora_owner ENCODING 'UTF8';"
    }
    foreach ($db in @($Database, $TestDatabase)) {
        Write-Host "[5/7] Configuring schema '$Schema' in '$db' (existing objects untouched)..."
        Invoke-Sql $db -Quiet @"
GRANT CONNECT, TEMPORARY ON DATABASE "$db" TO lumora_owner, lumora_app;
CREATE SCHEMA IF NOT EXISTS $Schema AUTHORIZATION lumora_owner;
REVOKE ALL ON SCHEMA $Schema FROM PUBLIC;
GRANT USAGE ON SCHEMA $Schema TO lumora_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA $Schema TO lumora_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA $Schema TO lumora_app;
ALTER DEFAULT PRIVILEGES FOR ROLE lumora_owner IN SCHEMA $Schema GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO lumora_app;
ALTER DEFAULT PRIVILEGES FOR ROLE lumora_owner IN SCHEMA $Schema GRANT USAGE, SELECT ON SEQUENCES TO lumora_app;
ALTER ROLE lumora_owner IN DATABASE "$db" SET search_path = $Schema, public;
ALTER ROLE lumora_app   IN DATABASE "$db" SET search_path = $Schema, public;
"@
        try { Invoke-Sql $db -Quiet "CREATE EXTENSION IF NOT EXISTS pg_trgm WITH SCHEMA public;" }
        catch { Write-Warning "pg_trgm could not be created in '$db' (needs DB owner/superuser). Admin search will fall back." }
    }

    # ---- 7. backend/.env ---------------------------------------------------------------
    Write-Host "[7/7] Writing backend/.env..."
    $url = "postgresql+asyncpg://{0}:{1}@{2}:{3}/{4}"
    $lines = @(
        "# Generated by scripts/setup-local-db.ps1 on $(Get-Date -Format s). NEVER COMMIT.",
        "APP_ENV=development",
        "SECRET_KEY=$(New-Secret 32)",
        "CORS_ALLOWED_ORIGINS=http://localhost:5173",
        "DATABASE_URL=$($url -f 'lumora_app', $appPw, $DbHost, $Port, $Database)",
        "MIGRATIONS_DATABASE_URL=$($url -f 'lumora_owner', $ownerPw, $DbHost, $Port, $Database)",
        "TEST_DATABASE_URL=$($url -f 'lumora_app', $appPw, $DbHost, $Port, $TestDatabase)",
        "TEST_MIGRATIONS_DATABASE_URL=$($url -f 'lumora_owner', $ownerPw, $DbHost, $Port, $TestDatabase)"
    )
    if (Test-Path $envFile) { Copy-Item $envFile "$envFile.previous" -Force }
    Set-Content -Path $envFile -Value $lines -Encoding utf8NoBOM

    Write-Host ""
    Write-Host "Done. Nothing existing was dropped or modified."
    Write-Host "  Inspection report : $report"
    Write-Host "  Backup            : $backupDir"
    Write-Host "  Credentials       : backend\.env (git-ignored; passwords not printed)"
}
finally {
    Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
}
