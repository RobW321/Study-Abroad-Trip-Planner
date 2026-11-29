# AI Usage Log

## 1. SQLite Setup

**Commit:** fe17fed
**Tool:** ChatGPT

**Prompt**

Help set up the SQLite database and Trip model for the Study-Abroad-Trip-Planner.

**Disposition**

Accepted

**What changed and why (if modified):**

The suggested structure was adapted to the project's existing package organization.

**How this works (in my own words)**

The Trip model represents a trip as an object with fields such sa name, destination, and dates.
The database connection module creates the SQLite database and manages it.

---

## 2. CRUD Operations

**Commit:** 64071cc
**Tool:** ChatGPT

**Prompt**

Help implement CRUD operations and tests for trips

**Disposition**

Modified

**What changed and why (if modified):**

The approach was adapted to the project's service layer structure and the tests were modified to have more coverage.

**How this works (in my own words)**

The trip service performs create, read, update, and delete operations by executing the SQL queries that are in the parameters against the SQLite. After that, it converts the database rows into Trip objects.

---

## 3. Expense Domain Design and Implementation

**Commit:** 33cd64f
**Tool:** ChatGPT

**Prompt**

Help establish the expense domain separately from the Trip domain

**Disposition**

Modified

**What changed and why (if modified):**

Organized the expense domain into its own model and service modules.

**How this works (in my own words)**

The Expenses domain represents the actual spending that is done and reference a trip through the trip_id field.
By keeping the model separate from the service, we prevent the Trip domain owning info that should be expense-specific.

---

## 4. Expense CRUD Operations

**Commit:** 86e8200
**Tool:** ChatGPT

**Prompt**

Help implement expense CRUD operations and testing.

**Disposition**

Modified

**What changed and why (if modified):**

The implementation was adjusted to match the project's validation rules and database structure.

**How this works (in my own words)**

The Expense CRUD SQL operations through the expense service.
We add additional testing to prevent invalid amounts and check for required fields that may be missing.

---

## 5. Trip and Expense Applications

**Commit:** 6e281da
**Tool:** ChatGPT

**Prompt**

Help create an application service that combines trip and expense information.

**Disposition**

Modified

**What changed and why (if modified):**

The application service was kept separate from the domain services.

**How this works (in my own words)**

The application layer calls both domain services and combines their results.
This allows the Trip and Expense domains to remain separately responsible for their own data.

---

## 6. Trip Test Isolation

**Commit:** 7929a36
**Tool:** ChatGPT

**Prompt**

Help isolate trip tests from the application database.

**Disposition**

Modified

**What changed and why (if modified):**

Tests were changed to use a separate test database rather than modifying the real SQLite database.

**How this works (in my own words)**

Each test uses an isolated database so that the test data does not accidentally change the application's real data.

---

## 6. ADR Documentation

**Commit:** e230987
**Tool:** ChatGPT

**Prompt**

Help update the ADR documentation to explain project decisions and exclusions.

**Disposition**

Modified

**What changed and why (if modified):**

The ADRs were kept to exactly five entries as required by the assignment.

**How this works (in my own words)**

ADRs are meant to record important decisions and the reasonings behind.
It allows whoever reviewing the project to understand its architecture.

---

## 7. README File

**Commit:** 0a943f0
**Tool:** ChatGPT

**Prompt**

Help create a README explaining the project and how to run it.

**Disposition**

Modified

**What changed and why (if modified):**

The README was adapted to the project's actual commands, structure, and testing process.

**How this works (in my own words)**

The README provides important setup instructions, explains the project's architecture, and documents how to run and test the application.

---

## 8. Flask API and Planned Budget

**Commit:** b0c5c81
**Tool:** ChatGPT

**Prompt**

Help convert the interactive application into a Flask application and integrate planned budget for comaprison

**Disposition**

Accepted

**What changed and why (if modified):**

**How this works (in my own words)**

Flask creates HTTP routes that call the application's servic layer. PORT is what lets the runtime choose the server port while 0.0.0.0 allows the application to accept connections from outside the local machine.
As for the plannet budget, a trip stores a planned budget (how much the user expects to spend), while expenses store the actual spending. The application layer subtracts the actual expenses from the planned budget to calculate the remaining budget.

---

**## 9. SQL Server Database Separation and Service Communication**

**Commit:** 33db58c and 472c8ab
**Tool:** ChatGPT

**Prompt**

Help migrate the Trips and Expenses services from a shared SQLite database to separate SQL Server databases. Implement versioned migrations, preserve existing records, and update Expenses to validate trips through HTTP communication with Trips.

**Disposition**

Accepted

**What changed and why (if modified):**

Both services were migrated to independent SQL Server databases, TripsDB and ExpensesDB, with separate database credentials. Each service received its own database connection module, versioned migrations, migration runner, and legacy data import script. Existing record IDs and data were preserved. The Trips database also received a migration adding a nullable notes column.

