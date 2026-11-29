# Assignment 2 Report: Migrating the Study Abroad Trip Planner to Microservices

**Student:** Robel Wondwosen  
**Repository:** https://github.com/RobW321/Study-Abroad-Trip-Planner  
**Live application:** https://rjwonexstudents2026ui.z1.web.core.windows.net/

## 1. Architecture: From Monolith to Microservices

### Assignment 1: Monolithic architecture

The original Study Abroad Trip Planner was implemented as a single Flask application. It contained two distinct domains: Trip Planning and Expense Tracking. Both domains shared one SQLite database, with the `expenses.trip_id` foreign key referencing the `trips` table. An application service combined information from both domains to provide trip summaries and budget comparisons.

ASSIGNMENT 1 — MONOLITHIC ARCHITECTURE

                    ┌──────────────────┐
                    │   Web Frontend   │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │  Flask Backend   │
                    │                 │
                    │  Trips Domain   │
                    │  Expenses Domain│
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │ SQLite Database │
                    │                 │
                    │ Trips + Expenses│
                    └─────────────────┘

This design was appropriate for Assignment 1 because it kept deployment simple while maintaining logical separation between the two domains.

### Assignment 2: Service separation

For Assignment 2, the application was split into two independently deployable Flask services. The Trips service owns trip creation, retrieval, updates, and deletion. The Expenses service owns expense operations.

The service boundary is between Trip Planning and Expense Tracking. When an expense is created, the Expenses service sends an HTTP request to the Trips service to verify that the referenced trip exists. This replaces the original cross-table foreign key relationship with application-level validation. Outbound requests use timeouts and explicit error handling.

The frontend is now a static website that communicates with both services through their public HTTPS endpoints.

              ASSIGNMENT 2 — MICROSERVICES ARCHITECTURE

                       ┌──────────────────┐
                       │   Web Frontend   │
                       │  (Azure Storage) │
                       └────────┬─────────┘
                                │ HTTP / REST
                    ┌───────────┴───────────┐
                    │                      │
             ┌──────▼───────┐       ┌──────▼────────┐
             │ Trips Service│       │Expenses Service│
             │  Flask API   │◄──────│   Flask API    │
             └──────┬───────┘ HTTP └───────────────┘
                    │              │
             ┌──────▼───────┐ ┌────▼──────────────┐
             │  Trips DB    │ │   Expenses DB    │
             │  SQL Server  │ │   SQL Server     │
             └──────────────┘ └───────────────────┘

The original domain boundary was retained. Each service now owns its data and database, while the Expenses service relies on the Trips API when it needs to validate a trip reference.

## 2. Azure Deployment Architecture

The application is deployed using GitHub Actions and Microsoft Azure. The intended deployment flow begins with a push or pull request to GitHub. CI validates the application, and the CD workflow deploys changes from `main`.

 AZURE DEPLOYMENT ARCHITECTURE

 ┌──────────┐    ┌──────────────┐    ┌──────────────┐
 │  GitHub  │───►│ GitHub       │───►│     GHCR     │
 │   Repo   │    │ Actions CI/CD│    │  Images      │
 └──────────┘    └──────────────┘    └──────┬───────┘
                                           │ Deploy
                              ┌────────────▼────────────┐
                              │   Azure Container Apps  │
                              │                          │
                              │  ┌──────────┐ ┌────────┐│
                              │  │  Trips   │ │Expenses││
                              │  │  Service │ │Service ││
                              │  └────┬─────┘ └───┬────┘│
                              └───────┼───────────┼─────┘
                                      │           │
                              ┌───────▼───┐ ┌─────▼──────┐
                              │  Trips DB │ │ Expenses DB│
                              │ Azure SQL │ │ Azure SQL  │
                              └───────────┘ └────────────┘

 ┌──────────────────────────────┐
 │ Azure Storage                │
 │ rjwonexstudents2026ui         │
 │ Static Website — Frontend    │
 └──────────────────────────────┘

The Azure resources created for the project are:

- Resource group: `rg-rjwon-exstudents2026`
- Container Apps environment: `rjwon-exstudents2026-env`
- Trips Container App: `rjwon-exstudents2026-trips`
- Expenses Container App: `rjwon-exstudents2026-expenses`
- SQL Server: `rjwon-exstudents2026-sql`
- Trips database: `rjwon-exstudents2026-trips-db`
- Expenses database: `rjwon-exstudents2026-expenses-db`
- Storage account: `rjwonexstudents2026ui`
- Container image registry: GitHub Container Registry (`ghcr.io/robw321`)

The frontend is hosted through the storage account's static website feature. The backend services run on Azure Container Apps using the Consumption plan. The SQL databases use serverless compute, with a 0.5-vCore minimum, 1-vCore maximum, and a 60-minute auto-pause delay. Container Apps are configured to scale to zero, reducing idle compute usage at the cost of cold-start delays.

The services expose public HTTPS ingress, with CORS restricted to the frontend origin. Azure credentials are not stored in the repository. GitHub Actions authenticates to Azure through a user-assigned managed identity and OpenID Connect.

## 3. Database Design and Migrations

Each service owns a separate SQL Server database. This prevents either service from directly accessing the other service's tables.

### Trips database

The Trips database contains the `trips` table, with the original trip information and a nullable `notes` field added by the second migration.

TRIPS SERVICE — DATABASE SCHEMA

             ┌─────────────────────────────┐
             │            TRIPS            │
             ├─────────────────────────────┤
             │ PK  id          INT IDENTITY │
             │     name        NVARCHAR(255)│
             │     destination NVARCHAR(255)│
             │     start_date  DATE         │
             │     end_date    DATE         │
             │     planned_budget DECIMAL   │
             │     notes       NVARCHAR(500)│
             │                 NULL         │
             └─────────────────────────────┘
              Database: rjwon-exstudents2026-trips-db
              Migrations: V1, V2 (adds notes)

### Expenses database

The Expenses database contains the `expenses` table. The `trip_id` field stores the identifier of the associated trip, but it is not a foreign key to the Trips database. The Expenses service validates the identifier through an HTTP request to the Trips service.

            EXPENSES SERVICE — DATABASE SCHEMA

             ┌─────────────────────────────┐
             │          EXPENSES           │
             ├─────────────────────────────┤
             │ PK  id          INT IDENTITY │
             │     trip_id     INT NOT NULL │
             │     description NVARCHAR(255)│
             │     amount      DECIMAL(10,2)│
             │     category    NVARCHAR(100)│
             └─────────────────────────────┘
              Database: rjwon-exstudents2026-expenses-db
              Migration: V1

              trip_id is validated through the Trips API;
              it is not a database-level foreign key.

### Migration strategy and Azure evidence

The services use versioned SQL migration files and a `schema_migrations` table to record applied migrations. Migration runners execute unapplied migrations in order and skip migrations already recorded. This makes startup migrations repeatable and prevents already-applied schema changes from running again.

The Trips database contains:
- `V1__create_trips_table.sql`
- `V2__add_notes_to_trips.sql`

The Expenses database contains:
- `V1__create_expenses_table.sql`

The Trips V2 migration adds a nullable `notes` column to the existing table rather than dropping and recreating it. This preserves existing trip records.

Production Azure database inspection confirmed that the Trips database had both migrations recorded and the Expenses database had its V1 migration recorded. The Trips table contained three records, and the Expenses table contained three records at the time of inspection. The `notes` column was present in the Trips database.

## 4. Cross-Service Communication and Partial Failure

The Expenses service depends on the Trips service when validating a trip reference during expense creation. This communication occurs over HTTP, with a configured timeout and error handling.

If the Trips service is unavailable, the Expenses service cannot safely validate the trip reference. It therefore returns a designed error instead of creating an expense without validation or exposing an unhandled stack trace. The services remain independently responsible for their own domains and databases.

The frontend also accounts for temporary service unavailability and cold starts. It retries eligible GET requests after temporary network failures and selected gateway or availability responses, while avoiding automatic POST retries that could create duplicate records.

## 5. CI/CD Pipeline and Deployment Verification

