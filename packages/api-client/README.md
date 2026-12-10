# @arogyarakshak/api-client

Typed client for the [ArogyaRakshak](https://github.com/Viraj281105/Arogyarakshak) REST API
(`/api/v1`). The types are generated from the API's committed OpenAPI contract
(`docs/api/openapi.json`), so a call that does not match the API fails to type-check.

```ts
import { createClient, isApiError } from "@arogyarakshak/api-client";

const api = createClient({ baseUrl: "https://arogya.example.org", credentials: () => "include" });
```

Session cookies are sent only when `credentials` returns `"include"`; the API decides who may
read a case. Errors are normalised to `ApiError` (`isApiError`).

Part of a student project. Not medical, legal or financial advice. GNU AGPL-3.0 licence.
