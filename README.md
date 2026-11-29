# Study Abroad Trip Planner

A cloud-native study-abroad trip planning and expense tracking application built with Flask, Azure SQL, Docker, and Azure Container Apps. The application separates trip planning and expense tracking into independent backend services, with a static frontend hosted on Azure Storage.

This repository contains the application, automated testing, containerization, database migrations, and CI/CD infrastructure developed for Assignment 2.

---

## 1. Project Overview

The Study Abroad Trip Planner helps users organize trips, manage planned budgets, and track actual expenses.

The application has two independent backend services:

1. **Trips Service**
   - Creates, retrieves, updates, and deletes trip information.
   - Stores trip destinations, dates, and planned budgets.
   - Provides trip-related API endpoints.

2. **Expenses Service**
   - Creates, retrieves, updates, and deletes expenses.
   - Associates expenses with trips.
   - Stores expense descriptions, amounts, and categories.

The frontend communicates with both services through HTTP APIs. Each backend service owns its own database, allowing the services to be deployed and maintained independently.

### Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | Azure SQL |
| Database connectivity | pyodbc, Microsoft ODBC Driver 18 |
| Database migrations | SQL migration scripts |
| Containerization | Docker |
| Container hosting | Azure Container Apps |
| Static website hosting | Azure Storage Static Website |
| CI/CD | GitHub Actions |
| Container registry | GitHub Container Registry (GHCR) |
| Authentication | Azure Managed Identity and GitHub OIDC |
| Testing | pytest, pytest-cov |
| Security analysis | Semgrep, Snyk |

---

## 2. System Architecture

The application follows a microservices architecture. The frontend is hosted separately from the backend services, and each service maintains its own database.

```text
                       Users
                         |
                         v
              Azure Storage Static Website
                    HTML / CSS / JS
                         |
                +--------+--------+
                |                 |
                v                 v
          Trips Service     Expenses Service
          Flask API          Flask API
          Port 5001          Port 5002
                |                 |
                v                 v
           Azure SQL          Azure SQL
            trips-db         expenses-db
```

### Trips Service

The Trips Service is responsible for trip planning and planned budgets.

It runs as an independent Flask application in its own Azure Container App and connects exclusively to the Trips database.

### Expenses Service

The Expenses Service manages expenses associated with trips.

It runs independently from the Trips Service and connects exclusively to the Expenses database.

### Frontend

The frontend is a static HTML, CSS, and JavaScript application.

It is hosted using Azure Storage Static Website hosting. Its API endpoints are configured through `ui/config.js`, allowing the frontend to communicate with the deployed backend services.

### Service Communication and CORS

Both Flask services implement CORS handling in their application code.

The allowed frontend origin is supplied through the `UI_ORIGIN` environment variable. The services allow the `Content-Type` request header and the required HTTP methods.

CORS is handled in the Flask applications rather than through Azure Container Apps ingress CORS configuration.

---

## 3. Repository Structure

The main project components are organized as follows:

```text
Study-Abroad-Trip-Planner/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── cd.yml
├── services/
│   ├── trips/
│   │   ├── Dockerfile
│   │   ├── migrations/
│   │   └── ...
│   └── expenses/
│       ├── Dockerfile
│       ├── migrations/
│       └── ...
├── ui/
│   ├── app.js
│   ├── config.js
│   ├── Dockerfile
│   ├── index.html
│   └── styles.css
├── tests/
├── ADR.md
├── AI_Usage.md
├── README.md
└── requirements.txt
```

The Trips and Expenses services have separate application code, Dockerfiles, database migration directories, and database configurations.

---

## 4. Database Design and Migrations

The application uses two separate Azure SQL databases.

| Database | Service | Application user |
|---|---|---|
| `trips-db` | Trips Service | `trips_app` |
| `expenses-db` | Expenses Service | `expenses_app` |

Each service connects only to its own database.

### Database permissions

Each application user has the following database roles:

- `db_ddladmin`: Allows the application user to execute database schema changes required by migrations.
- `db_datareader`: Allows reading database records.
- `db_datawriter`: Allows inserting, updating, and deleting records.

The users are separate contained database users. Their passwords are not stored in the repository.

### Database migrations

Database schema changes are managed through versioned SQL migration scripts.