The CI workflow runs automated tests for both services, enforces a minimum coverage threshold of 70% per service, and performs additional quality and architecture checks. These include linting, OpenAPI validation, `system.yaml` schema validation, security analysis, and Docker image builds.

The CD workflow is designed to deploy only from `main`, use SHA-tagged container images, update both Azure Container Apps, generate the production frontend configuration, upload the static website, and perform post-deployment health checks.

Both production service health endpoints returned HTTP 200 with a healthy status and connected database. Production request logs also showed successful API requests from the frontend.

**Successful CD run:** [INSERT LINK TO SUCCESSFUL CD RUN ON MAIN]

**Failed run that was fixed:** [INSERT LINK TO FAILED RUN AND EXPLAIN THE CAUSE AND FIX]

At the time this report was prepared, GitHub Actions jobs were blocked from starting because of an account billing restriction. The GitHub billing dashboard showed no usage charges, and a support request had already been submitted. The live application was corrected manually to use the production API endpoints, but this manual configuration must not be confused with a successful automated CD deployment. The successful CD evidence will be added after the Actions restriction is resolved and the workflow completes.

## 6. Documentation and AI Disclosure

The repository README documents how to run the application locally using Docker Compose, run an individual service, execute automated tests and coverage, configure the Azure deployment, and access the live application. The repository also contains service-specific OpenAPI documents, `system.yaml`, its JSON schema, architecture decision records, and the AI usage log.

### AI disclosure

I acknowledge the use of ChatGPT to assist with the design, implementation, testing, debugging, and documentation of the Study Abroad Trip Planner. The prompts used include requests to separate the application into independent Trips and Expenses services, migrate the databases from SQLite to Azure SQL Server using versioned migrations, implement HTTP communication and error handling between services, configure Docker and GitHub Actions workflows, deploy the application to Azure, and prepare technical documentation. The output of these prompts was used to support implementation, troubleshooting, testing, and documentation. I reviewed and adapted the generated output, made implementation decisions, and documented AI assistance and my understanding of the resulting changes in `AI_Usage.md`.

## Assignment Constraints and Implementation Deviations

Two external platform restrictions affected the implementation and verification of this assignment.

### GitHub Actions billing restriction

The assignment called for CI/CD workflows to be executed and verified through GitHub Actions. However, GitHub prevented workflow jobs from starting because of an account billing restriction. The error indicated that recent account payments had failed or that the spending limit needed to be increased. This occurred even though the billing dashboard showed no usage charges.

A support request was submitted to GitHub, but the restriction prevented the CI and CD workflows from being executed during the assignment verification period. As a result, I could not provide a successful GitHub Actions run demonstrating the complete automated pipeline.

Instead, I performed application verification locally. This included running the service tests and coverage checks, linting, validating the API and architecture configuration, building the Docker images, and testing the complete application using Docker Compose. The local Docker Compose deployment successfully initialized the databases, applied the migrations, started both services, and passed their health checks.

These local checks provided evidence that the application and its components worked, but they do not replace a successful GitHub-hosted CI/CD execution. The automated deployment workflow therefore remains unverified.

### Azure SQL Database Free Offer restriction

The assignment encouraged using the Azure SQL Database Free Offer to reduce deployment costs. I investigated the available SQL Server configurations, but none of the available options simultaneously met the Free Offer eligibility requirements and the Azure subscription's provisioning and policy restrictions.

Rather than use a configuration that could not be provisioned successfully, I deployed the databases using regular pay-as-you-go serverless pricing. The databases use a 0.5-vCore minimum, a 1-vCore maximum, and a 60-minute auto-pause delay to limit idle compute costs.

This means the database deployment does not use the assignment's suggested Free Offer. The deployed SQL databases are operational, but incur regular serverless charges when compute resources are used.

## Conclusion

Assignment 2 transformed the original monolithic Trip Planner into a system composed of independently deployable Trips and Expenses services, each with its own SQL Server database. The static frontend communicates with both services, and the Expenses service validates trip references through the Trips API. Versioned migrations, automated testing, containerization, and Azure hosting provide a foundation for maintaining and deploying the application. The remaining deployment evidence will be completed once GitHub Actions is able to run successfully.
