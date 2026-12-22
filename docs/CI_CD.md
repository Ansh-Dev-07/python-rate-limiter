# CI/CD Pipeline

Current Documentation Version: **v1.1.0**

## Overview

Starting with **v0.9.0**, the Python Rate Limiter project uses **GitHub Actions** to automate Continuous Integration (CI).
The CI pipeline validates code quality, runs automated tests, and verifies that a Docker image can be built successfully. These checks help detect issues before changes are integrated into the main branch.
The current implementation provides Continuous Integration only. Automated deployment and image publishing are not part of the pipeline.

## v1.1.0 CI Verification

The v1.1.0 milestone retains the existing GitHub Actions CI pipeline without introducing changes to its workflow configuration.
The workflow continues to validate:
- Automated tests across Python 3.10–3.13.
- Code quality and formatting using Ruff.
- Docker image build success.
The release does not introduce automated deployment, container image publishing, or package publishing.

## Continuous Integration Workflow

The workflow is defined in:

`.github/workflows/ci.yml`

It is triggered by the following GitHub events:
- **Push:** When commits are pushed to the `main` branch.
- **Pull Request:** When a pull request targets the `main` branch.
The workflow contains three jobs:
1. Test
2. Lint
3. Docker Build

## Pipeline Jobs

### 1. Test

The test job runs the automated test suite across multiple Python versions to verify compatibility.

**Configuration:**

- Runner: `ubuntu-latest`
- Python versions: 3.10, 3.11, 3.12, and 3.13
- Redis service: Redis 7
- Test framework: Python `unittest`

**Execution:**

1. Checks out the repository.
2. Starts a Redis 7 service with a health check.
3. Sets up the Python environment using the configured version matrix.
4. Installs the project and its dependencies.
5. Runs the automated test suite using: `python -m unittest discover`
The test suite covers the rate limiter's core functionality, in-memory and Redis backend implementations, and FastAPI integration.

### 2. Lint

The lint job checks code quality and formatting using **Ruff**.
It runs independently of the test job.

**Checks performed:**

- `ruff check .` — identifies linting issues.
- `ruff format --check .` — verifies that files follow the expected formatting rules without modifying them.
This helps maintain consistent code style and catches common code-quality issues.

### 3. Docker Build

The Docker Build job verifies that the application can be packaged into a Docker image.
The Docker Build job depends on both the Test and Lint jobs and runs only after both complete successfully.

**Dependency:**

- Test job: Must succeed.
- Lint job: Must succeed.

**Execution:**

1. Checks out the repository.
2. Builds the Docker image using the project's Dockerfile.
3. Tags the image as: `python-rate-limiter:ci`
The image is built as part of CI verification. It is not automatically pushed to a container registry.
The Docker build validates the current Dockerfile and application packaging configuration without publishing the resulting image.

## Job Dependencies

The pipeline uses the following execution structure:

```text
              GitHub Event
                   |
                Workflow
                   |
           +-------+-------+
           |               |
         Test             Lint
           |               |
           +-------+-------+
                   |
              Docker Build
```

The Test and Lint jobs can run independently. Docker Build runs only after both jobs succeed.
If either Test or Lint fails, the Docker Build job will not execute.

## CI vs. CD

Continuous Integration and Continuous Delivery/Deployment are related but serve different purposes.
| Practice | Purpose | Project Status |
|---|---|---|
| Continuous Integration (CI) | Automatically validates code through tests, linting, and build checks. | Implemented |
| Continuous Delivery (CD) | Automates preparing and delivering validated software for release. | Not implemented |
| Continuous Deployment (CD) | Automatically deploys validated changes to a production environment. | Not implemented |
The current pipeline focuses on validating changes rather than releasing or deploying them.

## Current Scope and Limitations

Introduced in **v0.9.0** and retained through **v1.1.0**, the current CI implementation provides:
- Automated workflow execution through GitHub Actions.
- Testing across Python 3.10–3.13.
- Redis-backed test execution using a Redis 7 service.
- Automated linting and formatting checks with Ruff.
- Docker image build verification.
- Job dependency management to prevent Docker builds when tests or linting fail.
The current implementation does not include:
- Automated application deployment.
- Automatic publishing of Docker images to a container registry.
- Automated PyPI package publishing.
- Production deployment environments.
- Deployment approval workflows.
- Automated release creation.

## Future Improvements

Potential improvements for future versions include:
- Automated Docker image publishing to a container registry.
- Automated package publishing to PyPI.
- Continuous Delivery or Deployment workflows.
- Deployment to a cloud or production environment.
- Environment-specific configuration and deployment management.
- Release automation and deployment approval processes.
These improvements will extend the existing CI pipeline without changing the core rate-limiting architecture.

---

# Summary

The Python Rate Limiter project introduced automated Continuous Integration in **v0.9.0** using GitHub Actions.

The pipeline has been retained through **v1.1.0**, providing automated verification through:
- Automated testing across Python 3.10–3.13.
- Redis 7 service integration for Redis backend tests.
- Ruff linting and formatting checks.
- Docker image build verification.

The **v1.1.0** milestone retains the existing CI workflow while extending the application's public API through structured rate-limit results and updated HTTP response contracts.

The pipeline currently implements Continuous Integration only. Automated deployment, Docker image publishing, and package publishing remain future improvements.

---