The Expenses service now calls the Trips API to verify a trip exists before creating an expense. HTTP timeouts and error handling were added for missing trips and service outages. Dockerfiles were created with the dependencies needed for SQL Server connectivity.

**How this works (in my own words):**

Each service reads its DATABASE_URL environment variable to connect to its own SQL Server database using pyodbc. Migration files define schema changes, while the migration runner tracks applied versions in a schema_migrations table to prevent migrations from running more than once.

The import scripts transfer existing SQLite records while preserving their IDs. Since the services no longer share a database, expenses service cannot use a foreign key to verify trips. Instead, it sends an HTTP request to Trips before inserting an expense. If the trip doesn't exist or Trips is unavailable, Expenses returns an appropriate error rather than creating an invalid record.

---

## 10. Docker Compose Environment and Repository Cleanup

**Commit:** 37c2399
**Tool:** ChatGPT

**Prompt**

Help create a Docker Compose environment for the application that runs the Trips service, Expenses service, SQL Server database, and frontend together. Configure database initialization, environment variables, persistent storage, service dependencies, and health checks.

**Disposition**

Accepted

**What changed and why (if modified):**

A Docker Compose configuration was added to run the application components together. The configuration defines the SQL Server database, Trips service, Expenses service, and frontend, along with their ports, environment variables, dependencies, health checks, and persistent database storage.

A database initialization script was added to create the separate Trips and Expenses databases and configure their database users. An `.env.example` file documents the environment variables needed to run the application locally without committing actual credentials.

A Dockerfile was added for the frontend. The existing service Dockerfiles were also cleaned up.

**How this works (in my own words):**

Docker Compose allows the entire application to run through one configuration instead of requiring each component to be started independently. Each service runs in its own container and communicates with the other containers through the Compose network.

SQL Server initializes the Trips and Expenses databases using the initialization script. The application services receive their database connection strings through environment variables, while the frontend communicates with the backend APIs.

Persistent storage keeps database files available when containers are stopped or recreated. Health checks and service dependencies also help ensure that services start in the correct order and can detect when dependencies are ready.

---

## 11. Service Unit Tests and Continuous Integration Pipeline

**Commit:** fe07c3a
**Tool:** ChatGPT

**Prompt**

Help expand automated test coverage for the Trips and Expenses microservices and create a GitHub Actions CI workflow. Add tests for API endpoints, service-layer functionality, validation, error handling, and database interactions. Configure the pipeline to run code quality checks and automated tests when changes are pushed or submitted through pull requests.

**Disposition**

Accepted

**What changed and why (if modified):**

Automated tests were added for both the Trips and Expenses services. The tests cover API endpoints, service-layer behavior, input validation, and error handling.

The application code was also adjusted to make certain behaviors easier to test and to improve consistency in how database and service operations are handled.

A GitHub Actions CI workflow was introduced to automate validation of the project. This established the initial pipeline for running code quality checks and tests rather than relying entirely on manual local verification.

**How this works (in my own words):**

The application separates HTTP request handling from the underlying service logic. Tests can therefore verify API behavior and business logic independently.

The CI workflow runs automatically when the configured GitHub events occur. It checks the code and executes the automated test suite so that problems can be detected before changes are merged into the main branch.

This makes it easier to identify regressions when either microservice is modified.

---

## 12. OpenAPI Specifications and Architecture Validation

**Commit:** 0b3a818
**Tool:** ChatGPT

**Prompt**

Help document the Trips and Expenses APIs using OpenAPI specifications and introduce architecture validation into the CI pipeline. Create API specifications for the available endpoints, define the expected request and response structures, and add a system architecture configuration with a JSON Schema so that architectural changes can be validated automatically.

**Disposition**

Accepted

**What changed and why (if modified):**

OpenAPI specifications were added for both the Trips and Expenses services. These files document their API endpoints, request parameters, response structures, and expected status codes.

A `system.yaml` file was introduced to describe the application's architecture, and `system.schema.json` was added to define the expected structure of that configuration.

The CI workflow was expanded to validate the OpenAPI specifications and check the architecture configuration against its JSON Schema.

Minor adjustments were also made to the legacy import scripts and Expenses service implementation.

**How this works (in my own words):**

OpenAPI provides a structured description of each service's HTTP API. It allows developers and tools to understand which endpoints exist, what data they accept, and what responses they return.

The `system.yaml` file describes the application's components and how they relate to each other. The JSON Schema defines which properties and structures are valid.

During CI, validation tools check the API specifications and architecture configuration. This helps catch documentation errors and unintended architecture configuration changes before they are merged.

---

## 13. CI Workflow Trigger Testing and Configuration

