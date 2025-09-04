# Bari AI Mandates App

![technology Python](https://img.shields.io/badge/technology-python-blue.svg) ![Python 3.11](https://img.shields.io/badge/python-3.11-green.svg) ![AutoGen Badge](https://img.shields.io/badge/autogen-with_AI-orange)

## Overview

Bari AI Mandates App is a specialized Flask-based service designed to analyze payment card mandates from Mastercard and Visa. The application leverages Large Language Model (LLM) technology to extract insights from mandate documents, enabling automated analysis of requirements and changes from card network issuers.

The application processes mandate documents stored in Google Drive, performs analysis using AI, and provides structured data about mandate requirements through a REST API interface.

## Technologies

- **Framework**: Flask 2.x, Flask-RESTX
- **Python Version**: 3.11
- **Database**: MySQL
- **AI/ML**: melitk-genai integration
- **Authentication**: Google OAuth2
- **Infrastructure**: Docker, Fury
- **Monitoring**: NewRelic
- **Documentation**: OpenTelemetry

## Architecture

The application follows a structured architecture:

```mermaid
graph TD
    A[HTTP Controllers] --> B[Application Services]
    B --> C[Domain Models]
    B --> D[Storage]
    D --> E[(MySQL Database)]
    B --> F[Infrastructure]
    F --> G[Google Drive API]
    F --> H[LLM Service]
```

### Folder Structure

- **app/** - Main application package
  - **application/** - Application services and business logic
  - **config/** - Configuration management
  - **domain/** - Domain models and entities
  - **http/** - HTTP controllers and API endpoints
  - **infra/** - Infrastructure integrations (LLM, Google Drive)
  - **storage/** - Data access and repository implementations
- **migrations/** - Database migrations
- **tests/** - Unit and integration tests
- **docs/** - Documentation files

## Installation

### Prerequisites

- Python 3.11+
- Poetry
- Docker and Docker Compose
- Google Cloud credentials for API access

### Local Setup

1. Clone the repository:
   ```bash
   git clone [repository-url]
   cd bari-ai-mandates-app
   ```

2. Install dependencies:
   ```bash
   poetry install
   ```

3. Set up local MySQL database:
   ```bash
   docker-compose up -d mysql-mandates
   ```

4. Configure environment variables:
   ```bash
   cp .env.example .env
   # Update .env with required settings
   ```

5. Run the application:
   ```bash
   poetry run flask run
   ```

### Running with Docker

```bash
# Build and run the Docker container
docker build -t bari-ai-mandates-app .
docker run -p 8080:8080 bari-ai-mandates-app
```

## Usage

### API Endpoints

The application exposes several REST API endpoints:

- `GET /ping` - Service health check
- `GET /analysis` - Retrieve mandate analysis results
- `POST /analysis` - Start a new mandate analysis
- `GET /question` - Retrieve analysis questions
- `GET /release` - Get information about releases
- `POST /chat` - Interact with the mandate analysis chat interface

For complete API documentation, refer to the SpecHub link: [API Specifications](https://web.furycloud.io/bari-ai-mandates-app/specs-hub/)

### Command Line Interface

You can also run the application from the command line:

```bash
# Activate the virtual environment
poetry shell

# Set Flask debug mode (optional)
export FLASK_DEBUG=1

# Run the Flask app
flask run
```

## Development

### Code Quality Tools

This project uses several code quality tools:

- **Black**: Code formatting
- **Flake8**: Style guide enforcement
- **Pylint**: Static code analysis
- **MyPy**: Type checking
- **Bandit**: Security linting
- **Pre-commit**: Git hooks for code quality checks

To install pre-commit hooks:

```bash
poetry run pre-commit install
```

### Testing

Run tests with pytest:

```bash
# Run all tests
poetry run pytest

# Run with coverage report
poetry run pytest --cov=app
```

## Contributing

We welcome contributions to the Bari AI Mandates App! Please read our [Contributing Guidelines](CONTRIBUTING.md) and [Coding Guidelines](CODING_GUIDELINES.md) before submitting a pull request.

The contribution process follows these steps:

1. Create an issue for bug reports or feature requests
2. Fork the repository
3. Make your changes following the coding guidelines
4. Submit a pull request linking to the original issue
5. Wait for review from maintainers

## Documentation

For additional documentation, please refer to: [Bari AI Mandates App Documentation](https://web.furycloud.io/workspace/documentation/bari-ai-mandates-app)

## License and Authors

Copyright © MercadoLibre. All rights reserved.

### Contributors

- Santiago Gonzalez <santiago.ggonzalez@mercadolibre.com.co>
- Cosme Escobedo <cosme.escobedo@mercadolibre.com.mx>
- Joaquin Ramirez <joaquin.ramirez@mercadolibre.com.mx>
- Angelica Marin <angelica.marin@mercadolibre.com.co>