**Trips migrations:**

- `V1__create_trips_table.sql`
- `V2__add_notes_to_trips.sql`

**Expenses migrations:**

- `V1__create_expenses_table.sql`

Each service has a migration runner that:

1. Creates the `schema_migrations` tracking table if it does not exist.
2. Checks which migrations have already been applied.
3. Executes unapplied migration scripts in sorted order.
4. Records successfully applied migrations.
5. Commits successful changes and rolls back failed migrations.

Migrations are executed separately from normal application startup.

Both services' initial migrations were successfully executed against their respective Azure SQL databases.

### Database connectivity

The services use `pyodbc` and Microsoft ODBC Driver 18 for SQL Server.

The database connection string is supplied through the `DATABASE_URL` environment variable. Azure Container Apps receives this value through a secret reference rather than a plaintext environment variable.

Azure SQL connections use encrypted connections.

---

## 5. Azure Infrastructure

The application is deployed using Azure resources under an Azure for Students subscription.

### Subscription and region selection

The active subscription is **Azure for Students**.

Azure Policy restricts the available deployment regions. The allowed deployment regions were inspected before provisioning resources.

The resource group and application resources were created in the following locations:

| Resource | Region |
|---|---|
| Resource group | Spain Central |
| Storage account | Norway East |
| Container Apps environment | Norway East |
| Trips Container App | Norway East |
| Expenses Container App | Norway East |
| SQL Server | Denmark East |
| Trips database | Denmark East |
| Expenses database | Denmark East |

The resources were split across regions because the applicable subscription and IE management-group policies had different allowed-location restrictions. The SQL free offer was also unavailable in the originally selected region.

### Resource group

The resource group containing the Assignment 2 infrastructure is:

`rg-rjwon-exstudents2026`

It contains the new Storage account, Container Apps environment and applications, SQL Server, and managed identity.

### Registered resource providers

The following Azure resource providers were registered:

- `Microsoft.App`
- `Microsoft.OperationalInsights`
- `Microsoft.Sql`
- `Microsoft.Storage`
- `Microsoft.ManagedIdentity`

### Azure Storage Static Website

The frontend is hosted using an Azure StorageV2 account with Standard_LRS redundancy.

| Setting | Value |
|---|---|
| Storage account | `rjwonexstudents2026ui` |
| Account type | StorageV2 |
| SKU | Standard_LRS |
| Static website | Enabled |
| Index document | `index.html` |

The public frontend endpoint is:

https://rjwonexstudents2026ui.z1.web.core.windows.net/

The frontend is uploaded to the `$web` container by the CD workflow.

### Azure SQL Server

The SQL Server is:

`rjwon-exstudents2026-sql`

Its fully qualified domain name is:

`rjwon-exstudents2026-sql.database.windows.net`

Two independent databases were created:

- `trips-db`
- `expenses-db`

Both databases use:

| Setting | Configuration |
|---|---|
| Edition | General Purpose |
| Compute model | Serverless |
| Hardware family | Gen5 |
| Minimum vCores | 0.5 |
| Maximum vCores | 1 |
| Maximum storage | 32 GB |
| Backup redundancy | Locally redundant |
| Auto-pause delay | 60 minutes |

**Free offer note:** The Azure SQL free offer could not be provisioned under the available subscription and region restrictions. The databases were therefore created using the regular pay-as-you-go serverless configuration. These databases are billable resources. Compute can pause when idle, but storage and other applicable charges may still apply.

### SQL firewall

The SQL Server firewall includes:

- An Azure services access rule.
- A temporary local IP access rule used during database administration and migration setup.

The temporary local IP rule was used to configure database users and execute migrations. It should be removed when no longer required.

### Azure Container Apps

The Container Apps environment is:

`rjwon-exstudents2026-env`

It is deployed in Norway East.

Azure automatically created a Log Analytics workspace for container logging. This workspace is retained as part of the Container Apps environment.

Two Container Apps run the backend services:

| Setting | Trips | Expenses |
|---|---|---|
| Container App | `rjwon-exstudents2026-trips` | `rjwon-exstudents2026-expenses` |
| Target port | 5001 | 5002 |
| Ingress | External | External |
| Minimum replicas | 0 | 0 |
| Maximum replicas | 1 | 1 |
| CPU | 0.25 | 0.25 |
| Memory | 0.5 GiB | 0.5 GiB |