**Commit:** c6ba904
**Tool:** ChatGPT

**Prompt**

Help troubleshoot and refine the GitHub Actions workflow triggers. Ensure the CI workflow runs for the intended push and pull request events, investigate why workflow executions are not starting, and test whether GitHub Actions is available again.

**Disposition**

Partially accepted and modified

**What changed and why (if modified):**

The CI workflow's push trigger configuration was adjusted so that changes to the main branch and other branches could be handled as intended.

Several iterations were made to the workflow while testing GitHub Actions execution and investigating an account billing restriction that prevented hosted jobs from starting.

**How this works (in my own words):**

GitHub Actions uses workflow event triggers to determine when a workflow should run. Push and pull request events can target specific branches, allowing the project to validate feature branches and changes proposed for the main branch.

The workflow configuration was adjusted and tested to ensure the intended events were covered. However, GitHub-hosted executions were blocked by an account billing restriction. The workflow configuration could still be checked locally, but the billing restriction meant that successful hosted execution could not be confirmed through those tests.

---

## 14. Azure CI/CD Deployment Workflows

**Commit:** b2057e2 and 098f074
**Tool:** ChatGPT

**Prompt**

Help create GitHub Actions workflows for deploying the Trips and Expenses microservices and frontend to Azure. Configure the deployment workflow to build and publish container images, authenticate with Azure using GitHub Actions, deploy the services to Azure Container Apps, and publish the frontend. Also restructure CI and CD so deployment only happens after CI succeeds.

**Disposition**

Accepted and modified

**What changed and why (if modified):**

An Azure deployment workflow was introduced in `.github/workflows/cd.yml`. It defines the steps needed to build and publish the Trips and Expenses container images and deploy the application components to Azure.

The workflow also configures Azure authentication and uses the deployment configuration to supply the necessary application settings.

The CI and CD workflow architecture was subsequently revised. Instead of relying on a separate workflow execution event to start deployment, CD now calls the CI workflow as a reusable workflow through `workflow_call`. The deployment job depends on the CI job succeeding.

**How this works (in my own words):**

The CI workflow validates the application before deployment. The CD workflow invokes CI as a reusable workflow, which allows the deployment process to depend directly on the result of those checks.

After CI succeeds, the deployment job builds the service container images, publishes them to GitHub Container Registry, and updates the Azure resources.

The Trips and Expenses services run as separate Azure Container Apps, while the frontend is hosted separately. This keeps the deployment process aligned with the application's microservices architecture.

The workflow uses GitHub Actions secrets and Azure authentication rather than storing credentials directly in the repository.

---

## 15. Architecture Decision Records for Assignment 2

**Commit:** b01398d
**Tool:** ChatGPT

**Prompt**

Help update the architecture decision records to document important architectural choices made during Assignment 2.

**Disposition**

Accepted

**What changed and why (if modified):**

The `ADR.md` file was expanded with additional architecture decision records documenting implementation choices made during Assignment 2.

These entries explain why particular approaches were selected, what alternatives were considered, and how the decisions affect the application's architecture.

**How this works (in my own words):**

Architecture Decision Records provide a history of important technical decisions. Rather than only describing what the application currently does, they explain why the architecture was designed that way.

Each record documents the context behind a decision, the selected approach, alternatives that were considered, and the resulting trade-offs. This makes it easier for future developers to understand the reasoning behind the implementation and evaluate whether a decision should change as the application grows.

---

## 16. Frontend Cold-Start Handling and Documentation Updates

**Commit:** 362a81c
**Tool:** ChatGPT

**Prompt**

Help improve the frontend's handling of backend service cold starts. Since the Trips and Expenses services may take time to become available, implement retry behavior for requests that fail because a service is temporarily starting or unavailable. Provide appropriate user-facing feedback and update the README to document the current application architecture, setup instructions, and deployment process.

**Disposition**

Accepted

**What changed and why (if modified):**

The frontend JavaScript was updated to handle temporary backend unavailability more gracefully. Retry logic was introduced for requests that encounter retryable service errors, allowing the application to recover when a backend service is starting up.

A user-facing message was also added to explain when a service is temporarily unavailable rather than immediately presenting the failure as a permanent application error.

The README was revised to reflect the Assignment 2 architecture and implementation. It documents the microservices, database separation, local setup, API specifications, CI/CD workflows, and Azure deployment.

The `.gitignore` file was also updated.

**How this works (in my own words):**

Azure Container Apps can scale services down to zero replicas when they are not being used. When a request arrives after a service has scaled down, the platform may need to start a new container before the request can be handled.

The frontend now retries certain failed requests instead of assuming that the first failure means the service is permanently unavailable. A delay between attempts gives the backend time to start.

If the service becomes available, the request can succeed without requiring the user to reload the application. If it remains unavailable after the retry attempts, the frontend displays a message explaining the temporary service issue.

