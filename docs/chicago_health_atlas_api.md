# Chicago Health Atlas / public health data client

This module adds a small, read-only Python client for bringing public Chicago
community-health indicators into Make DEEP Human Chat Too workflows. It uses
Python's standard library only and is deliberately separate from the CTE models
and dialogue-generation code.

## Dataset configuration

The repository does not identify a Chicago Health Atlas API endpoint, dataset
ID, or field schema. Rather than guessing those details, this adapter uses the
Chicago Data Portal's Socrata API and requires the caller to supply the ID of a
verified public dataset. Choose an aggregate/community-level dataset and check
its field names and usage terms on its source page before using it. The source
may be hosted elsewhere; configure `base_url` for a compatible Socrata resource
endpoint in that case.

```python
from code.health_atlas import ChicagoHealthAtlasClient

client = ChicagoHealthAtlasClient(
    dataset_id="abcd-1234",  # replace with the verified dataset resource ID
)
records = client.get_community_area(
    "Austin",
    area_column="community_area_name",  # use the selected dataset's real column
    limit=100,
)
```

`CHICAGO_HEALTH_ATLAS_APP_TOKEN` can be set for Socrata application-token
access; it is optional for many public datasets. `CHICAGO_HEALTH_ATLAS_BASE_URL`
can override the resource root (default:
`https://data.cityofchicago.org/resource`). A token is sent only in the request
header and should not be committed to this repository.

## API

- `ChicagoHealthAtlasClient(dataset_id, app_token=None, base_url=None, timeout=10)`
- `query(filters=None, limit=100, offset=0)` returns a page of JSON record objects.
- `get_community_area(name, area_column="community_area", limit=100)` fetches
  records matching one community-area field.
- `HealthAtlasAPIError` represents transport and upstream-response failures.

Limits are capped at 1,000 records per request. Filter columns are validated,
and filter values are encoded as escaped string literals. Calls are read-only;
this module does not cache, persist, or transmit personal health information.

## Tests

Run the mocked, network-free tests from the repository root:

```bash
python -m unittest discover -s code/health_atlas/tests -v
```

## Responsible use

Use only public, aggregate data, follow the dataset's license/attribution
requirements, and avoid using small-area values to infer information about
individuals. Health indicators are population-level context, not a diagnosis,
treatment recommendation, or substitute for clinical judgment. Do not feed
identifiable patient details into API filters or generated dialogue prompts.
