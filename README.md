
# Data Quality Pipeline

A professional Python-based data quality pipeline
for automated data ingestion, validation,
transformation and storage.

## Architecture

API → Extraction → Pydantic Validation
→ Great Expectations → Data Cleaning
→ PostgreSQL → Monitoring

## Technology Stack

- Python 3.11+
- Pydantic
- Great Expectations
- Pandas
- SQLAlchemy
- PostgreSQL
- Pytest
- Ruff
- Docker
- GitHub Actions

## Main Features

- REST API data extraction
- Schema validation
- Data quality expectations
- Data cleaning and transformation
- Invalid record quarantine
- PostgreSQL storage
- Structured JSON logging
- Automated testing
- Docker containerization
- CI/CD automation

## Project Structure

```text
app/
tests/
sql/
great_expectations/
logs/
data/
.github/
```

## Installation

Clone the repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd data_quality_pipeline
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env`
and configure your local environment.

## Testing

```bash
pytest
```

## Code Quality

```bash
ruff check app tests
ruff format --check app tests
```

## Docker

```bash
docker compose up --build
```

## License

MIT