The README provides the instructions and architectural context needed to understand, run, and deploy the application.

---

## 17. Azure Deployment Configuration Fixes

**Commit:** a806977
**Tool:** ChatGPT

**Prompt**

Help troubleshoot and correct the Azure deployment configuration. Review the Container Apps environment variables, database connection settings, and architecture configuration to ensure that the deployment workflow references the correct Azure resources and that the system architecture documentation matches the deployed application.

**Disposition**

Accepted

**What changed and why (if modified):**

The Azure deployment workflow was updated to correct configuration issues affecting the deployment of the Trips and Expenses services.

The `system.yaml` architecture configuration was also revised to reflect the current application structure and deployment setup.

These changes helped align the deployment workflow with the actual Azure resources and application configuration.

**How this works (in my own words):**

The deployment workflow supplies configuration to each Azure Container App when deploying a new container revision. Environment variables provide application settings, while secret references allow sensitive connection information to be retrieved from Azure without exposing credentials in the workflow.

The architecture configuration describes the application's components and their relationships. Keeping it synchronized with the deployment configuration helps ensure that the documented architecture accurately represents the deployed system.

---

## 18. CI Pipeline Completion and Microservices Hardening

**Commit:** 532e43d
**Tool:** ChatGPT

**Prompt**

Help complete and harden the CI pipeline and microservices implementation. Review the Dockerfiles, database connection handling, service configuration, and frontend request logic. Improve database connection reliability, add database-specific tests, refine the Docker Compose setup, and ensure the CI and CD workflows validate and deploy the application consistently.

**Disposition**

Accepted and modified

**What changed and why (if modified):**

The CI and CD workflows were refined to improve consistency between validation and deployment.

Both microservices received improvements to their database connection handling. Database connection modules were updated, and tests were added to verify database-related behavior.

The Trips and Expenses Dockerfiles and dependency configurations were adjusted to improve their container builds and runtime setup.

Docker Compose was expanded to better support the local multi-service environment. The frontend JavaScript was also updated to improve request handling and resilience when communicating with the backend services.

The root application, database configuration, system architecture configuration, and existing tests were cleaned up and aligned with the updated implementation.

**How this works (in my own words):**

Each microservice manages its own database connection and communicates with its corresponding SQL Server database using its configured connection string.

The database connection modules centralize connection creation and configuration, making it easier to manage database access consistently. Dedicated tests verify that database connection behavior works as expected and that configuration problems can be detected.

Dockerfiles package each service with its required dependencies, while Docker Compose provides a consistent environment for running the complete application locally.

The CI pipeline validates the application through automated checks and tests. The CD workflow uses the CI result as a prerequisite for deployment, helping prevent deployment when validation fails.

The frontend uses its request-handling logic to communicate with the independent backend services and handle temporary service availability issues.

---

## 19. Automatic Database Migrations During Service Startup

**Commit:** de2ab9c
**Tool:** ChatGPT

**Prompt**

Help configure the Trips and Expenses Dockerfiles so that each service automatically runs its database migration process before starting Gunicorn. Preserve the existing versioned migration system, ensure that a failed migration prevents the application from starting, and verify that the changes work with the existing Docker Compose setup.

**Disposition**

Accepted

**What changed and why (if modified):**

Both service Dockerfiles were updated so their startup commands execute the corresponding migration module before launching Gunicorn.

The Trips service runs `python -m services.trips.migrate`, while the Expenses service runs `python -m services.expenses.migrate`. Gunicorn starts only if the migration command succeeds. The commands use `exec` when launching Gunicorn so that the server process receives container signals correctly.

The existing Docker Compose migration containers were retained. No changes were made to the versioned SQL migration files or existing database records.

**How this works (in my own words):**

When a service container starts, its migration process checks the database's `schema_migrations` table to determine which migrations have already been applied. It applies any outstanding migrations in version order and records each successful migration.

If all migrations succeed, the container starts Gunicorn and begins serving requests. If a migration fails, the startup command stops before Gunicorn launches. This prevents the service from accepting requests with an incomplete database schema.

The migration history also makes the process idempotent. The existing Docker Compose migration containers and the application startup commands can both invoke the migration process without applying the same migration repeatedly.

Both services were rebuilt and recreated using the local Docker Compose environment. Their logs confirmed that previously applied migrations were skipped, migration execution completed, and Gunicorn started afterward. Both health endpoints returned HTTP 200, and existing trip and expense records remained available.

---

**Note on GitHub Actions execution:** The workflow configuration was implemented and locally validated, but hosted GitHub Actions runs were blocked by an account billing restriction during this work. The entries above describe the intended CI/CD behavior and implementation, not a claim that every hosted workflow or deployment completed successfully.