The applications were initially created using the Azure quickstart placeholder image. The CD pipeline replaces these images with the application images published to GitHub Container Registry.

**Trips Service URL:**

https://rjwon-exstudents2026-trips.yellowglacier-275215f0.norwayeast.azurecontainerapps.io/

**Expenses Service URL:**

https://rjwon-exstudents2026-expenses.yellowglacier-275215f0.norwayeast.azurecontainerapps.io/

Both services expose a `/health` endpoint that checks database connectivity.

### Container App environment variables and secrets

Both Container Apps use environment variables to configure their runtime behavior.

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Database connection string, supplied through an Azure secret reference |
| `UI_ORIGIN` | Allowed frontend origin for CORS |

The database connection strings are stored as Container Apps secrets:

- Trips: `trips-db-connection-v2`
- Expenses: `expenses-db-connection-v2`

The `DATABASE_URL` environment variable references the corresponding secret using Azure's `secretref:` syntax.

Database passwords are never committed to GitHub or stored in the README.

---

## 6. GitHub Actions and Azure Authentication

GitHub Actions automates testing, Docker image builds, and deployment.

The repository uses a user-assigned managed identity to authenticate GitHub Actions to Azure without storing a long-lived Azure client secret.

### Managed identity

The managed identity is:

`rjwon-exstudents2026-github`

It has the **Contributor** role scoped only to:

`rg-rjwon-exstudents2026`

This limits the identity's resource-management permissions to the Assignment 2 resource group.

### Federated credentials

The managed identity has a federated credential configured with:

| Setting | Value |
|---|---|
| Issuer | `https://token.actions.githubusercontent.com` |
| Subject | `repo:RobW321/Study-Abroad-Trip-Planner:ref:refs/heads/main` |
| Audience | `api://AzureADTokenExchange` |

GitHub Actions obtains an OIDC token, which Azure exchanges for an access token associated with the managed identity.

This avoids storing an Azure client secret in GitHub.

### Storage permissions

The managed identity also has the **Storage Blob Data Contributor** role on the frontend Storage account.

This allows the deployment workflow to upload the static website files to the `$web` container.

---

## 7. GitHub Repository Configuration

GitHub Actions uses repository secrets and variables to configure Azure authentication and identify the deployment resources.

### Repository secrets

The following secrets are configured under:

GitHub → Repository Settings → Secrets and variables → Actions.

| Secret | Purpose |
|---|---|
| `AZURE_CLIENT_ID` | Managed identity client ID |
| `AZURE_TENANT_ID` | Azure tenant ID |
| `AZURE_SUBSCRIPTION_ID` | Azure subscription ID |
| `TRIPS_DB_PASSWORD` | Trips database application password |
| `EXPENSES_DB_PASSWORD` | Expenses database application password |

Database passwords are stored only as GitHub Actions secrets and Azure Container Apps secrets. They are never committed to the repository.

### Repository variables

| Variable | Value |
|---|---|
| `PREFIX` | `rjwon-exstudents2026` |
| `RESOURCE_GROUP` | `rg-rjwon-exstudents2026` |
| `UI_STORAGE` | `rjwonexstudents2026ui` |

---

## 8. Continuous Integration and Deployment

The repository uses two GitHub Actions workflows:

- `.github/workflows/ci.yml`
- `.github/workflows/cd.yml`

### Continuous Integration

The CI workflow validates the application before deployment.

It includes:

1. Trips service tests.
2. Expenses service tests.
3. Test coverage checks requiring at least 70% coverage.
4. Linting.
5. Architecture and API specification validation.
6. Semgrep static application security testing.
7. Snyk software composition analysis.
8. Docker image builds for both backend services.

The CI Docker builds use Docker Buildx and build both service images without publishing them.

### Continuous Deployment

The CD workflow deploys the application after a successful CI run on the `main` branch.

Its deployment process is:

1. Check out the exact commit that passed CI.
2. Authenticate to GitHub Container Registry.
3. Build and push the Trips Docker image.
4. Build and push the Expenses Docker image.
5. Authenticate to Azure using `azure/login` and the managed identity's OIDC credentials.
6. Update the Trips Container App with the new image and its environment configuration.
7. Update the Expenses Container App with the new image and its environment configuration.
8. Generate the production `ui/config.js` file containing both service URLs.
9. Upload the frontend directory to the Azure Storage `$web` container.
10. Retry the Trips `/health` endpoint until it succeeds or the deployment times out.
11. Retry the Expenses `/health` endpoint until it succeeds or the deployment times out.

The container images are tagged using the commit SHA:

```text
ghcr.io/robw321/study-abroad-trip-planner-trips:<commit-sha>
ghcr.io/robw321/study-abroad-trip-planner-expenses:<commit-sha>
```

The Docker build-and-push steps use:

```yaml
provenance: false
```

This avoids image provenance metadata causing image-pull compatibility issues with Azure Container Apps.

### Frontend production configuration

During deployment, the workflow generates:

```javascript
window.APP_CONFIG = {
  TRIPS_API_URL: "https://rjwon-exstudents2026-trips.yellowglacier-275215f0.norwayeast.azurecontainerapps.io",
  EXPENSES_API_URL: "https://rjwon-exstudents2026-expenses.yellowglacier-275215f0.norwayeast.azurecontainerapps.io"
};
```

This production configuration is generated in the workflow rather than committed over the local development configuration.

### GitHub Container Registry

The backend Docker images are published to GitHub Container Registry.

Azure Container Apps must be able to pull these images. The packages should be configured as public in GitHub's package settings after their first publication, as required by the assignment deployment process.

### Deployment health checks

Both services expose `/health` endpoints.

The CD workflow retries each health endpoint up to 18 times, with a 10-second delay between attempts.

A successful HTTP response indicates that the service is running and can connect to its database. If the health endpoint does not succeed within the retry window, the deployment job fails.

### Workflow trigger implementation

The CD workflow triggers on pushes to `main` and invokes the CI workflow as a reusable workflow through `workflow_call`. Deployment runs only after CI completes successfully.

---

## 9. Database Availability and Cold Starts

The Azure SQL databases and Container Apps use serverless and scale-to-zero configurations to reduce idle compute usage.

When a database has been paused, the first application request may take longer because Azure SQL must resume the database.

During this period, the service may temporarily fail to establish a database connection. Azure Container Apps may also temporarily return a `503` response while the container starts.

The `/health` endpoints check database connectivity, and the CD workflow retries them to allow time for the application and database to become ready.

The frontend should provide a clear retry or starting-up message when a service is temporarily unavailable.

---

## 10. Local Development

The application can be developed locally without deploying to Azure.

### Requirements

- Python
- Docker
- Git

Install Python dependencies:

```bash
pip install -r requirements.txt
```

The local frontend configuration in `ui/config.js` points to the local backend service addresses:

```javascript
window.APP_CONFIG = {
  TRIPS_API_URL: "http://localhost:5001",
  EXPENSES_API_URL: "http://localhost:5002"
};
```

Run the backend services using their respective application entry points and configured ports.

The Trips service listens on port `5001`, and the Expenses service listens on port `5002`.

The frontend can be served locally using a static file server.

### Docker builds

Build the Trips image:

```bash
docker build \
  -f services/trips/Dockerfile \
  -t trips-service .
```

Build the Expenses image:

```bash
docker build \
  -f services/expenses/Dockerfile \
  -t expenses-service .
```

The Dockerfiles install the Microsoft ODBC Driver 18 and the Python dependencies required by each service.

---

## 11. Testing

The backend services use pytest for automated testing.

The CI workflow runs the test suites independently and enforces a minimum coverage threshold of 70%.

Additional CI checks validate application architecture, API specifications, linting, and security.

Run the relevant test suites locally using the repository's configured pytest commands.

---

## 12. Professor Read Access

The following IE University accounts have been assigned the Azure **Reader** role on the Assignment 2 resource group:

| Account | Role |
|---|---|
| `amartini@faculty.ie.edu` | Reader |
| `bserra@faculty.ie.edu` | Reader |

The role assignments are scoped to:

`rg-rjwon-exstudents2026`

This allows the professors to inspect the Azure deployment and its resources without granting permission to modify them.

---

## 13. Security and Configuration Practices

The deployment follows these security practices:

- Azure authentication uses GitHub OIDC and a user-assigned managed identity.
- The managed identity's Contributor permission is scoped to the Assignment 2 resource group.
- The managed identity receives separate Storage Blob Data Contributor access to the frontend Storage account.
- Database connection strings are stored as Azure Container Apps secrets.
- Database passwords are stored in GitHub Actions secrets.
- Application database users are separated by service.
- The frontend origin is configured through environment variables.
- Static analysis and dependency security checks run in CI.
- Credentials and passwords are not committed to the repository.

---

## 14. Assignment 2 Deployment Resources

| Resource | Azure name |
|---|---|
| Resource group | `rg-rjwon-exstudents2026` |
| Storage account | `rjwonexstudents2026ui` |
| SQL Server | `rjwon-exstudents2026-sql` |
| Trips database | `trips-db` |
| Expenses database | `expenses-db` |
| Container Apps environment | `rjwon-exstudents2026-env` |
| Trips Container App | `rjwon-exstudents2026-trips` |
| Expenses Container App | `rjwon-exstudents2026-expenses` |
| Managed identity | `rjwon-exstudents2026-github` |

**Frontend URL:**

https://rjwonexstudents2026ui.z1.web.core.windows.net/

**Trips API:**

https://rjwon-exstudents2026-trips.yellowglacier-275215f0.norwayeast.azurecontainerapps.io/

**Expenses API:**

https://rjwon-exstudents2026-expenses.yellowglacier-275215f0.norwayeast.azurecontainerapps.io/

---

## 15. Important Deployment Notes

- The Azure SQL databases were provisioned using regular pay-as-you-go serverless pricing because the free offer was unavailable.
- The resource regions reflect the actual Azure Policy restrictions applied to the subscription.
- The Azure Log Analytics workspace created with the Container Apps environment should be retained.
- Database passwords and other credentials must never be added to this README or committed to Git.
- After the initial deployment, application changes should be delivered through the CI/CD pipeline rather than manually updating the deployed application resources.

---

## Assignment Constraints and Implementation Deviations

Two external platform restrictions affected the assignment requirements:

### GitHub Actions execution

GitHub blocked workflow jobs from starting because of an account billing restriction, despite the billing dashboard showing no usage charges. A support request was submitted, but the restriction prevented verification of the GitHub-hosted CI/CD workflows.

Application verification was therefore performed locally. This included service tests, coverage checks, linting, API and architecture validation, Docker image builds, and a successful full-stack Docker Compose run. The local checks verified application functionality but do not constitute a successful GitHub Actions CI/CD run. Automated deployment through the workflow remains unverified.

### Azure SQL Database Free Offer

The Azure SQL Database Free Offer was not used because none of the available SQL Server configurations simultaneously satisfied Free Offer compatibility and the subscription's provisioning and policy restrictions.

The databases were instead deployed using regular pay-as-you-go serverless pricing, configured with a 0.5-vCore minimum, 1-vCore maximum, and 60-minute auto-pause delay. This allowed the databases to be provisioned and used by the deployed application.

---

## 16. Running Locally with Docker Compose

### Prerequisites

- Docker Desktop installed and running.
- Git.

### Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/RobelW321/Study-Abroad-Trip-Planner.git
   cd Study-Abroad-Trip-Planner
   ```

2. Create your local environment file:

   ```bash
   cp .env.example .env
   ```

3. Open `.env` and replace the placeholder values with strong passwords for:

   - `MSSQL_SA_PASSWORD`
   - `TRIPS_DB_PASSWORD`
   - `EXPENSES_DB_PASSWORD`

   Do not commit `.env` or share its contents.

4. Start the application:

   ```bash
   docker compose up --build
   ```

   Docker Compose starts SQL Server, initializes the databases and application logins, applies each service's database migrations, and starts the Trips, Expenses, and UI containers.

5. Open the application:

   http://localhost:8080

### Stopping the Application

```bash
docker compose down
```

Database data is persisted in the Docker volume, so stopping the containers does not delete your data.

To start the application again, run:

```bash
docker compose up -d
```

### Architecture and API Specifications

The architecture is documented in `system.yaml`, validated against `system.schema.json`, and each backend service provides an OpenAPI specification:

- `services/trips/openapi.yaml`
- `services/expenses/openapi.yaml`
